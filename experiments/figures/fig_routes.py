"""Figure: which route carries hunger to the motor neuron.

Panels a and b: MN9 against hunger, by arm, read from the committed report
    benchmarks/x1s_report.md (experiment X1s, soft stimulus: the sugar neurons
    fire at 65 Hz, the bitter ones are silent or at 50 Hz; the sections are
    named by the Poisson lambdas, 3148.5 and 2598.8). X1s repeats X1b, which used
    Shiu's original stimulus, under which the driven neurons cannot be
    inhibited. Arm A is the control, B lets hunger act only through the synapses of the connectome, C only through the
    modulatory rules we wrote, E through both.
Panel c: the bitter threshold B50 under the sweet gain g and the GABA brake gb,
    computed from benchmarks/m2c_summary.csv with the same crossing function
    the M2c report uses.

No simulation is run here.

    python experiments/figures/fig_routes.py [--out docs/figures/fig_routes.png]
"""
from __future__ import annotations

import argparse
import re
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
from report_m1 import _cross  # noqa: E402

HUNGER = [0.0, 0.25, 0.5, 0.75, 1.0]
ARMS = [
    ("C_neuromod", "the rules we wrote", "#1f4e9c", "o", "-"),
    ("E_rete_e_neuromod", "both together", "#8d9db6", "D", "-"),
    ("B_rete", "the synapses alone", "#6B6B6B", "s", "--"),
]
CELL = re.compile(r"^\s*(-?[\d.]+)\s*±\s*([\d.]+)\s*$")


def read_x1s(section: str) -> pd.DataFrame:
    """Rows of one section of the X1s report: arm, hunger, mean, sd."""
    text = (BENCH / "x1s_report.md").read_text().split("\n## ")
    block = [t for t in text if t.startswith(section)]
    if not block:
        raise SystemExit(f"section not found in x1s_report.md: {section}")
    rows = []
    for line in block[0].splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] in ("Arm", "---"):
            continue
        for h, cell in zip(HUNGER, cells[1:6]):
            m = CELL.match(cell)
            if m:
                rows.append(dict(arm=cells[0], hunger=h, mean=float(m.group(1)), sd=float(m.group(2))))
    return pd.DataFrame(rows)


def b50_table() -> pd.DataFrame:
    s = pd.read_csv(BENCH / "m2c_summary.csv")
    rows = []
    for (g, gb), q in s.groupby(["g", "gb"]):
        q = q.sort_values("bitter_grn")
        top = float(q[q.bitter_grn == 0].mn9.iloc[0])
        rows.append(dict(g=g, gb=gb, b50=float(_cross(q.bitter_grn, q.mn9, top / 2, rising=False))))
    r = pd.DataFrame(rows)
    ref = float(r[(r.g == 0) & (r.gb == 0)].b50.iloc[0])
    r["shift"] = r.b50 / ref
    return r


def _arm_panel(ax, d: pd.DataFrame, title: str) -> None:
    n = 30  # trials per condition, stated in the report's header
    for arm, label, colour, marker, dash in ARMS:
        q = d[d.arm == arm].sort_values("hunger")
        if q.empty:
            continue
        ci = 1.96 * q.sd / np.sqrt(n)
        ax.fill_between(q.hunger, q["mean"] - ci, q["mean"] + ci, color=colour, alpha=.18, lw=0)
        ax.plot(q.hunger, q["mean"], dash, color=colour, lw=1.4, marker=marker, ms=3.6, label=label)
    ctl = d[d.arm == "A_controllo"]
    if not ctl.empty:
        ax.axhline(float(ctl["mean"].iloc[0]), color="#CCCCCC", lw=0.8, ls=":", zorder=0)
    ax.set_xlabel("hunger")
    ax.set_xticks([0, 0.5, 1])
    ax.set_xticklabels(["fed", "0.5", "starved"])
    ax.set_title(title)


def draw(out: Path):
    a = read_x1s("Sugar 3148.5 Hz, bitter 0 Hz")
    b = read_x1s("Sugar 3148.5 Hz, bitter 2598.8 Hz")
    r = b50_table()

    plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
                         "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titlelocation": "left", "axes.titleweight": "regular",
                         "savefig.dpi": 400, "savefig.bbox": "tight",
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    fig, axes = plt.subplots(1, 3, figsize=(6.9, 2.8), layout="constrained")

    _arm_panel(axes[0], a, "Sugar alone")
    axes[0].set_ylabel("MN9 firing rate (Hz)")
    axes[0].set_ylim(0, 78)
    axes[0].legend(loc="lower right", frameon=False, fontsize=7, handlelength=1.8)
    _arm_panel(axes[1], b, "Sugar against bitter")
    axes[1].set_ylim(0, 78)
    axes[1].set_yticklabels([])   # same limits as panel a: label the axis once

    ax = axes[2]
    piv = r.pivot(index="g", columns="gb", values="shift").sort_index(ascending=False)
    im = ax.imshow(piv.values, cmap="Blues", vmin=1.0, vmax=3.4, aspect="auto")
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v = piv.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if v > 2.4 else "#222222")
    ax.set_xticks(range(piv.shape[1]), [f"{c:g}" for c in piv.columns])
    ax.set_yticks(range(piv.shape[0]), [f"{i:g}" for i in piv.index])
    ax.set_xlabel("GABA brake gb")
    ax.set_ylabel("sweet gain g")
    ax.set_title("Bitter threshold, \u00d7 the fed fly's")
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.colorbar(im, ax=ax, fraction=0.045, pad=0.03).set_label("B50 shift (\u00d7)", fontsize=7)

    for ax, letter in zip(axes, "abc"):
        ax.text(-0.26, 1.12, letter, transform=ax.transAxes, fontsize=10, fontweight="bold")

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    print(f"wrote {out}")
    for name, d in (("sugar alone", a), ("sugar against bitter", b)):
        print(f"  {name}:")
        for arm, label, *_ in ARMS:
            q = d[d.arm == arm].sort_values("hunger")
            if len(q) > 1:
                print(f"    {label:22s} fed {q['mean'].iloc[0]:5.1f} Hz -> starved {q['mean'].iloc[-1]:5.1f} Hz"
                      f"  ({q['mean'].iloc[-1] - q['mean'].iloc[0]:+5.1f})")
    print("  both routes minus the rules alone, by hunger level (sugar alone):")
    c = a[a.arm == "C_neuromod"].set_index("hunger")
    e = a[a.arm == "E_rete_e_neuromod"].set_index("hunger")
    for h in HUNGER:
        if h in c.index and h in e.index:
            se = float(np.sqrt(c.loc[h, "sd"]**2/30 + e.loc[h, "sd"]**2/30))
            d = float(e.loc[h, "mean"] - c.loc[h, "mean"])
            print(f"    hunger {h:4.2f}  {d:+5.1f} Hz   t = {d/se:+5.2f}")
    print("  B50 shift, g x gb:")
    print("   ", r.pivot(index="g", columns="gb", values="shift").round(2).to_dict("index"))
    return fig


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "docs" / "figures" / "fig_routes.png")
    plt.close(draw(p.parse_args().out))
