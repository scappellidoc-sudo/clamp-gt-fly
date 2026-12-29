"""Structure behind H7, computed before the run: how far are the sensors from MN9?

For every role that reads a haemolymph sugar, and for two yardsticks whose simulated answer is
already known: outgoing synapses, partners at both conventions, and the weighted share of MN9's
own incoming weight that the role can reach in up to three steps.

The share is defined once and reported four ways, because the project uses two conventions and
the preprint has to declare which. At each step a neuron passes on (weight of the edge / **total
incoming weight of the target on the published graph**) and the paths are summed over one, two
and three steps; edges back into the source set are dropped. `thr` is the graph the path runs
on, 1 (every connection, the graph we simulate) or 5 (the descriptive convention); the
denominator is the published graph in both cases. `signed` uses Shiu's Excitatory column, so a
negative value means the net path is inhibitory.

    python experiments/h7_reach.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from flystate import neurons  # noqa: E402

ROLES = ["sensor_DH44_PI", "sensor_Hugin_RG", "CN_glucose_pair", "CRZ_DNg27_branch",
         "Gr43a_brain_candidate"]
# Positive controls. Every sensor above came out null, so their shares alone cannot say what
# share is enough: a null result does not test an ordering. These two do move MN9 in the model,
# the sugar GRNs being the stimulus itself, so their shares bracket the measure from above.
CONTROLS = {"GRN_sugar_annot_left": ("GRN_sugar_annot", "left"),
            "GRN_sugar_annot": ("GRN_sugar_annot", None),
            "GRN_bitter_annot": ("GRN_bitter_annot", None)}
MAXSTEP = 3


def main():
    c = pd.read_parquet(ROOT / "data" / "Connectivity_783.parquet",
                        columns=["Presynaptic_ID", "Postsynaptic_ID", "Connectivity",
                                 "Excitatory x Connectivity"])
    tot_in = c.groupby("Postsynaptic_ID").Connectivity.sum()
    mn9 = set(int(r) for r in neurons.ids("PER_output_MN9"))

    def share(src, thr, signed):
        g = c[c.Connectivity >= thr] if thr > 1 else c
        front, tot, first = {i: 1.0 for i in src}, 0.0, None
        for step in range(1, MAXSTEP + 1):
            nxt = {}
            for pre, post, w, sw in g[g.Presynaptic_ID.isin(front)].itertuples(index=False):
                if post in src:
                    continue
                s = front[pre] * (sw if signed else w) / max(1, tot_in.get(post, 1))
                if post in mn9:
                    tot += s
                    first = step if first is None else first
                elif step < MAXSTEP:
                    nxt[post] = nxt.get(post, 0.0) + s
            front = nxt
            if not front:
                break
        return tot, first

    rows = []
    jobs = [(r, set(int(x) for x in neurons.ids(r))) for r in ROLES]
    for label, (role, side) in CONTROLS.items():
        jobs.append((label, set(int(x) for x in neurons.ids(role, side=side))))
    for role, src in jobs:
        out = c[c.Presynaptic_ID.isin(src) & ~c.Postsynaptic_ID.isin(src)]
        r = dict(role=role, control=role in CONTROLS, cells=len(src), out_synapses=int(out.Connectivity.sum()),
                 out_partners=out.Postsynaptic_ID.nunique(),
                 out_partners_ge5=out[out.Connectivity >= 5].Postsynaptic_ID.nunique(),
                 direct_onto_mn9=int(out[out.Postsynaptic_ID.isin(mn9)].Connectivity.sum()))
        for thr in (1, 5):
            for signed in (False, True):
                f, step = share(src, thr, signed)
                tag = f"thr{thr}" + ("_signed" if signed else "")
                r[f"fraction_{tag}"] = f
                if not signed:
                    r[f"steps_{tag}"] = step
        rows.append(r)
    df = pd.DataFrame(rows)
    out = ROOT / "benchmarks" / "h7_reach.csv"
    df.to_csv(out, index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(df.to_string(index=False))
    print(f"\nMN9 incoming weight on the published graph: "
          f"{int(sum(tot_in.get(i, 0) for i in mn9))} synapses")
    print(out)


if __name__ == "__main__":
    main()
