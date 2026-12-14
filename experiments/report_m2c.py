"""Report of M2c (bitter under hunger, sweet gain g and GABA brake gb together).

Per trial: MN9 = mean of the two sides; GRN = mean of the stimulated left GRNs. 1000 ms window after 200 ms.
B50 = target bitter GRN rate at which MN9 drops to half its value without bitter, for the same (g, gb);
shift = B50(g, gb) / B50(0, 0).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from report_m1 import _cross, _labels
from report_t0 import _load


def report(cfg, inp, out):
    out.mkdir(parents=True, exist_ok=True)
    tr = _load(inp, "trials")
    sug, bit = _labels("GRN_sugar_annot"), _labels("GRN_bitter_annot")
    tr["grp"] = np.select([tr.neuron.astype(str).str.startswith("MN9"), tr.neuron.isin(sug), tr.neuron.isin(bit)],
                          ["mn9", "sugar", "bitter"], "other")
    p = tr[tr.grp != "other"].groupby(["variant", "input_hz", "trial", "grp"]).rate_hz.mean().unstack("grp").reset_index()
    V = cfg["_variants"]
    for k in ("g", "gb", "bitter_grn"):
        p[k] = p.variant.map(lambda v: V[v][k])
    p.to_csv(out / "per_trial.csv", index=False)
    s = p.groupby(["g", "gb", "bitter_grn"]).agg(mn9=("mn9", "mean"), sd=("mn9", "std"), sug=("sugar", "mean"),
                                                 bit=("bitter", "mean")).reset_index()
    s.to_csv(out / "summary.csv", index=False)
    pairs = sorted({(g, gb) for g, gb in zip(s.g, s.gb)})
    L = [f"# {cfg['name']}: bitter under hunger, sweet GRN gain g and GABA brake gb together (soft stimulus 0.25 mV)", "",
         "Sugar GRNs: 65 Hz in M2c, each state's own S50 in M2d; 30 trials per point; MN9 mean of the two sides (Hz, mean ± sd).", "",
         "| Target bitter GRNs (Hz) | " + " | ".join(f"g {g:g}, gb {gb:g}" for g, gb in pairs) + " |",
         "| --- |" + " --- |" * len(pairs)]
    for b in sorted(s.bitter_grn.unique()):
        cells = []
        for g, gb in pairs:
            q = s[(s.g == g) & (s.gb == gb) & (s.bitter_grn == b)]
            cells.append(f"{q.mn9.iloc[0]:.1f} ± {q.sd.iloc[0]:.1f}" if len(q) else "")
        L.append(f"| {b} | " + " | ".join(cells) + " |")
    L += ["", "| g | gb | MN9 without bitter | sugar GRNs (Hz) | B50 (bitter GRN Hz) | shift B50/B50(0, 0) |",
          "| --- | --- | --- | --- | --- | --- |"]
    b00 = None
    for g, gb in pairs:
        q = s[(s.g == g) & (s.gb == gb)].sort_values("bitter_grn")
        top = q[q.bitter_grn == 0].mn9.iloc[0]
        x = _cross(q.bitter_grn, q.mn9, top / 2, rising=False)
        b00 = x if (g, gb) == (0, 0) else b00
        L.append(f"| {g:g} | {gb:g} | {top:.1f} | {q[q.bitter_grn == 0].sug.iloc[0]:.1f} | {x:.1f} | "
                 + (f"{x / b00:.2f} |" if b00 else " |"))
    (out / "report.md").write_text("\n".join(L) + "\n")
