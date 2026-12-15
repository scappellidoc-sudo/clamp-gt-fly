"""Report of I1 (experiments/make_i1_config.py): synaptic output of the IPC on the taste circuit, whole brain.

For each condition and sweet-GRN rate, against control_A:
- every neuron of the brain except the driven ones: how many change by more than the largest change seen between the
  two independent controls (control_B against control_A), and the largest change;
- the same restricted to the 620 neurons of the live taste circuit (app/clamp_live/data.json);
- MN9 (mean of both sides), mean and 95% interval of the difference over 30 trials.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from flystate import neurons
from report_t0 import _load

ROOT = Path(__file__).resolve().parents[1]


def report(cfg, inp: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    nr = _load(inp, "neurons")
    tr = _load(inp, "trials")
    app = json.load(open(ROOT / "app" / "clamp_live" / "data.json"))
    circuit = {int(u["id"]) for u in app["neurons"] if u.get("mod") != "IPC"}
    driven = set(neurons.ids("endocrine_IPC")) | set(neurons.ids("control_DA_CB0573"))
    gsug = set(neurons.ids("GRN_sugar_annot", side="left"))
    rates = sorted(nr.input_hz.unique())
    m9 = tr[tr.neuron.astype(str).str.startswith("MN9")].groupby(["variant", "input_hz", "trial"]).rate_hz.mean()
    rows = []
    for r in rates:
        def vec(v):
            q = nr[(nr.variant == v) & (nr.input_hz == r)]
            return q.set_index("root_id").rate_hz
        A, B = vec("control_A"), vec("control_B")
        ids = sorted((set(nr[nr.input_hz == r].root_id) - driven) - gsug)
        noise = (B.reindex(ids, fill_value=0) - A.reindex(ids, fill_value=0)).abs()
        floor = float(noise.max()) if len(noise) else 0.0
        for v in cfg["_variants"]:
            if v == "control_A":
                continue
            X = vec(v)
            d = X.reindex(ids, fill_value=0) - A.reindex(ids, fill_value=0)
            dc = d[[i in circuit for i in d.index]]
            big = d[d.abs() > max(floor, 0.0) + 1e-9]
            a9, x9 = m9.loc[("control_A", r)], m9.loc[(v, r)]
            diff = x9.mean() - a9.mean()
            se = np.sqrt(x9.var(ddof=1) / len(x9) + a9.var(ddof=1) / len(a9))
            role = set(neurons.ids("control_DA_CB0573")) if v.startswith("positive") else set(neurons.ids("endocrine_IPC"))
            drv = X.reindex(sorted(role & set(X.index)))
            rows.append(dict(sugar_lambda=r, condition=v, driven_mean_hz=round(float(drv[drv > 0].mean()) if (drv > 0).any() else 0.0, 1),
                             neurons_firing_not_driven=int((X.reindex(ids, fill_value=0) > 0).sum()),
                             noise_floor_hz=round(floor, 2), brain_neurons_above_floor=int(len(big)),
                             brain_max_change_hz=round(float(d.abs().max()) if len(d) else 0.0, 2),
                             circuit_neurons_above_floor=int((dc.abs() > floor + 1e-9).sum()),
                             circuit_max_change_hz=round(float(dc.abs().max()) if len(dc) else 0.0, 2),
                             mn9_control=round(a9.mean(), 2), mn9=round(x9.mean(), 2),
                             mn9_diff_lo=round(diff - 1.96 * se, 2), mn9_diff_hi=round(diff + 1.96 * se, 2)))
    s = pd.DataFrame(rows)
    s.to_csv(out / "summary.csv", index=False)
    L = ["# I1: do the IPC act on the taste circuit through synapses? (whole brain)", "",
         "30 trials of 1.2 s per condition. All 18 IPC driven with the hard stimulus; positive control: CB0573 pair at 200 Hz. In the controls the driven column shows the IPC (silent). "
         "Sweet GRNs (left) at 0 Hz or 65 Hz (soft stimulus). Noise floor: largest change of any neuron between the two "
         "independent controls. Driven neurons and stimulated GRNs are excluded from the counts.", "",
         "| sweet GRN | condition | driven neurons, mean (Hz) | brain neurons firing at sugar 0 | brain neurons above floor | brain max change (Hz) | "
         "circuit neurons above floor | circuit max change (Hz) | MN9 control | MN9 | MN9 difference, 95% |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for x in rows:
        L.append(f"| {'65 Hz' if x['sugar_lambda'] else '0'} | {x['condition']} | {x['driven_mean_hz']} | "
                 f"{x['neurons_firing_not_driven'] if not x['sugar_lambda'] else ''} | {x['brain_neurons_above_floor']} | {x['brain_max_change_hz']} | "
                 f"{x['circuit_neurons_above_floor']} | {x['circuit_max_change_hz']} | {x['mn9_control']} | {x['mn9']} | "
                 f"{x['mn9_diff_lo']} to {x['mn9_diff_hi']} |")
    (out / "report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
