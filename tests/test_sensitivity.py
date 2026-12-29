"""The sensitivity table must keep reproducing the values published in the lab notebook.

experiments/sensitivity.py recomputes S50 and B50 from the committed sweep tables. These
pins tie that recomputation to the numbers the notebook entries report, so neither the
script nor the tables can drift from the text of the preprint.
"""
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("sens", ROOT / "experiments" / "sensitivity.py")
sens = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sens)
BM = ROOT / "benchmarks"


@pytest.mark.parametrize("g,expected", [(0.0, 63.1), (0.5, 43.9), (0.88, 32.6), (1.0, 31.2)])
def test_s50_against_m2_table(g, expected):
    m2 = pd.read_csv(BM / "m2_summary.csv")
    t = sens.s50_by(m2[m2.part == "v0"], ["g"])
    assert t.loc[t.g == g, "s50"].iloc[0] == pytest.approx(expected, abs=0.5)


@pytest.mark.parametrize("dv,expected", [(1, 73.3), (2, 82.4), (3, 90.6), (4, 98.0)])
def test_s50_against_m2b_chronic(dv, expected):
    m2b = pd.read_csv(BM / "m2b_summary.csv")
    t = sens.s50_by(m2b[(m2b.g == 0) & (m2b.w == 1.0)], ["dv"])
    assert t.loc[t.dv == dv, "s50"].iloc[0] == pytest.approx(expected, abs=0.5)


@pytest.mark.parametrize("table,g,gb,expected", [
    ("m2c", 0.0, 4, 1.56), ("m2c", 0.9, 0, 1.98), ("m2c", 0.9, 4, 3.36),
    ("m2d", 0.9, 0, 1.22), ("m2d", 0.9, 4, 2.25),
])
def test_b50_shift(table, g, gb, expected):
    df = pd.read_csv(BM / f"{table}_summary.csv")
    t = sens.b50_by(df, ["g", "gb"])
    ref = t[(t.g == 0) & (t.gb == 0)].b50.iloc[0]
    got = t[(t.g == g) & (t.gb == gb)].b50.iloc[0] / ref
    assert got == pytest.approx(expected, abs=0.03)
