"""Calibrazione dello stimolo morbido, fase A: curva ingresso -> uscita dei GRN.

Per ogni peso per evento w (mV) e ogni classe di GRN (zucchero, amaro; lato sinistro) si
misura la frequenza di uscita dei GRN stimolati a varie intensita' di ingresso lambda, con
tutta la rete attiva e senza stato. Serve a trovare, per ogni w, la lambda che da' la stessa
uscita dello stimolo standard (Shiu: uscita = lambda), cosi' la fase B confronta i pesi a
parita' di frequenza dei GRN.

    python experiments/calib_transfer.py --out benchmarks/calib/transfer.csv
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from flystate import data, engine, neurons  # noqa: E402

W_GRID = [0.25, 0.5, 1.0, 2.0, 4.0, 6.0, 8.0]
FACTORS = [0.3, 0.5, 0.75, 1.0, 1.3, 1.7]
T_RUN, T_READ = 700.0, 100.0
_net = _con = None


def lam_est(w, r=100.0):
    return r * max(1.0, 12.5 / w)


def _job(args):
    global _net, _con
    cls, w, lam, n, seed = args
    if _net is None:
        _con = data.load()
        _net = engine.make_network(_con)
    idx = _con.index_of(neurons.ids(f"GRN_{cls}_annot", side="left"), strict=True)
    res = _net.run(n, T_RUN, [engine.Stimulus(idx, lam, weight_mv=w)], seed=seed)
    r = res.rates(idx, T_READ, T_RUN)  # (trials, neurons)
    return dict(cls=cls, w_mv=w, lam_hz=lam, out_hz=float(r.mean()), out_sd_trials=float(r.mean(1).std(ddof=1)), n=n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    jobs = []
    for cls in ("sugar", "bitter"):
        for w in W_GRID:
            for f in FACTORS:
                lam = round(min(lam_est(w) * f * (1.6 if w >= 7 else 1.0), 9000.0), 1)
                jobs.append((cls, w, lam, a.n, hash((cls, w, f)) % 2**31))
    with ProcessPoolExecutor(a.procs) as ex:
        rows = []
        for row in ex.map(_job, jobs):
            print(row, flush=True)
            rows.append(row)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).sort_values(["cls", "w_mv", "lam_hz"]).to_csv(a.out, index=False)


if __name__ == "__main__":
    main()
