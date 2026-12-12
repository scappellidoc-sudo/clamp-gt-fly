"""Rapporto della curva base del PER con stimolo standard e morbido (0,25 mV).

Per prova: MN9 = media dei due lati; GRN zucchero = media dei GRN sinistri stimolati; finestra di 1000 ms
dopo 200 ms senza stimolo. Confronto a parita' di frequenza obiettivo dei GRN, Welch, 30 prove.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from report_t0 import _load


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    tr = _load(inp, "trials")
    tr["grp"] = np.where(tr.neuron.astype(str).str.startswith("MN9"), "mn9", "sugar")
    p = tr.groupby(["variant", "input_hz", "trial", "grp"]).rate_hz.mean().unstack("grp").reset_index()
    V = cfg["_variants"]
    p["target"] = [V[v]["target"][min(V[v]["target"], key=lambda k: abs(float(k) - x))] for v, x in zip(p.variant, p.input_hz)]
    p["resp"] = p.mn9 >= cfg["readout"]["p_thresh_hz"]
    p.to_csv(out / "per_trial.csv", index=False)
    s = p.groupby(["variant", "target"]).agg(lam=("input_hz", "first"), grn=("sugar", "mean"), mn9=("mn9", "mean"),
                                             sd=("mn9", "std"), p_resp=("resp", "mean")).reset_index()
    s.to_csv(out / "summary.csv", index=False)
    L = ["# Curva base del PER: stimolo standard contro morbido (0,25 mV)", "",
         "30 prove per punto. GRN zucchero del lato sinistro; MN9 media dei due lati, media ± sd; "
         "P(risposta) = frazione di prove con MN9 ≥ 20 Hz. Δ = morbido − standard, p di Welch.", "",
         "| GRN obiettivo (Hz) | λ morbido (Hz) | GRN misurati std / morbido | MN9 standard | MN9 morbido | Δ | p | P(risp.) std / morbido |",
         "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for t in sorted(s.target.unique()):
        a = s[(s.variant == "standard") & (s.target == t)].iloc[0]
        b = s[(s.variant == "morbido") & (s.target == t)].iloc[0]
        xa = p[(p.variant == "standard") & (p.target == t)].mn9
        xb = p[(p.variant == "morbido") & (p.target == t)].mn9
        pv = stats.ttest_ind(xb, xa, equal_var=False).pvalue if (xa.std() + xb.std()) > 0 else np.nan
        L.append(f"| {t} | {b.lam:.0f} | {a.grn:.1f} / {b.grn:.1f} | {a.mn9:.1f} ± {a.sd:.1f} | {b.mn9:.1f} ± {b.sd:.1f} | "
                 f"{b.mn9 - a.mn9:+.1f} | {pv:.3f} | {a.p_resp:.2f} / {b.p_resp:.2f} |")
    for v in ("standard", "morbido"):
        q = s[s.variant == v].sort_values("target")
        half = q.mn9.max() / 2
        x50 = float(np.interp(half, q.mn9, q.target)) if q.mn9.is_monotonic_increasing else np.nan
        L.append(f"\n{v}: MN9 massimo {q.mn9.max():.1f} Hz; metà del massimo a circa {x50:.0f} Hz di GRN.")
    (out / "report.md").write_text("\n".join(L) + "\n")
