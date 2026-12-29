"""Figure: the Gr43a candidates on the graph, against matched random groups.

Both panels read benchmarks/gr43a/graph_null.csv: the four FlyWire CRZ01,CRZ02
cells and 300 random groups of four neurons with the same number of downstream
partners, on the simulator's graph (Shiu et al. 2024, FAFB v783, edges of at
least 5 synapses). No simulation is run here.

    python experiments/figures/fig_gr43a.py [--out docs/figures/fig_gr43a.png]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TARGETS = [("MN9", "MN9"), ("IPC", "insulin\ncells"), ("DH44", "DH44"),
           ("lNSC_CRZ", "corazonin\nl-NSC")]
BLUE, GREY = "#1f4e9c", "#6B6B6B"


def draw(out: Path):
    d = pd.read_csv(ROOT / "benchmarks" / "gr43a" / "graph_null.csv")
    cand, null = d.iloc[0], d.iloc[1:]

    plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
                         "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titlelocation": "left", "axes.titleweight": "regular",
                         "savefig.dpi": 400, "savefig.bbox": "tight",
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.0), layout="constrained")

    # (a) weighted influence, candidates against the null
    ax = axes[0]
    pos = np.concatenate([null[f"unsigned_{t}"].values for t, _ in TARGETS])
    floor = float(pos[pos > 0].min()) / 3
    rng = np.random.default_rng(0)
    for i, (t, label) in enumerate(TARGETS):
        v = null[f"unsigned_{t}"].to_numpy(float)
        jitter = i + (np.linspace(-0.3, 0.3, len(v)))[rng.permutation(len(v))]
        nz, z = v > 0, v == 0
        ax.plot(jitter[nz], v[nz], "o", ms=1.8, color=GREY, alpha=.45, mew=0)
        ax.plot(jitter[z], np.full(z.sum(), floor), "o", ms=1.8, mfc="none", mec=GREY,
                alpha=.45, mew=0.5)
        ax.plot([i], [cand[f"unsigned_{t}"]], "D", ms=6, color=BLUE, zorder=3)
        share = float((v >= cand[f"unsigned_{t}"]).mean())
        ax.text(i, 4.5e-2, f"{share:.0%}", ha="center", fontsize=7, color=BLUE)
        ax.text(i, floor / 2.4, f"{int(z.sum())}", ha="center", fontsize=7, color=GREY)
    ax.set_yscale("log")
    ax.set_ylim(floor / 6, 2.2e-1)
    ax.set_xlim(-0.55, 3.75)
    ax.set_xticks(range(len(TARGETS)), [l for _, l in TARGETS], fontsize=7)
    ax.set_ylabel("share of the target's input reached in up to\nthree steps, on edges of at least 5 synapses")
    ax.set_title("How much of the target they reach")
    ax.axhline(floor, color="#DDDDDD", lw=0.8, zorder=0)
    ax.text(3.42, floor / 1.6, "nothing\nreached", fontsize=7, color=GREY, va="center", ha="left")

    # (b) how many steps away
    ax = axes[1]
    share = [float((null[f"hops_{t}"] <= cand[f"hops_{t}"]).mean()) for t, _ in TARGETS]
    y = np.arange(len(TARGETS))[::-1]
    ax.barh(y, share, color=GREY, height=.55)
    for yi, s in zip(y, share):
        ax.text(s + 0.015, yi, f"{s:.0%}", va="center", fontsize=7, color=GREY)
    ax.set_yticks(y, [l for _, l in TARGETS], fontsize=7)
    ax.set_xlim(0, 0.68)
    ax.set_xticks([0, 0.25, 0.5], ["0", "25%", "50%"])
    ax.set_xlabel("matched random groups that are as close,\nor closer, on edges of at least 5 synapses")
    ax.set_title("How close they are")
    ax.text(0.02, 3.6, "the candidates are three steps from every target",
            fontsize=7, color=BLUE, va="top")
    ax.set_ylim(-0.6, 3.9)

    for ax, letter, dx in zip(axes, "ab", (-0.40, -0.34)):
        ax.text(dx, 1.10, letter, transform=ax.transAxes, fontsize=10, fontweight="bold")

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    print(f"wrote {out}")
    for t, label in TARGETS:
        v = null[f"unsigned_{t}"].to_numpy(float)
        print(f"  {label:16s} candidates {cand[f'unsigned_{t}']:.3e}  null median {np.median(v):.3e}"
              f"  null at or above {float((v >= cand[f'unsigned_{t}']).mean()):.3f}"
              f"  null as close {float((null[f'hops_{t}'] <= cand[f'hops_{t}']).mean()):.3f}")
    return fig


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "docs" / "figures" / "fig_gr43a.png")
    plt.close(draw(p.parse_args().out))
