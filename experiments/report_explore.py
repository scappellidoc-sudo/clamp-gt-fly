"""Rapporto dell'esplorativa E10 (produttori di peptide). Disegno e criteri: docs/esperimento_3.md

Lettura per prova: frequenza media di ogni gruppo di produttori nella finestra di stimolo.
Senza fondo: un gruppo si accende se spara (> 0 Hz in media). Con fondo: differenza da "solo fondo"
>= 1 Hz e p di Welch < 0,05 dopo Bonferroni sul numero di confronti.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from report_t0 import _load


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    g = _load(inp, "groups")
    V = cfg["_variants"]
    g["input"] = g.variant.map(lambda v: V[v]["input"])
    g["fondo"] = g.variant.map(lambda v: V[v]["fondo"])
    g.to_csv(out / "groups_per_trial.csv", index=False)
    prods = cfg["group_readout"]
    inputs = [V[v]["input"] for v in V if not V[v]["fondo"]]
    m = g.groupby(["fondo", "input", "group"]).rate_hz.mean().unstack("group").reindex(columns=prods)
    m.round(3).to_csv(out / "summary.csv")
    short = {p: p.removeprefix("NSC_") for p in prods}
    L = ["# E10: la rete può accendere i produttori di peptide?", "",
         f"{cfg['seeds']} prove per condizione, finestra di {cfg['t_run'] - cfg['defaults']['t_pre']} ms dopo {cfg['defaults']['t_pre']} ms di assestamento. "
         "Ogni gruppo di ingresso è attivato bilateralmente a 100 Hz (stimolo standard). Cella: frequenza media del gruppo di produttori (Hz).", ""]
    L += ["## Senza attività di fondo", "", "| Ingresso | " + " | ".join(short.values()) + " |",
          "| --- | " + " | ".join("---" for _ in prods) + " |"]
    nof = m.loc[False] if False in m.index.get_level_values(0) else pd.DataFrame()
    lit = []
    for i in inputs:
        if i not in nof.index:
            continue
        row = nof.loc[i]
        lit += [(i, p, row[p]) for p in prods if row[p] > 0]
        L.append(f"| {i} | " + " | ".join(("**%.2f**" % row[p]) if row[p] > 0 else "0" for p in prods) + " |")
    L += ["", f"Combinazioni ingresso → produttori con attività > 0: {len(lit)}.", ""]
    base = g[(g.input == "nessuno")]
    L += ["## Con attività di fondo", ""]
    if len(base):
        bm = base.groupby("group").rate_hz.mean().reindex(prods)
        allr = None
        L += ["Frequenza dei produttori con il solo fondo: " + ", ".join(f"{short[p]} {bm[p]:.2f} Hz" for p in prods) + ".", ""]
        k = len(prods) * len(inputs)
        L += [f"Cella: Δ dal solo fondo in Hz; in grassetto se |Δ| ≥ 1 Hz e p × {k} < 0,05 (Bonferroni).", "",
              "| Ingresso | " + " | ".join(short.values()) + " |", "| --- | " + " | ".join("---" for _ in prods) + " |"]
        hits = []
        for i in inputs:
            q = g[(g.input == i) & g.fondo]
            if not len(q):
                continue
            cells = []
            for p in prods:
                a = q[q.group == p].rate_hz.to_numpy(float)
                b = base[base.group == p].rate_hz.to_numpy(float)
                d = a.mean() - b.mean()
                pv = stats.ttest_ind(a, b, equal_var=False).pvalue if (a.std() + b.std()) > 0 else 1.0
                sig = abs(d) >= 1.0 and pv * k < 0.05
                if sig:
                    hits.append((i, p, d, pv))
                cells.append(f"**{d:+.2f}**" if sig else f"{d:+.2f}")
            L.append(f"| {i} | " + " | ".join(cells) + " |")
        L += ["", f"Effetti che passano il criterio: {len(hits)}."]
        for i, p, d, pv in hits:
            L.append(f"- {i} → {short[p]}: {d:+.2f} Hz (p = {pv:.1e})")
    (out / "report.md").write_text("\n".join(L) + "\n")
