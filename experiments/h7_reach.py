"""Structure behind H7, computed before the run: how far are the glucose sensors from MN9?

For each role that reads G in layer B, and for the Gr43a fructose sensor as a yardstick whose
simulated answer is already known (H6, null): outgoing synapses, partners at both conventions,
the shortest path to MN9, and the weighted input fraction arriving on MN9 over up to three steps.

The weighted input fraction is the share of MN9's own incoming weight that the role can reach:
at each step a neuron passes on (weight of the edge / total incoming weight of the target), and
the paths are summed. It is the same measure the Gr43a thread used, so the numbers compare.

    python experiments/h7_reach.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from flystate import neurons  # noqa: E402

ROLES = ["sensor_DH44_PI", "sensor_Hugin_RG", "CN_glucose_pair", "CRZ_DNg27_branch",
         "Gr43a_brain_candidate"]


def main():
    c = pd.read_parquet(ROOT / "data" / "Connectivity_783.parquet",
                        columns=["Presynaptic_ID", "Postsynaptic_ID", "Connectivity"])
    mn9 = set(int(r) for r in neurons.ids("PER_output_MN9"))
    # incoming weight of every neuron, for the input fraction
    tot_in = c.groupby("Postsynaptic_ID").Connectivity.sum()
    rows = []
    for role in ROLES:
        src = set(int(r) for r in neurons.ids(role))
        out = c[c.Presynaptic_ID.isin(src) & ~c.Postsynaptic_ID.isin(src)]
        # breadth-first over up to 4 steps, and the weighted fraction over up to 3
        frontier = {i: 1.0 for i in src}
        steps_to_mn9, frac = None, 0.0
        seen = set(src)
        for step in range(1, 5):
            nxt = {}
            e = c[c.Presynaptic_ID.isin(frontier)]
            for pre, post, w in e.itertuples(index=False):
                if post in src:
                    continue
                share = frontier[pre] * w / max(1, tot_in.get(post, 1))
                if post in mn9:
                    if steps_to_mn9 is None:
                        steps_to_mn9 = step
                    if step <= 3:
                        frac += share
                elif step < 3:
                    nxt[post] = nxt.get(post, 0.0) + share
            seen |= set(nxt)
            frontier = nxt
            if not frontier:
                break
        rows.append(dict(role=role, cells=len(src), out_synapses=int(out.Connectivity.sum()),
                         out_partners=out.Postsynaptic_ID.nunique(),
                         out_partners_ge5=out[out.Connectivity >= 5].Postsynaptic_ID.nunique(),
                         direct_onto_mn9=int(out[out.Postsynaptic_ID.isin(mn9)].Connectivity.sum()),
                         steps_to_mn9=steps_to_mn9, input_fraction_on_mn9=frac))
    df = pd.DataFrame(rows)
    out = ROOT / "benchmarks" / "h7_reach.csv"
    df.to_csv(out, index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(df.to_string(index=False))
    print(f"\nMN9 incoming weight: {int(sum(tot_in.get(i, 0) for i in mn9))} synapses")
    print(out)


if __name__ == "__main__":
    main()
