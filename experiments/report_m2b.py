"""Report of M2b (docs/esperimento_6.md): PER curve for the chronic threshold dv of the sweet GRNs x fast knob g_s,
and for the global weight reduction (H-energy). x axis: target GRN rate at dv = 0 (same stimulus);
the rate measured at 65 Hz is also reported. S50 = threshold at half the maximum of the M2 control (36.2 Hz of MN9)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from report_m1 import _cross, _labels
from report_t0 import _load

HALF = 36.2


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    tr = _load(inp, "trials")
    sug = _labels("GRN_sugar_annot")
    tr["grp"] = np.select([tr.neuron.astype(str).str.startswith("MN9"), tr.neuron.isin(sug)], ["mn9", "sugar"], "other")
    p = tr[tr.grp != "other"].groupby(["variant", "input_hz", "trial", "grp"]).rate_hz.mean().unstack("grp").reset_index()
    V = cfg["_variants"]
    for k in ("g", "dv", "w"):
        p[k] = p.variant.map(lambda v, k=k: V[v][k])
    p["sgrn"] = [V[v]["target"][min(V[v]["target"], key=lambda k: abs(float(k) - x))] for v, x in zip(p.variant, p.input_hz)]
    p.to_csv(out / "per_trial.csv", index=False)
    s = p.groupby(["variant", "g", "dv", "w", "sgrn"]).agg(mn9=("mn9", "mean"), sd=("mn9", "std"), sug=("sugar", "mean")).reset_index()
    s.to_csv(out / "summary.csv", index=False)
    vs = sorted(s.variant.unique(), key=lambda v: (V[v]["w"] != 1.0, V[v]["dv"], V[v]["g"], -V[v]["w"]))
    L = ["# M2b: chronic state of the sweet GRNs and H-energy", "",
         "30 trials per point; MN9 mean of the two sides (Hz, mean ± sd). Columns: dv = raised threshold of the sweet GRNs (mV); "
         "g = fast knob; w = global weight scale. Rows: target GRN rate at dv = 0.", "",
         "| GRN (Hz) | " + " | ".join(f"dv {V[v]['dv']}, g {V[v]['g']:+g}" if V[v]["w"] == 1.0 else f"w {V[v]['w']:g}" for v in vs) + " |",
         "| --- |" + " --- |" * len(vs)]
    for r in sorted(s.sgrn.unique()):
        cells = []
        for v in vs:
            q = s[(s.variant == v) & (s.sgrn == r)]
            cells.append(f"{q.mn9.iloc[0]:.1f} ± {q.sd.iloc[0]:.1f}" if len(q) else "")
        L.append(f"| {r} | " + " | ".join(cells) + " |")
    L += ["", f"| Variant | S50 (target Hz; MN9 threshold {HALF}) | Measured GRN at 65 Hz target | MN9 at 65 Hz |", "| --- | --- | --- | --- |"]
    for v in vs:
        q = s[s.variant == v].sort_values("sgrn")
        x = _cross(q.sgrn, q.mn9, HALF)
        m = q[q.sgrn == 65]
        lab = f"dv {V[v]['dv']} mV, g {V[v]['g']:+g}" if V[v]["w"] == 1.0 else f"w_scale {V[v]['w']:g}"
        L.append(f"| {lab} | {'' if np.isnan(x) else f'{x:.1f}'} | {m.sug.iloc[0]:.1f} | {m.mn9.iloc[0]:.1f} |")
    L.append("\nReference without chronic state (dv 0): M2 table (`benchmarks/m2_report.md`).")
    (out / "report.md").write_text("\n".join(L) + "\n")
