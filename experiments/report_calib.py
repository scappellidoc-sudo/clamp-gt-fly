"""Report of the soft-stimulus calibration (C1, phase B). Design and rule: docs/esperimento_3.md

Per trial: MN9 = mean of left and right MN9; sweet / bitter GRNs = mean of the stimulated left GRNs,
over the 1000 ms of stimulus. Effects = difference between means, Welch, 30 trials.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from report_t0 import _load
from flystate import neurons

MDD = 4.0
LIMIT = 0.25
CONDS = ["S50", "S100", "S100B50", "S100B100", "S100B50_G3", "S100B100_G3", "S100B100_noGABA6", "S100_noINHsug"]


def _welch(a, b):
    if len(a) < 2 or len(b) < 2 or (a.std() + b.std()) == 0:
        return np.nan
    return stats.ttest_ind(a, b, equal_var=False).pvalue


def _role_of_label(cfg):
    m = {}
    for spec in cfg["readout"]["roles"]:
        role, side = (spec["role"], spec.get("side")) if isinstance(spec, dict) else (spec, None)
        t = neurons.table()
        t = t[t.role == role]
        if side:
            t = t[t.side == side]
        for _, r in t.iterrows():
            lab = f"MN9_{r.side[0].upper()}" if role == "PER_output_MN9" else f"{r.cell_type}_{r.side[0].upper()}_{str(r.root_id)[-4:]}"
            m[lab] = {"PER_output_MN9": "mn9", "GRN_bitter_annot": "bitter", "GRN_sugar_annot": "sugar"}[role]
    return m


def per_trial(cfg, inp):
    tr = _load(inp, "trials")
    tr["grp"] = tr.neuron.astype(str).map(_role_of_label(cfg))
    p = tr.groupby(["variant", "trial", "grp"]).rate_hz.mean().unstack("grp").reset_index()
    V = cfg["_variants"]
    p["w"] = p.variant.map(lambda v: str(V[v]["w_mv"]))
    p["cond"] = p.variant.map(lambda v: V[v]["cond"])
    return p


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    p = per_trial(cfg, inp)
    p.to_csv(out / "per_trial.csv", index=False)
    ws = sorted({w for w in p.w if w != "std"}, key=float) + ["std"]
    g = lambda w, c, col: p[(p.w == w) & (p.cond == c)][col].to_numpy(float)
    summ = p.groupby(["w", "cond"])[["mn9", "sugar", "bitter"]].agg(["mean", "std"]).round(2)
    summ.to_csv(out / "summary.csv")
    L = ["# C1: soft-stimulus calibration", "",
         "30 trials per condition. Soft sugar and bitter with the same weight w; lambda chosen so that the GRNs fire at 50 or 100 Hz without state. "
         "MN9 = mean of the two sides; GRN = mean of the stimulated left GRNs. Mean ± sd.", ""]

    L += ["## GRN rate obtained (parity check)", "",
          "| w (mV) | sugar, S50 | sugar, S100 | bitter, S100B50 | bitter, S100B100 |", "| --- | --- | --- | --- | --- |"]
    for w in ws:
        f = lambda c, col: f"{g(w, c, col).mean():.1f}"
        L.append(f"| {w} | {f('S50', 'sugar')} | {f('S100', 'sugar')} | {f('S100B50', 'bitter')} | {f('S100B100', 'bitter')} |")

    L += ["", "## R1: without modulation, does MN9 stay as with the standard stimulus?", "",
          "Δ = soft − standard, at equal GRN rate. Threshold: |Δ| < 4 Hz in the conditions without bitter (S50, S100).", "",
          "| w (mV) | S50 | Δ | S100 | Δ | S100+B50 | Δ | S100+B100 | Δ | R1 |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    r1 = {}
    for w in ws:
        cells, ok = [], True
        for c in ["S50", "S100", "S100B50", "S100B100"]:
            a, s = g(w, c, "mn9"), g("std", c, "mn9")
            d = a.mean() - s.mean()
            if c in ("S50", "S100") and abs(d) >= MDD:
                ok = False
            cells += [f"{a.mean():.1f} ± {a.std(ddof=1):.1f}", f"{d:+.1f}"]
        r1[w] = ok
        L.append(f"| {w} | " + " | ".join(cells) + f" | {'yes' if ok else 'no'} |")

    effects = {
        "G3 on MN9 (bitter 50)": ("S100B50_G3", "S100B50", "mn9"),
        "G3 on MN9 (bitter 100)": ("S100B100_G3", "S100B100", "mn9"),
        "G3 on bitter GRNs (bitter 100)": ("S100B100_G3", "S100B100", "bitter"),
        "6 GABA silenced: bitter GRNs": ("S100B100_noGABA6", "S100B100", "bitter"),
        "6 GABA silenced: MN9": ("S100B100_noGABA6", "S100B100", "mn9"),
        "inhibitors of sweet GRNs silenced: sweet GRNs": ("S100_noINHsug", "S100", "sugar"),
        "inhibitors of sweet GRNs silenced: MN9": ("S100_noINHsug", "S100", "mn9"),
        "bitter 100 on sweet GRNs (Chu 2014)": ("S100B100", "S100", "sugar"),
    }
    E = {}
    L += ["", "## Effects of inhibition by weight", "", "Cell: Δ in Hz (Welch p).", "",
          "| Effect | " + " | ".join(ws) + " |", "| --- | " + " | ".join("---" for _ in ws) + " |"]
    for name, (c1, c0, col) in effects.items():
        row = []
        for w in ws:
            a, b = g(w, c1, col), g(w, c0, col)
            d = a.mean() - b.mean()
            E[(name, w)] = d
            row.append(f"{d:+.1f} ({_welch(a, b):.3f})")
        L.append(f"| {name} | " + " | ".join(row) + " |")

    lim = f"{LIMIT:g}" if f"{LIMIT:g}" in ws else str(LIMIT)
    L += ["", f"## R2: convergence towards the current limit (w = {lim} mV)", "",
          "Ratio effect(w) / effect(limit), only for effects above 4 Hz at the limit. Threshold: between 0.8 and 1.2.", "",
          "| w (mV) | " + " | ".join(n for n in effects if abs(E.get((n, lim), 0)) >= MDD) + " | R2 |",
          "| --- | " + " | ".join("---" for n in effects if abs(E.get((n, lim), 0)) >= MDD) + " | --- |"]
    r2 = {}
    for w in ws:
        cells, ok = [], True
        for n in effects:
            e0 = E.get((n, lim), 0)
            if abs(e0) < MDD:
                continue
            q = E[(n, w)] / e0
            ok &= 0.8 <= q <= 1.2
            cells.append(f"{q:.2f}")
        r2[w] = ok
        L.append(f"| {w} | " + " | ".join(cells) + f" | {'yes' if ok else 'no'} |")
    good = [w for w in ws if w != "std" and r1[w] and r2[w]]
    L += ["", "## Choice", ""]
    if good:
        best = max(good, key=float)
        L.append(f"Weights that meet R1 and R2: {', '.join(good)} mV. **Choice: w = {best} mV** (the largest, as per the rule).")
    else:
        L.append("No weight meets R1 and R2 together: by the rule the smallest tested one is used, and this must be stated.")
    (out / "report.md").write_text("\n".join(L) + "\n")
