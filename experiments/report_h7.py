"""Report of H7: do DH44 and Hugin, the other glucose sensors of layer B, reach MN9?

Each sensor is driven alone and then all three together, and MN9 is read at three
Poisson lambdas of the sugar stimulus. Three questions, in order.

1. Does MN9 move with glucose in any arm, and does it clear the no-rule floor?
2. If it moves, is its curve shifted (the same delta at every lambda) or tilted (a delta that
   grows with lambda)?
3. Who fired: the driven corazonin cells themselves, and whether anything reached the IPC, which
   share no synapse with any corazonin neuron (benchmarks/crz_identity.md).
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

ARMS = ["nessuna_regola", "DH44", "Hugin", "tutti_i_sensori"]


def _mn9_per_trial(trials: pd.DataFrame) -> pd.DataFrame:
    """One MN9 rate per trial: the mean of the two sides."""
    return (trials.groupby(["arm", "glucose_mm", "input_hz", "trial"], dropna=False)
            .rate_hz.mean().reset_index())


def tables(cfg, inp: Path):
    cells, groups, trials = _load(inp, "cells"), _load(inp, "groups"), _load(inp, "trials")
    V = cfg["_variants"]
    for df in (cells, groups):
        if not df.empty:
            df["glucose_mm"] = df.variant.map(lambda v: V[v].get("glucose_mm"))
            df["arm"] = df.variant.map(lambda v: V[v].get("arm", v))
    mn9 = _mn9_per_trial(trials) if not trials.empty else pd.DataFrame()
    by_side = (trials.groupby(["arm", "glucose_mm", "input_hz", "neuron"], dropna=False)
               .rate_hz.mean().reset_index() if not trials.empty else pd.DataFrame())
    stats_mn9 = (mn9.groupby(["arm", "glucose_mm", "input_hz"]).rate_hz
                 .agg(["mean", "std", "size"]).reset_index() if not mn9.empty else pd.DataFrame())
    # delta of MN9 between the ends of glucose, per arm and lambda
    rows = []
    for (arm, lam), d in (mn9.groupby(["arm", "input_hz"]) if not mn9.empty else []):
        lo, hi = d.glucose_mm.min(), d.glucose_mm.max()
        if lo == hi:
            continue
        a = d[d.glucose_mm == lo].rate_hz.to_numpy(float)
        b = d[d.glucose_mm == hi].rate_hz.to_numpy(float)
        t, p = stats.ttest_ind(b, a, equal_var=False)
        rows.append(dict(arm=arm, input_hz=lam, glucose_from_mm=lo, glucose_to_mm=hi,
                         mn9_ref_hz=a.mean(), mn9_test_hz=b.mean(), delta_hz=b.mean() - a.mean(),
                         t=t, p=p, n=len(a)))
    delta = pd.DataFrame(rows)
    means = (groups.groupby(["arm", "glucose_mm", "input_hz", "group"]).rate_hz
             .agg(["mean", "std", "size"]).reset_index() if not groups.empty else pd.DataFrame())
    per_neuron = []
    if not cells.empty:
        for (arm, lam), c in cells.groupby(["arm", "input_hz"]):
            lo, hi = c.glucose_mm.min(), c.glucose_mm.max()
            if lo == hi:
                continue
            ref = c[c.glucose_mm == lo].variant.iloc[0]
            test = c[c.glucose_mm == hi].variant.iloc[0]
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
    L = ["# H7: DH44 and Hugin, the other glucose sensors of layer B", "",
         f"{cfg['seeds']} trials per condition, window of "
         f"{cfg['t_run'] - cfg['defaults']['t_pre']} ms, soft stimulus on the sugar GRNs at the "
         "Poisson lambdas below (about 45, 59 and 75 Hz of GRN firing; 3065.9 is the M2 "
         "calibration point). M2's protocol: left sugar GRNs only, no background input. The "
         "arms switch on DH44_glucose_sensor, Hugin_glucose and then both of those with "
         "CN_glucose_sensor, each rule with the parameters it has in coupling.yaml and nothing "
         "else on. `nessuna_regola` carries no rule, so what it does is the simulation's own "
         "noise. Structure computed before the run: benchmarks/h7_reach.csv.", "",
         "## 1. MN9, mean Hz, per arm and glucose", ""]
    if not stats_mn9.empty:
        piv = stats_mn9.pivot_table(index=["arm", "glucose_mm"], columns="input_hz", values="mean")
        L += [_md(piv.round(2), index=True), "",
              "Standard deviation over the trials:", "",
              _md(stats_mn9.pivot_table(index=["arm", "glucose_mm"], columns="input_hz",
                                        values="std").round(2), index=True), ""]
    if not by_side.empty:
        L += ["The two sides apart. Only the left sugar GRNs are stimulated, so MN9_L and MN9_R "
              "are not the same condition; the table above is their mean per trial.", "",
              _md(by_side.pivot_table(index=["arm", "glucose_mm"], columns=["input_hz", "neuron"],
                                      values="rate_hz").round(2), index=True), ""]
    L += ["## 2. Shift or slope: MN9 at 20 mM minus MN9 at 1 mM", "",
          "A delta of the same size at every lambda is a shifted curve; one that grows with "
          "lambda is a changed slope. |t| > 4.1 is the cut-off used elsewhere in this repo.", ""]
    if not delta.empty:
        cols = ["arm", "input_hz", "mn9_ref_hz", "mn9_test_hz", "delta_hz", "t", "n"]
        L += [_md(delta[cols].round(3)), ""]
        moved = delta[delta.t.abs() > 4.1]
        L += [f"{len(moved)} of {len(delta)} arm-lambda cells cleared |t| > 4.1.", ""]
    L += ["## 3. Role rates", ""]
    if not means.empty:
        L += [_md(means.pivot_table(index=["arm", "group"], columns=["input_hz", "glucose_mm"],
                                    values="mean").round(2), index=True), ""]
    L += ["## 4. The driven sensors and the insulin cells, neuron by neuron", ""]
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
                  "glucose sensor of layer B shares a synapse with any IPC, so movement there could only "
                  "come from a rule or from noise.", ""]
    (out / "report.md").write_text("\n".join(L))
    print("\n".join(L), flush=True)
