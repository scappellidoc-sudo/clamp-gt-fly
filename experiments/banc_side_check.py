"""Left/right check of gustatory sensory neurons on a second connectome (BANC v888).

Downloads from the BANC Harvard Dataverse deposit (doi:10.7910/DVN/7WTH1N, Bates et al.
2026 Nature) the per-neuron metadata and the neuron-to-neuron edgelist, then compares
left and right gustatory receptor neurons (number, synapses out) with other sensory
modalities, as done for FAFB in benchmarks/t0_report.md.

Runs in GitHub Actions (authorised by the project owner): the development container
cannot reach dataverse.harvard.edu.
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

import pandas as pd

API = "https://dataverse.harvard.edu/api"
UA = {"User-Agent": "Mozilla/5.0 (compatible; flystate-research)"}
FILES = {"meta": (14033740, "banc_888_meta.feather"), "edges": (13992792, "banc_888_edgelist_simple_v2.feather")}
OUT = Path("banc")


def get(key):
    fid, name = FILES[key]
    dst = OUT / name
    if not dst.exists():
        OUT.mkdir(exist_ok=True)
        req = urllib.request.Request(f"{API}/access/datafile/{fid}", headers=UA)
        with urllib.request.urlopen(req) as r, open(dst, "wb") as f:
            while chunk := r.read(1 << 22):
                f.write(chunk)
    return pd.read_feather(dst)


def pick(cols, *keys):
    for k in keys:
        for c in cols:
            if c.lower() == k:
                return c
    for k in keys:
        for c in cols:
            if k in c.lower():
                return c
    return None


def main():
    meta = get("meta")
    print("META", meta.shape)
    print(list(meta.columns))
    edges = get("edges")
    print("EDGES", edges.shape, list(edges.columns))
    print(edges.head(3).to_string())

    cid = pick(meta.columns, "root_id", "root_888", "id")
    side = pick(meta.columns, "side", "soma_side")
    cls = pick(meta.columns, "cell_class")
    sub = pick(meta.columns, "cell_sub_class", "subclass")
    sup = pick(meta.columns, "super_class")
    nerve = pick(meta.columns, "nerve")
    print("using", dict(id=cid, side=side, cls=cls, sub=sub, sup=sup, nerve=nerve))
    for c in [sup, cls, side]:
        if c:
            print(c, meta[c].value_counts(dropna=False).head(25).to_dict())

    pre = pick(edges.columns, "pre", "pre_id", "pre_root_id", "from")
    w = pick(edges.columns, "count", "weight", "n_syn", "syn_count")
    print("edge columns", pre, w)
    out = edges.groupby(pre)[w].sum()
    meta["out_syn"] = meta[cid].map(out).fillna(0)

    sens = meta[meta[sup].astype(str).str.contains("sensory", case=False, na=False)] if sup else meta
    print("\n=== sensory classes: n and median synapses out by side ===")
    print(sens.groupby([cls, side]).out_syn.agg(["size", "median"]).unstack().to_string())
    gus = meta[meta[cls].astype(str).str.contains("gust", case=False, na=False)]
    if sub:
        print("\n=== gustatory sub-classes ===")
        print(gus.groupby([sub, side]).out_syn.agg(["size", "median", "mean"]).unstack().round(0).to_string())
    if nerve:
        print(gus.groupby([nerve, side]).size().to_string())

    lab = meta[meta[sub].astype(str).str.startswith("labellum_taste")].copy()
    print("proofread values:", lab["proofread"].value_counts(dropna=False).to_dict())
    lab["proofread"] = lab["proofread"].astype(str).str.lower().isin(["true", "t", "1", "yes"])
    for c in ["l2_cable_length_um", "output_connections"]:
        lab[c] = pd.to_numeric(lab[c], errors="coerce")
    print("\n=== labellar GRNs: completeness by side ===")
    agg = dict(n=(cid, "size"), proofread=("proofread", "mean"), cable_um=("l2_cable_length_um", "median"),
               out_syn=("out_syn", "median"), out_conn=("output_connections", "median"))
    print(lab.groupby([sub, side]).agg(**agg).round(2).to_string())
    print("\n=== labellar GRNs by FAFB cell type (LB3* = sugar-like in FAFB) ===")
    lab = lab.assign(ft=lab["fafb_cell_type"].astype(str).str.extract(r"^(LB\d[a-z]?)", expand=False))
    print(lab.groupby(["ft", side]).agg(n=(cid, "size"), out_syn=("out_syn", "median")).unstack().to_string())
    print("\n=== cell_function of labellar GRNs ===")
    print(lab.groupby(["cell_function", side]).agg(n=(cid, "size"), out_syn=("out_syn", "median")).unstack().to_string())


if __name__ == "__main__":
    sys.exit(main())
