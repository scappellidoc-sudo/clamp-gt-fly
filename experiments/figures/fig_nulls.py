"""Figure: no modelled sugar sensor reaches MN9 through the graph.

Panel a: the change in MN9's firing rate when each sensor group is driven from
low to high, at three sugar levels, with 95% confidence intervals and the
smallest change the run would have called real.
Panel b: the share of MN9's synaptic input each group reaches in up to three
steps, with the three positive controls that do move MN9.

Everything is read from the committed tables in benchmarks/; no simulation is
run here.

    python experiments/figures/fig_nulls.py [--out docs/figures/fig_nulls.png]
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

# |t| at which a run calls a change real; the same threshold the sweep reports use.
T_CRIT = 4.1

RUNS = [("h5_summary.csv", "h5_mn9_delta.csv"),
        ("h6_summary.csv", "h6_mn9_delta.csv"),
        ("h7_summary.csv", "h7_mn9_delta.csv")]

ARM_NAME = {"coppia": "Corazonin pair",
            "quattro": "Corazonin, DNg27 branch",
            "tutte_e_sei": "Corazonin, all six",
            "fruttosio": "Gr43a (fructose)",
            "DH44": "DH44",
            "Hugin": "Hugin",
            "tutti_i_sensori": "DH44, Hugin and corazonin together"}

ROLE_NAME = {"sensor_DH44_PI": "DH44",
             "sensor_Hugin_RG": "Hugin",
             "CN_glucose_pair": "Corazonin pair",
             "CRZ_DNg27_branch": "Corazonin, DNg27 branch",
             "Gr43a_brain_candidate": "Gr43a (fructose)",
             "GRN_sugar_annot_left": "Sugar GRNs, stimulated side",
             "GRN_sugar_annot": "Sugar GRNs, both sides",
             "GRN_bitter_annot": "Bitter GRNs"}

LEVEL_TITLE = {2500.0: "Low sugar\n2,500 Hz",
               3065.9: "Calibration point\n3,065.9 Hz",
               3750.0: "High sugar\n3,750 Hz"}

FOCAL, NULL_C, CTRL_C = "#1f4e9c", "#6B6B6B", "#b3561d"


def deltas() -> pd.DataFrame:
    """One row per arm and sugar level: the MN9 change, its standard error and
    the smallest change the run could have called real."""
    rows = []
    for summary, delta in RUNS:
        s = pd.read_csv(BENCH / summary)
        d = pd.read_csv(BENCH / delta)
        xcol = next(c for c in s.columns if c.endswith("_mm"))
        lo, hi = s[xcol].min(), s[xcol].max()
        for _, r in d.iterrows():
            arm = s[(s.arm == r.arm) & (s.input_hz == r.input_hz)]
            a, b = arm[arm[xcol] == lo], arm[arm[xcol] == hi]
            se = float(np.sqrt(a["std"].values[0] ** 2 / a["size"].values[0]
                               + b["std"].values[0] ** 2 / b["size"].values[0]))
            rows.append(dict(arm=r.arm, input_hz=float(r.input_hz), base=float(r.mn9_ref_hz),
                             delta=float(r.delta_hz), se=se, mdd=T_CRIT * se, n=int(r.n)))
    return pd.DataFrame(rows)


def reach() -> pd.DataFrame:
    r = pd.read_csv(BENCH / "h7_reach.csv")
    return r.assign(label=r.role.map(ROLE_NAME)).sort_values("fraction_thr1")


def draw(out: Path) -> None:
    e, rch = deltas(), reach()
    order = [a for a in ARM_NAME if a in set(e.arm)]
    levels = sorted(e.input_hz.unique())
    gap_lo = rch.loc[~rch.control, "fraction_thr1"].max()
    gap_hi = rch.loc[rch.control, "fraction_thr1"].min()

    plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
                         "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titlelocation": "left", "axes.titleweight": "regular",
                         "xtick.direction": "out", "ytick.direction": "out",
                         "savefig.dpi": 400, "savefig.bbox": "tight",
                         "pdf.fonttype": 42, "ps.fonttype": 42})

    fig = plt.figure(figsize=(7.0, 4.9), layout="constrained")
    gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 0.82])

    y = np.arange(len(order))[::-1]
    for i, level in enumerate(levels):
        ax = fig.add_subplot(gs[0, i])
        sub = e[e.input_hz == level].set_index("arm").loc[order]
        mdd = sub.mdd.mean()
        ax.axvspan(-mdd, mdd, color="#d8d8d8", alpha=.55, lw=0, zorder=0)
        ax.axvline(0, color="#9a9a9a", lw=.8, zorder=1)
        ax.errorbar(sub.delta.values, y, xerr=1.96 * sub.se.values, fmt="o", ms=4.2,
                    color=FOCAL, ecolor=FOCAL, elinewidth=1.1, capsize=2.2, zorder=3)
        ax.set_title(LEVEL_TITLE[level])
        ax.set_xlim(-4.4, 4.4)
        ax.set_xticks([-4, -2, 0, 2, 4])
        ax.set_ylim(-0.55, len(order) + 0.35)
        ax.set_yticks(y)
        ax.set_yticklabels([ARM_NAME[a] for a in order] if i == 0 else [])
        ax.text(0, len(order) + 0.22, f"detectable: {mdd:.1f} Hz", ha="center", va="top",
                fontsize=7, color="#6B6B6B")
        # The one interval that does not cover zero; it still does not clear the cut-off.
        worst = sub.delta.abs().idxmax()
        if level == max(levels):
            w = sub.loc[worst]
            ax.text(0.7, y[list(order).index(worst)], f"|t| = {abs(w.delta / w.se):.1f}",
                    fontsize=7, color="#6B6B6B", ha="left", va="center")
        if i == 0:
            ax.text(-0.92, 1.14, "a", transform=ax.transAxes, fontsize=10, fontweight="bold")
        if i == 1:
            ax.set_xlabel("Change in MN9 firing rate from low to high sensor drive (Hz)")

    ax = fig.add_subplot(gs[1, :])
    yb = np.arange(len(rch))
    ax.set_xscale("log")
    ax.set_xlim(5e-7, 1.3e-2)
    ax.axvspan(gap_lo, gap_hi, color="#f2e2d2", alpha=.8, lw=0, zorder=0)
    ax.grid(axis="x", color="#e6e6e6", lw=.7)
    ax.set_axisbelow(True)
    for j, (_, r) in enumerate(rch.iterrows()):
        ax.plot(r.fraction_thr1, yb[j], "o" if r.control else "s", ms=5.5,
                color=CTRL_C if r.control else NULL_C, zorder=3)
    ax.set_yticks(yb)
    ax.set_yticklabels(rch.label.values)
    ax.set_ylim(-0.7, len(rch) - 0.3)
    ax.set_xlabel("Share of MN9's total synaptic input reached in up to three steps, whole graph")
    ax.text(np.sqrt(gap_lo * gap_hi), -0.6, f"{gap_hi / gap_lo:.0f}\u00d7 window, not tested",
            ha="center", va="bottom", fontsize=7, color="#8a5a33")
    ax.plot([], [], "s", color=NULL_C, label="driven in a run; MN9 did not move")
    ax.plot([], [], "o", color=CTRL_C, label="positive control; moves MN9")
    ax.legend(loc="upper left", fontsize=7, frameon=False)
    ax.text(-0.29, 1.05, "b", transform=ax.transAxes, fontsize=10, fontweight="bold")

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)
    print(f"wrote {out.relative_to(ROOT)}")
    out_of_zero = e[(e.delta.abs() - 1.96 * e.se) > 0]
    print("intervals excluding zero:",
          [(r.arm, r.input_hz, round(r.delta, 2), round(abs(r.delta / r.se), 2))
           for _, r in out_of_zero.iterrows()] or "none")
    print(f"largest |change| {e.delta.abs().max():.2f} Hz; "
          f"detectable {e.groupby('input_hz').mdd.mean().min():.1f}-"
          f"{e.groupby('input_hz').mdd.mean().max():.1f} Hz; "
          f"untested window {gap_hi / gap_lo:.1f}-fold")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "docs" / "figures" / "fig_nulls.png")
    draw(p.parse_args().out)
