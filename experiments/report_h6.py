"""Report of H6: does a meal-scale fructose signal reach MN9 through the Gr43a candidates?

The same shape as the H5 report, with fructose as the variable instead of glucose: MN9 per arm
and fructose level at three Poisson lambdas of the sugar stimulus, the delta between the ends of
the fructose range with its Welch t, the role rates, and the driven cells neuron by neuron.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flystate import readout  # noqa: E402
from report_t0 import _load  # noqa: E402
from report_h2 import _md  # noqa: E402

ARMS = ["nessuna_regola", "fruttosio"]


def _mn9_per_trial(trials: pd.DataFrame) -> pd.DataFrame:
    """One MN9 rate per trial: the mean of the two sides."""
    return (trials.groupby(["arm", "fructose_mm", "input_hz", "trial"], dropna=False)
            .rate_hz.mean().reset_index())


def tables(cfg, inp: Path):
    cells, groups, trials = _load(inp, "cells"), _load(inp, "groups"), _load(inp, "trials")
    V = cfg["_variants"]
    for df in (cells, groups):
        if not df.empty:
            df["fructose_mm"] = df.variant.map(lambda v: V[v].get("fructose_mm"))
            df["arm"] = df.variant.map(lambda v: V[v].get("arm", v))
    mn9 = _mn9_per_trial(trials) if not trials.empty else pd.DataFrame()
    by_side = (trials.groupby(["arm", "fructose_mm", "input_hz", "neuron"], dropna=False)
               .rate_hz.mean().reset_index() if not trials.empty else pd.DataFrame())
    stats_mn9 = (mn9.groupby(["arm", "fructose_mm", "input_hz"]).rate_hz
                 .agg(["mean", "std", "size"]).reset_index() if not mn9.empty else pd.DataFrame())
    # delta of MN9 between the ends of glucose, per arm and lambda
    rows = []
    for (arm, lam), d in (mn9.groupby(["arm", "input_hz"]) if not mn9.empty else []):
        lo, hi = d.fructose_mm.min(), d.fructose_mm.max()
        if lo == hi:
            continue
        a = d[d.fructose_mm == lo].rate_hz.to_numpy(float)
        b = d[d.fructose_mm == hi].rate_hz.to_numpy(float)
        t, p = stats.ttest_ind(b, a, equal_var=False)
        rows.append(dict(arm=arm, input_hz=lam, fructose_from_mm=lo, glucose_to_mm=hi,
                         mn9_ref_hz=a.mean(), mn9_test_hz=b.mean(), delta_hz=b.mean() - a.mean(),
                         t=t, p=p, n=len(a)))
    delta = pd.DataFrame(rows)
    means = (groups.groupby(["arm", "fructose_mm", "input_hz", "group"]).rate_hz
             .agg(["mean", "std", "size"]).reset_index() if not groups.empty else pd.DataFrame())
    per_neuron = []
    if not cells.empty:
        for (arm, lam), c in cells.groupby(["arm", "input_hz"]):
            lo, hi = c.fructose_mm.min(), c.fructose_mm.max()
            if lo == hi:
                continue
            ref = c[c.fructose_mm == lo].variant.iloc[0]
            test = c[c.fructose_mm == hi].variant.iloc[0]
            pn = readout.group_delta_by_neuron(c, ref, test)
            pn.insert(0, "arm", arm)
            pn.insert(1, "input_hz", lam)
            per_neuron.append(pn)
    pn = pd.concat(per_neuron, ignore_index=True) if per_neuron else pd.DataFrame()
    return stats_mn9, by_side, delta, means, pn


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    stats_mn9, by_side, delta, means, per_neuron = tables(cfg, inp)
    stats_mn9.to_csv(out / "summary.csv", index=False)
    delta.to_csv(out / "mn9_delta.csv", index=False)
    means.to_csv(out / "groups.csv", index=False)
    per_neuron.to_csv(out / "per_neuron.csv", index=False)
    L = ["# H6: a meal-scale fructose signal through the brain Gr43a candidates", "",
         f"{cfg['seeds']} trials per condition, window of "
         f"{cfg['t_run'] - cfg['defaults']['t_pre']} ms, soft stimulus on the sugar GRNs at the "
         "Poisson lambdas below (about 45, 59 and 75 Hz of GRN firing; 3065.9 is the M2 "
         "calibration point). M2's protocol: left sugar GRNs only, no background input. Glucose is "
         "held at 5 mM and trehalose at 20 while fructose varies. The arm `fruttosio` carries "
         "Gr43a_fructose_sensor and no other rule; `nessuna_regola` carries none, so what it "
         "does is the simulation's own noise.", "",
         "## 1. MN9, mean Hz, per arm and fructose", ""]
    if not stats_mn9.empty:
        piv = stats_mn9.pivot_table(index=["arm", "fructose_mm"], columns="input_hz", values="mean")
        L += [_md(piv.round(2), index=True), "",
              "Standard deviation over the trials:", "",
              _md(stats_mn9.pivot_table(index=["arm", "fructose_mm"], columns="input_hz",
                                        values="std").round(2), index=True), ""]
    if not by_side.empty:
        L += ["The two sides apart. Only the left sugar GRNs are stimulated, so MN9_L and MN9_R "
              "are not the same condition; the table above is their mean per trial.", "",
              _md(by_side.pivot_table(index=["arm", "fructose_mm"], columns=["input_hz", "neuron"],
                                      values="rate_hz").round(2), index=True), ""]
    L += ["## 2. Shift or slope: MN9 at the highest fructose minus MN9 at the lowest", "",
          "A delta of the same size at every lambda is a shifted curve; one that grows with "
          "lambda is a changed slope. |t| > 4.1 is the cut-off used elsewhere in this repo.", ""]
    if not delta.empty:
        cols = ["arm", "input_hz", "mn9_ref_hz", "mn9_test_hz", "delta_hz", "t", "n"]
        L += [_md(delta[cols].round(3)), ""]
        moved = delta[delta.t.abs() > 4.1]
        L += [f"{len(moved)} of {len(delta)} arm-lambda cells cleared |t| > 4.1.", ""]
    L += ["## 3. Role rates", ""]
    if not means.empty:
        L += [_md(means.pivot_table(index=["arm", "group"], columns=["input_hz", "fructose_mm"],
                                    values="mean").round(2), index=True), ""]
    L += ["## 4. The driven cells, the insulin cells and the DH44, neuron by neuron", ""]
    if not per_neuron.empty:
        moved = per_neuron[per_neuron.direction != "flat"]
        L += [f"{len(moved)} of {len(per_neuron)} neuron rows moved beyond the cut-offs "
              "(|t| > 4.1 and at least 0.5 Hz).", ""]
        if not moved.empty:
            cols = ["arm", "input_hz", "group", "root_id", "side", "rate_ref_hz", "rate_test_hz",
                    "delta_hz", "t", "direction"]
            L += [_md(moved[cols].round(2)), ""]
        ipc = per_neuron[per_neuron.group == "endocrine_IPC"]
        if not ipc.empty:
            L += [f"{int((ipc.direction != 'flat').sum())} of {len(ipc)} IPC rows moved. No "
                  "Gr43a candidate shares a synapse with any IPC, so movement there could only "
                  "come through the network or from noise.", ""]
    (out / "report.md").write_text("\n".join(L))
    print("\n".join(L), flush=True)
