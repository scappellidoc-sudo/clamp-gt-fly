import numpy as np
import pytest

from flystate import data, state

needs_data = pytest.mark.skipif(not (data.DATA_DIR / "Connectivity_783.parquet").exists(),
                                reason="connectome not downloaded (python -m flystate.data)")


def test_rules_file_parses_and_names_known_modes():
    rules = state.load_rules(state.COUPLING)
    assert rules and all(r["mode"] in {"drive", "threshold", "gain"} for r in rules)
    assert all("evidence" in r for r in rules)


@needs_data
def test_only_named_neurons_see_the_state():
    con = data.load()
    rules = state.load_rules(layers={"B"})
    sa = state.apply([state.MetabolicState(G=2, T=30), state.MetabolicState(G=20, T=30)], con, rules)
    touched = np.nonzero(sa.drive_hz.any(0))[0]
    assert 0 < len(touched) <= 16           # DH44 + CRZ + Hugin, nothing else
    assert (sa.drive_hz[1, touched] >= sa.drive_hz[0, touched]).all()
    assert sa.dv_th is None and sa.out_gain is None
