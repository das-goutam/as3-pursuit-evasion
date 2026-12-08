"""Fig. 8, trajectories under the IAS from an initial state on AS3.

The initial state E1 = [2, 3], E2 = [2, 5], P1 = [0, 0], P2 = [4, 0] lies on
attraction-type AS3. The joint assignment-following closed loop is integrated with the
forward Euler method (dt = 2e-4) until the first capture, and the remaining pair then
moves straight to its one-versus-one capture point. The insets magnify short segments,
where the assignment switches every other step. The script writes
data/ias_trajectory.npz and figures/generated/2v2_ias_as3.pdf.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from as3.closed_loop import ias_closed_loop  # noqa: E402
from as3.configs import sweep_state  # noqa: E402
from as3.model import apollonius, assignment_headings, value_a, value_b  # noqa: E402
from as3.plotting import (E1_COLOR, E2_COLOR, P1_COLOR, P2_COLOR, data_path, save,  # noqa: E402
                          use_paper_style)

DT = 2e-4
A_COLOR, B_COLOR = (0.55, 0.75, 0.95), (0.96, 0.62, 0.58)


def simulate():
    E1, E2, P1, P2 = sweep_state(2.0)
    payoff, tr = ias_closed_loop(E1, E2, P1, P2, dt=DT, record=True)
    i, j = tr["captured_pair"]
    other_e, other_p = ("E2" if i == 1 else "E1"), ("P1" if j == 2 else "P2")
    B = tr["capture_point_phase2"]
    s = np.linspace(0, 1, 100)[:, None]
    tr["phase2_" + other_e] = tr[other_e][-1] + s * (B - tr[other_e][-1])
    tr["phase2_" + other_p] = tr[other_p][-1] + s * (B - tr[other_p][-1])
    np.savez(data_path("ias_trajectory.npz"), **tr)
    return tr


def full_path(tr, name):
    key = "phase2_" + name
    return np.vstack([tr[name], tr[key]]) if key in tr else tr[name]


def add_inset(ax, path, center, box, color):
    """Magnify about 14 steps of a path around the point nearest to center."""
    k = int(np.argmin(np.linalg.norm(path - center, axis=1)))
    seg = path[max(k - 7, 0):k + 8]
    ins = ax.inset_axes(box, transform=ax.transData)
    ins.plot(seg[:, 0], seg[:, 1], color=color, lw=1.0)
    lo, hi = seg.min(0), seg.max(0)
    pad = 0.15 * (hi - lo) + 1e-12
    ins.set_xlim(lo[0] - pad[0], hi[0] + pad[0])
    ins.set_ylim(lo[1] - pad[1], hi[1] + pad[1])
    ins.set_xticklabels([])
    ins.set_yticklabels([])
    ins.tick_params(length=0)
    ins.grid(True, color="0.85", lw=0.4)
    p = path[k]
    ax.plot(*p, "s", ms=5, mfc="white", mec="k", mew=0.7, zorder=8)
    corners = np.array([[box[0], box[1]], [box[0] + box[2], box[1]],
                        [box[0], box[1] + box[3]], [box[0] + box[2], box[1] + box[3]]])
    c = corners[np.argmin(np.linalg.norm(corners - p, axis=1))]
    ax.plot([p[0], c[0]], [p[1], c[1]], color="k", lw=0.5, zorder=7)


def build_figure(tr):
    use_paper_style(10)
    E1, E2, P1, P2 = sweep_state(2.0)
    fig, ax = plt.subplots(figsize=(3.2, 3.8))
    th = np.linspace(0, 2 * np.pi, 600)
    for (Ei, Pj), col, ls in (((E1, P1), A_COLOR, "-"), ((E2, P2), A_COLOR, "-"),
                              ((E1, P2), B_COLOR, "--"), ((E2, P1), B_COLOR, "--")):
        c, r = apollonius(Ei, Pj)
        ax.plot(c[0] + r * np.cos(th), c[1] + r * np.sin(th), color=col, lw=0.8, ls=ls, zorder=1)

    names = ("P1", "P2", "E1", "E2")
    colors = dict(P1=P1_COLOR, P2=P2_COLOR, E1=E1_COLOR, E2=E2_COLOR)
    labels = dict(P1=r"$P_1$ trajectory", P2=r"$P_2$ trajectory",
                  E1=r"$E_1$ trajectory", E2=r"$E_2$ trajectory")
    for n in names:
        path = full_path(tr, n)
        ax.plot(path[:, 0], path[:, 1], color=colors[n], lw=1.5, label=labels[n], zorder=3)
        ax.plot(*tr[n][0], "s", ms=5, mfc=colors[n], mec=colors[n], zorder=4)
    ax.plot([], [], color=A_COLOR, lw=0.8, label=r"$E_1$-$P_1$, $E_2$-$P_2$")
    ax.plot([], [], color=B_COLOR, lw=0.8, ls="--", label=r"$E_1$-$P_2$, $E_2$-$P_1$")

    i = tr["captured_pair"][0]
    cap_e, other_e = ("E1", "E2") if i == 1 else ("E2", "E1")
    ax.plot(*tr[cap_e][-1], "*", ms=8, color=colors[cap_e], zorder=5)
    ax.plot(*tr["capture_point_phase2"], "*", ms=8, color=colors[other_e], zorder=5)

    # initial evader headings under the initial assignment
    k0 = "a" if value_a(E1, E2, P1, P2) >= value_b(E1, E2, P1, P2) else "b"
    dE1, dE2 = assignment_headings(E1, E2, P1, P2, k0)[:2]
    for x0, d, col in ((E1, dE1, E1_COLOR), (E2, dE2, E2_COLOR)):
        ax.annotate("", xy=x0 + 0.75 * d, xytext=x0, zorder=4,
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=1.2, mutation_scale=9))

    add_inset(ax, full_path(tr, "E2"), np.array([2.0, 4.05]), [-0.45, 2.45, 0.9, 1.0], E2_COLOR)
    add_inset(ax, tr["E1"], np.array([2.0, 2.05]), [3.15, 2.45, 0.9, 1.0], E1_COLOR)
    add_inset(ax, tr["P1"], np.array([1.0, 0.55]), [-0.45, 0.8, 1.05, 0.85], P1_COLOR)
    add_inset(ax, tr["P2"], np.array([3.0, 0.55]), [3.1, 0.8, 1.05, 0.85], P2_COLOR)

    ax.text(-0.45, -0.5, r"$P_1$", fontsize=12)
    ax.text(4.2, -0.5, r"$P_2$", fontsize=12)
    ax.text(1.05, 3.05, r"$E_1$", fontsize=12)
    ax.text(1.75, 5.1, r"$E_2$", fontsize=12, ha="right")
    ax.legend(loc="upper right", fontsize=8.2, framealpha=0.95, edgecolor="0.6",
              handlelength=1.5, handletextpad=0.5, labelspacing=0.2, borderpad=0.3)
    ax.set_xlim(-1, 5)
    ax.set_ylim(-1, 6)
    ax.set_aspect("equal")
    ax.grid(True, color="0.9", lw=0.5)
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$y$")
    return fig


def main():
    tr = simulate()
    i, j = tr["captured_pair"]
    print("payoff %.4f, first capture of E%d by P%d at t1 = %.4f" % (tr["payoff"], i, j, tr["t1"]))
    print("assignment switches before t1: %d" % int(np.count_nonzero(np.diff(tr["assignment"]))))
    print("wrote", save(build_figure(tr), "2v2_ias_as3"))


if __name__ == "__main__":
    main()
