"""Fig. 5, angular condition of the lemma in Section VI for an inverse-T configuration.

The figure shows the Apollonius circles (AC) of both assignments, the capture points
B_ij at the lowest points of the ACs, and the equilibrium headings of each agent under
assignment a (solid) and assignment b (dashed). The arcs mark the angular separation
theta of each agent. The script writes figures/generated/guaranteed_loss_geometry.pdf.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Arc  # noqa: E402

from as3.configs import GUARANTEED_LOSS as C  # noqa: E402
from as3.model import apollonius, capture_point  # noqa: E402
from as3.plotting import save, use_paper_style  # noqa: E402

RED, BLUE = "#d62728", "#1f77b4"


def build_figure():
    use_paper_style()
    E = {1: C["E1"], 2: C["E2"]}
    P = {1: C["P1"], 2: C["P2"]}
    B = {(i, j): capture_point(P[j], E[i]) for i in (1, 2) for j in (1, 2)}
    fig, ax = plt.subplots(figsize=(5.6, 5.5))

    for pairs, ls in (([(1, 1), (2, 2)], "-"), ([(1, 2), (2, 1)], "--")):
        for (i, j) in pairs:
            c, r = apollonius(E[i], P[j])
            th = np.linspace(0, 2 * np.pi, 600)
            ax.plot(c[0] + r * np.cos(th), c[1] + r * np.sin(th), color="0.6", lw=1.2, ls=ls, zorder=1)

    def heading(x0, target, length, col, ls):
        u = (target - x0) / np.linalg.norm(target - x0)
        tip = x0 + length * u
        ax.plot([tip[0], target[0]], [tip[1], target[1]], color=col, alpha=0.6, lw=1.2, ls=ls, zorder=2)
        ax.annotate("", xy=tip, xytext=x0, zorder=3,
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2, mutation_scale=16))
        return u

    def arc(x0, u1, u2, rad, label, off):
        a1, a2 = np.degrees(np.arctan2(u1[1], u1[0])), np.degrees(np.arctan2(u2[1], u2[0]))
        lo, hi = sorted([a1, a2])
        ax.add_patch(Arc(x0, 2 * rad, 2 * rad, theta1=lo, theta2=hi, color="k", lw=2, zorder=4))
        mid = np.radians((lo + hi) / 2)
        ax.text(x0[0] + off * np.cos(mid), x0[1] + off * np.sin(mid), label, ha="center", va="center",
                fontsize=17, zorder=5, bbox=dict(boxstyle="square,pad=0.05", fc="white", ec="none", alpha=0.8))

    ua = heading(E[1], B[1, 1], 0.95, RED, "-")
    ub = heading(E[1], B[1, 2], 0.95, RED, "--")
    arc(E[1], ua, ub, 0.6, r"$\theta_{E_1}$", 0.95)
    ua = heading(E[2], B[2, 2], 1.05, RED, "-")
    ub = heading(E[2], B[2, 1], 1.05, RED, "--")
    arc(E[2], ua, ub, 0.6, r"$\theta_{E_2}$", 0.95)
    ua = heading(P[1], B[1, 1], 1.35, BLUE, "-")
    ub = heading(P[1], B[2, 1], 1.45, BLUE, "--")
    arc(P[1], ua, ub, 0.75, r"$\theta_{P_1}$", 1.05)
    ua = heading(P[2], B[2, 2], 1.45, BLUE, "-")
    ub = heading(P[2], B[1, 2], 1.35, BLUE, "--")
    arc(P[2], ua, ub, 0.75, r"$\theta_{P_2}$", 1.05)

    for k, b in B.items():
        ax.plot(*b, marker="*", ms=17, mfc="gold", mec="k", mew=1, zorder=6)
        right = b[0] > 2
        ax.text(b[0] + (0.1 if right else -0.1), b[1] - 0.28, rf"$B_{{{k[0]}{k[1]}}}$",
                ha="left" if right else "right", va="center", fontsize=17)
    ax.plot(*E[1], "o", ms=14, mfc=RED, mec="k", zorder=7)
    ax.text(E[1][0] + 0.2, E[1][1] + 0.05, r"$E_1$", fontsize=19, va="center")
    ax.plot(*E[2], "o", ms=14, mfc=RED, mec="k", zorder=7)
    ax.text(E[2][0] - 0.2, E[2][1] + 0.05, r"$E_2$", fontsize=19, va="center", ha="right")
    for j in (1, 2):
        ax.plot(*P[j], "o", ms=14, mfc=BLUE, mec="k", zorder=7)
        ax.text(P[j][0] + (-0.3 if j == 1 else 0.18), P[j][1] - 0.32, rf"$P_{j}$", fontsize=19, va="center")

    handles = [Line2D([], [], ls="", marker="o", ms=9, mfc=RED, mec="k", label=r"$\mathrm{Evader}$"),
               Line2D([], [], ls="", marker="o", ms=9, mfc=BLUE, mec="k", label=r"$\mathrm{Pursuer}$"),
               Line2D([], [], ls="", marker="*", ms=12, mfc="gold", mec="k", label=r"$B_{ij}$"),
               Line2D([], [], color="0.6", lw=1.5, ls="-", label=r"$\mathrm{AC\ under}\ a$"),
               Line2D([], [], color="0.6", lw=1.5, ls="--", label=r"$\mathrm{AC\ under}\ b$")]
    ax.legend(handles=handles, loc="upper right", frameon=True, framealpha=0.95, edgecolor="0.8",
              handlelength=1.3, handletextpad=0.4, borderpad=0.35, labelspacing=0.25, fontsize=13)
    ax.set_xlim(-1, 5)
    ax.set_ylim(-1, 5)
    ax.set_aspect("equal")
    ax.set_xticks(range(0, 6))
    ax.set_yticks(range(-1, 6))
    ax.tick_params(labelsize=15)
    ax.set_xlabel(r"$x$", fontsize=17)
    ax.set_ylabel(r"$y$", fontsize=17)
    ax.grid(True, color="0.9", lw=0.6)
    return fig


def main():
    print("wrote", save(build_figure(), "guaranteed_loss_geometry"))


if __name__ == "__main__":
    main()
