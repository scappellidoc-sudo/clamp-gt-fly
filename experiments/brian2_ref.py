"""Reference run with the original Brian2 code of Shiu et al. 2024 (philshiu/Drosophila_brain_model).

    python experiments/brian2_ref.py --shiu path/to/Drosophila_brain_model --rate 100 --trials 30 --out out/

Writes the same two files as `sweep.py run`, with variant 'brian2', so the report can compare them.
Only the base variant (Shiu sugar list, stimulus from t = 0, default w_syn) is supported.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from flystate import data, neurons  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shiu", type=Path, required=True)
    ap.add_argument("--rate", type=float, required=True)
    ap.add_argument("--trials", type=int, default=30)
    ap.add_argument("--n-proc", type=int, default=-1)
    ap.add_argument("--out", type=Path, default=Path("out"))
    a = ap.parse_args()
    sys.path.insert(0, str(a.shiu))
    from brian2 import Hz
    from model import default_params, run_exp

    con = data.load()
    comp, conn = data.DATA_DIR / "Completeness_783.csv", data.DATA_DIR / "Connectivity_783.parquet"
    params = dict(default_params, n_run=a.trials, r_poi=a.rate * Hz)
    sugar = neurons.ids("GRN_sugar_Shiu_example")
    tmp = a.out / "brian2_raw"
    tmp.mkdir(parents=True, exist_ok=True)
    name = f"brian2_{a.rate:g}"
    t0 = time.time()
    if a.rate > 0:
        run_exp(exp_name=name, neu_exc=sugar, path_res=tmp, path_comp=comp, path_con=conn, params=params,
                n_proc=a.n_proc, force_overwrite=True)
        sp = pd.read_parquet(tmp / f"{name}.parquet")
    else:
        sp = pd.DataFrame({"t": [], "trial": [], "flywire_id": []})
    labs = {r: f"MN9_{s[0].upper()}" for s in ("left", "right") for r in neurons.ids("PER_output_MN9", side=s)}
    rows = []
    for rid, lab in labs.items():
        for tr in range(a.trials):
            t = np.sort(sp.t[(sp.flywire_id == rid) & (sp.trial == tr)].to_numpy(float)) * 1000.0
            bins = np.histogram(t, bins=np.arange(0, 1000.1, 50))[0] / 0.05
            rows.append(dict(variant="brian2", input_hz=a.rate, trial=tr, neuron=lab, rate_hz=len(t),
                             peak_hz=bins.max(), latency_ms=t[0] if len(t) else np.nan, responded=len(t) >= 20))
    pd.DataFrame(rows).to_csv(a.out / f"trials_brian2_{a.rate:g}.csv", index=False)
    rates = sp.flywire_id.value_counts() / a.trials
    pd.DataFrame({"variant": "brian2", "input_hz": a.rate, "root_id": rates.index.astype("int64"),
                  "rate_hz": rates.values}).to_csv(a.out / f"neurons_brian2_{a.rate:g}.csv", index=False)
    print(f"brian2 {a.rate:g} Hz: {a.trials} trials, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
