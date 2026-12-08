"""Images of the README, i.e., the figure gallery and the animation of the IAS run.

The gallery images are PNG copies of the figures drawn by the figure scripts, and the
animation shows the run of Fig. 8 together with V_max(t). Run the other scripts first
(or ./run_all.sh), since this script reads their data files. The script writes
docs/images/*.png and docs/images/ias_animation.gif.
"""
import importlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402

from as3.configs import sweep_state  # noqa: E402
from as3.model import ALPHA, BETA, GAMMA, apollonius  # noqa: E402
from as3.plotting import E1_COLOR, E2_COLOR, P1_COLOR, P2_COLOR, data_path, use_paper_style  # noqa: E402

OUT = os.path.join(ROOT, "docs", "images")
A_COLOR, B_COLOR = (0.45, 0.68, 0.93), (0.95, 0.55, 0.50)
LABEL_OFFSET = dict(P1=np.array([-0.55, 0.0]), P2=np.array([0.15, -0.35]),
                    E1=np.array([0.15, 0.08]), E2=np.array([0.15, 0.08]))


def gallery():
    """Save a PNG of every figure drawn by the figure scripts."""
    ias = dict(np.load(data_path("ias_trajectory.npz")))
    with open(data_path("stackelberg_trajectory.json")) as f:
        st = json.load(f)
    jobs = [("fig_as3_projection", "as3_config1", ()), ("fig_as3_flowfield", "as3_flowfield", ()),
            ("fig_guaranteed_loss_geometry", "guaranteed_loss_geometry", ()),
            ("fig_ias_trajectories", "2v2_ias_as3", (ias,)),
            ("fig_stackelberg_trajectories", "2v2_stackelberg_as3", (st,)),
            ("fig_payoff_comparison", "Comparison_Updated", None)]
    for module, name, args in jobs:
        mod = importlib.import_module(module)
        fig = mod.build_figure(mod.load()) if args is None else mod.build_figure(*args)
        fig = fig[0] if isinstance(fig, tuple) else fig
        fig.savefig(os.path.join(OUT, name + ".png"), dpi=170, facecolor="white")
        plt.close(fig)


def values_along(tr):
    """V_a and V_b along a recorded trajectory (vectorized)."""
    E1, E2, P1, P2 = tr["E1"], tr["E2"], tr["P1"], tr["P2"]

    def v(P, E):
        return ALPHA * E[:, 1] - BETA * P[:, 1] - GAMMA * np.linalg.norm(E - P, axis=1)

    return v(P1, E1) + v(P2, E2), v(P2, E1) + v(P1, E2)


def animation(n_frames=90, hold=20, fps=15):
    """Animate the IAS run of Fig. 8 next to the value V_max(t)."""
    tr = dict(np.load(data_path("ias_trajectory.npz")))
    t = tr["t"]
    Va, Vb = values_along(tr)
    vmax = np.maximum(Va, Vb)
    V_FA = vmax[0]
    switches = np.concatenate([[0, 0], np.cumsum(np.abs(np.diff(tr["assignment"])))])   # one entry per state
    idx = np.unique(np.linspace(0, len(t) - 1, n_frames).astype(int))
    frames = list(idx) + [idx[-1]] * hold

    use_paper_style(11)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.0, 4.3), gridspec_kw=dict(width_ratios=[1, 1.15]))
    fig.subplots_adjust(left=0.06, right=0.98, bottom=0.14, top=0.88, wspace=0.28)
    colors = dict(P1=P1_COLOR, P2=P2_COLOR, E1=E1_COLOR, E2=E2_COLOR)
    th = np.linspace(0, 2 * np.pi, 300)
    circles = {}
    for key, col, ls in (("11", A_COLOR, "-"), ("22", A_COLOR, "-"), ("12", B_COLOR, "--"), ("21", B_COLOR, "--")):
        circles[key], = ax.plot([], [], color=col, lw=1.0, ls=ls, zorder=1)
    trails = {n: ax.plot([], [], color=colors[n], lw=2.0, zorder=3)[0] for n in colors}
    dots = {n: ax.plot([], [], "o", ms=8, mfc=colors[n], mec="k", mew=0.6, zorder=5)[0] for n in colors}
    labels = {n: ax.text(0, 0, "$%s_%s$" % (n[0], n[1]), fontsize=12, zorder=6) for n in colors}
    for n in colors:
        ax.plot(*tr[n][0], "s", ms=5, mfc=colors[n], mec=colors[n], alpha=0.5, zorder=2)
    ax.plot([], [], color=A_COLOR, lw=1.0, label=r"AC of assignment $a$")
    ax.plot([], [], color=B_COLOR, lw=1.0, ls="--", label=r"AC of assignment $b$")
    ax.legend(loc="upper right", fontsize=9, framealpha=0.95, edgecolor="0.7", handlelength=1.8)
    ax.set_xlim(-1, 5)
    ax.set_ylim(-1, 6)
    ax.set_aspect("equal")
    ax.grid(True, color="0.92", lw=0.5)
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$y$")
    ax.set_title("Joint closed loop under the IAS", fontsize=12)
    info = ax.text(0.03, 0.03, "", transform=ax.transAxes, fontsize=10, va="bottom",
                   bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.7", alpha=0.9))

    bx.axhline(V_FA, color="0.35", ls="--", lw=1.2)
    bx.text(0.05, V_FA - 0.06, r"$V_{\mathrm{FA}} = %.4f$" % V_FA, color="0.35", fontsize=11, va="top")
    bx.axhline(tr["payoff"], color=P1_COLOR, ls=":", lw=1.0)
    bx.text(0.05, tr["payoff"] + 0.03, r"payoff $= %.4f$" % tr["payoff"], color=P1_COLOR, fontsize=11)
    curve, = bx.plot([], [], color=P1_COLOR, lw=2.2, label=r"$V_{\max}(\mathbf{z}(t))$")
    head, = bx.plot([], [], "o", ms=7, color=P1_COLOR)
    bx.set_xlim(0, t[-1] * 1.03)
    bx.set_ylim(V_FA - 0.25, tr["payoff"] + 0.2)
    bx.set_xlabel(r"$t$")
    bx.set_ylabel("Value")
    bx.grid(True, color="0.92", lw=0.5)
    bx.legend(loc="lower right", fontsize=10, framealpha=0.95, edgecolor="0.7")
    bx.set_title(r"$V_{\max}$ rises above $V_{\mathrm{FA}}$ along AS3", fontsize=12)

    def draw(k):
        z = {n: tr[n][k] for n in colors}
        for key, (e, p) in {"11": ("E1", "P1"), "22": ("E2", "P2"), "12": ("E1", "P2"), "21": ("E2", "P1")}.items():
            c, r = apollonius(z[e], z[p])
            circles[key].set_data(c[0] + r * np.cos(th), c[1] + r * np.sin(th))
        for n in colors:
            trails[n].set_data(tr[n][:k + 1, 0], tr[n][:k + 1, 1])
            dots[n].set_data([z[n][0]], [z[n][1]])
            labels[n].set_position(z[n] + LABEL_OFFSET[n])
        info.set_text("$t = %.2f$\nassignment switches: %d" % (t[k], switches[k]))
        curve.set_data(t[:k + 1], vmax[:k + 1])
        head.set_data([t[k]], [vmax[k]])
        return []

    anim = FuncAnimation(fig, draw, frames=frames, blit=False)
    path = os.path.join(OUT, "ias_animation.gif")
    anim.save(path, writer=PillowWriter(fps=fps), dpi=90)
    plt.close(fig)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    gallery()
    path = animation()
    print("wrote the gallery images and %s (%.1f MB)" % (path, os.path.getsize(path) / 1e6))


if __name__ == "__main__":
    main()
