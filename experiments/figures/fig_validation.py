"""Figure: the engine matches Brian2, and what the absolute rates depend on.

Panel a: this engine against Shiu et al.'s original Brian2 code, same stimulus.
Panel b: the synaptic weight at 0.8, 1.0 and 1.2 of its calibrated value.
Panel c: which sweet gustatory neurons are stimulated.

All three read benchmarks/t0_summary.csv, written by the T0 hardening sweep;
no simulation is run here.

    python experiments/figures/fig_validation.py [--out docs/figures/fig_validation.png]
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
BENCH = ROOT / "benchmarks"

PANELS = [
    ("a", "Engine against Brian2",
     [("base", "this engine", "#1f4e9c", "-", "o"),
      ("brian2", "Shiu et al., Brian2", "#6B6B6B", "--", "s")]),
    ("b", "Synaptic weight",
     [("w120", "+20%", "#8d9db6", "-", "^"),
      ("base", "calibrated", "#1f4e9c", "-", "o"),
      ("w080", "\u221220%", "#6B6B6B", "-", "v")]),
    ("c", "Which sweet neurons are driven",
     [("annot_left", "annotated, left", "#1f4e9c", "-", "o"),
      ("annot_both", "annotated, both sides", "#8d9db6", "-", "D"),
      ("base", "Shiu's list (left)", "#6B6B6B", "--", "s"),
      ("annot_right", "annotated, right", "#b3561d", "-", "v")]),
]


def two_sided(t0: pd.DataFrame, variant: str) -> pd.DataFrame:
    """MN9 as the mean of its two sides, with a 95% interval for that mean."""
    v = t0[t0.variant == variant]
    out = []
    for hz, g in v.groupby("input_hz"):
        g = g.set_index("neuron")
        m = g.loc[["MN9_L", "MN9_R"], "rate_mean"].mean()
        se = float(np.sqrt((g.loc["MN9_L", "rate_sd"] ** 2 / g.loc["MN9_L", "n"]
                            + g.loc["MN9_R", "rate_sd"] ** 2 / g.loc["MN9_R", "n"]))) / 2
        out.append(dict(input_hz=float(hz), mean=float(m), ci=1.96 * se))
    return pd.DataFrame(out).sort_values("input_hz")


def draw(out: Path):
    t0 = pd.read_csv(BENCH / "t0_summary.csv")

    plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
                         "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titlelocation": "left", "axes.titleweight": "regular",
                         "xtick.direction": "out", "ytick.direction": "out",
                         "savefig.dpi": 400, "savefig.bbox": "tight",
                         "pdf.fonttype": 42, "ps.fonttype": 42})

    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.7), sharey=True, layout="constrained")
    for ax, (letter, title, series) in zip(axes, PANELS):
        for variant, label, colour, dash, marker in series:
            d = two_sided(t0, variant)
            ax.fill_between(d.input_hz, d["mean"] - d.ci, d["mean"] + d.ci,
                            color=colour, alpha=.18, lw=0)
            ax.plot(d.input_hz, d["mean"], dash, color=colour, lw=1.4,
                    marker=marker, ms=3.6, label=label)
        ax.set_title(title)
        ax.set_xlim(-8, 208)
        ax.set_xticks([0, 50, 100, 150, 200])
        ax.set_yticks([0, 20, 40, 60, 80])
        ax.set_ylim(-4, 108)   # headroom so that no key sits on a curve
        ax.legend(loc="upper left", frameon=False, fontsize=7, handlelength=1.8)
        ax.text(-0.10 if letter != "a" else -0.30, 1.10, letter, transform=ax.transAxes,
                fontsize=10, fontweight="bold")
    axes[0].set_ylabel("MN9 firing rate (Hz)")
    axes[1].set_xlabel("Drive to the stimulated sugar neurons (Hz)")

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    print(f"wrote {out.relative_to(ROOT)}")
    for v in ["base", "brian2", "w080", "w120", "annot_right"]:
        d = two_sided(t0, v).set_index("input_hz")
        print(f"  {v:12s} MN9 at 50 Hz {d.loc[50.0,'mean']:5.1f}   at 100 Hz {d.loc[100.0,'mean']:5.1f}")
    return fig


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "docs" / "figures" / "fig_validation.png")
    plt.close(draw(p.parse_args().out))
