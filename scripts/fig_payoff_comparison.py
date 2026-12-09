"""Fig. 10, payoff comparison drawn from data/payoff_sweep.csv.

Run payoff_sweep.py first. The script writes figures/generated/Comparison_Updated.pdf.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MultipleLocator  # noqa: E402

from as3.plotting import E1_COLOR, P1_COLOR, data_path, save, use_paper_style  # noqa: E402


def load():
    with open(data_path("payoff_sweep.csv")) as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def build_figure(d):
    use_paper_style(10)
    fig, ax = plt.subplots(figsize=(4.4, 3.4))
    ax.plot(d["x_E2"], d["V_FA"], ls="--", color=P1_COLOR, lw=1.5,
            label=r"Fixed-assignment value $V_{\mathrm{FA}}$")
    ax.plot(d["x_E2"], d["joint_closed_loop"], "-o", ms=5.5, mfc="none", mew=1.2, color=P1_COLOR,
            lw=1.5, label="Joint assignment-following closed loop")
    ax.plot(d["x_E2"], d["stackelberg_vs_ias"], "-^", ms=5.5, mfc="none", mew=1.2, color=E1_COLOR,
            lw=1.5, label="Stackelberg evaders vs. IAS pursuers")
    ax.set_xlabel(r"$x_{E_2}$")
    ax.set_ylabel("Payoff")
    ax.tick_params(direction="in", top=True, right=True)
    ax.grid(True, color="0.88", lw=0.6)
    ax.set_xlim(1.9, 5.1)
    ax.set_ylim(3.0, 4.6)
    ax.xaxis.set_major_locator(MultipleLocator(0.5))
    ax.yaxis.set_major_locator(MultipleLocator(0.2))
    ax.legend(loc="upper right", fontsize=8.5, frameon=True, edgecolor="k", fancybox=False,
              borderpad=0.4, labelspacing=0.3)
    info = "\n".join([r"$\mathbf{x}_{E_1} = [2,\,3]^\top$",
                      r"$\mathbf{x}_{E_2} = [x_{E_2},\,5]^\top,\ x_{E_2} \in [2.0,\,5.0]$",
                      r"$\mathbf{x}_{P_1} = [0,\,0]^\top$",
                      r"$\mathbf{x}_{P_2} = [4,\,0]^\top$"])
    ax.text(0.97, 0.05, info, transform=ax.transAxes, fontsize=8.5, va="bottom", ha="right",
            multialignment="left", linespacing=1.4,
            bbox=dict(boxstyle="square,pad=0.4", facecolor="white", edgecolor="k", lw=0.8))
    return fig


def main():
    print("wrote", save(build_figure(load()), "Comparison_Updated"))


if __name__ == "__main__":
    main()
