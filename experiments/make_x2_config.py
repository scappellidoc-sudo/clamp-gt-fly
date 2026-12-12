"""Writes configs/x2_gaba.yaml (Esperimento 2 ridotto, docs/esperimento_2.md).

Needs the FlyWire annotation table (Schlegel et al. 2024, Supplemental_file1_neuron_annotations.tsv) only to pick
the random GABAergic control sets; their root ids are then written into the config, so the sweep does not need it.

    python experiments/make_x2_config.py --annotations /path/to/Supplemental_file1_neuron_annotations.tsv
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from flystate import data  # noqa: E402

TARGET_TYPES = ["CB0159", "CB0860", "CB0211"]  # GABAergic neurons presynaptic to bitter GRNs (passo 0)
EVID = ("Inagaki et al. 2014 (doi:10.1016/j.neuron.2014.09.032): con il digiuno AKH -> sNPF delle LNC -> sNPFR su neuroni "
        "GABAergici riduce la sensibilita' all'amaro. Bersagli: neuroni GABA presinaptici ai GRN amaro in FlyWire v783 "
        "(docs/x2_passo0.md). Segno e ampiezza: assumption.")


def gaba_rule(name, ids, mode, amp):
    r = {"name": name, "layer": "X2", "root_ids": [int(i) for i in ids], "mode": mode,
         "inputs": [{"var": "hunger", "K": 0.7, "n": 4, "w": 1.0}], "evidence": EVID}
    r["gmax" if mode == "gain" else "dv_max_mv"] = amp
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--annotations", required=True)
    ap.add_argument("--draws", type=int, default=5)
    ap.add_argument("--seed", type=int, default=20261212)
    a = ap.parse_args()
    ann = pd.read_csv(a.annotations, sep="\t", low_memory=False, usecols=["root_id", "super_class", "cell_type", "top_nt"])
    con = data.load()
    out_syn = pd.Series(np.bincount(con.pre, weights=np.abs(con.signed_count), minlength=con.n), index=con.root_ids)
    tgt = ann[ann.cell_type.isin(TARGET_TYPES)].root_id.astype(int).tolist()
    lo, hi = out_syn[tgt].min() * 0.8, out_syn[tgt].max() * 1.2
    pool = ann[(ann.top_nt == "gaba") & (ann.super_class == "central") & ~ann.root_id.isin(tgt)].root_id.astype(int)
    pool = [r for r in pool if r in out_syn.index and lo <= out_syn[r] <= hi]
    rng = np.random.default_rng(a.seed)
    print(f"bersagli: {len(tgt)} neuroni, sinapsi in uscita {out_syn[tgt].min():.0f}-{out_syn[tgt].max():.0f}; "
          f"serbatoio casuale: {len(pool)} neuroni GABA centrali con uscita simile")

    sweet = {"layers": ["H"], "rules": ["X1_sweet_GRN_gain"]}
    arms = {
        "A_controllo": {"bitter_levels": [0, 50, 100]},
        "G1": {"inline_rules": [gaba_rule("X2_sNPF_GABA_gain", tgt, "gain", 1.0)], "hunger_levels": [0, 0.5, 0.75, 1], "bitter_levels": [0, 50, 100]},
        "G3": {"inline_rules": [gaba_rule("X2_sNPF_GABA_gain", tgt, "gain", 3.0)], "hunger_levels": [0, 0.5, 0.75, 1], "bitter_levels": [0, 50, 100]},
        "T": {"inline_rules": [gaba_rule("X2_sNPF_GABA_threshold", tgt, "threshold", -3.0)], "hunger_levels": [0, 1], "bitter_levels": [0, 50, 100]},
    }
    for k in range(a.draws):
        ids = rng.choice(pool, size=len(tgt), replace=False)
        arms[f"R{k + 1}"] = {"inline_rules": [gaba_rule(f"X2_random_GABA_{k + 1}", ids, "gain", 3.0)], "hunger_levels": [1], "bitter_levels": [0, 50, 100]}
    arms["F"] = {**sweet, "inline_rules": [gaba_rule("X2_sNPF_GABA_gain", tgt, "gain", 3.0)], "hunger_levels": [0, 0.5, 1], "bitter_levels": [0, 50, 100]}
    arms["F_senza_sNPFR"] = {**sweet, "hunger_levels": [0, 0.5, 1], "bitter_levels": [0, 50, 100]}
    arms["C_diretto"] = {"layers": ["H"], "rules": ["X1_bitter_GRN_gain"], "hunger_levels": [0, 1], "bitter_levels": [0, 50, 100]}
    # Emendamento prima del lancio (docs/esperimento_2.md): stimolo amaro "morbido", 4 mV per evento con
    # refrattarieta' normale, cosi' che l'inibizione sui GRN amaro possa agire.
    soft = {"bitter_weight_mv": 4.0, "bitter_levels": [0, 100, 200]}
    for name in ["A_controllo", "G3", "F", "F_senza_sNPFR"] + [f"R{k + 1}" for k in range(a.draws)]:
        arm = {**arms[name], **soft}
        if name in ("F", "F_senza_sNPFR"):
            arm["hunger_levels"] = [0, 1]
        arms[f"{name}_morbido"] = arm
    cfg = {
        "name": "x2_gaba", "report": "report_x1", "t_run": 1200, "seeds": 30, "batch": 10, "rates": [100],
        "readout": {"roles": ["PER_output_MN9", {"role": "GRN_bitter_annot", "side": "left"}], "p_thresh_hz": 20},
        "defaults": {"stim": [{"role": "GRN_sugar_annot", "side": "left"}], "bitter": [{"role": "GRN_bitter_annot", "side": "left"}],
                     "t_pre": 200, "w_scale": 1.0},
        "arms": arms,
    }
    head = ("# Esperimento 2 ridotto (X2r). Disegno e previsioni: docs/esperimento_2.md\n"
            "# Generato da experiments/make_x2_config.py (seed %d): non modificare a mano.\n" % a.seed)
    (ROOT / "configs" / "x2_gaba.yaml.draft").write_text(head + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))


if __name__ == "__main__":
    main()
