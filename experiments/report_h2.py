"""Report of H2: the two corazonin subgroups against haemolymph glucose, read neuron by neuron.

Three questions, in order.
1. Does each role's mean rate change with glucose? (the reading every earlier sweep gave)
2. Inside each role, do the members move the same way? `mixed` marks a role that does not.
3. Does anything reach the insulin cells? Nothing can through the graph, since no corazonin
   neuron shares a synapse with any IPC (benchmarks/crz_identity.md): movement there would come
   from a rule written in coupling.yaml, or from noise.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flystate import readout  # noqa: E402
from report_t0 import _load  # noqa: E402


def _md(df: pd.DataFrame, index: bool = False) -> str:
    """A pipe table without tabulate, which is not installed on the runners."""
    d = df.reset_index() if index else df
    head = [str(c) for c in d.columns]
    rows = [[("" if pd.isna(x) else (f"{x:g}" if isinstance(x, float) else str(x))) for x in r]
            for r in d.itertuples(index=False)]
    sep = ["---"] * len(head)
    return "\n".join("| " + " | ".join(r) + " |" for r in [head, sep] + rows)


def _glucose(cfg, v):
    return cfg["_variants"][v].get("glucose_mm")


def tables(cfg, inp: Path):
    cells, groups = _load(inp, "cells"), _load(inp, "groups")
    for df in (cells, groups):
        if not df.empty:
            df["glucose_mm"] = df.variant.map(lambda v: _glucose(cfg, v))
            df["arm"] = df.variant.map(lambda v: cfg["_variants"][v].get("arm", v))
    means = (groups.groupby(["arm", "glucose_mm", "group"]).rate_hz.agg(["mean", "std", "size"])
             .reset_index() if not groups.empty else pd.DataFrame())
    per_neuron, mixed = [], []
    for arm, c in (cells.groupby("arm") if not cells.empty else []):
        lo, hi = c.glucose_mm.min(), c.glucose_mm.max()
        ref = c[c.glucose_mm == lo].variant.iloc[0]
        test = c[c.glucose_mm == hi].variant.iloc[0]
        pn = readout.group_delta_by_neuron(c, ref, test)
        pn.insert(0, "arm", arm)
        pn.insert(1, "glucose_from_mm", lo)
        pn.insert(2, "glucose_to_mm", hi)
        mx = readout.mixed_direction_groups(pn)
        mx.insert(0, "arm", arm)
        per_neuron.append(pn)
        mixed.append(mx)
    cat = lambda x: pd.concat(x, ignore_index=True) if x else pd.DataFrame()
    return means, cat(per_neuron), cat(mixed)


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    means, per_neuron, mixed = tables(cfg, inp)
    means.to_csv(out / "summary.csv", index=False)
    per_neuron.to_csv(out / "per_neuron.csv", index=False)
    mixed.to_csv(out / "mixed.csv", index=False)
    L = ["# H2: the two corazonin subgroups against glucose", "",
         f"{cfg['seeds']} trials per condition; sugar GRNs at {cfg['rates'][0]:g} Hz with the soft "
         f"stimulus; window of {cfg['t_run'] - cfg['defaults']['t_pre']} ms. The arm "
         "`glucosio_senza_regole` runs the same glucose levels with no coupling rule, so whatever "
         "moves there is the simulation's own noise.", "",
         "## 1. Role means, the reading earlier sweeps gave", ""]
    if not means.empty:
        piv = means.pivot_table(index=["arm", "group"], columns="glucose_mm", values="mean")
        L += [_md(piv.round(2), index=True), ""]
    L += ["## 2. The same roles opened neuron by neuron", "",
          "Lowest against highest glucose. `mixed` is true where members move both ways.", ""]
    if not mixed.empty:
        L += [_md(mixed.round(2)), ""]
    if not per_neuron.empty:
        moved = per_neuron[per_neuron.direction != "flat"]
        L += [f"{len(moved)} of {len(per_neuron)} neurons moved beyond the cut-offs "
              "(|t| > 4.1 and at least 0.5 Hz).", ""]
        if not moved.empty:
            cols = ["arm", "group", "root_id", "side", "rate_ref_hz", "rate_test_hz", "delta_hz",
                    "t", "direction"]
            L += [_md(moved[cols].round(2)), ""]
    L += ["## 3. Did anything reach the insulin cells?", ""]
    ipc = per_neuron[per_neuron.group == "endocrine_IPC"] if not per_neuron.empty else pd.DataFrame()
    if ipc.empty:
        L += ["No IPC rows in the output.", ""]
    else:
        n_moved = int((ipc.direction != "flat").sum())
        L += [f"{n_moved} of {len(ipc)} IPC rows moved. No corazonin neuron shares a synapse with "
              "any IPC, so any movement here comes from a rule in coupling.yaml or from noise, "
              "never from the graph.", ""]
    (out / "report.md").write_text("\n".join(L))
    print("\n".join(L), flush=True)
