"""Esplorativa E10a: da dove ricevono sinapsi i produttori di peptide (FlyWire v783).

Per ogni gruppo di cellule neurosecretorie (annotazioni Schlegel et al. 2024) conta le sinapsi
in ingresso, per classe del neurone presinaptico, e stima se un singolo tipo presinaptico puo'
bastare ad accenderle nel modello LIF di Shiu.

Regola del pollice dal modello: una sinapsi aggiunge w_syn = 0,275 mV di conduttanza che decade
con tau = 5 ms, quindi un presinaptico che spara a f Hz con k sinapsi eccitatorie sposta il
potenziale medio di k * 0,275 * 5 ms * f. Per 7 mV (soglia) a 100 Hz servono circa 51 sinapsi.

    python experiments/explore_inputs.py --ann ann.tsv --out benchmarks/explore/inputs.md
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SYN_100HZ = 7.0 / (0.275 * 5.0 * 0.1)  # ~51


def groups(a):
    g = {}
    e = a[a.super_class == "endocrine"]
    for ct, d in e.groupby("cell_type"):
        g[ct] = d.root_id.tolist()
    g["NPFL1-I (dNPF)"] = a[a.cell_type == "NPFL1-I"].root_id.tolist()
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ann", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a_ = ap.parse_args()
    a = pd.read_csv(a_.ann, sep="\t", low_memory=False)
    a["klass"] = np.where(a.super_class == "sensory", "sensory:" + a.cell_class.fillna("?") + "/" + a.cell_sub_class.fillna("?"),
                          a.super_class.fillna("?"))
    a["label"] = a.cell_type.fillna(a.hemibrain_type).fillna(a.klass)
    info = a.set_index("root_id")
    c = pd.read_parquet(ROOT / "data" / "Connectivity_783.parquet",
                        columns=["Presynaptic_ID", "Postsynaptic_ID", "Connectivity", "Excitatory"])
    c.columns = ["pre", "post", "n", "exc"]
    c = c.join(info[["klass", "label", "top_nt"]], on="pre")
    sens = set(a.root_id[a.super_class == "sensory"])
    to_sens_hop = c[c.pre.isin(sens)].groupby("post").n.sum()  # sensory synapses received by each neuron
    lines = ["# E10a: ingressi sinaptici dei produttori di peptide (FlyWire v783)", "",
             f"Soglia indicativa: circa {SYN_100HZ:.0f} sinapsi eccitatorie da presinaptici che sparano a 100 Hz portano un neurone a soglia.", "",
             "| Gruppo | Neuroni | Sinapsi in ingresso per neurone | % eccitatorie | % da sensoriali (diretto) | % da neuroni che ricevono ≥ 50 sinapsi sensoriali | Tipo presinaptico più forte (sinapsi per neurone bersaglio) |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    detail = []
    for name, ids in groups(a).items():
        d = c[c.post.isin(ids)]
        n = len(ids)
        tot = d.n.sum()
        exc = d.n[d.exc == 1].sum()
        sd = d.n[d.pre.isin(sens)].sum()
        sh = d.n[d.pre.map(to_sens_hop).fillna(0) >= 50].sum()
        top = d[d.exc == 1].groupby("label").n.sum().sort_values(ascending=False) / n
        best = f"{top.index[0]} ({top.iloc[0]:.0f})" if len(top) else "-"
        lines.append(f"| {name} | {n} | {tot / n:.0f} | {100 * exc / max(tot, 1):.0f} | {100 * sd / max(tot, 1):.1f} | {100 * sh / max(tot, 1):.0f} | {best} |")
        cls = d.groupby("klass").n.sum().sort_values(ascending=False) / max(tot, 1) * 100
        detail.append(f"**{name}.** Per classe: " + ", ".join(f"{k} {v:.0f}%" for k, v in cls.head(5).items()) +
                      ". Tipi eccitatori più forti (sinapsi per neurone): " + ", ".join(f"{k} {v:.0f}" for k, v in top.head(5).items()) + ".")
    lines += ["", *[x + "\n" for x in detail]]
    a_.out.parent.mkdir(parents=True, exist_ok=True)
    a_.out.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
