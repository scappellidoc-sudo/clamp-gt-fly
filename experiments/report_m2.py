"""Report of M2 (docs/esperimento_5.md): lookup table g_s -> PER curve, then the clamp conditions
read by interpolation on g_s, for the two hypotheses (H-insulin, H-glucose) and the variants."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

import report_m1


def gs(x, half=False):
    g = -math.log(x) / math.log(4)
    if half and x > 1:
        g /= 2
    return max(-0.9, min(1.0, g))


def dilp(G, K):
    return 5 * G * G / (G * G + K * K)


def conditions():
    C = [("Baseline", 1, 1, 1)]
    C += [(f"Euglycaemic, DILP {d:g}", 1, d, 1) for d in (2, 4)]
    for K in (2, 4):
        C += [(f"Hyperglycaemic K = {K}, G {G:g}", G, dilp(G, K), 1 / G) for G in (1, 1.5, 2, 3, 4, 6) if not (K == 2 and G == 1)]
    C += [("Trehalose clamped (T 2 or 0.5), G 1", 1, 1, 1)]
    return C


def report(cfg, inp: Path, out: Path):
    report_m1.report(cfg, inp, out)
    base = (out / "report.md").read_text().replace("# M1 v0 and v1: calibration of the Inagaki pathways",
                                                   "# M2: clamps on the virtual fly").replace(
        "## v0 · sweet GRN gain (dopamine pathway)", "## Lookup table: sugar knob g_s")
    s = pd.read_csv(out / "summary.csv")
    s = s[s.part == "v0"]
    c = s[s.g == 0].sort_values("sgrn")
    half = c.mn9.max() / 2
    tab = []
    for g in sorted(s.g.unique()):
        q = s[s.g == g].sort_values("sgrn")
        tab.append((g, report_m1._cross(q.sgrn, q.mn9, half), float(q[q.sgrn == 65].mn9.iloc[0])))
    tab = pd.DataFrame(tab, columns=["g", "s50", "mn65"])

    def look(g):
        mn = float(np.interp(g, tab.g, tab.mn65))
        ok = tab.dropna()
        s50 = float(np.interp(g, ok.g, ok.s50)) if ok.g.min() <= g <= ok.g.max() else np.nan
        return s50, mn

    L = ["", "## Clamp conditions (read from the table)", "",
         "g_s = −ln(x)/ln 4, between −0.9 and 1; x = DILP (H-insulin) or G (H-glucose). \"Resistance\" variant: g_s halved for x > 1. "
         "AKH = 1/G (A1) ≤ 1 in all clamps, hence g_b = 0. S50 in GRN Hz (empty = above 150 Hz); MN9 at 65 Hz of GRN.", "",
         "| Condition | G | DILP | g_s H-ins | S50 / MN9₆₅ H-ins | g_s H-glu | S50 / MN9₆₅ H-glu | g_s H-ins resist. | S50 / MN9₆₅ |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    f = lambda v: "" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:.1f}"
    for name, G, D, A in conditions():
        cells = []
        for g in (gs(D), gs(G), gs(D, half=True)):
            s50, mn = look(g)
            cells += [f"{g:+.2f}", f"{f(s50)} / {mn:.1f}"]
        L.append(f"| {name} | {G:g} | {D:.2f} | " + " | ".join(cells) + " |")
    (out / "report.md").write_text(base + "\n".join(L) + "\n")
