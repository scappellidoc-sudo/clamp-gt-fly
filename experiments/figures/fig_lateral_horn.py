"""Figure: the Gr43a candidates and the lateral horn, in projection and in 3D.

Reads three tables in benchmarks/gr43a/, written from the FlyWire v783 skeletons
(Schlegel et al. 2024, Zenodo 10877326, sk_lod1_783_healed_ds2.parquet); nothing
is downloaded here:

- lh_candidate_skeletons.csv: the four CRZ01,CRZ02 cells (nodes in um).
- lh_hull_vertices.csv: the lateral horn of each side, approximated by the skeleton
  nodes of the 514 LHLN cells (lateral-horn local neurons) within the 80th or 95th
  percentile distance of their median; stored as the vertices of the 3D convex hull.
- lh_lhln_sample.csv: one LHLN node in 40, for the grey background.

The share of each candidate's cable inside the 3D hulls is recomputed here and
printed. The panel itself is a frontal projection, so the outlines are projected
volumes and a branch drawn over one can lie in front of or behind it.

    python experiments/figures/fig_lateral_horn.py [--out docs/figures/fig_lateral_horn.png]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from scipy.spatial import ConvexHull, Delaunay

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "benchmarks" / "gr43a"
COLORS = {"left": "#1f4e9c", "right": "#c2591a"}
GREY, LIGHT = "#6B6B6B", "#BBBBBB"


def cable_inside(sk: pd.DataFrame, hulls: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for rid, g in sk.groupby("root_id"):
        idx = pd.Series(np.arange(len(g)), index=g.node_id.values)
        par = idx.reindex(g.parent_id.values).to_numpy()
        xyz = g[["x", "y", "z"]].to_numpy()
        length = np.zeros(len(g))
        ok = ~np.isnan(par)
        length[ok] = np.linalg.norm(xyz[ok] - xyz[par[ok].astype(int)], axis=1)
        side = g.side.iloc[0]
        row = {"root_id": rid, "side": side, "cable_um": length.sum()}
        for pct in (80, 95):
            v = hulls[(hulls.side == side) & (hulls.pct == pct)][["x", "y", "z"]].to_numpy()
            inside = Delaunay(v).find_simplex(xyz) >= 0
            row[f"inside_{pct}_um"] = length[inside].sum()
            row[f"share_{pct}"] = length[inside].sum() / length.sum()
        rows.append(row)
    return pd.DataFrame(rows)


def draw(out: Path):
    sk = pd.read_csv(DATA / "lh_candidate_skeletons.csv")
    hulls = pd.read_csv(DATA / "lh_hull_vertices.csv")
    bg = pd.read_csv(DATA / "lh_lhln_sample.csv")

    res = cable_inside(sk, hulls)
    print(res.round(4).to_string(index=False))
    top = res.share_95.max()

    plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
                         "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titlelocation": "left", "axes.titleweight": "regular",
                         "savefig.dpi": 400, "savefig.bbox": "tight",
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.2, 3.7))

    for side in ("left", "right"):
        b = bg[bg.side == side]
        ax.scatter(b.x, b.y, s=0.3, color=LIGHT, lw=0, zorder=0)
        for pct, ls in ((80, "-"), (95, "--")):
            v = hulls[(hulls.side == side) & (hulls.pct == pct)][["x", "y"]].to_numpy()
            h = ConvexHull(v)
            ring = np.r_[h.vertices, h.vertices[0]]
            ax.plot(v[ring, 0], v[ring, 1], color=GREY, lw=0.8, ls=ls, zorder=1)
        c = b[["x", "y"]].median().to_numpy()
        ax.text(c[0], c[1] + 62, f"lateral horn ({side})", ha="center", va="top",
                fontsize=8, color=GREY)

    for rid, g in sk.groupby("root_id"):
        idx = pd.Series(np.arange(len(g)), index=g.node_id.values)
        par = idx.reindex(g.parent_id.values).to_numpy()
        xy = g[["x", "y"]].to_numpy()
        ok = ~np.isnan(par)
        segs = np.stack([xy[ok], xy[par[ok].astype(int)]], axis=1)
        ax.add_collection(LineCollection(segs, colors=COLORS[g.side.iloc[0]],
                                         linewidths=0.5, alpha=0.8, zorder=2))

    ax.plot([], [], color=COLORS["left"], label="CRZ01/02, left (n = 2)")
    ax.plot([], [], color=COLORS["right"], label="CRZ01/02, right (n = 2)")
    ax.plot([], [], color=GREY, lw=0.8, label="LH core (80% of LHLN cable), projected outline")
    ax.plot([], [], color=GREY, lw=0.8, ls="--", label="LH (95% of LHLN cable), projected outline")
    ax.set_aspect("equal")
    ax.set_xlim(295, 760)
    ax.set_ylim(80, 235)
    ax.invert_yaxis()
    ax.set_xlabel("FlyWire x (µm)")
    ax.set_ylabel("FlyWire y (µm)")
    ax.set_title("Frontal projection: the Gr43a candidates overlap the lateral horn.\n"
                 f"In 3D they skirt it: at most {top:.1%} of a cell's cable lies inside.")
    ax.legend(loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.22), frameon=False)

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)
    print("saved", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "figures" / "fig_lateral_horn.png")
    draw(ap.parse_args().out)
