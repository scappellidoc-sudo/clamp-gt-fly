"""Genera configs/m1_calibrazione.yaml (M1 v0 e v1, docs/esperimento_4.md).

v0: guadagno costante dei GRN zucchero (via dNPF -> dopamina -> DopEcR) x curva intera del PER (GRN zucchero da 25 a
150 Hz di uscita). Da qui: di quanto si sposta S50 (in Hz di GRN) per ogni guadagno.
v1: guadagno dei 6 neuroni GABA presinaptici ai GRN amaro (via AKH -> sNPF -> sNPFR) x curva dell'amaro
(GRN amaro da 0 a 150 Hz) con zucchero fisso a 65 Hz (meta' curva, B0m). Da qui: spostamento di B50.
Stimolo morbido 0,25 mV (C1); lambda per interpolazione su benchmarks/calib/transfer.csv.

    python experiments/make_m1_config.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from make_calib_config import GABA6, lam_for

ROOT = Path(__file__).resolve().parent.parent
EV = "Inagaki et al. 2014 (doi:10.1016/j.neuron.2014.09.032). Guadagno costante, da calibrare (M1)."
SUGAR_GRN = [25, 35, 50, 60, 65, 75, 100, 150]
BITTER_GRN = [0, 25, 50, 75, 100, 150]
G_SWEET = [0, 0.5, 1, 2, 4]
G_GABA = [0, 1, 3, 6, 10]


def rule(name, mode_key, amp, roles=None, ids=None):
    r = dict(name=name, layer="M1", mode="gain", gmax=float(amp), inputs=[dict(var="hunger", K=0.05, n=4, w=1.0)], evidence=EV)
    if roles:
        r["roles"] = roles
    if ids:
        r["root_ids"] = ids
    return r


def main():
    tr = pd.read_csv(ROOT / "benchmarks" / "calib" / "transfer.csv")
    ls = {r: lam_for(tr, "sugar", 0.25, r) for r in SUGAR_GRN}
    lb = {r: (0.0 if r == 0 else lam_for(tr, "bitter", 0.25, r)) for r in BITTER_GRN}
    V = {}
    for g in G_SWEET:
        v = dict(rates=[ls[r] for r in SUGAR_GRN], target={ls[r]: r for r in SUGAR_GRN}, part="v0", g=g, bitter_grn=0)
        if g:
            v.update(hunger=1.0, inline_rules=[rule(f"M1_sweet_GRN_gain_{g:g}", "gmax", g,
                                                     roles=["GRN_sugar_annot", "GRN_sugar_Shiu_example"])])
        V[f"v0_g{g:g}".replace(".", "p")] = v
    for g in G_GABA:
        for b in BITTER_GRN:
            v = dict(rates=[ls[65]], target={ls[65]: 65}, part="v1", g=g, bitter_grn=b, bitter_hz=lb[b])
            if g:
                v.update(hunger=1.0, inline_rules=[rule(f"M1_sNPF_GABA6_gain_{g:g}", "gmax", g, ids=GABA6)])
            V[f"v1_g{g:g}_b{b}"] = v
    cfg = dict(
        name="m1_calibrazione", report="report_m1", t_run=1200, seeds=30, batch=10, rates=[ls[65]],
        readout=dict(roles=["PER_output_MN9", dict(role="GRN_sugar_annot", side="left"),
                            dict(role="GRN_bitter_annot", side="left")], p_thresh_hz=20),
        defaults=dict(stim=[dict(role="GRN_sugar_annot", side="left")], bitter=[dict(role="GRN_bitter_annot", side="left")],
                      t_pre=200, w_scale=1.0, stim_weight_mv=0.25, bitter_weight_mv=0.25),
        variants=V)
    head = "# M1 v0 e v1: calibrazione delle due vie di Inagaki con lo stimolo morbido.\n# Generato da experiments/make_m1_config.py: non modificare a mano.\n"
    (ROOT / "configs" / "m1_calibrazione.yaml").write_text(head + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    print(len(V), "varianti;", sum(len(v["rates"]) for v in V.values()), "job")


if __name__ == "__main__":
    main()
