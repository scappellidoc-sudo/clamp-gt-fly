"""Genera configs/m2b_cronico.yaml (M2b, docs/esperimento_6.md).

Le manopole veloci (dopamina, InR) cambiano solo il guadagno delle uscite dei GRN zucchero: la tabella di M2 le copre gia'.
Qui si aggiungono:
- stato cronico (dieta zuccherina, OGT; May et al. 2019): soglia dei GRN zucchero alzata di dv = 1-4 mV, fissata prima dello
  stimolo, combinata con g_s = -0,5, 0, 1;
- ipotesi H-energia: pesi sinaptici di tutta la rete ridotti (w_scale 0,9 e 0,8) con g_s = 0.

    cd experiments && python make_m2b_config.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from make_calib_config import lam_for
from make_m1_config import SUGAR_GRN, rule

ROOT = Path(__file__).resolve().parent.parent
DV = [1, 2, 3, 4]
G_S = [-0.5, 0, 1]
W = [0.9, 0.8]
ROLES = ["GRN_sugar_annot", "GRN_sugar_Shiu_example"]
EV = "May et al. 2019 (doi:10.1016/j.celrep.2019.04.027): la dieta zuccherina riduce la risposta dei GRN zucchero via OGT. Soglia: assumption."


def main():
    tr = pd.read_csv(ROOT / "benchmarks" / "calib" / "transfer.csv")
    ls = {r: lam_for(tr, "sugar", 0.25, r) for r in SUGAR_GRN}
    base = dict(rates=[ls[r] for r in SUGAR_GRN], target={ls[r]: r for r in SUGAR_GRN}, part="v0", bitter_grn=0)
    V = {}
    for dv in DV:
        for g in G_S:
            rules = [dict(name=f"M2b_OGT_threshold_{dv}", layer="M2b", roles=ROLES, mode="threshold", dv_max_mv=float(dv),
                          inputs=[dict(var="hunger", K=0.05, n=4, w=1.0)], evidence=EV)]
            if g:
                rules.append(rule(f"M2b_sweet_GRN_gain_{g:g}", "gmax", g, roles=ROLES))
            V[f"dv{dv}_g{g:+g}".replace("+", "p").replace("-", "m").replace(".", "p")] = dict(
                base, g=g, dv=dv, w=1.0, hunger=1.0, inline_rules=rules)
    for w in W:
        V[f"w{w:g}".replace(".", "p")] = dict(base, g=0, dv=0, w=w, w_scale=w)
    cfg = dict(
        name="m2b_cronico", report="report_m2b", t_run=1200, seeds=30, batch=10, rates=[ls[65]],
        readout=dict(roles=["PER_output_MN9", dict(role="GRN_sugar_annot", side="left")], p_thresh_hz=20),
        defaults=dict(stim=[dict(role="GRN_sugar_annot", side="left")], bitter=[dict(role="GRN_bitter_annot", side="left")],
                      t_pre=200, w_scale=1.0, stim_weight_mv=0.25, bitter_weight_mv=0.25),
        variants=V)
    head = "# M2b: stato cronico (soglia dei GRN zucchero) e H-energia (docs/esperimento_6.md).\n# Generato da experiments/make_m2b_config.py: non modificare a mano.\n"
    (ROOT / "configs" / "m2b_cronico.yaml").write_text(head + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    print(len(V), "varianti;", sum(len(v["rates"]) for v in V.values()), "job")


if __name__ == "__main__":
    main()
