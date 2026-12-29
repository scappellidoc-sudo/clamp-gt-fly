import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, navis, flybrains, numpy as np

n = navis.read_swc("cb4202_jrc2018f.swc", units="1 micrometer"); n.name = "CB4202"
tpl = flybrains.JRC2018F
V = tpl.mesh.vertices
MID = (V[:, 0].min() + V[:, 0].max()) / 2

panels = [("Frontal (anterior view)", "xy", True), ("Ventral (from below)", "xz", False),
          ("Lateral (right side)", "zy", True)]
fig, axes = plt.subplots(1, 3, figsize=(16, 6), dpi=200)
for ax, (title, view, flip_y) in zip(axes, panels):
    navis.plot2d([tpl], method="2d", view=view, ax=ax, color=(0.72, 0.72, 0.76), alpha=0.12, linewidth=0.4)
    navis.plot2d([n], method="2d", view=view, ax=ax, color=(0.80, 0.12, 0.22), linewidth=0.5, alpha=0.95)
    if view in ("xy", "xz"):
        ax.axvline(MID, color="0.45", lw=0.7, ls=(0, (4, 4)), zorder=0)
    if flip_y and ax.get_ylim()[0] < ax.get_ylim()[1]:
        ax.invert_yaxis()
    ax.set_title(title, fontsize=11); ax.set_axis_off(); ax.set_aspect("equal")

# 50 um scale bar on the first panel
ax = axes[0]; x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
xa = x0 + 0.06 * (x1 - x0); ya = y0 + 0.06 * (y1 - y0)
ax.plot([xa, xa + 50], [ya, ya], color="0.2", lw=2)
ax.text(xa + 25, ya, "50 µm", ha="center", va="bottom", fontsize=9, color="0.2")

fig.suptitle("CB4202 in JRC2018F — FlyWire FAFB v783, root 720575940621875821\n"
             "dashed line: brain midline. 36,134 nodes, 19.1 mm of cable.", fontsize=11)
fig.tight_layout(); fig.savefig("cb4202_jrc2018f.png", bbox_inches="tight", facecolor="white")
print("ok")
