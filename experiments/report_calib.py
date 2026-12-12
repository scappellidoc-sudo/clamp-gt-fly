"""Rapporto della calibrazione dello stimolo morbido (C1, fase B). Disegno e regola: docs/esperimento_3.md

Per prova: MN9 = media di MN9 sinistro e destro; GRN zucchero / amaro = media dei GRN sinistri
stimolati, sui 1000 ms di stimolo. Effetti = differenza tra medie, Welch, 30 prove.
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
    L = ["# C1: calibrazione dello stimolo morbido", "",
         "30 prove per condizione. Zucchero e amaro morbidi con lo stesso peso w; lambda scelta perché i GRN escano a 50 o 100 Hz senza stato. "
         "MN9 = media dei due lati; GRN = media dei GRN sinistri stimolati. Media ± sd.", ""]

    L += ["## Frequenza ottenuta dei GRN (controllo della parità)", "",
          "| w (mV) | zucchero, S50 | zucchero, S100 | amaro, S100B50 | amaro, S100B100 |", "| --- | --- | --- | --- | --- |"]
    for w in ws:
        f = lambda c, col: f"{g(w, c, col).mean():.1f}"
        L.append(f"| {w} | {f('S50', 'sugar')} | {f('S100', 'sugar')} | {f('S100B50', 'bitter')} | {f('S100B100', 'bitter')} |")

    L += ["", "## R1: senza modulazione MN9 resta come con lo standard?", "",
          "Δ = morbido − standard, a parità di frequenza dei GRN. Soglia: |Δ| < 4 Hz nelle condizioni senza amaro (S50, S100).", "",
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
        L.append(f"| {w} | " + " | ".join(cells) + f" | {'sì' if ok else 'no'} |")

    effects = {
        "G3 su MN9 (amaro 50)": ("S100B50_G3", "S100B50", "mn9"),
        "G3 su MN9 (amaro 100)": ("S100B100_G3", "S100B100", "mn9"),
        "G3 sui GRN amaro (amaro 100)": ("S100B100_G3", "S100B100", "bitter"),
        "6 GABA silenziati: GRN amaro": ("S100B100_noGABA6", "S100B100", "bitter"),
        "6 GABA silenziati: MN9": ("S100B100_noGABA6", "S100B100", "mn9"),
        "inibitori dei GRN zucchero silenziati: GRN zucchero": ("S100_noINHsug", "S100", "sugar"),
        "inibitori dei GRN zucchero silenziati: MN9": ("S100_noINHsug", "S100", "mn9"),
        "amaro 100 sui GRN zucchero (Chu 2014)": ("S100B100", "S100", "sugar"),
    }
    E = {}
    L += ["", "## Effetti dell'inibizione per peso", "", "Cella: Δ in Hz (p di Welch).", "",
          "| Effetto | " + " | ".join(ws) + " |", "| --- | " + " | ".join("---" for _ in ws) + " |"]
    for name, (c1, c0, col) in effects.items():
        row = []
        for w in ws:
            a, b = g(w, c1, col), g(w, c0, col)
            d = a.mean() - b.mean()
            E[(name, w)] = d
            row.append(f"{d:+.1f} ({_welch(a, b):.3f})")
        L.append(f"| {name} | " + " | ".join(row) + " |")

    lim = f"{LIMIT:g}" if f"{LIMIT:g}" in ws else str(LIMIT)
    L += ["", f"## R2: convergenza verso il limite di corrente (w = {lim} mV)", "",
          "Rapporto effetto(w) / effetto(limite), solo per gli effetti che al limite superano 4 Hz. Soglia: tra 0,8 e 1,2.", "",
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
        L.append(f"| {w} | " + " | ".join(cells) + f" | {'sì' if ok else 'no'} |")
    good = [w for w in ws if w != "std" and r1[w] and r2[w]]
    L += ["", "## Scelta", ""]
    if good:
        best = max(good, key=float)
        L.append(f"Pesi che rispettano R1 e R2: {', '.join(good)} mV. **Scelta: w = {best} mV** (il più grande, come da regola).")
    else:
        L.append("Nessun peso rispetta insieme R1 e R2: secondo la regola si usa il più piccolo provato, e va detto.")
    (out / "report.md").write_text("\n".join(L) + "\n")
