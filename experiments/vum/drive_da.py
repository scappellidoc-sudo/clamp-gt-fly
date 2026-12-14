"""Fast synaptic effect on MN9 of driving candidate hunger dopamine neurons (whole brain, FAFB v783).

Sugar GRNs (left) at 65 Hz with the soft stimulus (0.25 mV), as in M1c; on top, the candidate neuron is driven with
Shiu's standard stimulus at r Hz (about r spikes/s): 1 Hz (fed TH-VUM, Marella 2012) and 25 Hz (24 h starved).
Candidates: CB4202 (unpaired, midline lineage MX0, predicted dopamine) and CB0573 (pair with synapses on sugar GRNs).
Only the synapses act here: the model has no dopamine receptors.

    python experiments/vum/drive_da.py --trials 20
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "experiments"))
from flystate import data, engine, neurons  # noqa: E402
from make_calib_config import lam_for  # noqa: E402

CAND = {"none": [], "CB4202": [720575940621875821], "CB0573": [720575940625867056, 720575940631349335]}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--trials", type=int, default=20); ap.add_argument("--out", default="benchmarks/vum_drive.csv")
    a = ap.parse_args()
    con = data.load()
    net = engine.make_network(con)
    tr = pd.read_csv(ROOT / "benchmarks" / "calib" / "transfer.csv")
    sug = con.index_of(neurons.ids("GRN_sugar_annot", side="left"), strict=True)
    mn9 = con.index_of(neurons.ids("PER_output_MN9"), strict=True)
    s = engine.Stimulus(sug, lam_for(tr, "sugar", 0.25, 65), t_on=200, weight_mv=0.25)
    rows = []
    for name, ids in CAND.items():
        for r in ([0] if not ids else [1, 25]):
            st = [s]
            if ids:
                st.append(engine.Stimulus(con.index_of(ids, strict=True), float(r), t_on=0, name=name))
            t0 = time.time()
            res = net.run(a.trials, 1200, st, seed=11)
            m = res.rates(mn9, 200, 1200).mean(1)
            d = res.rates(con.index_of(ids, strict=True), 200, 1200).mean(1) if ids else np.zeros(a.trials)
            g = res.rates(sug, 200, 1200).mean(1)
            rows.append(dict(neuron=name, drive_hz=r, mn9=m.mean(), mn9_sd=m.std(ddof=1), neuron_hz=d.mean(), sugar_grn=g.mean(), trials=a.trials))
            print(rows[-1], f"{time.time() - t0:.0f} s", flush=True)
    pd.DataFrame(rows).round(2).to_csv(ROOT / a.out, index=False)


if __name__ == "__main__":
    main()
