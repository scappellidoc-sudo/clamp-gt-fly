"""Named sets of neurons, read from ids/*.csv (one row per root id, column `role`)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

IDS_DIR = Path(__file__).resolve().parent.parent / "ids"


def table(dataset: str = "fafb_v783") -> pd.DataFrame:
    if dataset != "fafb_v783":
        raise ValueError("only FAFB v783 ids are inventoried so far; BANC ids must not be mixed in")
    return pd.read_csv(IDS_DIR / "fafb783_core_high.csv")


def ids(role: str, dataset: str = "fafb_v783", side: str | None = None) -> list[int]:
    """Root ids for a role of the inventory, e.g. ids('PER_output_MN9', side='left')."""
    t = table(dataset)
    t = t[t.role == role]
    if side:
        t = t[t.side == side]
    if t.empty:
        raise KeyError(f"no neurons with role={role!r} side={side!r}")
    return t.root_id.astype("int64").tolist()


def roles(dataset: str = "fafb_v783") -> list[str]:
    return sorted(table(dataset).role.unique())
