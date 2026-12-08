"""Fig. 9, trajectories under the Stackelberg evader strategy.

The initial state is the same as in Fig. 8. The evaders commit to the headings phi* that
minimize max(V_{S,a}, V_{S,b}), and the pursuers play the best response within the
restricted class of pursuer responses under the assignment that attains this maximum.
In phase I (solid), the pursuer of the earlier interception heads straight to the
interception point, and the free pursuer heads to the point that maximizes the phase-II
value. In phase II (dashed), the remaining pair plays the one-versus-one equilibrium.
The gray circles are the Apollonius circles of this assignment at the initial state,
and their lowest points are marked.

Since the configuration is symmetric about x = 2, V_{S,a} = V_{S,b} at phi*. The tie
is broken toward assignment b, so that P2 captures E1 as in the paper. The script
writes data/stackelberg_trajectory.json and figures/generated/2v2_stackelberg_as3.pdf.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from as3.configs import sweep_state  # noqa: E402
from as3.model import PAIRS, apollonius, capture_point  # noqa: E402
from as3.plotting import (E1_COLOR, E2_COLOR, P1_COLOR, P2_COLOR, data_path, save,  # noqa: E402
                          use_paper_style)
from as3.stackelberg import stackelberg_construction, stackelberg_headings, vs_assignment  # noqa: E402


def to_list(d):
    return {k: (to_list(v) if isinstance(v, dict) else np.asarray(v).tolist()) for k, v in d.items()}


def simulate():
    E1, E2, P1, P2 = sweep_state(2.0)
    phi, VS = stackelberg_headings(E1, E2, P1, P2)
    va, vb = (vs_assignment(E1, E2, P1, P2, phi, k) for k in ("a", "b"))
    k = "a" if va > vb + 1e-9 else "b"
    c = stackelberg_construction(E1, E2, P1, P2, phi, k)
    c.update(phi_star=phi, V_S=VS, V_Sa=va, V_Sb=vb, assignment=k)
    with open(data_path("stackelberg_trajectory.json"), "w") as f:
        json.dump(to_list(c), f, indent=1)
    return c


def build_figure(c):
    use_paper_style(10)
    colors = dict(P1=P1_COLOR, P2=P2_COLOR, E1=E1_COLOR, E2=E2_COLOR)
    s, e, B = c["start"], c["end_phase1"], c["capture_point_phase2"]
    fig, ax = plt.subplots(figsize=(3.2, 3.8))
    th = np.linspace(0, 2 * np.pi, 600)
    E = (s["E1"], s["E2"])
    P = (s["P1"], s["P2"])
    for i, j in PAIRS[c["assignment"]]:
        center, r = apollonius(E[i], P[j])
        ax.plot(center[0] + r * np.cos(th), center[1] + r * np.sin(th), color="0.5", lw=0.7, zorder=1)
        ax.plot(*capture_point(P[j], E[i]), "o", ms=3.5, mfc="none", mec="0.5", mew=0.7, zorder=1)

    for n in ("P1", "P2", "E1", "E2"):
        ax.plot([s[n][0], e[n][0]], [s[n][1], e[n][1]], color=colors[n], lw=1.6, zorder=3)
        ax.plot(*s[n], "s", ms=5, mfc=colors[n], mec=colors[n], zorder=4)
    remaining_e = "E2" if c["captured_evader"] == 1 else "E1"
    remaining_p = "P2" if c["capturing_pursuer"] == 1 else "P1"
    for n in (remaining_e, remaining_p):
        ax.plot([e[n][0], B[0]], [e[n][1], B[1]], color=colors[n], lw=1.6, ls="--", zorder=3)
    for n in ("E1", "E2"):
        a, b = np.asarray(s[n]), np.asarray(e[n])
        ax.annotate("", xy=a + 0.62 * (b - a), xytext=a + 0.6 * (b - a), zorder=5,
                    arrowprops=dict(arrowstyle="-|>", color=colors[n], lw=1.2, mutation_scale=10))
    ax.plot(*e["E%d" % c["captured_evader"]], "*", ms=8, mfc="k", mec="k", zorder=6)

    ax.text(-0.6, -0.45, r"$P_1$", fontsize=12)
    ax.text(4.25, -0.45, r"$P_2$", fontsize=12)
    ax.text(1.15, 3.05, r"$E_1$", fontsize=12)
    ax.text(1.75, 5.1, r"$E_2$", fontsize=12, ha="right")
    handles = [Line2D([], [], color=P1_COLOR, lw=1.6, label="Phase I"),
               Line2D([], [], color=P1_COLOR, lw=1.6, ls="--", label="Phase II"),
               Line2D([], [], color="0.5", lw=0.7, label="Apollonius circles")]
    ax.legend(handles=handles, loc="upper right", fontsize=7.8, framealpha=0.95, edgecolor="0.6",
              handlelength=1.2, handletextpad=0.4, labelspacing=0.25, borderpad=0.3, borderaxespad=0.3)
    ax.set_xlim(-1, 5)
    ax.set_ylim(-1, 6)
    ax.set_aspect("equal")
    ax.grid(True, color="0.9", lw=0.5)
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$y$")
    return fig


def main():
    c = simulate()
    print("phi* = (%.5f, %.5f), V_S = %.4f (V_S,a = %.4f, V_S,b = %.4f)"
          % (*c["phi_star"], c["V_S"], c["V_Sa"], c["V_Sb"]))
    print("assignment %s: E%d intercepted by P%d at t1 = %.4f at y = %.4f; payoff of the construction %.4f"
          % (c["assignment"], c["captured_evader"], c["capturing_pursuer"], c["t1"],
             c["end_phase1"]["E%d" % c["captured_evader"]][1], c["value"]))
    print("wrote", save(build_figure(c), "2v2_stackelberg_as3"))


if __name__ == "__main__":
    main()
