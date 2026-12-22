"""Writes configs/h5_crz_three_arms.yaml: which corazonin cells, if any, carry glucose to MN9?

H2 gave the glucose rule to the CN pair alone and found the pair answering while the four
DNg27-branch cells stayed flat. That result is circular: the pair answered because the rule was
written on the pair. It says nothing about what would happen if the sensor sat on the other
subgroup, and the identity of the pair is not settled (benchmarks/crz_identity.md).

H5 removes the circularity by moving the same rule, parameters unchanged, across three targets,
and by reading MN9 along the whole sugar dose-response instead of at one point:

    coppia        CN_glucose_sensor as it stands, on the 2 cells (role CN_glucose_pair)
    quattro       the same rule on the 4 DNg27-branch cells
    tutte_e_sei   the same rule on all 6 (role endocrine_CRZ_pars_lateralis)
    nessuna_regola   no rule at all: the noise floor

`tutte_e_sei` means the six cells of role `endocrine_CRZ_pars_lateralis`, not every corazonin
neuron in the brain: FlyWire holds four more (types CRZ01 and CRZ02) that are not endocrine and
share no synapse with these six, and they are no part of H5.

No other coupling rule is on in any arm, so the only route from haemolymph glucose into the
network is the corazonin one and nothing else has to be subtracted. Glucose runs at 1 and 20 mM,
the ends of Oh et al. 2019's band; the sugar GRNs run at three Poisson lambdas from the transfer
table (benchmarks/calib/transfer.csv), so that a change in MN9 can be read as a shift of its
curve or as a change of its slope.

The protocol is M2's, not H2's: sugar GRNs on the left side only, no background input, trials of
1.2 s. H2 and H4 used E10's exploratory arrangement (both sides plus a 200 Hz background on every
neuron), where MN9 sits near zero at every sugar level and so has no curve to shift or tilt. On
M2's protocol MN9 runs 12.8, 32.2 and 49.2 Hz at the three lambdas below (H3,
benchmarks/h3_threshold_check.csv), which is the working point this question needs.

Predictions, written before the run.
1. `coppia`: MN9 does not move with glucose at any lambda. The pair is a leaf of the graph: 4 and
   18 output synapses, nothing above 3 onto any one target, no synapse onto MN9 and no two-step
   route to it (benchmarks/crz_identity.md).
2. `quattro` and `tutte_e_sei`: a change in MN9 is possible, since those four hold 204 output
   synapses and reach MN9 in two steps through 6 intermediates. I expect it to be small: 204
   synapses spread over many targets against the 11,465 synaptic weight arriving on MN9.
3. `nessuna_regola`: whatever MN9 does here is the simulation's own noise and sets the bar the
   other arms have to clear. With 100 trials and MN9's spread of about 4 Hz, the run resolves a
   change of roughly 2.5 Hz on a 32 Hz baseline, so a null result here means "no effect above
   about 8%", not "no effect".
4. A positive result in arm 2 or 3 would be conditional on the sensor sitting on those cells,
   which McKim et al. 2026 (doi:10.7554/eLife.102684) say it does not. A null result there is the
   stronger outcome: it would mean no corazonin cell can carry glucose to the proboscis through
   synapses in this model, whichever subgroup senses the sugar.

    python experiments/make_h5_config.py
"""
from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

# The ends of Oh et al. 2019's band. Two levels, not seven: H5 asks whether the route carries a
# signal at all, and spends the runs it saves on the lambda curve and on more trials instead.
GLUCOSE_MM = [1.0, 20.0]
# Poisson lambdas of the soft stimulus, from benchmarks/calib/transfer.csv: about 45, 59 and 75 Hz
# of GRN firing, where MN9 answers 12.8, 32.2 and 49.2 Hz (H3). 3065.9 is the M2 calibration
# point. Lambda 1500 is left out: MN9 is silent there, so it would carry no information.
RATES = [2500.0, 3065.9, 3750.0]
# CN_glucose_sensor of coupling.yaml, parameters unchanged, with the target as the only variable.
INPUTS = [{"var": "G", "K": 4.0, "n": 2, "w": 1.0}, {"var": "T", "K": 20.0, "n": 2, "w": 0.3}]


def moved_rule(role: str) -> dict:
    return dict(name=f"H5_CN_glucose_on_{role}", layer="B", mode="drive", rmax_hz=50,
                roles=[role], inputs=INPUTS,
                evidence=("Experimental, for H5 only: CN_glucose_sensor of coupling.yaml with its "
                          "parameters unchanged and its target moved, to ask what the model would "
                          "do if the glucose sensor sat on these cells. Not a rule of the model."))


def main():
    # M2's protocol: the left sugar GRNs alone, no background input
    base = dict(stim=[dict(role="GRN_sugar_annot", side="left")], trehalose_mm=20.0)
    arms = {
        # no rule reads G here, so the two glucose levels would give the same simulation twice:
        # the floor is run at one level only
        "nessuna_regola": {**base, "glucose_levels": [20.0]},
        "coppia": {**base, "glucose_levels": GLUCOSE_MM, "layers": ["B"],
                   "rules": ["CN_glucose_sensor"]},
        "quattro": {**base, "glucose_levels": GLUCOSE_MM,
                    "inline_rules": [moved_rule("CRZ_DNg27_branch")]},
        "tutte_e_sei": {**base, "glucose_levels": GLUCOSE_MM,
                        "inline_rules": [moved_rule("endocrine_CRZ_pars_lateralis")]},
    }
    cfg = dict(name="h5_crz_three_arms", report="report_h5", t_run=1200, seeds=100, batch=10,
               rates=RATES, readout=dict(roles=["PER_output_MN9"], p_thresh_hz=20),
               group_readout=["CN_glucose_pair", "CRZ_DNg27_branch", "endocrine_IPC",
                              "sensor_DH44_PI", "sensor_Hugin_RG"],
               defaults=dict(t_pre=200, w_scale=1.0, stim_weight_mv=0.25), arms=arms)
    head = ("# H5: the same glucose rule moved across the three corazonin targets, with MN9 read\n"
            "# along the sugar dose-response, on M2's protocol. No other coupling rule is on in\n"
            "# any arm, and tutte_e_sei means the six endocrine cells, not every corazonin neuron.\n"
            "# Generated by experiments/make_h5_config.py: do not edit by hand.\n")
    out = ROOT / "configs" / "h5_crz_three_arms.yaml"
    out.write_text(head + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    print(out)


if __name__ == "__main__":
    main()
