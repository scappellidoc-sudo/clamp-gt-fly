"""Which corazonin neurons (CRZ) are the glucose sensors of Oh et al. 2019?

McKim et al. 2026 (doi:10.7554/eLife.102684) report that of the 6 lateral neurosecretory CRZ cells only one pair are
the internal glucose sensors, while the others carry the branch to the descending neuron DNg27 (wing neuropil, egg
laying). Their supplementary table is not reachable from this environment, so the split is derived here from the FAFB
v783 connectome: output synapses of each CRZ cell and how many land on DNg27, plus its three strongest targets.

Writes benchmarks/crz_subgroups.csv. Needs the FlyWire annotation table (Schlegel et al. 2024) for the cell types:
    python experiments/crz_subgroups.py --annotations /path/to/Supplemental_file1_neuron_annotations.tsv
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from flystate import neurons

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--annotations", required=True)
    a = ap.parse_args()
    ann = pd.read_csv(a.annotations, sep="\t", low_memory=False).drop_duplicates("root_id").set_index("root_id")
    con = pd.read_parquet(ROOT / "data" / "Connectivity_783.parquet",
                          columns=["Presynaptic_ID", "Postsynaptic_ID", "Connectivity"])
    crz = neurons.ids("endocrine_CRZ_pars_lateralis")
    dng = ann.index[ann.cell_type.astype(str).eq("DNg27")].tolist()
    rows = []
    for r in crz:
        q = con[con.Presynaptic_ID == r]
        tops = q.groupby("Postsynaptic_ID").Connectivity.sum().sort_values(ascending=False).head(3)
        rows.append(dict(root_id=r, side=ann.side.get(r, ""), output_synapses=int(q.Connectivity.sum()),
                         to_DNg27=int(q[q.Postsynaptic_ID.isin(dng)].Connectivity.sum()),
                         top_targets="; ".join(f"{ann.cell_type.get(i, '?')}:{v}" for i, v in tops.items())))
    df = pd.DataFrame(rows).sort_values("to_DNg27")
    out = ROOT / "benchmarks" / "crz_subgroups.csv"
    df.to_csv(out, index=False)
    print(df.to_string(index=False))
    print("\nglucose sensor pair (no DNg27 output):", df[df.to_DNg27 == 0].root_id.tolist())


if __name__ == "__main__":
    main()
