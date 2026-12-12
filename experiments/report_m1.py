"""Rapporto di M1 v0 e v1 (docs/esperimento_4.md).

Per prova: MN9 = media dei due lati; GRN = media dei GRN sinistri stimolati (zucchero, amaro); finestra di 1000 ms
dopo 200 ms. v0: S50 = frequenza dei GRN zucchero a cui MN9 raggiunge meta' del massimo del controllo (g = 0),
per interpolazione lineare; spostamento = S50(0) / S50(g). v1: B50 = frequenza dei GRN amaro (obiettivo) a cui MN9
scende a meta' del suo valore senza amaro, per lo stesso g; spostamento = B50(g) / B50(0).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from report_t0 import _load

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flystate import neurons  # noqa: E402


def _labels(role):
    t = neurons.table()
    t = t[(t.role == role) & (t.side == "left")]
    return {f"{r.cell_type}_{r.side[0].upper()}_{str(r.root_id)[-4:]}" for _, r in t.iterrows()}


def _cross(x, y, level, rising=True):
    x, y = np.asarray(x, float), np.asarray(y, float)
    for i in range(len(x) - 1):
        a, b = y[i] - level, y[i + 1] - level
        if (a < 0 <= b) if rising else (a > 0 >= b):
            return float(x[i] + (x[i + 1] - x[i]) * (level - y[i]) / (y[i + 1] - y[i]))
    return np.nan


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    tr = _load(inp, "trials")
    sug, bit = _labels("GRN_sugar_annot"), _labels("GRN_bitter_annot")
    tr["grp"] = np.select([tr.neuron.astype(str).str.startswith("MN9"), tr.neuron.isin(sug), tr.neuron.isin(bit)],
                          ["mn9", "sugar", "bitter"], "other")
    p = tr[tr.grp != "other"].groupby(["variant", "input_hz", "trial", "grp"]).rate_hz.mean().unstack("grp").reset_index()
    V = cfg["_variants"]
    p["part"] = p.variant.map(lambda v: V[v]["part"])
    p["g"] = p.variant.map(lambda v: V[v]["g"])
    p["bgrn"] = p.variant.map(lambda v: V[v]["bitter_grn"])
    p["sgrn"] = [V[v]["target"][min(V[v]["target"], key=lambda k: abs(float(k) - x))] for v, x in zip(p.variant, p.input_hz)]
    p.to_csv(out / "per_trial.csv", index=False)
    agg = dict(mn9=("mn9", "mean"), sd=("mn9", "std"), sug=("sugar", "mean"))
    if "bitter" in p:
        agg["bit"] = ("bitter", "mean")
    s = p.groupby(["part", "g", "sgrn", "bgrn"]).agg(**agg).reset_index()
    s.to_csv(out / "summary.csv", index=False)
    L = ["# M1 v0 e v1: calibrazione delle vie di Inagaki (stimolo morbido 0,25 mV)", "",
         "30 prove per punto; MN9 media dei due lati (Hz, media ± sd); GRN = frequenza misurata dei GRN sinistri.", ""]
    v0 = s[s.part == "v0"]
    if len(v0):
        gs = sorted(v0.g.unique())
        L += ["## v0 · guadagno dei GRN zucchero (via dopamina)", "",
              "| GRN zucchero (Hz) | " + " | ".join(f"g = {g:g}" for g in gs) + " |", "| --- |" + " --- |" * len(gs)]
        for r in sorted(v0.sgrn.unique()):
            cells = []
            for g in gs:
                q = v0[(v0.g == g) & (v0.sgrn == r)]
                cells.append(f"{q.mn9.iloc[0]:.1f} ± {q.sd.iloc[0]:.1f}" if len(q) else "")
            L.append(f"| {r} | " + " | ".join(cells) + " |")
        c = v0[v0.g == 0].sort_values("sgrn")
        half = c.mn9.max() / 2
        s0 = _cross(c.sgrn, c.mn9, half)
        L += ["", f"Metà del massimo del controllo: {half:.1f} Hz di MN9.", "",
              "| g | S50 (Hz di GRN) | spostamento S50(0)/S50(g) | GRN misurati a 65 Hz |", "| --- | --- | --- | --- |"]
        for g in gs:
            q = v0[v0.g == g].sort_values("sgrn")
            x = _cross(q.sgrn, q.mn9, half)
            m65 = q[q.sgrn == 65].sug
            L.append(f"| {g:g} | {x:.1f} | {s0 / x:.2f} | {m65.iloc[0]:.1f} |" if len(m65) else f"| {g:g} | {x:.1f} | {s0 / x:.2f} | |")
    v1 = s[s.part == "v1"]
    if len(v1):
        gs = sorted(v1.g.unique())
        L += ["", "## v1 · guadagno dei 6 neuroni GABA sui GRN amaro (via AKH → sNPF), zucchero 65 Hz", "",
              "| GRN amaro obiettivo (Hz) | " + " | ".join(f"g = {g:g}" for g in gs) + " |", "| --- |" + " --- |" * len(gs)]
        for b in sorted(v1.bgrn.unique()):
            cells = []
            for g in gs:
                q = v1[(v1.g == g) & (v1.bgrn == b)]
                cells.append(f"{q.mn9.iloc[0]:.1f} ± {q.sd.iloc[0]:.1f} (amaro {q.bit.iloc[0]:.0f})" if len(q) else "")
            L.append(f"| {b} | " + " | ".join(cells) + " |")
        L += ["", "| g | MN9 senza amaro | B50 (Hz di GRN amaro, obiettivo) | spostamento B50(g)/B50(0) |", "| --- | --- | --- | --- |"]
        b0 = None
        for g in gs:
            q = v1[v1.g == g].sort_values("bgrn")
            top = q[q.bgrn == 0].mn9.iloc[0]
            x = _cross(q.bgrn, q.mn9, top / 2, rising=False)
            b0 = x if g == 0 else b0
            L.append(f"| {g:g} | {top:.1f} | {x:.1f} | {x / b0:.2f} |")
    L.append("\nLe soglie nel modello sono in Hz di GRN; la conversione in concentrazione è un passo separato (docs/esperimento_4.md).")
    (out / "report.md").write_text("\n".join(L) + "\n")
