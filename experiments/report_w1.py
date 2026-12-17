"""Report of W1 (experiments/make_w1_config.py): what +-20% on w_syn does to the PER threshold with the soft stimulus.

S50 is read off each curve at the usual half-maximum reference (36.2 Hz of MN9), against the frequency the sweet
GRNs are driven to at w_syn = 1. Reported for the fed state (g = 0) and the fasted state (g = 1), with the
sensitivity ratio S50(fed, w = 1) / S50 so the two can be compared on the scale used everywhere else.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from report_m1 import _labels
from report_t0 import _load

HALF = 36.2


def _s50(x, y):
    for i in range(len(x) - 1):
        if y[i] < HALF <= y[i + 1]:
            return x[i] + (x[i + 1] - x[i]) * (HALF - y[i]) / (y[i + 1] - y[i])
    return x[0] if y[0] >= HALF else np.nan


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    tr = _load(inp, "trials")
    sug = _labels("GRN_sugar_annot")
    tr["grp"] = np.select([tr.neuron.astype(str).str.startswith("MN9"), tr.neuron.isin(sug)], ["mn9", "sugar"], "other")
    p = tr[tr.grp != "other"].groupby(["variant", "input_hz", "trial", "grp"]).rate_hz.mean().unstack("grp").reset_index()
    V = cfg["_variants"]
    for k in ("g", "w"):
        p[k] = p.variant.map(lambda v, k=k: V[v][k])
    p["sgrn"] = [V[v]["target"][min(V[v]["target"], key=lambda t: abs(float(t) - x))] for v, x in zip(p.variant, p.input_hz)]
    s = p.groupby(["variant", "g", "w", "sgrn"]).agg(mn9=("mn9", "mean"), sd=("mn9", "std"), sug=("sugar", "mean")).reset_index()
    s.to_csv(out / "summary.csv", index=False)
    rows = []
    for (g, w), q in s.groupby(["g", "w"]):
        q = q.sort_values("sgrn")
        rows.append(dict(g=g, w=w, s50=_s50(q.sgrn.to_numpy(float), q.mn9.to_numpy(float)),
                         grn65=float(q[q.sgrn == 65].sug.iloc[0]), mn9_65=float(q[q.sgrn == 65].mn9.iloc[0])))
    r = pd.DataFrame(rows)
    ref = float(r[(r.g == 0) & (r.w == 1.0)].s50.iloc[0])
    r["sensitivity"] = np.nan if np.isnan(ref) else ref / r.s50
    r.to_csv(out / "s50.csv", index=False)
    L = ["# W1: sensitivity of the PER threshold to w_syn, with the soft stimulus", "",
         "30 trials per point. S50 in Hz of the sweet GRNs, read at 36.2 Hz of MN9; sensitivity = S50(fed, w = 1) / S50. "
         "g = 0 is the fed state, g = 1 the fasted one. The GRN column is what the same stimulus drives the GRNs to, "
         "which w_syn also changes.", "",
         "| state | w_syn (× 0.275) | GRN at the 65 Hz stimulus | S50 (Hz) | sensitivity |", "| --- | --- | --- | --- | --- |"]
    for x in rows:
        q = r[(r.g == x["g"]) & (r.w == x["w"])].iloc[0]
        state = "fed" if x["g"] == 0 else "fasted (g = 1)"
        s50 = "> 150" if np.isnan(x["s50"]) else f"{x['s50']:.1f}"
        sens = "" if np.isnan(q.sensitivity) else f"{q.sensitivity:.2f}x"
        L.append(f"| {state} | {x['w']:g} | {x['grn65']:.1f} | {s50} | {sens} |")
    (out / "report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
