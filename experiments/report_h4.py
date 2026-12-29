"""Report of H4: can a meal-scale fructose signal enter the model at all?

Glucose is fixed here and fructose is the variable, so the comparison runs along fructose and
the behavioural readout (MN9) is in the table beside the role rates: the question is whether a
drive that reaches the CN pair reaches anything else.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flystate import readout  # noqa: E402
from report_t0 import _load  # noqa: E402
from report_h2 import _md  # noqa: E402


def tables(cfg, inp: Path):
    cells, groups, trials = _load(inp, "cells"), _load(inp, "groups"), _load(inp, "trials")
    V = cfg["_variants"]
    for df in (cells, groups):
        if not df.empty:
            df["fructose_mm"] = df.variant.map(lambda v: V[v].get("fructose_mm"))
            df["arm"] = df.variant.map(lambda v: V[v].get("arm", v))
    means = (groups.groupby(["arm", "fructose_mm", "group"]).rate_hz.agg(["mean", "std", "size"])
             .reset_index() if not groups.empty else pd.DataFrame())
    mn9 = (trials.groupby(["arm", "fructose_mm"]).rate_hz.agg(["mean", "std", "size"]).reset_index()
           if not trials.empty else pd.DataFrame())
    per_neuron, mixed = [], []
    for arm, c in (cells.groupby("arm") if not cells.empty else []):
        lo, hi = c.fructose_mm.min(), c.fructose_mm.max()
        if lo == hi:
            continue
        ref = c[c.fructose_mm == lo].variant.iloc[0]
        test = c[c.fructose_mm == hi].variant.iloc[0]
        pn = readout.group_delta_by_neuron(c, ref, test)
        pn.insert(0, "arm", arm)
        pn.insert(1, "fructose_from_mm", lo)
        pn.insert(2, "fructose_to_mm", hi)
        mx = readout.mixed_direction_groups(pn)
        mx.insert(0, "arm", arm)
        per_neuron.append(pn)
        mixed.append(mx)
    cat = lambda x: pd.concat(x, ignore_index=True) if x else pd.DataFrame()
    return means, mn9, cat(per_neuron), cat(mixed)


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    means, mn9, per_neuron, mixed = tables(cfg, inp)
    means.to_csv(out / "summary.csv", index=False)
    mn9.to_csv(out / "mn9.csv", index=False)
    per_neuron.to_csv(out / "per_neuron.csv", index=False)
    mixed.to_csv(out / "mixed.csv", index=False)
    g = cfg["arms"]["senza_F"]["glucose_levels"][0]
    L = ["# H4: can a meal-scale fructose signal enter the model?", "",
         f"{cfg['seeds']} trials per condition; glucose held at {g:g} mM, trehalose at 20 mM, "
         f"sugar GRNs at λ {cfg['rates'][0]:g} with the soft stimulus. `senza_F` carries no "
         "fructose rule; `F_K5` and `F_K25` give the CN pair a fructose drive with that K.", "",
         "## 1. MN9, the behavioural readout, against fructose", ""]
    if not mn9.empty:
        L += [_md(mn9.pivot_table(index="arm", columns="fructose_mm", values="mean").round(2),
                  index=True), ""]
    L += ["## 2. Role rates against fructose", ""]
    if not means.empty:
        L += [_md(means.pivot_table(index=["arm", "group"], columns="fructose_mm",
                                    values="mean").round(2), index=True), ""]
    L += ["## 3. Lowest against highest fructose, neuron by neuron", ""]
    if not mixed.empty:
        L += [_md(mixed.round(2)), ""]
    if not per_neuron.empty:
        moved = per_neuron[per_neuron.direction != "flat"]
        L += [f"{len(moved)} of {len(per_neuron)} neurons moved beyond the cut-offs.", ""]
        if not moved.empty:
            cols = ["arm", "group", "root_id", "side", "rate_ref_hz", "rate_test_hz", "delta_hz",
                    "t", "direction"]
            L += [_md(moved[cols].round(2)), ""]
    (out / "report.md").write_text("\n".join(L))
    print("\n".join(L), flush=True)
