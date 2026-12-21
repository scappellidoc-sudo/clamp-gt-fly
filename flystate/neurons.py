"""Named sets of neurons, read from ids/fafb783_*.csv (one row per root id, column `role`).

fafb783_core_high.csv   hand-curated inventory of the protocol (MN9, GF, IPC, sensors ...)
fafb783_gustatory.csv   sugar, bitter and water GRNs from the FlyWire annotations
                        (Schlegel et al. 2024, cell_sub_class), both sides
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

IDS_DIR = Path(__file__).resolve().parent.parent / "ids"


def table(dataset: str = "fafb_v783") -> pd.DataFrame:
    if dataset != "fafb_v783":
        raise ValueError("only FAFB v783 ids are inventoried so far; BANC ids must not be mixed in")
    return pd.concat([pd.read_csv(f) for f in sorted(IDS_DIR.glob("fafb783_*.csv"))], ignore_index=True)


def _as_list(x) -> list[str] | None:
    if x is None:
        return None
    return [str(v) for v in (x if isinstance(x, (list, tuple, set)) else [x])]


def ids(role: str, dataset: str = "fafb_v783", side: str | None = None,
        cell_type=None) -> list[int]:
    """Root ids for a role of the inventory, or for a subset of one.

    `side` and `cell_type` select inside the role: either a single value or a list of them,
    e.g. ids('endocrine_IPC', side='left') or ids('sensor_DH44_PI', cell_type=['DH44']).
    A filter that matches nothing raises, so a mistyped subset fails loudly instead of
    quietly applying a rule to no neuron.
    """
    t = table(dataset)
    t = t[t.role == role]
    sides, types = _as_list(side), _as_list(cell_type)
    if sides is not None:
        t = t[t.side.isin(sides)]
    if types is not None:
        t = t[t.cell_type.astype(str).isin(types)]
    if t.empty:
        raise KeyError(f"no neurons with role={role!r} side={side!r} cell_type={cell_type!r}")
    return t.root_id.astype("int64").tolist()


def roles(dataset: str = "fafb_v783") -> list[str]:
    return sorted(table(dataset).role.unique())
