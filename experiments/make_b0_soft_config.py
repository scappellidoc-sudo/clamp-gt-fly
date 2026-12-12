"""Genera configs/b0_morbido.yaml: curva base del PER (MN9 contro frequenza dei GRN zucchero)
con lo stimolo standard di Shiu e con lo stimolo morbido calibrato (0,25 mV per evento, C1).
Per il morbido la lambda viene dalla curva di benchmarks/calib/transfer.csv.

    python experiments/make_b0_soft_config.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
W = 0.25
TARGETS = [10, 25, 35, 50, 60, 75, 100, 150]


def main():
    tr = pd.read_csv(ROOT / "benchmarks" / "calib" / "transfer.csv")
    d = tr[(tr.cls == "sugar") & (tr.w_mv == W) & (tr.out_hz > 0)].sort_values("lam_hz")
    lam = {r: round(float(np.interp(r, d.out_hz, d.lam_hz)), 1) for r in TARGETS}
    variants = {"standard": dict(rates=[float(r) for r in TARGETS], target={float(r): r for r in TARGETS})}
    variants["morbido"] = dict(rates=[lam[r] for r in TARGETS], stim_weight_mv=W, target={lam[r]: r for r in TARGETS})
    cfg = dict(name="b0_morbido", report="report_b0soft", t_run=1200, seeds=30, batch=10, rates=[100],
               readout=dict(roles=["PER_output_MN9", dict(role="GRN_sugar_annot", side="left")], p_thresh_hz=20),
               defaults=dict(stim=[dict(role="GRN_sugar_annot", side="left")], t_pre=200, w_scale=1.0),
               variants=variants)
    head = ("# Curva base del PER con lo stimolo morbido calibrato (0,25 mV, C1) contro lo standard.\n"
            "# Generato da experiments/make_b0_soft_config.py: non modificare a mano.\n")
    (ROOT / "configs" / "b0_morbido.yaml").write_text(head + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    print(lam)


if __name__ == "__main__":
    main()
