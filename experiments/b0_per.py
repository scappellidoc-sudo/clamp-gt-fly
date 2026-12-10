"""Benchmark B0: proboscis extension (PER) without metabolic state.

Sugar GRNs (Shiu et al. 2024 list, 20 neurons in FAFB v783) are driven at each input rate;
MN9 left and right are read. With --t-pre 0 (default) the stimulus starts at t = 0 as in
Shiu; with --t-pre 200 it follows the v0.3 protocol (200 ms of state, then stimulus).

    python experiments/b0_per.py --seeds 10 --rates 0 10 25 50 100 200 --out runs/b0
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flystate import data, engine, neurons, readout  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rates", type=float, nargs="+", default=[0, 10, 25, 50, 100, 200])
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--t-run", type=float, default=1000.0, help="trial length, ms")
    ap.add_argument("--t-pre", type=float, default=0.0, help="stimulus onset, ms")
    ap.add_argument("--batch", type=int, default=30, help="trials per batch (memory)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, default=Path("runs/b0"))
    a = ap.parse_args(argv)

    con = data.load()
    net = engine.Network(con)
    sugar = con.index_of(neurons.ids("GRN_sugar_Shiu_example"), strict=True)
    mn9 = con.index_of(neurons.ids("PER_output_MN9", side="left") + neurons.ids("PER_output_MN9", side="right"), strict=True)

    conds = np.repeat(np.asarray(a.rates, float), a.seeds)  # one trial per (rate, seed)
    tables, t0 = [], time.time()
    for k in range(0, len(conds), a.batch):
        chunk = conds[k:k + a.batch]
        res = net.run(len(chunk), a.t_run, [engine.Stimulus(sugar, chunk, t_on=a.t_pre, name="sugar_GRN")],
                      seed=a.seed + k)
        df = readout.effector_table(res, mn9, ["MN9_L", "MN9_R"], t_on=a.t_pre)
        df["trial"] += k
        df["input_hz"] = chunk[df.trial - k]
        tables.append(df)
        print(f"  trials {k}-{k + len(chunk) - 1} done, {time.time() - t0:.0f} s", flush=True)

    import pandas as pd
    df = pd.concat(tables, ignore_index=True)
    summ = readout.summarise(df, ["input_hz", "neuron"])
    a.out.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.out / "trials.csv", index=False)
    summ.to_csv(a.out / "summary.csv", index=False)
    (a.out / "config.json").write_text(json.dumps({**vars(a), "out": str(a.out), "dataset": con.dataset,
                                                   "n_sugar_grn": int(len(sugar)), "wall_s": round(time.time() - t0)}, indent=2))
    print(summ.to_string(index=False))


if __name__ == "__main__":
    main()
