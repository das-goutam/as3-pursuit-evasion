"""Fig. 4, local classification of AS3 and the normal rates of Delta_S.

The figure uses the same projection as Fig. 2. The background shows the rate of Delta_S
under the joint assignment-following closed loop, which is L_{f_a}V_b / gamma in D_a
(Delta_S < 0) and -L_{f_b}V_a / gamma in D_b (Delta_S > 0), computed from the closed
form in the supplementary material. AS3 is colored by its local type. Near AS3, the red
and blue arrows show the direction of the normal components of f_a and f_b, and the
cyan arrows show the direction of the Filippov sliding velocity of E2 along AS3.
The script writes figures/generated/as3_flowfield.pdf.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from as3.configs import PROJECTION  # noqa: E402
from as3.lie import as3_type, lie_derivatives_xy, sliding_fraction  # noqa: E402
from as3.model import GAMMA, NU, assignment_headings, delta_s_grid  # noqa: E402
from as3.plotting import save, use_paper_style  # noqa: E402

TYPE_COLORS = {"transition": "#2ca02c", "divergence": "#ff7f0e", "attraction": "#9467bd"}
FA_COLOR, FB_COLOR, SL_COLOR = "#e41a1c", "#1f3fd6", "#00c8d6"
AGENT_BOX = dict(boxstyle="round,pad=0.2", fc="white", ec="0.3", lw=0.5)


def rate_field(X, Y, E1, P1, P2):
    """Rate of Delta_S under the closed loop on a grid of E2 positions."""
    E2 = np.stack([X, Y], -1)
    La, Lb = lie_derivatives_xy(E1, E2, P1, P2)
    D = delta_s_grid(X, Y, E1, P1, P2)
    return np.where(D < 0, La / GAMMA, -Lb / GAMMA), D


def resample(seg, spacing):
    """Points along a polyline at a fixed arc-length spacing."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(seg, axis=0), axis=1))])
    targets = np.arange(spacing / 2, s[-1], spacing)
    return np.stack([np.interp(targets, s, seg[:, 0]), np.interp(targets, s, seg[:, 1])], 1)


def arrow(ax, tail, head, color):
    ax.annotate("", xy=head, xytext=tail, zorder=6,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.3, mutation_scale=8,
                                shrinkA=0, shrinkB=0))


def build_figure(vlim=1.5):
    """Draw the figure, where vlim is the color limit and larger rates are clipped."""
    use_paper_style(10.5)
    P1, P2, E1 = PROJECTION["P1"], PROJECTION["P2"], PROJECTION["E1"]
    xlim, ylim = (-2, 6), (-2, 7)
    X, Y = np.meshgrid(np.linspace(*xlim, 401), np.linspace(*ylim, 451))
    R, D = rate_field(X, Y, E1, P1, P2)

    fig, ax = plt.subplots(figsize=(4.2, 4.0))
    cf = ax.contourf(X, Y, np.clip(R, -vlim, vlim), levels=np.linspace(-vlim, vlim, 25),
                     cmap="RdBu", alpha=0.6, extend="both")
    ax.contour(X, Y, D, levels=[-4, -3, -2, -1, 1, 2], colors="0.55", linewidths=0.5)

    # AS3 curve colored by local type
    zero = ax.contour(X, Y, D, levels=[0], colors="none")
    segments = [s for s in zero.allsegs[0] if len(s) > 2]
    for seg in segments:
        La, Lb = lie_derivatives_xy(E1, seg, P1, P2)
        kinds = [as3_type(a, b) for a, b in zip(La, Lb)]
        lines = np.stack([seg[:-1], seg[1:]], 1)
        ax.add_collection(LineCollection(lines, colors=[TYPE_COLORS[k] for k in kinds[:-1]],
                                         linewidths=2.6, zorder=5))

    # normal and sliding arrows at evenly spaced points of AS3
    L = 0.32
    for seg in segments:
        for p in resample(seg, 0.42):
            if not (xlim[0] + 0.2 < p[0] < xlim[1] - 0.2 and ylim[0] + 0.15 < p[1] < ylim[1] - 0.25):
                continue
            n = (p - P2) / np.linalg.norm(p - P2) - (p - P1) / np.linalg.norm(p - P1)
            n /= np.linalg.norm(n)                       # grad of Delta_S in x_E2, toward D_b
            La, Lb = lie_derivatives_xy(E1, p, P1, P2)
            ra, rb = La / GAMMA, -Lb / GAMMA             # rates of Delta_S under f_a and f_b
            off = 0.04
            if ra > 0:                                   # f_a on the D_a side, toward AS3
                arrow(ax, p - (L + off) * n, p - off * n, FA_COLOR)
            else:
                arrow(ax, p - off * n, p - (L + off) * n, FA_COLOR)
            if rb < 0:                                   # f_b on the D_b side, toward AS3
                arrow(ax, p + (L + off) * n, p + off * n, FB_COLOR)
            else:
                arrow(ax, p + off * n, p + (L + off) * n, FB_COLOR)
            if as3_type(La, Lb) == "attraction":
                lam = sliding_fraction(La, Lb)
                va = assignment_headings(E1, p, P1, P2, "a")[1]
                vb = assignment_headings(E1, p, P1, P2, "b")[1]
                v = NU * (lam * va + (1 - lam) * vb)
                t = np.array([-n[1], n[0]])
                t *= np.sign(v @ t)
                arrow(ax, p, p + 0.8 * L * t, SL_COLOR)

    ax.plot(*P1, "o", ms=8, mfc="#3b7dc4", mec="k", zorder=7)
    ax.plot(*P2, "o", ms=8, mfc="#20456e", mec="k", zorder=7)
    ax.plot(*E1, "s", ms=7.5, mfc="#d62728", mec="k", zorder=7)
    ax.text(P1[0] - 0.15, P1[1] - 0.42, r"$P_1$", ha="right", va="center", bbox=AGENT_BOX, zorder=8)
    ax.text(P2[0] + 0.15, P2[1] - 0.42, r"$P_2$", ha="left", va="center", bbox=AGENT_BOX, zorder=8)
    ax.text(E1[0] + 0.25, E1[1] + 0.1, r"$E_1$", ha="left", va="center", bbox=AGENT_BOX, zorder=8)
    ax.text(-0.8, 2.3, r"$\mathcal{D}_b$", fontsize=17, color="0.45", ha="center")
    ax.text(3.7, 2.3, r"$\mathcal{D}_a$", fontsize=17, color="0.45", ha="center")

    info = "\n".join([rf"$P_1 = [{{{P1[0]:.1f}}},\, {{{P1[1]:.1f}}}]^\top$",
                      rf"$P_2 = [{{{P2[0]:.1f}}},\, {{{P2[1]:.1f}}}]^\top$",
                      rf"$E_1 = [{{{E1[0]:.1f}}},\, {{{E1[1]:.1f}}}]^\top$"])
    ax.text(0.025, 0.975, info, transform=ax.transAxes, va="top", ha="left", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.6", lw=0.5, alpha=0.9))
    handles = [Line2D([], [], color=TYPE_COLORS["transition"], lw=2.5, label="Transition"),
               Line2D([], [], color=TYPE_COLORS["divergence"], lw=2.5, label="Divergence"),
               Line2D([], [], color=TYPE_COLORS["attraction"], lw=2.5, label="Attraction"),
               Line2D([], [], color=FA_COLOR, lw=1.3, marker=">", ms=5, label=r"$f_a$ normal"),
               Line2D([], [], color=FB_COLOR, lw=1.3, marker=">", ms=5, label=r"$f_b$ normal"),
               Line2D([], [], color=SL_COLOR, lw=1.3, marker=">", ms=5, label=r"Sliding $f_{\mathrm{sl}}$")]
    ax.legend(handles=handles, loc="upper right", fontsize=9, title="AS3 type and flow",
              title_fontsize=9, framealpha=0.92, edgecolor="0.6", handlelength=1.6,
              labelspacing=0.25, borderpad=0.4)
    cb = fig.colorbar(cf, ax=ax, fraction=0.05, pad=0.03)
    cb.set_label(r"$\dot{\Delta}_S$")
    cb.set_ticks(np.linspace(-vlim, vlim, 5))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$y$")
    return fig, vlim


def main():
    fig, vlim = build_figure()
    print("wrote", save(fig, "as3_flowfield"))


if __name__ == "__main__":
    main()
