"""Figure: what the model was calibrated on, and what the calibration survives.

Panel a: the published dose-response curves the bridge rests on (Arntsen et al.
    2026, Fig. 2A), read off the figures into benchmarks/literatura/valori_figure.csv.
Panel b: the model's sensitivity in four states, against the published value
    where there is one (benchmarks/calib/control_points.csv).
Panel c: the same threshold under a +/-20% change of synaptic weight
    (benchmarks/w1_summary.csv, S50 by experiments/report_w1.tables).

No simulation is run here.

    python experiments/figures/fig_calibration.py [--out docs/figures/fig_calibration.png]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "benchmarks"
sys.path.insert(0, str(ROOT / "experiments"))
from report_w1 import tables as w1_tables  # noqa: E402

EXPONENT = 0.305  # frequency ~ concentration^0.305 (QUADERNO L1)

ARNTSEN = [
    ("24h-starved females InR WT", "24 h starved", "#1f4e9c", "o", "-"),
    ("fed females InR DN", "fed, insulin receptor blocked", "#8d9db6", "D", "-"),
    ("fed females InR WT", "fed", "#6B6B6B", "s", "--"),
]
SHORT = {"fed": "fed", "fed, insulin receptor blocked": "InR blocked",
         "24 h starved": "starved"}
S50_MM = {"fed": 638, "fed, insulin receptor blocked": 230, "24 h starved": 85}


def draw(out: Path):
    lit = pd.read_csv(BENCH / "literatura" / "valori_figure.csv")
    lit = lit[(lit.source == "Arntsen2026") & (lit.figure == "2A")]
    pts = pd.read_csv(BENCH / "calib" / "control_points.csv")
    _, st = w1_tables(pd.read_csv(BENCH / "w1_summary.csv"))

    plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
                         "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titlelocation": "left", "axes.titleweight": "regular",
                         "savefig.dpi": 400, "savefig.bbox": "tight",
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    fig, axes = plt.subplots(1, 3, figsize=(6.8, 2.8), layout="constrained")

    # (a) the published curves
    ax = axes[0]
    for cond, label, colour, marker, dash in ARNTSEN:
        d = lit[lit.condition == cond].sort_values("x")
        ax.plot(d.x, d.y, dash, color=colour, lw=1.4, marker=marker, ms=3.6, label=label)
        ax.plot([S50_MM[label]], [50], marker="|", ms=9, color=colour, mew=1.6)
    ax.set_xscale("log")
    ax.set_xticks([10, 100, 1000])
    ax.set_xticklabels(["10", "100", "1000"])
    ax.set_xlim(7, 3400)
    ax.set_ylim(-6, 132)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.axhline(50, color="#CCCCCC", lw=0.8, zorder=0)
    ax.set_ylabel("flies extending the proboscis (%)")
    ax.set_xlabel("sucrose (mM)")
    ax.set_title("What the fly does")
    for cond, label, colour, marker, dash in ARNTSEN:
        d = lit[lit.condition == cond].sort_values("x")
        ax.text(1180, float(d.y.iloc[-1]), SHORT[label], color=colour, fontsize=7,
                va="center", ha="left")

    # (b) model against the published shift
    ax = axes[1]
    y = np.arange(len(pts))[::-1]
    for yi, row in zip(y, pts.itertuples()):
        ax.plot([row.target, row.model], [yi, yi], color="#CCCCCC", lw=1.4, zorder=0)
    ax.plot(pts.target, y, "o", mfc="white", mec="#6B6B6B", mew=1.4, ms=9, label="published")
    ax.plot(pts.model, y, "o", color="#1f4e9c", ms=6, label="this model")
    ax.axvline(1.0, color="#CCCCCC", lw=0.8, ls=":", zorder=0)
    ax.set_yticks(y)
    ax.set_yticklabels([c.replace(" DILP 4x", "\nDILP 4x") for c in pts.condition], fontsize=7)
    ax.set_xlim(0.45, 2.45)
    ax.set_ylim(-0.6, len(pts) - 0.3)
    ax.set_xlabel("sensitivity to sugar (fed = 1)")
    ax.set_title("What the model does")
    # boxed and away from the rows, so that its markers are not read as another data point
    ax.legend(loc="upper right", bbox_to_anchor=(1.02, 1.0), frameon=True, fancybox=False, framealpha=1,
              edgecolor="#6B6B6B", fontsize=7, numpoints=1, borderpad=0.6, handletextpad=0.3)

    # (c) the same threshold under a change of synaptic weight
    ax = axes[2]
    ax.plot(st.w, st.fed, "-", color="#6B6B6B", lw=1.4, marker="s", ms=3.6, label="fed")
    free = st[~st.lower_bound]
    cens = st[st.lower_bound]
    ax.plot(st.w, st.fasted, "-", color="#1f4e9c", lw=1.4, zorder=1)
    ax.plot(free.w, free.fasted, "o", color="#1f4e9c", ms=4, label="24 h starved")
    ax.plot(cens.w, cens.fasted, "o", mfc="white", mec="#1f4e9c", mew=1.4, ms=4,
            label="starved, below the\nlowest rate tested")
    for row in st.itertuples():
        dy = 16 if row.w > 1.15 else 7   # the last two labels would otherwise touch
        ax.text(row.w, row.fasted + dy, f"{row.ratio:.1f}\u00d7" + ("+" if row.lower_bound else ""),
                ha="center", fontsize=7, color="#1f4e9c")
    ax.set_xlabel("synaptic weight (\u00d7 calibrated)")
    ax.set_ylabel("sugar threshold S50 (Hz)")
    ax.set_title("What a 20% error does")
    ax.set_xticks([0.8, 0.9, 1.0, 1.1, 1.2])
    ax.set_xlim(0.755, 1.255)
    ax.set_ylim(0, 150)
    ax.legend(loc="upper right", frameon=False, fontsize=7, numpoints=1, handlelength=1.4)

    for ax, letter in zip(axes, "abc"):
        ax.text(-0.28, 1.12, letter, transform=ax.transAxes, fontsize=10, fontweight="bold")

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    print(f"wrote {out}")
    print("  states (model vs published):")
    for row in pts.itertuples():
        print(f"    {row.condition:28s} {row.model:4.2f}  vs {row.target:4.2f}")
    print("  fed/fasted ratio per synaptic weight:")
    for row in st.itertuples():
        print(f"    w {row.w:.1f}  fed S50 {row.fed:6.1f}  fasted {row.fasted:5.1f}"
              f"  ratio {row.ratio:.2f}{'  (lower bound)' if row.lower_bound else ''}")
    return fig


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "docs" / "figures" / "fig_calibration.png")
    plt.close(draw(p.parse_args().out))
