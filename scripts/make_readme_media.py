"""Images of the README, i.e., the figure gallery and four animations.

The gallery images are PNG copies of the figures drawn by the figure scripts. The
animations show (i) the IAS run of Fig. 8 with V_max(t), (ii) the sliding run of
Section VIII-A with Delta_S(t) and lambda*(t), (iii) the IAS run next to the run where
the evaders hold the Stackelberg headings, and (iv) three runs that start next to an
attraction-, transition- and divergence-type point of AS3. Each frame shows the
Apollonius circles (AC) of both assignments, their capture points B_ij, and the AS3
slice, i.e., the positions of E2 with Delta_S = 0 when E1, P1 and P2 are held at their
current positions, colored by its local type. A zoom inset follows one agent to show
the zigzag caused by the assignment switching. Run the other scripts first (or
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
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from as3.configs import AS3_TYPE_STARTS, PROJECTION, SLIDING_Z0, sweep_state  # noqa: E402
from as3.lie import as3_type, lie_derivatives_xy, simulate_switching  # noqa: E402
from as3.model import ALPHA, BETA, GAMMA, apollonius, as3_slice, capture_point, pack  # noqa: E402
from as3.plotting import E1_COLOR, E2_COLOR, P1_COLOR, P2_COLOR, data_path, use_paper_style  # noqa: E402
from as3.stackelberg import committed_vs_ias, stackelberg_headings  # noqa: E402

OUT = os.path.join(ROOT, "docs", "images")
COLORS = dict(P1=P1_COLOR, P2=P2_COLOR, E1=E1_COLOR, E2=E2_COLOR)
A_COLOR, B_COLOR = (0.45, 0.68, 0.93), (0.95, 0.55, 0.50)
TYPE_COLORS = {"attraction": "#9467bd", "transition": "#2ca02c", "divergence": "#ff7f0e"}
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


def state_paths(z):
    """Split recorded states z = [x_E1, x_E2, x_P1, x_P2] into four paths."""
    return {n: z[:, 2 * i:2 * i + 2] for i, n in enumerate(("E1", "E2", "P1", "P2"))}


def legend_handles(circles=True, capture=True, slice_types=("attraction", "transition", "divergence")):
    h = []
    if circles:
        h += [Line2D([], [], color=A_COLOR, lw=1.2, label=r"AC under $a$"),
              Line2D([], [], color=B_COLOR, lw=1.2, ls="--", label=r"AC under $b$")]
    if capture:
        h += [Line2D([], [], ls="", marker="*", ms=9, mfc=A_COLOR, mec="k", mew=0.4, label=r"$B_{ij}$ under $a$"),
              Line2D([], [], ls="", marker="*", ms=9, mfc=B_COLOR, mec="k", mew=0.4, label=r"$B_{ij}$ under $b$")]
    h += [Line2D([], [], color=TYPE_COLORS[k], lw=2.5, label="AS3, %s" % k) for k in slice_types]
    return h


class Arena:
    """Agents, trails, ACs, capture points and the AS3 slice, redrawn frame by frame."""

    def __init__(self, ax, tr, xlim, ylim, circles=True, capture=True, slice_=True,
                 label_offset=None, title=""):
        self.ax, self.tr, self.xlim, self.ylim = ax, tr, xlim, ylim
        self.th = np.linspace(0, 2 * np.pi, 300)
        self.circles, self.stars = {}, {}
        for key, (_, _, col, ls) in PAIRS.items():
            if circles:
                self.circles[key], = ax.plot([], [], color=col, lw=1.0, ls=ls, zorder=1)
            if capture:
                self.stars[key], = ax.plot([], [], ls="", marker="*", ms=10, mfc=col, mec="k",
                                           mew=0.4, zorder=4)
        self.slice = None
        if slice_:
            self.slice = LineCollection([], linewidths=2.4, zorder=2, alpha=0.9)
            ax.add_collection(self.slice)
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
        for key in PAIRS:
            e, p = z[PAIRS[key][0]], z[PAIRS[key][1]]
            if key in self.circles:
                c, r = apollonius(e, p)
                self.circles[key].set_data(c[0] + r * np.cos(self.th), c[1] + r * np.sin(self.th))
            if key in self.stars:
                b = capture_point(p, e)
                self.stars[key].set_data([b[0]], [b[1]])
        if self.slice is not None and np.linalg.norm(z["P1"] - z["P2"]) < 0.6:
            self.slice.set_segments([])          # the slice degenerates when the pursuers meet
        elif self.slice is not None:
            pts = as3_slice(z["E1"], z["P1"], z["P2"])
            keep = ((pts[:, 0] > self.xlim[0] - 1) & (pts[:, 0] < self.xlim[1] + 1)
                    & (pts[:, 1] > self.ylim[0] - 1) & (pts[:, 1] < self.ylim[1] + 1))
            pts = pts[keep]
            if len(pts) > 1:
                La, Lb = lie_derivatives_xy(z["E1"], pts, z["P1"], z["P2"])
                kinds = [as3_type(a, b) for a, b in zip(La[:-1], Lb[:-1])]
                self.slice.set_segments(np.stack([pts[:-1], pts[1:]], 1))
                self.slice.set_color([TYPE_COLORS[t] for t in kinds])
            else:
                self.slice.set_segments([])
        for n in COLORS:
            self.trails[n].set_data(self.tr[n][:k + 1, 0], self.tr[n][:k + 1, 1])
            self.dots[n].set_data([z[n][0]], [z[n][1]])
            self.labels[n].set_position(z[n] + self.offset[n])


class ZoomInset:
    """Inset that magnifies the recent path of one agent to show the zigzag."""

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


def info_box(ax, top=False):
    return ax.text(0.03, 0.97 if top else 0.03, "", transform=ax.transAxes, fontsize=10,
                   va="top" if top else "bottom", zorder=9,
                   bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.7", alpha=0.9))


def frame_indices(n_steps, n_frames, hold):
    idx = np.unique(np.linspace(0, n_steps - 1, n_frames).astype(int))
    return list(idx) + [idx[-1]] * hold


def save_gif(fig, draw, frames, name, fps=15):
    path = os.path.join(OUT, name)
    FuncAnimation(fig, draw, frames=frames, blit=False).save(path, writer=PillowWriter(fps=fps), dpi=90)
    plt.close(fig)
    return path


IAS_OFFSET = dict(P1=np.array([-0.55, 0.0]), P2=np.array([0.15, -0.35]),
                  E1=np.array([0.15, 0.08]), E2=np.array([0.15, 0.08]))


def ias_animation():
    """IAS run of Fig. 8 with a zoom on E1, next to V_max(t)."""
    tr = dict(np.load(data_path("ias_trajectory.npz")))
    t = tr["t"]
    vmax = np.maximum(*values_along(tr))
    switches = switch_count(tr["assignment"])
    use_paper_style(11)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.0, 4.7), gridspec_kw=dict(width_ratios=[1, 1.15]))
    fig.subplots_adjust(left=0.06, right=0.98, bottom=0.12, top=0.79, wspace=0.28)
    fig.legend(handles=legend_handles(), loc="upper center", ncol=4,
               fontsize=9.5, frameon=False, bbox_to_anchor=(0.5, 1.0), handlelength=1.6, columnspacing=1.2)
    arena = Arena(ax, tr, (-1, 5), (-1, 6), label_offset=IAS_OFFSET, title="Joint closed loop under the IAS")
    zoom = ZoomInset(ax, tr, "E1", [-0.85, 2.2, 1.6, 1.6], tr["assignment"])
    info = info_box(ax)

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
    tr = state_paths(d["z"])
    t, ds, La, Lb = d["t"], d["ds"], d["La"], d["Lb"]
    i_on = int(np.argmax(np.abs(ds) < 2e-3))
    leave = np.where((t > t[i_on]) & ((La <= 0) | (Lb <= 0)))[0]
    i_off = int(leave[0]) if len(leave) else len(t) - 1
    w = int(round(0.1 / dt))
    frac = np.convolve(d["mode"], np.ones(2 * w) / (2 * w), mode="same")
    lam = np.where((La > 0) & (Lb > 0), Lb / (La + Lb), np.nan)
    switches = np.concatenate([[0], np.cumsum(np.abs(np.diff(d["mode"])))])

    use_paper_style(11)
    fig = plt.figure(figsize=(9.0, 5.0))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.15], hspace=0.55, wspace=0.28,
                          left=0.06, right=0.98, bottom=0.11, top=0.82)
    fig.legend(handles=legend_handles(), loc="upper center", ncol=4, fontsize=9.5, frameon=False,
               bbox_to_anchor=(0.5, 1.0), handlelength=1.6, columnspacing=1.2)
    ax = fig.add_subplot(gs[:, 0])
    bx, cx = fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 1])
    offset = {n: np.array([0.15, 0.1]) for n in COLORS}
    arena = Arena(ax, tr, (-3.7, 2.4), (-2.6, 5.9), label_offset=offset,
                  title="Sliding on attraction-type AS3")
    zoom = ZoomInset(ax, tr, "E2", [0.0, 2.6, 2.2, 1.9], d["mode"])
    info = info_box(ax)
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
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 5.0))
    fig.subplots_adjust(left=0.06, right=0.98, bottom=0.11, top=0.74, wspace=0.18)
    fig.suptitle("Pursuers follow the IAS in both runs, from the same state on AS3", fontsize=12, y=0.995)
    fig.legend(handles=legend_handles(), loc="upper center", ncol=4, fontsize=9.5, frameon=False,
               bbox_to_anchor=(0.5, 0.94), handlelength=1.6, columnspacing=1.2)
    offset_right = dict(IAS_OFFSET, P2=np.array([0.15, 0.05]), E1=np.array([0.15, -0.3]))
    titles = ("Both teams follow the IAS", "Evaders hold the Stackelberg headings")
    arenas = [Arena(a, r, (-1, 5), (-1, 6), label_offset=o, title=s)
              for a, r, o, s in zip(axes, runs, (IAS_OFFSET, offset_right), titles)]
    zoom = ZoomInset(axes[0], left, "E1", [-0.85, 2.2, 1.6, 1.6], left["assignment"])
    infos = [info_box(a) for a in axes]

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


def as3_types_animation(T=1.0):
    """Three runs that start next to an attraction-, transition- and divergence-type point."""
    dt = 2e-4
    E1, P1, P2 = PROJECTION["E1"], PROJECTION["P1"], PROJECTION["P2"]
    kinds = ("attraction", "transition", "divergence")
    runs = [simulate_switching(pack(E1, AS3_TYPE_STARTS[k], P1, P2), dt=dt, delta=1e-9, T=T,
                               record_state=True) for k in kinds]
    paths = [state_paths(r["z"]) for r in runs]
    sw = [np.concatenate([[0], np.cumsum(np.abs(np.diff(r["mode"])))]) for r in runs]
    t = runs[0]["t"]
    behavior = {"attraction": "slides along AS3", "transition": "crosses AS3 once",
                "divergence": "moves away from AS3"}

    use_paper_style(10)
    fig = plt.figure(figsize=(9.6, 6.4))
    gs = fig.add_gridspec(2, 3, height_ratios=[2.4, 1], hspace=0.42, wspace=0.3,
                          left=0.06, right=0.985, bottom=0.08, top=0.85)
    fig.suptitle("Local behavior of the joint closed loop near the three types of AS3", fontsize=12, y=0.995)
    fig.legend(handles=legend_handles(circles=False), loc="upper center", ncol=5, fontsize=9.5,
               frameon=False, bbox_to_anchor=(0.5, 0.955), handlelength=1.6, columnspacing=1.2)
    offset = dict(P1=np.array([-0.6, 0.05]), P2=np.array([0.2, -0.45]),
                  E1=np.array([0.2, 0.1]), E2=np.array([0.2, 0.1]))
    arenas, infos, lines = [], [], []
    for j, (k, tr, r) in enumerate(zip(kinds, paths, runs)):
        ax = fig.add_subplot(gs[0, j])
        arenas.append(Arena(ax, tr, (-2, 6), (-2, 7), circles=False, label_offset=offset,
                            title="Start next to %s-type AS3" % k))
        infos.append(info_box(ax, top=True))
        bx = fig.add_subplot(gs[1, j])
        bx.axhline(0, color="0.4", lw=0.8)
        line, = bx.plot([], [], color=TYPE_COLORS[k], lw=2.0)
        lines.append(line)
        lo, hi = min(r["ds"].min(), 0), max(r["ds"].max(), 0)
        pad = 0.1 * (hi - lo)
        bx.set_xlim(0, T)
        bx.set_ylim(lo - pad, hi + pad)
        bx.grid(True, color="0.92", lw=0.5)
        bx.set_xlabel(r"$t$")
        bx.set_ylabel(r"$\Delta_S$")
        bx.set_title("The state %s" % behavior[k], fontsize=10.5)

    def draw(i):
        for j, (arena, r) in enumerate(zip(arenas, runs)):
            arena.update(i)
            infos[j].set_text("$t = %.2f$\nassignment switches: %d" % (t[i], sw[j][i]))
            lines[j].set_data(t[:i + 1], r["ds"][:i + 1])

    return save_gif(fig, draw, frame_indices(len(t), 80, 20), "as3_types_animation.gif")


def main():
    os.makedirs(OUT, exist_ok=True)
    gallery()
    for make in (ias_animation, sliding_animation, comparison_animation, as3_types_animation):
        path = make()
        print("wrote %s (%.1f MB)" % (path, os.path.getsize(path) / 1e6))


if __name__ == "__main__":
    main()
