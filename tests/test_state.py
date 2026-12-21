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


def test_a_rule_can_act_on_a_subset_of_a_role():
    from flystate import neurons
    whole = state._rule_ids({"roles": ["endocrine_IPC"]})
    left = state._rule_ids({"roles": [{"role": "endocrine_IPC", "side": "left"}]})
    right = state._rule_ids({"roles": ["endocrine_IPC"], "side": "right"})
    assert set(left) | set(right) == set(whole)
    assert set(left) & set(right) == set()
    by_type = state._rule_ids({"roles": [{"role": "endocrine_IPC", "cell_type": ["IPC"]}]})
    assert set(by_type) == set(whole)
    mixed = state._rule_ids({"roles": [{"role": "endocrine_IPC", "side": "left"}, "sensor_DH44_PI"],
                             "root_ids": [720575940622838154]})
    assert len(mixed) == len(left) + len(neurons.ids("sensor_DH44_PI")) + 1
    with pytest.raises(KeyError):
        state._rule_ids({"roles": [{"role": "endocrine_IPC", "cell_type": "not_a_cell_type"}]})


def test_subset_rule_reaches_only_its_subset():
    class FakeCon:
        n = 40
        def index_of(self, ids, strict=False):
            return np.arange(len(ids))
    rule = dict(name="half", layer="B", mode="drive", rmax_hz=10,
                roles=[{"role": "endocrine_IPC", "side": "left"}],
                inputs=[{"var": "G", "K": 1.0, "n": 2, "w": 1.0}], evidence="test")
    sa = state.apply([state.MetabolicState(G=10)], FakeCon(), [rule])
    assert int((sa.drive_hz[0] > 0).sum()) == len(state._rule_ids(rule))


def test_root_ids_select_inside_a_role_and_reject_strangers():
    pair = [720575940609268316, 720575940620332141]      # the CN glucose pair (L4, crz_identity)
    got = state._rule_ids({"roles": [{"role": "endocrine_CRZ_pars_lateralis", "root_ids": pair}]})
    assert sorted(got) == sorted(pair)
    with pytest.raises(KeyError):                         # an id from another role is not silently kept
        state._rule_ids({"roles": [{"role": "endocrine_CRZ_pars_lateralis", "root_ids": [pair[0], 1]}]})
