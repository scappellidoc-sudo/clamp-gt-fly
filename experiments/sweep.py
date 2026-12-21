"""Sweeps described by a YAML config, split into independent jobs (one per variant x input rate).

    python experiments/sweep.py matrix configs/t0_hardening.yaml          # JSON list of jobs, for CI
    python experiments/sweep.py run configs/t0_hardening.yaml base 100 --out out/
    python experiments/sweep.py report configs/t0_hardening.yaml --in out/ --out report/

Each job writes:
    trials_<variant>_<rate>.csv   effector readout per trial (rate, peak, latency, response)
    neurons_<variant>_<rate>.csv  mean rate of every neuron that spiked, over the trials
    groups_<variant>_<rate>.csv   mean rate of each group_readout role, per trial
    cells_<variant>_<rate>.csv    rate of every neuron of those roles, per trial, zeros included
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from flystate import data, engine, neurons, readout, state  # noqa: E402


def load_cfg(path):
    cfg = yaml.safe_load(Path(path).read_text())
    variants = {k: {**cfg["defaults"], **(v or {})} for k, v in (cfg.get("variants") or {}).items()}
    # arms x grid: one variant per arm and combination of hunger level and bitter rate
    for arm, a in (cfg.get("arms") or {}).items():
        a = {**cfg["defaults"], **(a or {})}
        for h in a.get("hunger_levels", [None]):
            for bh in a.get("bitter_levels", [0]):
                for g in a.get("glucose_levels", [None]):
                    for f in a.get("fructose_levels", [None]):
                        name = (arm + ("" if h is None else f"_h{h:g}") + (f"_b{bh:g}" if bh else "")
                                + ("" if g is None else f"_g{g:g}")
                                + ("" if f is None else f"_f{f:g}"))
                        variants[name] = {**a, "arm": arm, "hunger": h, "bitter_hz": bh,
                                          "glucose_mm": g, "fructose_mm": f}
    cfg["_variants"] = variants
    return cfg


def matrix(cfg):
    jobs = [{"kind": "flystate", "variant": v, "rate": r} for v, d in cfg["_variants"].items() for r in d.get("rates", cfg["rates"])]
    if "brian2" in cfg:
        jobs += [{"kind": "brian2", "variant": cfg["brian2"]["variant"], "rate": r} for r in cfg["rates"]]
    return jobs


def stim_ids(spec):
    out = []
    for s in spec:
        out += neurons.ids(s["role"], side=s.get("side"))
    return sorted(set(out))


def readout_ids(cfg):
    labs, ids = [], []
    for spec in cfg["readout"]["roles"]:
        role, side = (spec["role"], spec.get("side")) if isinstance(spec, dict) else (spec, None)
        t = neurons.table()
        t = t[t.role == role].sort_values(["side", "root_id"])
        if side:
            t = t[t.side == side]
        for _, r in t.iterrows():
            labs.append(f"{r.cell_type}_{r.side[0].upper()}_{str(r.root_id)[-4:]}" if role != "PER_output_MN9"
                        else f"MN9_{r.side[0].upper()}")
            ids.append(int(r.root_id))
    return labs, ids


def state_arrays(v, con):
    """Clamped state of a variant as per-neuron arrays (shared by all trials), or None.

    `hunger` is the generic hunger variable of X1; `glucose_mm` and `fructose_mm` clamp
    haemolymph glucose and fructose, which the rules of coupling.yaml read as G and F
    (trehalose is `trehalose_mm`, 0 unless given).
    """
    if not (v.get("layers") or v.get("inline_rules")):
        return None
    if v.get("hunger") is None and v.get("glucose_mm") is None and v.get("fructose_mm") is None:
        return None
    rules = state.load_rules(layers=set(v["layers"])) if v.get("layers") else []
    if v.get("rules"):
        rules = [r for r in rules if r["name"] in set(v["rules"])]
    rules = rules + list(v.get("inline_rules") or [])
    h = None if v.get("hunger") is None else float(v["hunger"])
    levels = {} if h is None else {"hunger": h, "satiety": 1.0 - h}
    g = v.get("glucose_mm")
    f = v.get("fructose_mm")
    ms = state.MetabolicState(G=0.0 if g is None else float(g),
                              T=float(v.get("trehalose_mm", 0.0)),
                              F=0.0 if f is None else float(f), levels=levels)
    sa = state.apply([ms], con, rules)
    first = lambda x: None if x is None else x[0]
    return engine.StateArrays(drive_hz=first(sa.drive_hz), dv_th=first(sa.dv_th), out_gain=first(sa.out_gain))


def run_job(cfg, variant, rate, out: Path, seed=0):
    v = cfg["_variants"][variant]
    con = data.load()
    net = engine.make_network(con, backend=v.get("backend", "numpy"), dtype=v.get("dtype", "float32"),
                              w_syn=engine.DEFAULTS["w_syn"] * v["w_scale"])
    stim = con.index_of(stim_ids(v["stim"]), strict=True) if v.get("stim") else np.zeros(0, dtype=np.int64)
    stimuli = [engine.Stimulus(stim, float(rate), t_on=v["t_pre"], weight_mv=v.get("stim_weight_mv"))] if len(stim) else []
    if v.get("background"):
        # background activity: weak independent Poisson input on every neuron, for the whole trial
        bg = v["background"]
        stimuli.append(engine.Stimulus(np.arange(con.n), float(bg["rate_hz"]), name="background",
                                       weight_mv=float(bg["weight_mv"])))
    if v.get("bitter_hz"):
        bit = con.index_of(stim_ids(v["bitter"]), strict=True)
        stimuli.append(engine.Stimulus(bit, float(v["bitter_hz"]), t_on=v["t_pre"], name="bitter",
                                       weight_mv=v.get("bitter_weight_mv")))
    sa = state_arrays(v, con)
    labs, rid = readout_ids(cfg)
    ridx = con.index_of(rid, strict=True)
    silence = con.index_of(v["silence"], strict=True) if v.get("silence") else None
    groups = {g: con.index_of(neurons.ids(g), strict=True) for g in cfg.get("group_readout", [])}
    gmeta = neurons.table().drop_duplicates("root_id").set_index("root_id") if groups else None
    grows, crows = [], []
    n, bsz, t0 = cfg["seeds"], cfg["batch"], time.time()
    tables, counts = [], np.zeros(con.n)
    for k in range(0, n, bsz):
        m = min(bsz, n - k)
        res = net.run(m, cfg["t_run"], stimuli, sa, silence=silence,
                      seed=zlib.crc32(f"{variant}|{rate:g}|{k}|{seed}".encode()))
        for g, gi in groups.items():
            # trial x neuron, before any averaging: the group mean hides neurons of the same
            # class that move in opposite directions (Endres et al. 2026, preprint
            # doi:10.64898/2026.09.08.750118), so both the mean and the members are written out
            rr = res.rates(gi, v["t_pre"], cfg["t_run"])
            gr = rr.mean(1)
            grows += [dict(trial=k + b, group=g, rate_hz=float(gr[b])) for b in range(m)]
            for j, ci in enumerate(gi):
                rid_j = int(con.root_ids[ci])
                meta = gmeta.loc[rid_j] if rid_j in gmeta.index else None
                for b in range(m):
                    crows.append(dict(trial=k + b, group=g, root_id=rid_j,
                                      cell_type=None if meta is None else meta.cell_type,
                                      side=None if meta is None else meta.side,
                                      rate_hz=float(rr[b, j])))
        df = readout.effector_table(res, ridx, labs, t_on=v["t_pre"], p_thresh_hz=cfg["readout"]["p_thresh_hz"])
        df["trial"] += k
        tables.append(df)
        sel = res.t >= v["t_pre"]
        counts += np.bincount(res.idx[sel], minlength=con.n)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.concat(tables, ignore_index=True)
    df.insert(0, "variant", variant)
    df.insert(1, "input_hz", rate)
    df.insert(2, "arm", v.get("arm", variant))
    df.insert(3, "hunger", v.get("hunger"))
    df.insert(4, "bitter_hz", v.get("bitter_hz", 0))
    df.insert(5, "glucose_mm", v.get("glucose_mm"))
    df.insert(6, "fructose_mm", v.get("fructose_mm"))
    df.to_csv(out / f"trials_{variant}_{rate:g}.csv", index=False)
    if grows:
        gdf = pd.DataFrame(grows)
        gdf.insert(0, "variant", variant)
        gdf.insert(1, "input_hz", rate)
        gdf.to_csv(out / f"groups_{variant}_{rate:g}.csv", index=False)
    if crows:
        cdf = pd.DataFrame(crows)
        cdf.insert(0, "variant", variant)
        cdf.insert(1, "input_hz", rate)
        cdf.to_csv(out / f"cells_{variant}_{rate:g}.csv", index=False)
    win_s = (cfg["t_run"] - v["t_pre"]) / 1000.0
    nz = np.nonzero(counts)[0]
    pd.DataFrame({"variant": variant, "input_hz": rate, "root_id": con.root_ids[nz],
                  "rate_hz": counts[nz] / n / win_s}).to_csv(out / f"neurons_{variant}_{rate:g}.csv", index=False)
    dt_run = time.time() - t0
    pd.DataFrame([{"variant": variant, "input_hz": rate, "backend": v.get("backend", "numpy"),
                   "dtype": v.get("dtype", "float32"), "device": str(getattr(net, "device", "cpu")),
                   "trials": n, "batch": bsz, "seconds": round(dt_run, 1)}]).to_csv(out / f"timing_{variant}_{rate:g}.csv", index=False)
    print(f"{variant} {rate:g} Hz: {n} trials, {len(stim)} stimulated, {dt_run:.0f} s", flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("matrix"); m.add_argument("config")
    r = sub.add_parser("run"); r.add_argument("config"); r.add_argument("variant"); r.add_argument("rate", type=float)
    r.add_argument("--out", type=Path, default=Path("out")); r.add_argument("--seeds", type=int)
    p = sub.add_parser("report"); p.add_argument("config"); p.add_argument("--in", dest="inp", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path("report"))
    a = ap.parse_args(argv)
    cfg = load_cfg(a.config)
    if a.cmd == "matrix":
        print(json.dumps(matrix(cfg)))
    elif a.cmd == "run":
        if a.seeds:
            cfg["seeds"] = a.seeds
        run_job(cfg, a.variant, a.rate, a.out)
    else:
        import importlib
        importlib.import_module(cfg.get("report", "report_t0")).report(cfg, a.inp, a.out)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
