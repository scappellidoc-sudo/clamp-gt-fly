"""Genera configs/m2_clamp.yaml (M2, docs/esperimento_5.md).

Tabella di riferimento: curva del PER (GRN zucchero 25-150 Hz, stimolo morbido 0,25 mV) per ogni valore della
manopola zucchero g_s previsto dalle condizioni di clamp, piu' una griglia regolare. Le condizioni si leggono poi
in experiments/report_m2.py.

    cd experiments && python make_m2_config.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from make_calib_config import lam_for
from make_m1_config import SUGAR_GRN, rule

ROOT = Path(__file__).resolve().parent.parent
G_S = [-0.9, -0.79, -0.75, -0.66, -0.5, -0.42, -0.29, -0.25, 0, 0.5, 0.88, 1]


def main():
    tr = pd.read_csv(ROOT / "benchmarks" / "calib" / "transfer.csv")
    ls = {r: lam_for(tr, "sugar", 0.25, r) for r in SUGAR_GRN}
    V = {}
    for g in G_S:
        v = dict(rates=[ls[r] for r in SUGAR_GRN], target={ls[r]: r for r in SUGAR_GRN}, part="v0", g=g, bitter_grn=0)
        if g:
            v.update(hunger=1.0, inline_rules=[rule(f"M2_sweet_GRN_gain_{g:g}", "gmax", g,
                                                     roles=["GRN_sugar_annot", "GRN_sugar_Shiu_example"])])
        V[f"gs_{g:+g}".replace(".", "p").replace("+", "p").replace("-", "m")] = v
    cfg = dict(
        name="m2_clamp", report="report_m2", t_run=1200, seeds=30, batch=10, rates=[ls[65]],
        readout=dict(roles=["PER_output_MN9", dict(role="GRN_sugar_annot", side="left")], p_thresh_hz=20),
        defaults=dict(stim=[dict(role="GRN_sugar_annot", side="left")], bitter=[dict(role="GRN_bitter_annot", side="left")],
                      t_pre=200, w_scale=1.0, stim_weight_mv=0.25, bitter_weight_mv=0.25),
        variants=V)
    head = "# M2: tabella di riferimento per i clamp (docs/esperimento_5.md).\n# Generato da experiments/make_m2_config.py: non modificare a mano.\n"
    (ROOT / "configs" / "m2_clamp.yaml").write_text(head + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    print(len(V), "varianti;", sum(len(v["rates"]) for v in V.values()), "job")


if __name__ == "__main__":
    main()
