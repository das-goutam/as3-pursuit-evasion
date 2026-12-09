"""Images of the README, i.e., the figure gallery and three animations.

The gallery images are PNG copies of the figures drawn by the figure scripts. The
animations show (i) the IAS run of Fig. 8 with V_max(t), (ii) the sliding run of
Section VIII-A with Delta_S(t) and lambda*(t), and (iii) the IAS run next to the run
where the evaders hold the Stackelberg headings. A zoom inset follows one agent to
show the zigzag caused by the assignment switching. Run the other scripts first (or
./run_all.sh), since this script reads their data files. The script writes
docs/images/*.png and docs/images/*.gif.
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

from as3.configs import SLIDING_Z0, sweep_state  # noqa: E402
from as3.lie import simulate_switching  # noqa: E402
from as3.model import ALPHA, BETA, GAMMA, apollonius  # noqa: E402
from as3.plotting import E1_COLOR, E2_COLOR, P1_COLOR, P2_COLOR, data_path, use_paper_style  # noqa: E402
from as3.stackelberg import committed_vs_ias, stackelberg_headings  # noqa: E402

OUT = os.path.join(ROOT, "docs", "images")
COLORS = dict(P1=P1_COLOR, P2=P2_COLOR, E1=E1_COLOR, E2=E2_COLOR)
A_COLOR, B_COLOR = (0.45, 0.68, 0.93), (0.95, 0.55, 0.50)
PAIRS = {"11": ("E1", "P1", A_COLOR, "-"), "22": ("E2", "P2", A_COLOR, "-"),
         "12": ("E1", "P2", B_COLOR, "--"), "21": ("E2", "P1", B_COLOR, "--")}
ZOOM_STEPS = 16      # fewest steps shown in the zoom inset
ZOOM_SWITCHES = 8    # the zoom window also covers at least this many recent switches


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
    def v(P, E):
        return ALPHA * E[:, 1] - BETA * P[:, 1] - GAMMA * np.linalg.norm(E - P, axis=1)

    return v(tr["P1"], tr["E1"]) + v(tr["P2"], tr["E2"]), v(tr["P2"], tr["E1"]) + v(tr["P1"], tr["E2"])


def switch_count(assignment):
    """Number of assignment switches before each recorded state."""
    return np.concatenate([[0, 0], np.cumsum(np.abs(np.diff(assignment)))])


class Arena:
    """Agents, trails and Apollonius circles in the plane, redrawn frame by frame."""

    def __init__(self, ax, tr, xlim, ylim, circles=True, label_offset=None, title=""):
        self.ax, self.tr = ax, tr
        self.th = np.linspace(0, 2 * np.pi, 300)
        self.circles = {}
        if circles:
            for key, (_, _, col, ls) in PAIRS.items():
                self.circles[key], = ax.plot([], [], color=col, lw=1.0, ls=ls, zorder=1)
        self.trails = {n: ax.plot([], [], color=c, lw=2.0, zorder=3)[0] for n, c in COLORS.items()}
        self.dots = {n: ax.plot([], [], "o", ms=8, mfc=c, mec="k", mew=0.6, zorder=5)[0]
                     for n, c in COLORS.items()}
        self.offset = label_offset or {n: np.array([0.15, 0.08]) for n in COLORS}
        self.labels = {n: ax.text(0, 0, "$%s_%s$" % (n[0], n[1]), fontsize=12, zorder=6) for n in COLORS}
        for n, c in COLORS.items():
            ax.plot(*tr[n][0], "s", ms=5, mfc=c, mec=c, alpha=0.5, zorder=2)
        ax.set_xlim(*xlim)
        ax.set_ylim(*ylim)
        ax.set_aspect("equal")
        ax.grid(True, color="0.92", lw=0.5)
        ax.set_xlabel(r"$x$")
        ax.set_ylabel(r"$y$")
        ax.set_title(title, fontsize=12)

    def update(self, k):
        z = {n: self.tr[n][k] for n in COLORS}
        for key, line in self.circles.items():
            c, r = apollonius(z[PAIRS[key][0]], z[PAIRS[key][1]])
            line.set_data(c[0] + r * np.cos(self.th), c[1] + r * np.sin(self.th))
        for n in COLORS:
            self.trails[n].set_data(self.tr[n][:k + 1, 0], self.tr[n][:k + 1, 1])
            self.dots[n].set_data([z[n][0]], [z[n][1]])
            self.labels[n].set_position(z[n] + self.offset[n])


class ZoomInset:
    """Inset that magnifies the last few steps of one agent to show the zigzag."""

    def __init__(self, ax, tr, name, box, assignment):
        self.ax, self.tr, self.name = ax, tr, name
        self.switches = np.flatnonzero(np.diff(assignment)) + 1
        self.k_max = int(self.switches[-1]) + 1 if len(self.switches) else len(tr[name]) - 1
        self.ins = ax.inset_axes(box, transform=ax.transData, zorder=8)
        self.line, = self.ins.plot([], [], color=COLORS[name], lw=1.2, marker=".", ms=2.5)
        self.dot, = self.ins.plot([], [], "o", ms=5, mfc=COLORS[name], mec="k", mew=0.5)
        self.ins.set_xticks([])
        self.ins.set_yticks([])
        self.ins.set_facecolor((1, 1, 1, 0.95))
        self.ins.set_title("zoom on $%s_%s$" % (name[0], name[1]), fontsize=9, pad=2)
        self.mark, = ax.plot([], [], "s", ms=6, mfc="none", mec="k", mew=0.8, zorder=7)
        self.box = np.array([[box[0], box[1]], [box[0] + box[2], box[1]],
                             [box[0], box[1] + box[3]], [box[0] + box[2], box[1] + box[3]]])
        self.link, = ax.plot([], [], color="k", lw=0.5, zorder=7)

    def update(self, k):
        k = min(k, self.k_max)                    # the inset stops at the last switch
        path = self.tr[self.name]
        start = k - ZOOM_STEPS
        pos = int(np.searchsorted(self.switches, k))
        if pos >= ZOOM_SWITCHES:
            start = max(min(start, int(self.switches[pos - ZOOM_SWITCHES]) - 1), k - 400)
        seg = path[max(start, 0):k + 1]
        p = path[k]
        self.line.set_data(seg[:, 0], seg[:, 1])
        self.dot.set_data([p[0]], [p[1]])
        lo, hi = seg.min(0), seg.max(0)
        pad = 0.15 * (hi - lo) + 1e-9
        self.ins.set_xlim(lo[0] - pad[0], hi[0] + pad[0])
        self.ins.set_ylim(lo[1] - pad[1], hi[1] + pad[1])
        self.mark.set_data([p[0]], [p[1]])
        c = self.box[np.argmin(np.linalg.norm(self.box - p, axis=1))]
        self.link.set_data([p[0], c[0]], [p[1], c[1]])


def frame_indices(n_steps, n_frames, hold):
    idx = np.unique(np.linspace(0, n_steps - 1, n_frames).astype(int))
    return list(idx) + [idx[-1]] * hold


def save_gif(fig, draw, frames, name, fps=15):
    path = os.path.join(OUT, name)
    FuncAnimation(fig, draw, frames=frames, blit=False).save(path, writer=PillowWriter(fps=fps), dpi=90)
    plt.close(fig)
    return path


def ias_animation():
    """IAS run of Fig. 8 with a zoom on E1, next to V_max(t)."""
    tr = dict(np.load(data_path("ias_trajectory.npz")))
    t = tr["t"]
    vmax = np.maximum(*values_along(tr))
    switches = switch_count(tr["assignment"])
    use_paper_style(11)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.0, 4.3), gridspec_kw=dict(width_ratios=[1, 1.15]))
    fig.subplots_adjust(left=0.06, right=0.98, bottom=0.14, top=0.88, wspace=0.28)
    offset = dict(P1=np.array([-0.55, 0.0]), P2=np.array([0.15, -0.35]),
                  E1=np.array([0.15, 0.08]), E2=np.array([0.15, 0.08]))
    arena = Arena(ax, tr, (-1, 5), (-1, 6), label_offset=offset, title="Joint closed loop under the IAS")
    zoom = ZoomInset(ax, tr, "E1", [-0.85, 2.2, 1.6, 1.6], tr["assignment"])
    ax.plot([], [], color=A_COLOR, lw=1.0, label=r"AC of assignment $a$")
    ax.plot([], [], color=B_COLOR, lw=1.0, ls="--", label=r"AC of assignment $b$")
    ax.legend(loc="upper right", fontsize=9, framealpha=0.95, edgecolor="0.7", handlelength=1.8)
    info = ax.text(0.03, 0.03, "", transform=ax.transAxes, fontsize=10, va="bottom",
                   bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.7", alpha=0.9))

    V_FA = vmax[0]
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
        arena.update(k)
        zoom.update(k)
        info.set_text("$t = %.2f$\nassignment switches: %d" % (t[k], switches[k]))
        curve.set_data(t[:k + 1], vmax[:k + 1])
        head.set_data([t[k]], [vmax[k]])

    return save_gif(fig, draw, frame_indices(len(t), 90, 20), "ias_animation.gif")


def sliding_animation():
    """Sliding run of Section VIII-A with a zoom on E2, Delta_S(t) and lambda*(t)."""
    dt = 2e-4
    d = simulate_switching(SLIDING_Z0, dt=dt, delta=1e-9, T=2.2, record_state=True)
    z = d["z"]
    tr = {n: z[:, 2 * i:2 * i + 2] for i, n in enumerate(("E1", "E2", "P1", "P2"))}
    t, ds, La, Lb = d["t"], d["ds"], d["La"], d["Lb"]
    i_on = int(np.argmax(np.abs(ds) < 2e-3))
    leave = np.where((t > t[i_on]) & ((La <= 0) | (Lb <= 0)))[0]
    i_off = int(leave[0]) if len(leave) else len(t) - 1
    w = int(round(0.1 / dt))
    frac = np.convolve(d["mode"], np.ones(2 * w) / (2 * w), mode="same")
    lam = np.where((La > 0) & (Lb > 0), Lb / (La + Lb), np.nan)
    switches = np.concatenate([[0], np.cumsum(np.abs(np.diff(d["mode"])))])

    use_paper_style(11)
    fig = plt.figure(figsize=(9.0, 4.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.15], hspace=0.55, wspace=0.28,
                          left=0.06, right=0.98, bottom=0.12, top=0.9)
    ax = fig.add_subplot(gs[:, 0])
    bx, cx = fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 1])
    offset = {n: np.array([0.15, 0.1]) for n in COLORS}
    arena = Arena(ax, tr, (-3.7, 2.4), (-2.6, 5.9), circles=False, label_offset=offset,
                  title="Sliding on attraction-type AS3")
    zoom = ZoomInset(ax, tr, "E2", [0.0, 2.6, 2.2, 1.9], d["mode"])
    info = ax.text(0.03, 0.03, "", transform=ax.transAxes, fontsize=10, va="bottom",
                   bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.7", alpha=0.9))
    for a in (bx, cx):
        a.axvspan(t[i_on], t[i_off], color="0.93", zorder=0)
        a.set_xlim(0, t[-1])
        a.grid(True, color="0.92", lw=0.5)
    bx.axhline(0, color="0.4", lw=0.8)
    ds_line, = bx.plot([], [], color=P1_COLOR, lw=2.0)
    bx.set_ylim(-0.01, 0.036)
    bx.set_ylabel(r"$\Delta_S$")
    bx.set_title(r"$\Delta_S$ stays at zero while the state slides on AS3", fontsize=11)
    bx.text(0.5 * (t[i_on] + t[i_off]), 0.028, "sliding", ha="center", color="0.4", fontsize=10)
    lam_line, = cx.plot([], [], color="k", lw=1.6, ls="--", label=r"$\lambda^\star(\mathbf{z})$")
    frac_line, = cx.plot([], [], color=E1_COLOR, lw=2.0, label="time fraction under $a$")
    cx.set_ylim(-0.05, 1.05)
    cx.set_xlabel(r"$t$")
    cx.set_ylabel("fraction")
    cx.legend(loc="upper right", fontsize=9, framealpha=0.95, edgecolor="0.7")
    cx.set_title(r"The switching follows $\lambda^\star$, not $1/2$", fontsize=11)

    def draw(k):
        arena.update(k)
        zoom.update(k)
        info.set_text("$t = %.2f$\nassignment switches: %d" % (t[k], switches[k]))
        ds_line.set_data(t[:k + 1], ds[:k + 1])
        frac_line.set_data(t[:k + 1], frac[:k + 1])
        lam_line.set_data(t[:k + 1], lam[:k + 1])

    return save_gif(fig, draw, frame_indices(len(t), 90, 20), "sliding_animation.gif")


def comparison_animation():
    """IAS run next to the run where the evaders hold the Stackelberg headings."""
    left = dict(np.load(data_path("ias_trajectory.npz")))
    E1, E2, P1, P2 = sweep_state(2.0)
    phi, _ = stackelberg_headings(E1, E2, P1, P2)
    _, right = committed_vs_ias(E1, E2, P1, P2, phi, record=True)
    runs = (left, right)
    sw = [switch_count(r["assignment"]) for r in runs]
    n = max(len(r["t"]) for r in runs)

    use_paper_style(11)
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.6))
    fig.subplots_adjust(left=0.06, right=0.98, bottom=0.12, top=0.86, wspace=0.18)
    offset = dict(P1=np.array([-0.55, 0.0]), P2=np.array([0.15, -0.35]),
                  E1=np.array([0.15, 0.08]), E2=np.array([0.15, 0.08]))
    offset_right = dict(offset, P2=np.array([0.15, 0.05]), E1=np.array([0.15, -0.3]))
    titles = ("Both teams follow the IAS", "Evaders hold the Stackelberg headings")
    arenas = [Arena(a, r, (-1, 5), (-1, 6), label_offset=o, title=s)
              for a, r, o, s in zip(axes, runs, (offset, offset_right), titles)]
    zoom = ZoomInset(axes[0], left, "E1", [-0.85, 2.2, 1.6, 1.6], left["assignment"])
    infos = [a.text(0.03, 0.03, "", transform=a.transAxes, fontsize=10, va="bottom",
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.7", alpha=0.9)) for a in axes]
    fig.suptitle("Pursuers follow the IAS in both runs, from the same state on AS3", fontsize=12)

    def draw(k):
        for j, (arena, r, info) in enumerate(zip(arenas, runs, infos)):
            kk = min(k, len(r["t"]) - 1)
            arena.update(kk)
            text = "$t = %.2f$\nassignment switches: %d" % (r["t"][kk], sw[j][kk])
            if kk == len(r["t"]) - 1:
                text += "\npayoff $= %.4f$" % r["payoff"]
            info.set_text(text)
        zoom.update(min(k, len(left["t"]) - 1))

    return save_gif(fig, draw, frame_indices(n, 90, 25), "comparison_animation.gif")


def main():
    os.makedirs(OUT, exist_ok=True)
    gallery()
    for path in (ias_animation(), sliding_animation(), comparison_animation()):
        print("wrote %s (%.1f MB)" % (path, os.path.getsize(path) / 1e6))


if __name__ == "__main__":
    main()
