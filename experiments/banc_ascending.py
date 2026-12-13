"""Exploratory E11: from which body sensors do signals reach the peptide producers (BANC v888)?

BANC (Bates et al. 2026, doi:10.7910/DVN/7WTH1N) holds brain and ventral nerve cord together, so the
chain body sensor -> ascending neuron -> peptide producer, which FAFB cuts, can be followed.

For each producer group (recognised by the matching FAFB types) it computes:
  1. direct inputs by presynaptic class;
  2. the strongest ascending neurons and which classes they receive from in the ventral nerve cord;
  3. the 1-, 2- and 3-step influence of each sensory class, as the product of input fractions
     (W[i, j] = synapses i -> j / total input synapses of j), summed over all paths.
Runs in GitHub Actions: this environment cannot reach dataverse.harvard.edu.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from banc_side_check import get  # noqa: E402

GROUPS = ["CRZ", "DH44", "IPC", "Hugin-RG", "DH31", "DMS", "CAPA", "ITP", "lNSC_unknown", "mNSC_unknown", "NPFL1-I"]


def s(x):
    return x.astype(str).str.strip().replace({"nan": "", "None": ""})


def main():
    meta = get("meta")
    edges = get("edges")
    m = meta.drop_duplicates("root_id").set_index("root_id")
    for c in ["super_class", "cell_class", "cell_sub_class", "cell_type", "fafb_cell_type", "body_part_sensory",
              "peripheral_target_type", "neuropeptide_verified", "region", "cell_function"]:
        m[c] = s(m[c])
    print("super_class:", m.super_class.value_counts().to_dict())
    print("body_part_sensory:", m.body_part_sensory.value_counts().head(40).to_dict())
    print("neuropeptide_verified:", m.neuropeptide_verified.value_counts().head(40).to_dict())
    sens_mask = m.super_class.str.contains("sensory")
    m["sens_label"] = np.where(sens_mask, m.body_part_sensory.where(m.body_part_sensory != "", "?") + "/" +
                               m.cell_class.where(m.cell_class != "", "?") + "/" + m.cell_sub_class.where(m.cell_sub_class != "", "?"), "")
    m["klass"] = np.where(sens_mask, "sensory:" + m.body_part_sensory.where(m.body_part_sensory != "", "?"), m.super_class)

    ids = m.index.to_numpy()
    pos = pd.Series(np.arange(len(ids)), index=ids)
    e = edges[edges.pre.isin(pos.index) & edges.post.isin(pos.index)]
    i, j, w = pos[e.pre].to_numpy(), pos[e.post].to_numpy(), e["count"].to_numpy(float)
    n = len(ids)
    tot_in = np.bincount(j, weights=w, minlength=n)
    A = sp.csr_matrix((w, (i, j)), shape=(n, n))
    W = sp.csr_matrix((w / np.maximum(tot_in[j], 1), (i, j)), shape=(n, n))
    sens_lab = m.sens_label.to_numpy()
    is_sens = sens_mask.to_numpy()
    is_an = m.super_class.str.contains("ascending").to_numpy()
    lines = ["# E11: chain body sensor → ascending neuron → peptide producers (BANC v888)", ""]

    # In BANC the neurosecretory cells are super_class visceral_circulatory: groups by type and region
    vc = m[m.super_class.str.contains("visceral_circulatory")].copy()
    vc["grp"] = (vc.cell_type.where(vc.cell_type != "", vc.neuropeptide_verified.where(vc.neuropeptide_verified != "", "?"))
                 + " [" + vc.region + "]")
    print("visceral_circulatory by type, neuropeptide, region:")
    print(vc.groupby(["cell_type", "neuropeptide_verified", "region"]).size().to_string())
    for gname, gd in sorted(vc.groupby("grp"), key=lambda x: -len(x[1])):
        P = pos[gd.index].to_numpy()
        lines += [f"## {gname}", "", f"Neurons in BANC: {len(P)}; neuropeptides: {gd.neuropeptide_verified.value_counts().to_dict()}; FAFB type: {gd.fafb_cell_type.value_counts().to_dict()}."]
        if not len(P):
            lines.append("")
            continue
        col = np.asarray(A[:, P].sum(1)).ravel()
        tot = col.sum()
        byk = pd.Series(col, index=m.klass.to_numpy()).groupby(level=0).sum().sort_values(ascending=False)
        lines.append("Direct inputs by class: " + ", ".join(f"{k} {100 * v / tot:.0f}%" for k, v in byk.head(6).items() if v > 0) + ".")
        an = pd.Series(col * is_an, index=ids)
        top_an = an[an > 0].sort_values(ascending=False).head(8)
        lines.append("Strongest ascending neurons (synapses onto the group): " + ", ".join(
            f"{(m.cell_type[r] or m.fafb_cell_type[r] or str(r)[-6:])} {v:.0f}" for r, v in top_an.items()) + ".")
        if len(top_an):
            Q = pos[top_an.index].to_numpy()
            cin = np.asarray(A[:, Q].sum(1)).ravel()
            byq = pd.Series(cin, index=m.klass.to_numpy()).groupby(level=0).sum().sort_values(ascending=False)
            lines.append("These ascending neurons receive from: " + ", ".join(f"{k} {100 * v / cin.sum():.0f}%" for k, v in byq.head(8).items() if v > 0) + ".")
        # k-step influence of the sensory classes
        v = np.asarray(W[:, P].mean(1)).ravel()  # mean direct input fraction of each neuron
        infl = {}
        cur = v.copy()
        for k in (1, 2, 3):
            if k > 1:
                cur = W @ cur
            infl[k] = pd.Series(cur * is_sens, index=sens_lab).groupby(level=0).sum()
            infl[k] = infl[k][infl[k].index != ""]
        df = pd.DataFrame(infl).fillna(0)
        df["tot"] = df.sum(1)
        df = df.sort_values("tot", ascending=False).head(10)
        lines += ["", "| Sensory class (body part/class/subclass) | 1 step | 2 steps | 3 steps |", "| --- | --- | --- | --- |"]
        for lab, r in df.iterrows():
            lines.append(f"| {lab} | {100 * r[1]:.2f}% | {100 * r[2]:.2f}% | {100 * r[3]:.2f}% |")
        lines.append("")

    # internal nutrient / digestive-tract sensors: where do they project?
    for pat in ["nutrient", "digestive", "aorta", "pharynx"]:
        q = m[sens_mask & m.sens_label.str.contains(pat)]
        if not len(q):
            continue
        Q = pos[q.index].to_numpy()
        out = np.asarray(A[Q, :].sum(0)).ravel()
        lab = (m.super_class + ":" + m.cell_type.where(m.cell_type != "", m.cell_class)).to_numpy()
        tgt = pd.Series(out, index=lab)
        tgt = tgt[tgt > 0].groupby(level=0).sum().sort_values(ascending=False).head(12)
        lines += [f"## Sensors '{pat}' ({len(q)} neurons: {q.sens_label.value_counts().head(5).to_dict()})", "",
                  "Main targets (synapses): " + ", ".join(f"{k} {v:.0f}" for k, v in tgt.items()) + ".", ""]
    # FAFB matches of the candidate entry points, to simulate them in the FAFB model
    cand = m[m.cell_type.isin(["AN27X017", "AN06A030", "AN06A027", "ANXXX139", "AN05B101_b", "AN05B096", "AN05B100", "AN09B037", "ANXXX202_b"]) |
             (sens_mask & m.sens_label.str.contains("nutrient|aorta|digestive"))]
    cols = ["cell_type", "sens_label", "side", "region", "fafb_cell_type", "fafb_match", "fafb_nblast_match", "neuropeptide_verified", "neurotransmitter_predicted"]
    lines += ["## Candidate entry points and FAFB matches", "", "| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    for r, row in cand.iterrows():
        lines.append("| " + " | ".join(str(row.get(c, "")) for c in cols) + " |")
    lines.append("")
    # Hugin neurons of the ventral nerve cord (Oh et al. 2021): where do they project?
    hv = m[(m.cell_type.str.contains("hugin", case=False) | m.neuropeptide_verified.str.contains("hugin", case=False)) &
           ~m.region.str.contains("brain|head", case=False, na=False)]
    lines += ["## Hugin of the ventral nerve cord (Oh et al. 2021)", "", f"Found {len(hv)} neurons (regions {hv.region.value_counts().to_dict()}, classes {hv.super_class.value_counts().to_dict()})."]
    if len(hv):
        H = pos[hv.index].to_numpy()
        out = np.asarray(A[H, :].sum(0)).ravel()
        tgt = pd.Series(out, index=(m.fafb_cell_type.where(m.fafb_cell_type != "", m.cell_type)).to_numpy())
        tgt = tgt[tgt > 0].groupby(level=0).sum().sort_values(ascending=False).head(15)
        lines.append("Main targets (synapses): " + ", ".join(f"{k or '?'} {v:.0f}" for k, v in tgt.items()) + ".")
    Path("banc_e11.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
