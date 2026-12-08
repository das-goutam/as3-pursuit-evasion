"""Shared figure style with Computer Modern text and TrueType (Type 42) fonts in PDF files."""
import logging
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# MATLAB default line colors, used for the agents in the trajectory figures
P1_COLOR = (0.0, 0.4470, 0.7410)
P2_COLOR = (0.3010, 0.7450, 0.9330)
E1_COLOR = (0.8500, 0.3250, 0.0980)
E2_COLOR = (0.9290, 0.6940, 0.1250)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(ROOT, "figures", "generated")
DATA_DIR = os.path.join(ROOT, "data")


def use_paper_style(fontsize=11):
    # fontTools warns about the old timestamps inside the Computer Modern font files
    logging.getLogger("fontTools").setLevel(logging.ERROR)
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["cmr10"],
        "mathtext.fontset": "cm",
        "axes.formatter.use_mathtext": True,
        "axes.unicode_minus": True,
        "font.size": fontsize,
        "pdf.fonttype": 42,          # no Type 3 fonts in the PDF
        "ps.fonttype": 42,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    })


def drop_hidden_labels(fig, ax, labels, covers):
    """Remove contour labels that sit under a legend or text box, or cross the axes edge."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    boxes = [a.get_window_extent(renderer) for a in covers]
    frame = ax.get_window_extent(renderer)
    for t in list(labels):
        bb = t.get_window_extent(renderer)
        inside = frame.x0 <= bb.x0 and bb.x1 <= frame.x1 and frame.y0 <= bb.y0 and bb.y1 <= frame.y1
        if not inside or any(bb.overlaps(b) for b in boxes):
            t.remove()


def save(fig, name):
    """Save a figure as figures/generated/<name>.pdf and return the path."""
    os.makedirs(FIG_DIR, exist_ok=True)
    path = os.path.join(FIG_DIR, name + ".pdf")
    fig.savefig(path)
    plt.close(fig)
    return path


def data_path(name):
    os.makedirs(DATA_DIR, exist_ok=True)
    return os.path.join(DATA_DIR, name)
