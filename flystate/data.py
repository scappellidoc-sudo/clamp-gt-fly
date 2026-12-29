"""Connectome data: download and load FlyWire FAFB v783 as used by Shiu et al. 2024.

The files are the ones published with https://github.com/philshiu/Drosophila_brain_model
(Completeness_783.csv, Connectivity_783.parquet). They are not committed here: run
`python -m flystate.data` once to fetch them into ./data/.
"""
from __future__ import annotations

import os
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

SHIU_RAW = "https://raw.githubusercontent.com/philshiu/Drosophila_brain_model/main/"
FILES = {"fafb_v783": ("Completeness_783.csv", "Connectivity_783.parquet")}

DATA_DIR = Path(os.environ.get("FLYSTATE_DATA", Path(__file__).resolve().parent.parent / "data"))

# Synapse-count threshold of the simulated network: none. Every connection of the table is
# kept, down to a single synapse, as in Shiu et al. 2024, whose model and file these are.
# Of the 15,091,983 connections of FAFB v783, 12,391,470 (82%) have fewer than 5 synapses,
# so a threshold of 5 would be another model and would void every calibration (C1 to W1).
# A threshold of 5 synapses is our convention for descriptive partner counts only, not here
# (Simone's choice, 2026-12-21; docs/QUADERNO.md, Decisions).
SYNAPSE_COUNT_THRESHOLD = None


def fetch(dataset: str = "fafb_v783", data_dir: Path = DATA_DIR) -> Path:
    """Download the connectome files if missing. Returns the folder that holds them."""
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    for name in FILES[dataset]:
        dst = data_dir / name
        if dst.is_file() and dst.stat().st_size > 0:
            continue
        print(f"download {name} ...", file=sys.stderr)
        tmp = dst.with_suffix(dst.suffix + ".part")
        urllib.request.urlretrieve(SHIU_RAW + name, tmp)
        tmp.rename(dst)
    return data_dir


@dataclass
class Connectome:
    """Neurons and signed synapse counts, indexed 0..n-1 in the order of the completeness file."""

    root_ids: np.ndarray  # int64, FlyWire root id per index
    pre: np.ndarray  # int32, presynaptic index per edge
    post: np.ndarray  # int32, postsynaptic index per edge
    signed_count: np.ndarray  # float32, synapse count x sign (+1 excitatory, -1 inhibitory)
    dataset: str = "fafb_v783"

    @property
    def n(self) -> int:
        return len(self.root_ids)

    def index_of(self, ids, strict: bool = False) -> np.ndarray:
        """Map FlyWire root ids to model indices. Unknown ids are dropped unless strict."""
        lut = self._lut()
        out, missing = [], []
        for i in ids:
            j = lut.get(int(i))
            (missing if j is None else out).append(int(i) if j is None else j)
        if missing and strict:
            raise KeyError(f"{len(missing)} ids not in {self.dataset}: {missing[:5]}")
        return np.asarray(out, dtype=np.int64)

    def _lut(self) -> dict:
        if not hasattr(self, "_lut_cache"):
            self._lut_cache = {int(r): k for k, r in enumerate(self.root_ids)}
        return self._lut_cache


def load(dataset: str = "fafb_v783", data_dir: Path = DATA_DIR) -> Connectome:
    comp_name, con_name = FILES[dataset]
    data_dir = fetch(dataset, data_dir)
    comp = pd.read_csv(data_dir / comp_name, index_col=0)
    con = pd.read_parquet(
        data_dir / con_name,
        columns=["Presynaptic_Index", "Postsynaptic_Index", "Excitatory x Connectivity"],
    )
    return Connectome(
        root_ids=comp.index.to_numpy(dtype=np.int64),
        pre=con["Presynaptic_Index"].to_numpy(dtype=np.int32),
        post=con["Postsynaptic_Index"].to_numpy(dtype=np.int32),
        signed_count=con["Excitatory x Connectivity"].to_numpy(dtype=np.float32),
        dataset=dataset,
    )


if __name__ == "__main__":
    print(fetch())
