"""Sweeps described by a YAML config, split into independent jobs (one per variant x input rate).

    python experiments/sweep.py matrix configs/t0_hardening.yaml          # JSON list of jobs, for CI
    python experiments/sweep.py run configs/t0_hardening.yaml base 100 --out out/
    python experiments/sweep.py report configs/t0_hardening.yaml --in out/ --out report/

Each job writes:
    trials_<variant>_<rate>.csv   effector readout per trial (rate, peak, latency, response)
    neurons_<variant>_<rate>.csv  mean rate of every neuron that spiked, over the trials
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
from flystate import data, engine, neurons, readout  # noqa: E402


def load_cfg(path):
    cfg = yaml.safe_load(Path(path).read_text())
    cfg["_variants"] = {k: {**cfg["defaults"], **(v or {})} for k, v in cfg["variants"].items()}
    return cfg


def matrix(cfg):
    jobs = [{"kind": "flystate", "variant": v, "rate": r} for v in cfg["_variants"] for r in cfg["rates"]]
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
    for role in cfg["readout"]["roles"]:
        t = neurons.table()
        t = t[t.role == role].sort_values(["side", "root_id"])
        for _, r in t.iterrows():
            labs.append(f"{r.cell_type}_{r.side[0].upper()}_{str(r.root_id)[-4:]}" if role != "PER_output_MN9"
                        else f"MN9_{r.side[0].upper()}")
            ids.append(int(r.root_id))
    return labs, ids


def run_job(cfg, variant, rate, out: Path, seed=0):
    v = cfg["_variants"][variant]
    con = data.load()
    net = engine.make_network(con, backend=v.get("backend", "numpy"), dtype=v.get("dtype", "float32"),
                              w_syn=engine.DEFAULTS["w_syn"] * v["w_scale"])
    stim = con.index_of(stim_ids(v["stim"]), strict=True)
    labs, rid = readout_ids(cfg)
    ridx = con.index_of(rid, strict=True)
    n, bsz, t0 = cfg["seeds"], cfg["batch"], time.time()
    tables, counts = [], np.zeros(con.n)
    for k in range(0, n, bsz):
        m = min(bsz, n - k)
        res = net.run(m, cfg["t_run"], [engine.Stimulus(stim, float(rate), t_on=v["t_pre"])],
                      seed=zlib.crc32(f"{variant}|{rate:g}|{k}|{seed}".encode()))
        df = readout.effector_table(res, ridx, labs, t_on=v["t_pre"], p_thresh_hz=cfg["readout"]["p_thresh_hz"])
        df["trial"] += k
        tables.append(df)
        sel = res.t >= v["t_pre"]
        counts += np.bincount(res.idx[sel], minlength=con.n)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.concat(tables, ignore_index=True)
    df.insert(0, "variant", variant)
    df.insert(1, "input_hz", rate)
    df.to_csv(out / f"trials_{variant}_{rate:g}.csv", index=False)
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
        from report_t0 import report  # noqa: E402
        report(cfg, a.inp, a.out)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
