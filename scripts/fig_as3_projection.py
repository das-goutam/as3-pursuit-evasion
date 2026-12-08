"""Fig. 2, projection of AS3 onto the (x_E2, y_E2) plane.

The background shows Delta_S = d11 + d22 - d12 - d21 with P1, P2 and E1 fixed.
Assignment b gives the larger value where Delta_S > 0 (red), and assignment a gives the
larger value where Delta_S < 0 (blue). The thick curve is AS3, i.e., Delta_S = 0.
The script writes figures/generated/as3_config1.pdf.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from as3.configs import PROJECTION  # noqa: E402
from as3.model import delta_s_grid  # noqa: E402
from as3.plotting import drop_hidden_labels, save, use_paper_style  # noqa: E402

AGENT_BOX = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.75)


def build_figure():
    use_paper_style(11)
    P1, P2, E1 = PROJECTION["P1"], PROJECTION["P2"], PROJECTION["E1"]
    X, Y = np.meshgrid(np.linspace(-2, 6, 401), np.linspace(-2, 7, 451))
    D = delta_s_grid(X, Y, E1, P1, P2)

    fig, ax = plt.subplots(figsize=(4.0, 4.55))
    cmap = LinearSegmentedColormap.from_list("as3", [(0.25, 0.46, 0.83), (1, 1, 1), (0.88, 0.42, 0.40)])
    lo, hi = -4.0, 3.0
    ax.contourf(X, Y, np.clip(D, lo, hi), levels=np.linspace(lo, hi, 57), cmap=cmap,
                norm=TwoSlopeNorm(vmin=lo, vcenter=0, vmax=hi))
    levels = [v for v in np.arange(-3, 2.51, 0.5) if abs(v) > 1e-9]
    cs = ax.contour(X, Y, D, levels=levels, colors="k", linewidths=0.4, linestyles="solid")
    # one label per level, alternating between two heights so that labels do not crowd
    spots = []
    for k, segs in enumerate(cs.allsegs):
        target = (3.2, 0.8)[k % 2]
        pts = [s[(s[:, 0] > -1.6) & (s[:, 0] < 5.6) & (s[:, 1] > -1.5) & (s[:, 1] < 5.3)] for s in segs]
        pts = np.vstack([p for p in pts if len(p)] or [np.empty((0, 2))])
        if len(pts):
            spots.append(tuple(pts[np.argmin(np.abs(pts[:, 1] - target))]))
    labels = ax.clabel(cs, fmt=lambda v: rf"${v:g}$", fontsize=8.5, inline_spacing=2, manual=spots)
    ax.contour(X, Y, D, levels=[0], colors="k", linewidths=2.0)

    ax.plot(*P1, "o", ms=9, mfc=(0.12, 0.30, 0.68), mec="k", zorder=5)
    ax.plot(*P2, "o", ms=9, mfc=(0.12, 0.30, 0.68), mec="k", zorder=5)
    ax.plot(*E1, "s", ms=8, mfc=(0.88, 0.22, 0.20), mec="k", zorder=5)
    ax.text(P1[0] - 0.15, P1[1] - 0.45, r"$P_1$", ha="right", va="center", bbox=AGENT_BOX)
    ax.text(P2[0] + 0.2, P2[1] - 0.45, r"$P_2$", ha="left", va="center", bbox=AGENT_BOX)
    ax.text(E1[0] + 0.25, E1[1] + 0.35, r"$E_1$", ha="left", va="center", bbox=AGENT_BOX)

    info = "\n".join([rf"$P_1 = [{{{P1[0]:.1f}}},\, {{{P1[1]:.1f}}}]^\top$",
                      rf"$P_2 = [{{{P2[0]:.1f}}},\, {{{P2[1]:.1f}}}]^\top$",
                      rf"$E_1 = [{{{E1[0]:.1f}}},\, {{{E1[1]:.1f}}}]^\top$"])
    box = ax.text(0.03, 0.975, info, transform=ax.transAxes, va="top", ha="left", fontsize=9.5, zorder=10,
            bbox=dict(boxstyle="square,pad=0.3", fc="white", ec="0.3", lw=0.6))
    leg = ax.legend(handles=[Line2D([], [], color="k", lw=2.0, label=r"AS3 ($\Delta_S = 0$)")],
                    loc="upper right", fontsize=9.5, framealpha=1, edgecolor="0.3", fancybox=False)
    leg.set_zorder(10)
    ax.set_xlim(-2, 6)
    ax.set_ylim(-2, 7)
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$y$")
    drop_hidden_labels(fig, ax, labels, [box, leg])
    return fig


def main():
    print("wrote", save(build_figure(), "as3_config1"))


if __name__ == "__main__":
    main()
