"""Figure: the model, and which of its arrows come from the connectome.

A schematic. The neuron counts are read from ids/*.csv so that they cannot
drift from the model; the size of the network is the one documented for
FlyWire FAFB v783. No simulation is run here.

    python experiments/figures/fig_model.py [--out docs/figures/fig_model.png]
"""
from __future__ import annotations

import argparse
import glob
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
N_NEURONS = "138,639"   # FlyWire FAFB v783, the graph the simulator loads
BLUE, GREY, DARK = "#1f4e9c", "#6B6B6B", "#222222"
PALE, EDGE = "#eef2f8", "#c9d4e6"
ORANGE = "#b4500f"   # the optional dopamine knob


def counts() -> dict:
    d = pd.concat([pd.read_csv(f) for f in glob.glob(str(ROOT / "ids" / "*.csv"))])
    return d.groupby("role").root_id.nunique().to_dict()


def box(ax, x, y, w, h, text, *, fc=PALE, ec=EDGE, fontsize=7.5, color=DARK, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.006,rounding_size=0.012",
                                fc=fc, ec=ec, lw=0.9, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize,
            color=color, zorder=3, fontweight="bold" if bold else "normal")


def arrow(ax, p, q, *, dashed=False, color=GREY, lw=1.2, rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9, lw=lw,
                                 color=color, zorder=4, shrinkA=1, shrinkB=1,
                                 linestyle=(0, (3, 2)) if dashed else "solid",
                                 connectionstyle=f"arc3,rad={rad}"))


def draw(out: Path):
    n = counts()
    plt.rcParams.update({"font.size": 9, "pdf.fonttype": 42, "ps.fonttype": 42,
                         "savefig.dpi": 400, "savefig.bbox": "tight"})
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    # the state the user sets: haemolymph and hunger, and apart from them the diet
    box(ax, 0.01, 0.45, 0.17, 0.39,
        "haemolymph\n\nglucose, trehalose,\nfructose, insulin,\nAKH\n\nhunger",
        fc="white", ec="#DDDDDD", fontsize=7)
    box(ax, 0.01, 0.31, 0.135, 0.10, "days on a\nsugar-rich diet", fc="white", ec="#DDDDDD", fontsize=7)
    ax.text(0.095, 0.865, "what you set", ha="center", fontsize=7.5, color=DARK, fontweight="bold")

    # the network
    ax.add_patch(FancyBboxPatch((0.255, 0.10), 0.47, 0.76,
                                boxstyle="round,pad=0.008,rounding_size=0.02",
                                fc="#fafafa", ec="#DDDDDD", lw=1.0, zorder=1))
    ax.text(0.49, 0.945, f"whole-brain network: {N_NEURONS} neurons, FlyWire FAFB v783",
            ha="center", fontsize=7.5, color=DARK, fontweight="bold")
    ax.text(0.49, 0.90, "leaky integrate-and-fire, after Shiu et al. 2024",
            ha="center", fontsize=7, color=GREY)

    box(ax, 0.275, 0.595, 0.43, 0.165,
        "nutrient sensors and endocrine cells\n\n"
        f"DH44 ({n['sensor_DH44_PI']})    corazonin pair ({n['CN_glucose_pair']})"
        f"    Hugin ({n['sensor_Hugin_RG']})\n"
        f"Gr43a candidates ({n['Gr43a_brain_candidate']})    "
        f"insulin cells ({n['endocrine_IPC']})", fontsize=7)
    box(ax, 0.275, 0.35, 0.19, 0.115, f"sugar neurons of\nthe mouthparts ({n['GRN_sugar_annot']})", fontsize=7)
    box(ax, 0.515, 0.35, 0.19, 0.115, f"bitter neurons of\nthe mouthparts ({n['GRN_bitter_annot']})", fontsize=7)
    box(ax, 0.275, 0.13, 0.43, 0.11, "the rest of the brain\n(every other neuron and synapse of the graph)", fontsize=7)

    # the readout
    box(ax, 0.775, 0.35, 0.19, 0.115, f"MN9 ({n['PER_output_MN9']})", fc="white", ec=BLUE,
        color=BLUE, bold=True, fontsize=8)
    ax.text(0.87, 0.485, "proboscis extension", ha="center", fontsize=7.5, color=BLUE)
    ax.text(0.785, 0.275, "S50: the sugar rate\nat half of MN9's\nmaximum\n\nB50: the bitter rate\nthat halves MN9",
            ha="left", va="top", fontsize=7, color=GREY)

    # rules we wrote (dashed)
    arrow(ax, (0.187, 0.69), (0.272, 0.69), dashed=True, color=BLUE)
    ax.text(0.218, 0.702, "drive", fontsize=7, color=BLUE, ha="center")
    # one gain line, two branches: sugar neurons and bitter neurons
    ax.plot([0.187, 0.560], [0.558, 0.558], color=BLUE, lw=1.2, ls=(0, (3, 2)), zorder=4)
    arrow(ax, (0.310, 0.558), (0.310, 0.470), dashed=True, color=BLUE)
    arrow(ax, (0.560, 0.558), (0.560, 0.470), dashed=True, color=BLUE)
    ax.text(0.218, 0.570, "gain", fontsize=7, color=BLUE, ha="center")
    arrow(ax, (0.152, 0.38), (0.272, 0.38), dashed=True, color=BLUE)
    ax.text(0.200, 0.335, "threshold", fontsize=7, color=BLUE, ha="center")

    # the optional dopamine knob of the interactive model (dotted): app/clamp_live/index.html,
    # switches "gain read from the hunger neuron's firing" and "hunger read from glucose"
    dots = (0, (1, 1.3))
    ax.add_patch(FancyBboxPatch((0.775, 0.60), 0.19, 0.22, boxstyle="round,pad=0.006,rounding_size=0.012",
                                fc="white", ec=ORANGE, lw=1.1, ls=dots, zorder=2))
    ax.text(0.87, 0.71, "hunger dopamine\nneuron (1)\n\ncandidate: CB4202", ha="center", va="center",
            fontsize=7, color=ORANGE, zorder=3)
    ax.text(0.87, 0.845, "optional, interactive model", ha="center", fontsize=7.5, color=ORANGE)
    ax.plot([0.187, 0.755], [0.815, 0.815], color=ORANGE, lw=1.3, ls=dots, zorder=4)
    arrow(ax, (0.745, 0.815), (0.772, 0.815), color=ORANGE)
    ax.text(0.49, 0.782, "low insulin, or low glucose", ha="center", fontsize=7, color=ORANGE)
    ax.plot([0.769, 0.750, 0.750, 0.430, 0.430], [0.64, 0.64, 0.515, 0.515, 0.49], color=ORANGE,
            lw=1.3, ls=dots, zorder=4)
    arrow(ax, (0.430, 0.500), (0.430, 0.470), color=ORANGE)

    # synapses (solid)
    arrow(ax, (0.370, 0.590), (0.370, 0.470))
    arrow(ax, (0.650, 0.590), (0.650, 0.470))
    arrow(ax, (0.330, 0.345), (0.330, 0.245))
    arrow(ax, (0.650, 0.345), (0.650, 0.245))
    # MN9 is driven by the network, not by the bitter neurons alone
    arrow(ax, (0.730, 0.17), (0.800, 0.343), rad=-0.30)

    # key
    ax.plot([0.02, 0.07], [0.235, 0.235], color=GREY, lw=1.2)
    ax.text(0.08, 0.235, "a synapse of\nthe connectome", fontsize=7, va="center", color=DARK)
    ax.plot([0.02, 0.07], [0.165, 0.165], color=BLUE, lw=1.2, ls=(0, (3, 2)))
    ax.text(0.08, 0.165, "a rule we wrote", fontsize=7, va="center", color=DARK)
    ax.plot([0.02, 0.07], [0.095, 0.095], color=ORANGE, lw=1.3, ls=dots)
    ax.text(0.08, 0.095, "an optional rule", fontsize=7, va="center", color=DARK)

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    print(f"wrote {out}")
    print("  counts read from ids/:", {k: n[k] for k in
          ["sensor_DH44_PI", "CN_glucose_pair", "sensor_Hugin_RG", "Gr43a_brain_candidate",
           "endocrine_IPC", "GRN_sugar_annot", "GRN_bitter_annot", "PER_output_MN9"]})
    return fig


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "docs" / "figures" / "fig_model.png")
    plt.close(draw(p.parse_args().out))
