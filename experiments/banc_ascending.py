"""Esplorativa E11: da quali sensori del corpo arrivano i segnali ai produttori di peptide (BANC v888).

BANC (Bates et al. 2026, doi:10.7910/DVN/7WTH1N) contiene cervello e cordone ventrale insieme, quindi si
puo' seguire la catena sensore del corpo -> neurone ascendente -> produttore di peptide, che FAFB taglia.

Per ogni gruppo di produttori (riconosciuto dai tipi FAFB corrispondenti) calcola:
  1. ingressi diretti per classe del presinaptico;
  2. gli ascendenti piu' forti e da quali classi ricevono nel cordone ventrale;
  3. l'influenza a 1, 2 e 3 passaggi di ogni classe sensoriale, come prodotto delle frazioni di ingresso
     (W[i, j] = sinapsi i -> j / sinapsi totali in ingresso a j), sommato su tutti i cammini.
Gira in GitHub Actions: questo ambiente non raggiunge dataverse.harvard.edu.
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
    lines = ["# E11: catena sensore del corpo → ascendente → produttori di peptide (BANC v888)", ""]

    # In BANC le cellule neurosecretorie sono super_class visceral_circulatory: gruppi per tipo e regione
    vc = m[m.super_class.str.contains("visceral_circulatory")].copy()
    vc["grp"] = (vc.cell_type.where(vc.cell_type != "", vc.neuropeptide_verified.where(vc.neuropeptide_verified != "", "?"))
                 + " [" + vc.region + "]")
    print("visceral_circulatory per tipo, neuropeptide, regione:")
    print(vc.groupby(["cell_type", "neuropeptide_verified", "region"]).size().to_string())
    for gname, gd in sorted(vc.groupby("grp"), key=lambda x: -len(x[1])):
        P = pos[gd.index].to_numpy()
        lines += [f"## {gname}", "", f"Neuroni in BANC: {len(P)}; neuropeptidi: {gd.neuropeptide_verified.value_counts().to_dict()}; tipo FAFB: {gd.fafb_cell_type.value_counts().to_dict()}."]
        if not len(P):
            lines.append("")
            continue
        col = np.asarray(A[:, P].sum(1)).ravel()
        tot = col.sum()
        byk = pd.Series(col, index=m.klass.to_numpy()).groupby(level=0).sum().sort_values(ascending=False)
        lines.append("Ingressi diretti per classe: " + ", ".join(f"{k} {100 * v / tot:.0f}%" for k, v in byk.head(6).items() if v > 0) + ".")
        an = pd.Series(col * is_an, index=ids)
        top_an = an[an > 0].sort_values(ascending=False).head(8)
        lines.append("Ascendenti più forti (sinapsi sul gruppo): " + ", ".join(
            f"{(m.cell_type[r] or m.fafb_cell_type[r] or str(r)[-6:])} {v:.0f}" for r, v in top_an.items()) + ".")
        if len(top_an):
            Q = pos[top_an.index].to_numpy()
            cin = np.asarray(A[:, Q].sum(1)).ravel()
            byq = pd.Series(cin, index=m.klass.to_numpy()).groupby(level=0).sum().sort_values(ascending=False)
            lines.append("Questi ascendenti ricevono da: " + ", ".join(f"{k} {100 * v / cin.sum():.0f}%" for k, v in byq.head(8).items() if v > 0) + ".")
        # influenza a k passaggi delle classi sensoriali
        v = np.asarray(W[:, P].mean(1)).ravel()  # frazione media di ingresso diretto di ciascun neurone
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
        lines += ["", "| Classe sensoriale (parte del corpo/classe/sottoclasse) | 1 passaggio | 2 passaggi | 3 passaggi |", "| --- | --- | --- | --- |"]
        for lab, r in df.iterrows():
            lines.append(f"| {lab} | {100 * r[1]:.2f}% | {100 * r[2]:.2f}% | {100 * r[3]:.2f}% |")
        lines.append("")

    # sensori interni di nutrienti / apparato digerente: verso chi vanno?
    for pat in ["nutrient", "digestive", "aorta", "pharynx"]:
        q = m[sens_mask & m.sens_label.str.contains(pat)]
        if not len(q):
            continue
        Q = pos[q.index].to_numpy()
        out = np.asarray(A[Q, :].sum(0)).ravel()
        lab = (m.super_class + ":" + m.cell_type.where(m.cell_type != "", m.cell_class)).to_numpy()
        tgt = pd.Series(out, index=lab)
        tgt = tgt[tgt > 0].groupby(level=0).sum().sort_values(ascending=False).head(12)
        lines += [f"## Sensori '{pat}' ({len(q)} neuroni: {q.sens_label.value_counts().head(5).to_dict()})", "",
                  "Bersagli principali (sinapsi): " + ", ".join(f"{k} {v:.0f}" for k, v in tgt.items()) + ".", ""]
    # corrispondenze FAFB dei candidati punti d'ingresso, per simularli nel modello FAFB
    cand = m[m.cell_type.isin(["AN27X017", "AN06A030", "AN06A027", "ANXXX139", "AN05B101_b", "AN05B096", "AN05B100", "AN09B037", "ANXXX202_b"]) |
             (sens_mask & m.sens_label.str.contains("nutrient|aorta|digestive"))]
    cols = ["cell_type", "sens_label", "side", "region", "fafb_cell_type", "fafb_match", "fafb_nblast_match", "neuropeptide_verified", "neurotransmitter_predicted"]
    lines += ["## Candidati punti d'ingresso e corrispondenze FAFB", "", "| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    for r, row in cand.iterrows():
        lines.append("| " + " | ".join(str(row.get(c, "")) for c in cols) + " |")
    lines.append("")
    # neuroni Hugin del cordone ventrale (Oh et al. 2021): verso chi vanno?
    hv = m[(m.cell_type.str.contains("hugin", case=False) | m.neuropeptide_verified.str.contains("hugin", case=False)) &
           ~m.region.str.contains("brain|head", case=False, na=False)]
    lines += ["## Hugin del cordone ventrale (Oh et al. 2021)", "", f"Trovati {len(hv)} neuroni (regioni {hv.region.value_counts().to_dict()}, classi {hv.super_class.value_counts().to_dict()})."]
    if len(hv):
        H = pos[hv.index].to_numpy()
        out = np.asarray(A[H, :].sum(0)).ravel()
        tgt = pd.Series(out, index=(m.fafb_cell_type.where(m.fafb_cell_type != "", m.cell_type)).to_numpy())
        tgt = tgt[tgt > 0].groupby(level=0).sum().sort_values(ascending=False).head(15)
        lines.append("Bersagli principali (sinapsi): " + ", ".join(f"{k or '?'} {v:.0f}" for k, v in tgt.items()) + ".")
    Path("banc_e11.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
