"""Report for Esperimento 1 (X1): MN9 against hunger level, per arm and stimulus. Design: docs/esperimento_1.md

Primary readout (declared before the data): per trial, the mean rate of MN9 left and right over the
1000 ms of stimulus. Effects are differences from the sated level (h = 0) of the same arm, and from the
control arm A; Welch t-test, 30 trials per condition.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from report_t0 import _fmt, _load


def _welch(a, b):
    if len(a) < 2 or len(b) < 2 or (a.std() + b.std()) == 0:
        return np.nan
    return stats.ttest_ind(a, b, equal_var=False).pvalue


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    tr, nr = _load(inp, "trials"), _load(inp, "neurons")
    tr["hunger"] = pd.to_numeric(tr["hunger"], errors="coerce")
    tr["neuron"] = tr["neuron"].astype(str)
    per = (tr[tr.neuron.str.startswith("MN9")]
           .groupby(["variant", "arm", "hunger", "bitter_hz", "input_hz", "trial"], dropna=False)
           .agg(mn9=("rate_hz", "mean"), resp=("responded", "max")).reset_index())
    per.to_csv(out / "mn9_per_trial.csv", index=False)
    summ = (per.groupby(["arm", "hunger", "bitter_hz", "input_hz"], dropna=False)
            .agg(n=("mn9", "size"), mean=("mn9", "mean"), sd=("mn9", "std"), p_response=("resp", "mean")).reset_index())
    summ.to_csv(out / "summary.csv", index=False)

    def sel(arm, h, b, r):
        q = per[(per.arm == arm) & (per.bitter_hz == b) & (per.input_hz == r)]
        q = q[q.hunger.isna()] if h is None else q[np.isclose(q.hunger, h)]
        return q.mn9.to_numpy(float)

    md = [f"# {cfg['name']}: rapporto", "",
          f"{cfg['seeds']} trial per condizione. Lettura primaria: media di MN9 sinistro e destro per trial (Hz), "
          "sui 1000 ms di stimolo, dopo 200 ms di solo stato. Cella: media ± sd; Δ = differenza da h = 0 dello stesso braccio, con p di Welch.", ""]
    all_arms = list(cfg["arms"])
    fams = [("", "")] + ([("_morbido", " (stimolo amaro morbido)")] if any(a.endswith("_morbido") for a in all_arms) else [])
    grn = (tr[~tr.neuron.str.startswith("MN9")]
           .groupby(["arm", "hunger", "bitter_hz", "input_hz", "trial"], dropna=False).rate_hz.mean().reset_index())

    def gsel(arm, h, b, r):
        q = grn[(grn.arm == arm) & (grn.bitter_hz == b) & (grn.input_hz == r)]
        q = q[q.hunger.isna()] if h is None else q[np.isclose(q.hunger, h)]
        return q.rate_hz.to_numpy(float)

    for suf, title in fams:
        arms = [a for a in all_arms if a.endswith("_morbido") == bool(suf)]
        ctl = "A_controllo" + suf
        sub = per[per.arm.isin(arms)]
        for r in sorted(sub.input_hz.unique()):
            for b in sorted(sub.bitter_hz.unique()):
                hs = sorted(sub[(sub.input_hz == r) & (sub.bitter_hz == b)].hunger.dropna().unique())
                if not hs:
                    continue
                md += [f"## Zucchero {r:g} Hz, amaro {b:g} Hz{title}", "",
                       "| Braccio | " + " | ".join(f"h = {h:g}" for h in hs) + " | Δ(h=1) | p |", "| --- |" + " --- |" * (len(hs) + 2)]
                ctrl = sel(ctl, None, b, r)
                if len(ctrl):
                    md.append(f"| {ctl} | " + " | ".join([f"{_fmt(ctrl.mean())} ± {_fmt(ctrl.std(ddof=1))}"] + [""] * (len(hs) - 1)) + " | | |")
                for arm in arms:
                    cells, base, top = [], sel(arm, 0.0, b, r), sel(arm, 1.0, b, r)
                    if not len(base) and not len(top):
                        continue
                    for h in hs:
                        x = sel(arm, h, b, r)
                        cells.append(f"{_fmt(x.mean())} ± {_fmt(x.std(ddof=1))}" if len(x) else "")
                    d = top.mean() - base.mean() if len(top) and len(base) else np.nan
                    md.append(f"| {arm} | " + " | ".join(cells) + f" | {_fmt(d)} | {_fmt(_welch(base, top), 3)} |")
                md.append("")

        # every arm at hunger 1 against the control, with the bitter GRNs as mechanism readout
        if len(grn) and ctl in set(per.arm):
            md += [f"## Ogni braccio a fame 1 contro il controllo{title}", "",
                   "MN9: media dei due lati. GRN amaro: frequenza media dei GRN amaro sinistri (lettura del meccanismo).", ""]
            for r in sorted(sub.input_hz.unique()):
                for b in sorted(sub.bitter_hz.unique()):
                    ctrl, gctrl = sel(ctl, None, b, r), gsel(ctl, None, b, r)
                    if not len(ctrl):
                        continue
                    md += [f"**Zucchero {r:g} Hz, amaro {b:g} Hz.** Controllo: MN9 {_fmt(ctrl.mean())} ± {_fmt(ctrl.std(ddof=1))} Hz, GRN amaro {_fmt(gctrl.mean())} Hz.", "",
                           "| Braccio | MN9 a fame 1 | Δ dal controllo | p | GRN amaro |", "| --- | --- | --- | --- | --- |"]
                    for arm in arms:
                        if arm == ctl:
                            continue
                        x, gx = sel(arm, 1.0, b, r), gsel(arm, 1.0, b, r)
                        if not len(x):
                            continue
                        md.append(f"| {arm} | {_fmt(x.mean())} ± {_fmt(x.std(ddof=1))} | {_fmt(x.mean() - ctrl.mean())} | {_fmt(_welch(ctrl, x), 3)} | {_fmt(gx.mean())} |")
                    md.append("")
            F, Fs = "F" + suf, "F_senza_sNPFR" + suf
            if {F, Fs} <= set(per.arm):
                md += [f"**Lesione ({F} contro {Fs}, fame 1)**", "", "| Stimolo | F | senza sNPFR | Δ | p |", "| --- | --- | --- | --- | --- |"]
                for r in sorted(sub.input_hz.unique()):
                    for b in sorted(sub.bitter_hz.unique()):
                        x, y = sel(F, 1.0, b, r), sel(Fs, 1.0, b, r)
                        if len(x) and len(y):
                            md.append(f"| zucchero {r:g} + amaro {b:g} Hz | {_fmt(x.mean())} | {_fmt(y.mean())} | {_fmt(x.mean() - y.mean())} | {_fmt(_welch(y, x), 3)} |")
                md.append("")
    arms = all_arms

    # interaction between the network route (B) and neuromodulation (C): E = both
    if "E_rete_e_neuromod" in set(per.arm):
        md += ["## Interazione fra rete e neuromodulazione", "",
               "Per ogni livello di fame: effetto della rete senza neuromodulazione (B − A) e con neuromodulazione (E − C). "
               "Interazione = (E − C) − (B − A); p di Welch su E contro C.", ""]
        for r in sorted(per.input_hz.unique()):
            for b in sorted(per.bitter_hz.unique()):
                ctrl = sel("A_controllo", None, b, r)
                hs = sorted(per[(per.arm == "E_rete_e_neuromod") & (per.input_hz == r) & (per.bitter_hz == b)].hunger.dropna().unique())
                if not hs or not len(ctrl):
                    continue
                md += [f"**Zucchero {r:g} Hz, amaro {b:g} Hz**", "",
                       "| h | B − A | E − C | interazione | p (E vs C) |", "| --- | --- | --- | --- | --- |"]
                for h in hs:
                    B_, C_, E_ = sel("B_rete", h, b, r), sel("C_neuromod", h, b, r), sel("E_rete_e_neuromod", h, b, r)
                    ba, ec = B_.mean() - ctrl.mean(), E_.mean() - C_.mean()
                    md.append(f"| {h:g} | {_fmt(ba)} | {_fmt(ec)} | {_fmt(ec - ba)} | {_fmt(_welch(C_, E_), 3)} |")
                md.append("")

    # neurons that change most with hunger (h 0 -> 1), sugar 50 Hz without bitter
    if len(nr):
        nr["variant"] = nr["variant"].astype(str)
        r0 = min(cfg["rates"])  # intensita' piu' bassa dello zucchero (50 Hz in X1; lambda per lo stimolo morbido)
        md += [f"## Neuroni che cambiano di più con la fame (zucchero {r0:g}, senza amaro, h 0 → 1)", ""]
        for arm in ("B_rete", "C_neuromod"):
            a = nr[(nr.variant == f"{arm}_h0") & (nr.input_hz == r0)].set_index("root_id").rate_hz
            z = nr[(nr.variant == f"{arm}_h1") & (nr.input_hz == r0)].set_index("root_id").rate_hz
            u = a.index.union(z.index)
            d = (z.reindex(u, fill_value=0) - a.reindex(u, fill_value=0)).sort_values(key=np.abs, ascending=False)
            md += [f"**{arm}**: {int((d.abs() > 1).sum())} neuroni cambiano di più di 1 Hz. I primi 10 (root id: Hz a h=0 → h=1):", ""]
            md += [f"- {rid}: {a.get(rid, 0):.1f} → {z.get(rid, 0):.1f}" for rid in d.index[:10]] + [""]
    tm = _load(inp, "timing")
    if len(tm):
        md += [f"Tempo totale di calcolo: {tm.seconds.sum() / 3600:.1f} ore-job.", ""]
    (out / "report.md").write_text("\n".join(md))
    print("\n".join(md))
