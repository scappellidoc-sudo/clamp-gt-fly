"""Scrive ids/fafb783_explore.csv: gruppi di produttori di peptide, gruppi sensoriali di ingresso
e presinaptici principali dei produttori (annotazioni FlyWire, Schlegel et al. 2024), solo neuroni
presenti nel modello di Shiu (Completeness_783.csv).

    python experiments/make_explore_ids.py --ann ann.tsv
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = "FlyWire annotations (Schlegel et al. 2024)"

# presinaptici eccitatori piu' forti dei produttori (benchmarks/explore/inputs.md)
UPSTREAM = ["CB4242", "CB4246", "SMP523,SMP524", "CB3500", "CB2468", "ENS4", "CB0991", "pC1d", "CB1031",
            "pC1b", "CB2017", "AN_multi_74", "AN_multi_77", "AN_GNG_SAD_28", "AN_multi_92", "DNp68"]


def safe(s):
    return "".join(ch if ch.isalnum() else "_" for ch in str(s)).strip("_")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ann", type=Path, required=True)
    a_ = ap.parse_args()
    a = pd.read_csv(a_.ann, sep="\t", low_memory=False)
    have = set(pd.read_csv(ROOT / "data" / "Completeness_783.csv").iloc[:, 0].astype("int64"))
    a = a[a.root_id.isin(have)]
    rows = []

    def add(role, d, note):
        for _, r in d.iterrows():
            rows.append(dict(role=role, confidence="high", root_id=int(r.root_id), side=r.side,
                             cell_type=r.cell_type, hemibrain_type=r.hemibrain_type, note=f"{SRC}, {note}"))

    e = a[a.super_class == "endocrine"]
    for ct, d in e.groupby("cell_type"):
        add(f"NSC_{safe(ct)}", d, f"super_class=endocrine, cell_type={ct}")
    add("NSC_NPFL1_I", a[a.cell_type == "NPFL1-I"], "cell_type=NPFL1-I (dNPF)")

    s = a[a.super_class == "sensory"]
    sub = s.cell_sub_class.fillna("")
    gus = s[s.cell_class == "gustatory"]
    gsub = gus.cell_sub_class.fillna("")
    for k in ["sugar", "sugar/low_salt", "bitter", "water", "high_salt/heavy_metal", "glutamate",
              "putative_attractive", "putative_aversive", "taste peg"]:
        add(f"IN_gust_{safe(k)}", gus[gsub == k], f"gustatory/{k}")
    add("IN_gust_pharyngeal", gus[gsub.str.contains("pharyngeal")], "gustatory/(accessory_)pharyngeal")
    mec = s[s.cell_class == "mechanosensory"]
    msub = mec.cell_sub_class.fillna("")
    add("IN_mech_JO", mec[msub.isin(["auditory", "wind_gravity"])], "mechanosensory/auditory+wind_gravity")
    add("IN_mech_bristle", mec[msub.isin(["eye bristle", "head bristle"])], "mechanosensory/eye+head bristle")
    add("IN_mech_grooming", mec[msub == "grooming"], "mechanosensory/grooming")
    add("IN_mech_tastepeg", mec[msub == "taste peg"], "mechanosensory/taste peg")
    add("IN_mech_other", mec[~msub.isin(["auditory", "wind_gravity", "eye bristle", "head bristle", "grooming", "taste peg"])], "mechanosensory/other")
    olf = s[s.cell_class == "olfactory"]
    add("IN_olf_ORN", olf[olf.cell_sub_class.fillna("") != "pheromone"], "olfactory (non pheromone)")
    add("IN_olf_pheromone", olf[olf.cell_sub_class.fillna("") == "pheromone"], "olfactory/pheromone")
    add("IN_hygro", s[s.cell_class == "hygrosensory"], "hygrosensory")
    add("IN_thermo", s[s.cell_class == "thermosensory"], "thermosensory")
    add("IN_unknown_sensory", s[s.cell_class == "unknown_sensory"], "unknown_sensory")
    sa = a[a.super_class == "sensory_ascending"]
    add("IN_sensasc_gust", sa[sa.cell_class == "gustatory"], "sensory_ascending/gustatory (gambe)")
    add("IN_sensasc_other", sa[sa.cell_class != "gustatory"], "sensory_ascending/altro")
    add("IN_ascending_all", a[a.super_class == "ascending"], "ascending (tutti gli AN)")
    for t in UPSTREAM:
        d = a[a.cell_type == t]
        if len(d):
            add(f"UP_{safe(t)}", d, f"cell_type={t}, presinaptico principale di produttori")
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "ids" / "fafb783_explore.csv", index=False)
    print(df.groupby("role").size().to_string())


if __name__ == "__main__":
    main()
