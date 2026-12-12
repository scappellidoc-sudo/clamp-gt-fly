"""Genera configs/e10_esplorativa.yaml: screening degli ingressi verso i produttori di peptide,
senza e con attivita' di fondo. Disegno: docs/esperimento_3.md (E10b, E10c, E10d).

    python experiments/make_explore_config.py --bg-rate 200
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bg-rate", type=float, required=True)
    ap.add_argument("--bg-weight", type=float, default=1.0)
    a = ap.parse_args()
    t = pd.read_csv(ROOT / "ids" / "fafb783_explore.csv")
    roles = sorted(t.role.unique())
    inputs = [r for r in roles if r.startswith(("IN_", "UP_"))]
    producers = [r for r in roles if r.startswith("NSC_")]
    bg = dict(rate_hz=a.bg_rate, weight_mv=a.bg_weight)
    variants = {"fondo_solo": dict(stim=[], background=bg, input="nessuno", fondo=True)}
    for r in inputs:
        variants[f"{r}__nofondo"] = dict(stim=[dict(role=r)], input=r, fondo=False)
        variants[f"{r}__fondo"] = dict(stim=[dict(role=r)], background=bg, input=r, fondo=True)
    cfg = dict(name="e10_esplorativa", report="report_explore", t_run=700, seeds=20, batch=10, rates=[100],
               readout=dict(roles=["PER_output_MN9"], p_thresh_hz=20), group_readout=producers,
               defaults=dict(t_pre=200, w_scale=1.0), variants=variants)
    head = ("# Esplorativa E10: la rete puo' accendere i produttori di peptide? Disegno: docs/esperimento_3.md\n"
            "# Generato da experiments/make_explore_config.py: non modificare a mano.\n")
    out = ROOT / "configs" / "e10_esplorativa.yaml"
    out.write_text(head + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    print(out, len(variants), "varianti")


if __name__ == "__main__":
    main()
