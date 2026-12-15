"""Exploratory E10a: where do the peptide producers receive synapses from (FlyWire v783)?

For each group of neurosecretory cells (Schlegel et al. 2024 annotations) it counts the input
synapses by class of the presynaptic neuron, and estimates whether a single presynaptic type could
be enough to switch them on in Shiu's LIF model.

Rule of thumb from the model: a synapse adds w_syn = 0.275 mV of conductance that decays
with tau = 5 ms, so a presynaptic neuron firing at f Hz with k excitatory synapses shifts the
mean potential by k * 0.275 * 5 ms * f. Reaching 7 mV (threshold) at 100 Hz takes about 51 synapses.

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
    lines = ["# E10a: synaptic inputs of the peptide producers (FlyWire v783)", "",
             f"Indicative threshold: about {SYN_100HZ:.0f} excitatory synapses from presynaptic neurons firing at 100 Hz bring a neuron to threshold.", "",
             "| Group | Neurons | Input synapses per neuron | % excitatory | % from sensory (direct) | % from neurons receiving ≥ 50 sensory synapses | Strongest presynaptic type (synapses per target neuron) |",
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
        detail.append(f"**{name}.** By class: " + ", ".join(f"{k} {v:.0f}%" for k, v in cls.head(5).items()) +
                      ". Strongest excitatory types (synapses per neuron): " + ", ".join(f"{k} {v:.0f}" for k, v in top.head(5).items()) + ".")
    lines += ["", *[x + "\n" for x in detail]]
    a_.out.parent.mkdir(parents=True, exist_ok=True)
    a_.out.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
