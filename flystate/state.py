"""Metabolic state and how it reaches neurons.

A `MetabolicState` holds the clamped values (G, T, F in mM, plus named relative levels such
as `hunger` or `dilp`). `coupling.yaml` says which neurons see which variable and how. Each
rule turns a value into an effect through a Hill function

    h(x; K, n) = x^n / (K^n + x^n)

and acts in one of three ways:

    drive     tonic Poisson input in Hz:        drive_hz += rmax * w * h
    threshold shift of spike threshold in mV:   dv_th    += dv_max * w * h
    gain      multiplier on outgoing synapses:  out_gain *= 1 + gmax * w * h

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
    out = []
    for role in rule.get("roles", []):
        out += neurons.ids(role)
    out += [int(i) for i in rule.get("root_ids", [])]
    return out
