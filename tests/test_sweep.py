import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))
from sweep import load_cfg, matrix  # noqa: E402


def test_arms_expand_into_one_variant_per_hunger_and_bitter_level():
    cfg = load_cfg(next((ROOT / "configs").glob("x1_hunger.yaml*")))
    v = cfg["_variants"]
    assert {"A_controllo", "A_controllo_b100", "C_neuromod_h0", "C_neuromod_h1_b100", "D_w080_h1"} <= set(v)
    assert v["C_neuromod_h0.5_b50"]["hunger"] == 0.5 and v["C_neuromod_h0.5_b50"]["bitter_hz"] == 50
    assert v["A_controllo"]["hunger"] is None
    assert len(matrix(cfg)) == 2 * len(v)


def test_old_configs_still_load():
    cfg = load_cfg(ROOT / "configs" / "t0_hardening.yaml")
    assert "base" in cfg["_variants"] and len(matrix(cfg)) > 40


def test_group_readout_writes_one_row_per_neuron_and_trial(tmp_path):
    """The per-neuron file must carry every member of the role, silent ones included."""
    import numpy as np
    import pandas as pd
    sys.path.insert(0, str(ROOT))
    from flystate import readout
    cells = pd.DataFrame([
        dict(variant=v, input_hz=100, trial=t, group="NSC_X", root_id=rid, cell_type="X",
             side="left", rate_hz=0.0 if rid == 2 else 10.0 + (5.0 if v == "test" else 0.0))
        for v in ("ref", "test") for t in range(4) for rid in (1, 2)])
    pn = readout.group_delta_by_neuron(cells, "ref", "test")
    assert set(pn.root_id) == {1, 2}                      # the silent neuron is not dropped
    assert float(pn[pn.root_id == 2].delta_hz.iloc[0]) == 0.0
    assert list(pn[pn.root_id == 1].direction) == ["up"]
    mix = readout.mixed_direction_groups(pn)
    assert bool(mix.mixed.iloc[0]) is False and int(mix.n_up.iloc[0]) == 1
    assert np.isclose(float(mix.mean_delta_hz.iloc[0]), 2.5)   # the group mean halves the effect
