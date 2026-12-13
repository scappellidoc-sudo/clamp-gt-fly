"""Rapporto di M2b (docs/esperimento_6.md): curva del PER per soglia cronica dv dei GRN zucchero x manopola veloce g_s,
e per la riduzione globale dei pesi (H-energia). Asse x: frequenza obiettivo dei GRN a dv = 0 (stesso stimolo);
si riporta anche la frequenza misurata a 65 Hz. S50 = soglia a meta' del massimo del controllo di M2 (36,2 Hz di MN9)."""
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
    L = ["# M2b: stato cronico dei GRN zucchero e H-energia", "",
         "30 prove per punto; MN9 media dei due lati (Hz, media ± sd). Colonne: dv = soglia alzata dei GRN zucchero (mV); "
         "g = manopola veloce; w = scala globale dei pesi. Righe: frequenza obiettivo dei GRN a dv = 0.", "",
         "| GRN (Hz) | " + " | ".join(f"dv {V[v]['dv']}, g {V[v]['g']:+g}" if V[v]["w"] == 1.0 else f"w {V[v]['w']:g}" for v in vs) + " |",
         "| --- |" + " --- |" * len(vs)]
    for r in sorted(s.sgrn.unique()):
        cells = []
        for v in vs:
            q = s[(s.variant == v) & (s.sgrn == r)]
            cells.append(f"{q.mn9.iloc[0]:.1f} ± {q.sd.iloc[0]:.1f}" if len(q) else "")
        L.append(f"| {r} | " + " | ".join(cells) + " |")
    L += ["", f"| Variante | S50 (Hz obiettivo; soglia MN9 {HALF}) | GRN misurati a 65 Hz obiettivo | MN9 a 65 Hz |", "| --- | --- | --- | --- |"]
    for v in vs:
        q = s[s.variant == v].sort_values("sgrn")
        x = _cross(q.sgrn, q.mn9, HALF)
        m = q[q.sgrn == 65]
        lab = f"dv {V[v]['dv']} mV, g {V[v]['g']:+g}" if V[v]["w"] == 1.0 else f"w_scale {V[v]['w']:g}"
        L.append(f"| {lab} | {'' if np.isnan(x) else f'{x:.1f}'} | {m.sug.iloc[0]:.1f} | {m.mn9.iloc[0]:.1f} |")
    L.append("\nRiferimento senza stato cronico (dv 0): tabella di M2 (`benchmarks/m2_report.md`).")
    (out / "report.md").write_text("\n".join(L) + "\n")
