"""Genera configs/c1_calibrazione.yaml (fase B della calibrazione dello stimolo morbido).

Per ogni peso w legge da benchmarks/calib/transfer.csv la lambda che porta i GRN (zucchero e
amaro, lato sinistro) a 50 e 100 Hz di uscita, per interpolazione lineare; lo standard di Shiu
usa lambda = frequenza. Disegno e regola di scelta: docs/esperimento_3.md.

    python experiments/make_calib_config.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
GABA6 = [720575940620553094, 720575940621818790, 720575940623208141,
         720575940630951424, 720575940614635175, 720575940623154712]
# inibitori presinaptici ai GRN zucchero sinistri con >= 10 sinapsi (96% delle sinapsi inibitorie)
INH_SUGAR = [720575940622695448, 720575940606866377, 720575940627383685, 720575940635179871, 720575940632648612,
             720575940619588568, 720575940618696989, 720575940641366517, 720575940630951424, 720575940616103218,
             720575940633771745, 720575940610916465, 720575940635274615, 720575940628114684, 720575940632407826,
             720575940632524559, 720575940623172843, 720575940607253170]
G3 = dict(name="X2_sNPF_GABA_gain", layer="X2", root_ids=GABA6, mode="gain", gmax=3.0,
          inputs=[dict(var="hunger", K=0.7, n=4, w=1.0)],
          evidence="Inagaki et al. 2014 (doi:10.1016/j.neuron.2014.09.032); bersagli e ampiezza come X2r (G3).")


def lam_for(tr, cls, w, r):
    d = tr[(tr.cls == cls) & (tr.w_mv == w)].sort_values("lam_hz")
    if not (d.out_hz.min() <= r <= d.out_hz.max()):
        raise ValueError(f"{cls} w={w}: {r} Hz fuori dalla curva misurata")
    return round(float(np.interp(r, d.out_hz, d.lam_hz)), 1)


def main():
    tr = pd.read_csv(ROOT / "benchmarks" / "calib" / "transfer.csv")
    ws = sorted(tr.w_mv.unique())
    variants = {}
    for w in ws + ["std"]:
        tag = "std" if w == "std" else f"w{w:g}".replace(".", "p")
        wm = None if w == "std" else float(w)
        L = (lambda cls, r: float(r)) if w == "std" else (lambda cls, r, w=w: lam_for(tr, cls, w, r))
        base = dict(stim_weight_mv=wm, bitter_weight_mv=wm, w_mv=("std" if w == "std" else float(w)))
        s50, s100 = L("sugar", 50), L("sugar", 100)
        b50, b100 = L("bitter", 50), L("bitter", 100)
        variants[f"{tag}_S50"] = dict(base, rates=[s50], cond="S50")
        variants[f"{tag}_S100"] = dict(base, rates=[s100], cond="S100")
        for bn, bl in (("B50", b50), ("B100", b100)):
            variants[f"{tag}_S100{bn}"] = dict(base, rates=[s100], bitter_hz=bl, cond=f"S100{bn}")
            variants[f"{tag}_S100{bn}_G3"] = dict(base, rates=[s100], bitter_hz=bl, hunger=1.0, inline_rules=[G3],
                                                  cond=f"S100{bn}_G3")
        variants[f"{tag}_S100B100_noGABA6"] = dict(base, rates=[s100], bitter_hz=b100, silence=GABA6, cond="S100B100_noGABA6")
        variants[f"{tag}_S100_noINHsug"] = dict(base, rates=[s100], silence=INH_SUGAR, cond="S100_noINHsug")
    cfg = dict(
        name="c1_calibrazione", report="report_calib", t_run=1200, seeds=30, batch=10, rates=[100],
        readout=dict(roles=["PER_output_MN9", dict(role="GRN_bitter_annot", side="left"),
                            dict(role="GRN_sugar_annot", side="left")], p_thresh_hz=20),
        defaults=dict(stim=[dict(role="GRN_sugar_annot", side="left")], bitter=[dict(role="GRN_bitter_annot", side="left")],
                      t_pre=200, w_scale=1.0),
        variants=variants,
    )
    head = ("# Calibrazione dello stimolo morbido, fase B (C1). Disegno: docs/esperimento_3.md\n"
            "# Generato da experiments/make_calib_config.py da benchmarks/calib/transfer.csv: non modificare a mano.\n")
    out = ROOT / "configs" / "c1_calibrazione.yaml"
    out.write_text(head + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    print(out, len(variants), "varianti")


if __name__ == "__main__":
    main()
