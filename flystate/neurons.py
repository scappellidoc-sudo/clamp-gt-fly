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
        cell_type=None, root_ids=None) -> list[int]:
    """Root ids for a role of the inventory, or for a subset of one.

    `side`, `cell_type` and `root_ids` select inside the role: each takes a single value or a
    list, e.g. ids('endocrine_IPC', side='left') or ids('sensor_DH44_PI', cell_type=['DH44']).
    `root_ids` is the selector of last resort, for a split that no column carries: the two
    glucose-sensing corazonin cells, for instance, share their cell_type with the other four
    and do not split by side. Ids that do not belong to the role raise, so a subset cannot
    silently name a neuron from somewhere else, and a filter that matches nothing raises too.
    """
    t = table(dataset)
    t = t[t.role == role]
    sides, types = _as_list(side), _as_list(cell_type)
    if sides is not None:
        t = t[t.side.isin(sides)]
    if types is not None:
        t = t[t.cell_type.astype(str).isin(types)]
    if root_ids is not None:
        want = {int(i) for i in (root_ids if isinstance(root_ids, (list, tuple, set)) else [root_ids])}
        stray = want - set(t.root_id.astype("int64"))
        if stray:
            raise KeyError(f"root_ids {sorted(stray)} are not in role={role!r} "
                           f"side={side!r} cell_type={cell_type!r}")
        t = t[t.root_id.astype("int64").isin(want)]
    if t.empty:
        raise KeyError(f"no neurons with role={role!r} side={side!r} cell_type={cell_type!r}")
    return t.root_id.astype("int64").tolist()


def roles(dataset: str = "fafb_v783") -> list[str]:
    return sorted(table(dataset).role.unique())
