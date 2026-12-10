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
