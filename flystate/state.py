"""Metabolic state and how it reaches neurons.

A `MetabolicState` holds the clamped values (G, T, F in mM, plus named relative levels such
as `hunger` or `dilp`). `coupling.yaml` says which neurons see which variable and how. Each
rule turns a value into an effect through a Hill function

    h(x; K, n) = x^n / (K^n + x^n)

and acts in one of three ways:

    drive     tonic Poisson input in Hz:        drive_hz += rmax * w * h
    threshold shift of spike threshold in mV:   dv_th    += dv_max * w * h
    gain      multiplier on outgoing synapses:  out_gain *= 1 + gmax * w * h

A rule can name a whole role, a subset of one (by the `side` or `cell_type` column of the id
tables), or bare root ids: endocrine classes are heterogeneous, so a rule that applies to all of
a class is a choice to be made explicitly, not the only option (McKim et al. 2026,
doi:10.7554/eLife.102684; Endres et al. 2026, doi:10.64898/2026.09.08.750118, preprint).

A neuron that no rule names does not see the state. Effects from several variables on the
same neuron add (drive, threshold) or multiply (gain); they are never merged into a single sugar.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

from . import neurons
from .data import Connectome
from .engine import StateArrays

COUPLING = Path(__file__).resolve().parent.parent / "coupling.yaml"


@dataclass
class MetabolicState:
    G: float = 0.0  # glucose, mM
    T: float = 0.0  # trehalose, mM
    F: float = 0.0  # fructose, mM
    levels: dict = field(default_factory=dict)  # other named variables, relative units

    def get(self, var: str) -> float:
        if var in ("G", "T", "F"):
            return getattr(self, var)
        return float(self.levels.get(var, 0.0))


def hill(x: float, K: float, n: float = 2.0) -> float:
    if x <= 0 or K <= 0:
        return 0.0
    return x**n / (K**n + x**n)


def load_rules(path: Path = COUPLING, layers: set[str] | None = None) -> list[dict]:
    rules = yaml.safe_load(Path(path).read_text())["rules"]
    if layers is not None:
        rules = [r for r in rules if r.get("layer") in layers]
    return [r for r in rules if r.get("enabled", True)]


def apply(states: list[MetabolicState], con: Connectome, rules: list[dict]) -> StateArrays:
    """One row of state arrays per state in `states` (one per trial of the batch)."""
    B, n = len(states), con.n
    drive = np.zeros((B, n), np.float32)
    dv = np.zeros((B, n), np.float32)
    gain = np.ones((B, n), np.float32)
    for r in rules:
        idx = con.index_of(_rule_ids(r), strict=True)
        for b, s in enumerate(states):
            eff = sum(t.get("w", 1.0) * hill(s.get(t["var"]), t["K"], t.get("n", 2.0)) for t in r["inputs"])
            if r["mode"] == "drive":
                drive[b, idx] += r["rmax_hz"] * eff
            elif r["mode"] == "threshold":
                dv[b, idx] += r["dv_max_mv"] * eff
            elif r["mode"] == "gain":
                gain[b, idx] *= 1.0 + r["gmax"] * eff
            else:
                raise ValueError(f"unknown mode {r['mode']!r} in rule {r['name']!r}")
    return StateArrays(
        drive_hz=drive if drive.any() else None,
        dv_th=dv if dv.any() else None,
        out_gain=gain if (gain != 1).any() else None,
    )


def _rule_ids(rule: dict) -> list[int]:
    """The neurons a rule acts on: whole roles, subsets of a role, and bare root ids.

    A role is either a name or a mapping that selects inside it with the `side` and
    `cell_type` columns of ids/fafb783_*.csv:

        roles: [endocrine_IPC]                          # the whole role
        roles: [{role: endocrine_IPC, side: left}]      # one side of it
        roles: [{role: NSC_CRZ, cell_type: [CRZ_lNSC]}]  # one cell type of it
        roles: [{role: NSC_CRZ, root_ids: [720575940609268316, 720575940620332141]}]  # named cells

    `root_ids` inside a role is for a split that no column carries, as with the two
    glucose-sensing corazonin cells, which share cell_type with the other four of their class
    and are one per hemisphere, so neither `cell_type` nor `side` separates them
    (benchmarks/crz_identity.md). An id that is not in the role raises.

    `side` and `cell_type` given at the top level of the rule apply to every role it names.
    A subset that matches no neuron raises, so a typo cannot silently empty a rule.
    """
    out = []
    side0, type0 = rule.get("side"), rule.get("cell_type")
    for role in rule.get("roles", []):
        if isinstance(role, dict):
            out += neurons.ids(role["role"], side=role.get("side", side0),
                               cell_type=role.get("cell_type", type0),
                               root_ids=role.get("root_ids"))
        else:
            out += neurons.ids(role, side=side0, cell_type=type0)
    out += [int(i) for i in rule.get("root_ids", [])]
    return out
