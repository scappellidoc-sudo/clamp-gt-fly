"""Report for the Traguardo 0 sweep: Brian2 agreement, power, sensitivity, onset and side checks."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from flystate import readout


def _load(inp: Path, prefix: str) -> pd.DataFrame:
    files = sorted(Path(inp).rglob(f"{prefix}_*.csv"))
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True) if files else pd.DataFrame()


def _fmt(x, d=1):
    return "" if pd.isna(x) else f"{x:.{d}f}"


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    tr, nr = _load(inp, "trials"), _load(inp, "neurons")
    summ = readout.summarise(tr, ["variant", "input_hz", "neuron"])
    summ.to_csv(out / "summary.csv", index=False)
    md = [f"# {cfg['name']}: rapporto", "",
          f"{cfg['seeds']} trial per condizione, trial di {cfg['t_run']} ms. Rate di MN9 in Hz, media ± deviazione standard.", ""]

    def mn9(variant, rate, side):
        s = tr[(tr.variant == variant) & (tr.input_hz == rate) & (tr.neuron == f"MN9_{side}")].rate_hz
        return s.to_numpy(float)

    rates = sorted(tr.input_hz.unique())
    # 1. curve per variant
    md += ["## Curve per variante", "", "| Variante | " + " | ".join(f"{r:g} Hz" for r in rates) + " |",
           "| --- |" + " --- |" * len(rates)]
    for v in [v for v in list(cfg["variants"]) + ["brian2"] if v in set(tr.variant)]:
        cells = []
        for r in rates:
            L, R = mn9(v, r, "L"), mn9(v, r, "R")
            cells.append(f"{_fmt(L.mean())} ± {_fmt(L.std(ddof=1))} / {_fmt(R.mean())} ± {_fmt(R.std(ddof=1))}" if len(L) else "")
        md.append(f"| {v} | " + " | ".join(cells) + " |")
    md += ["", "Ogni cella: MN9 sinistra / MN9 destra.", ""]

    # 2. Brian2 agreement
    if "brian2" in set(tr.variant):
        md += ["## Accordo con Brian2 (codice originale di Shiu)", "",
               "| Ingresso | MN9_L flystate | MN9_L Brian2 | p (Welch) | MN9_R flystate | MN9_R Brian2 | p (Welch) | r sui neuroni attivi | neuroni attivi flystate / Brian2 |",
               "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for r in rates:
            row = [f"{r:g} Hz"]
            for side in "LR":
                a, b = mn9("base", r, side), mn9("brian2", r, side)
                p = stats.ttest_ind(a, b, equal_var=False).pvalue if len(a) > 1 and len(b) > 1 and (a.std() + b.std()) > 0 else np.nan
                row += [f"{_fmt(a.mean())} ± {_fmt(a.std(ddof=1))}", f"{_fmt(b.mean())} ± {_fmt(b.std(ddof=1))}", _fmt(p, 2)]
            x = nr[(nr.variant == "base") & (nr.input_hz == r)].set_index("root_id").rate_hz
            y = nr[(nr.variant == "brian2") & (nr.input_hz == r)].set_index("root_id").rate_hz
            u = x.index.union(y.index)
            xr = x.reindex(u, fill_value=0).to_numpy(dtype=float)
            yr = y.reindex(u, fill_value=0).to_numpy(dtype=float)
            rr = np.corrcoef(xr, yr)[0, 1] if len(u) > 2 and xr.std() > 0 and yr.std() > 0 else np.nan
            row += [_fmt(rr, 4), f"{len(x)} / {len(y)}"]
            md.append("| " + " | ".join(row) + " |")
        md += ["", "p alto = nessuna differenza rilevabile fra i due simulatori con questi trial.", ""]

    # 3. power
    md += ["## Potenza statistica (variante base)", "",
           "Differenza minima rilevabile fra due condizioni con n trial per gruppo, alfa 0,05 bilaterale, potenza 80%: 2,8 × sd × √(2/n).", "",
           "| Ingresso | sd MN9_L | sd MN9_R | minima rilevabile con n = " + str(cfg["seeds"]) + " (Hz) | n per vedere 5 Hz |",
           "| --- | --- | --- | --- | --- |"]
    for r in rates:
        sds = [mn9("base", r, s).std(ddof=1) for s in "LR"]
        sd = max(sds)
        if not sd > 0:
            continue
        mdd = 2.8 * sd * np.sqrt(2 / cfg["seeds"])
        need = int(np.ceil(2 * (2.8 * sd / 5) ** 2))
        md.append(f"| {r:g} Hz | {_fmt(sds[0])} | {_fmt(sds[1])} | {_fmt(mdd)} | {need} |")
    md.append("")

    # 4. comparisons with base
    def versus(v, title, note):
        if v not in set(tr.variant):
            return []
        lines = [f"## {title}", "", note, "", "| Ingresso | MN9_L base | MN9_L " + v + " | p | MN9_R base | MN9_R " + v + " | p |",
                 "| --- | --- | --- | --- | --- | --- | --- |"]
        for r in rates:
            row = [f"{r:g} Hz"]
            for side in "LR":
                a, b = mn9("base", r, side), mn9(v, r, side)
                p = stats.ttest_ind(a, b, equal_var=False).pvalue if len(b) > 1 and (a.std() + b.std()) > 0 else np.nan
                row += [_fmt(a.mean()), _fmt(b.mean()), _fmt(p, 3)]
            lines.append("| " + " | ".join(row) + " |")
        return lines + [""]

    md += versus("w080", "Sensibilità: peso sinaptico −20%", "w_syn = 0,22 mV invece di 0,275.")
    md += versus("w120", "Sensibilità: peso sinaptico +20%", "w_syn = 0,33 mV invece di 0,275.")
    md += versus("tpre200", "Pre-stimolo di 200 ms con stato spento", "Deve coincidere con la base: altrimenti il disegno v0.3 introduce un artefatto. Lettura 200-1000 ms, rate riportato sugli 800 ms.")
    for v, t in [("annot_left", "GRN zucchero annotati, lato sinistro"), ("annot_right", "GRN zucchero annotati, lato destro"),
                 ("annot_both", "GRN zucchero annotati, entrambi i lati")]:
        md += versus(v, t, "Stimolo dai GRN `sugar` e `sugar/low_salt` delle annotazioni FlyWire invece della lista di Shiu.")
    # 5. any other variant: agreement with base on MN9 and on the whole brain (e.g. another engine)
    known = {"base", "w080", "w120", "tpre200", "annot_left", "annot_right", "annot_both"}
    for v in [v for v in cfg["variants"] if v not in known and v in set(tr.variant)]:
        md += [f"## Accordo con base: {v}", "", cfg.get("notes", {}).get(v, ""), "",
               "| Ingresso | MN9_L base | MN9_L " + v + " | p | MN9_R base | MN9_R " + v + " | p | r sui neuroni attivi | neuroni attivi base / " + v + " |",
               "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for r in rates:
            row = [f"{r:g} Hz"]
            for side in "LR":
                a, b = mn9("base", r, side), mn9(v, r, side)
                p = stats.ttest_ind(a, b, equal_var=False).pvalue if len(a) > 1 and len(b) > 1 and (a.std() + b.std()) > 0 else np.nan
                row += [f"{_fmt(a.mean())} ± {_fmt(a.std(ddof=1))}", f"{_fmt(b.mean())} ± {_fmt(b.std(ddof=1))}", _fmt(p, 2)]
            x = nr[(nr.variant == "base") & (nr.input_hz == r)].set_index("root_id").rate_hz
            y = nr[(nr.variant == v) & (nr.input_hz == r)].set_index("root_id").rate_hz
            u = x.index.union(y.index)
            xr = x.reindex(u, fill_value=0).to_numpy(dtype=float)
            yr = y.reindex(u, fill_value=0).to_numpy(dtype=float)
            rr = np.corrcoef(xr, yr)[0, 1] if len(u) > 2 and xr.std() > 0 and yr.std() > 0 else np.nan
            row += [_fmt(rr, 4), f"{len(x)} / {len(y)}"]
            md.append("| " + " | ".join(row) + " |")
        md.append("")

    # 6. run times
    tm = _load(inp, "timing")
    if len(tm):
        tm.to_csv(out / "timing.csv", index=False)
        md += ["## Tempi di calcolo", "", "| Variante | Motore | Precisione | Dispositivo | Secondi per trial (mediana fra intensità) |",
               "| --- | --- | --- | --- | --- |"]
        for (v, b, d, dev), t in tm.groupby(["variant", "backend", "dtype", "device"]):
            md.append(f"| {v} | {b} | {d} | {dev} | {_fmt((t.seconds / t.trials).median(), 2)} |")
        md.append("")
    (out / "report.md").write_text("\n".join(md))
    print("\n".join(md))
