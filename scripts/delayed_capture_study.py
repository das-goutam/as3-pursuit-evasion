"""Random study of the supplementary material on delayed capture.

The study checks how often delayed capture gives a payoff above V_S. All four agents
are sampled uniformly from [-4, 4]^2 with the evaders shifted upward by 4 (seed 5), and
a configuration is kept when every evader-pursuer distance is at least 0.5, until 200
configurations are kept. For each configuration, the script computes phi* and V_S with
the FINE settings and the best payoff when both captures happen at a common time.
A row with gap = J_delayed - V_S > 1e-4 is flagged as a violation, and each violating
configuration is rechecked with a denser heading search. The study takes about
9 minutes and writes data/delayed_capture_study.csv. The option --n runs fewer
configurations, and the first rows are the same for any n.
"""
import argparse
import csv
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402

from as3.plotting import data_path  # noqa: E402
from as3.stackelberg import FINE, best_delayed_capture, stackelberg_headings, vs_assignment  # noqa: E402

DENSE = dict(FINE, grid=121, starts=12)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200, help="number of configurations to keep")
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--sep", type=float, default=0.5, help="minimum evader-pursuer distance")
    ap.add_argument("--out", default=data_path("delayed_capture_study.csv"))
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    rows, drawn, t0 = [], 0, time.time()
    while len(rows) < args.n:
        drawn += 1
        E1 = rng.uniform(-4, 4, 2) + np.array([0, 4.0])
        E2 = rng.uniform(-4, 4, 2) + np.array([0, 4.0])
        P1 = rng.uniform(-4, 4, 2)
        P2 = rng.uniform(-4, 4, 2)
        dmin = min(np.linalg.norm(E1 - P1), np.linalg.norm(E2 - P2),
                   np.linalg.norm(E1 - P2), np.linalg.norm(E2 - P1))
        if dmin < args.sep:
            continue
        phi, VS = stackelberg_headings(E1, E2, P1, P2, FINE)
        VSa = vs_assignment(E1, E2, P1, P2, phi, "a", FINE)
        VSb = vs_assignment(E1, E2, P1, P2, phi, "b", FINE)
        J, T, pairing = best_delayed_capture(E1, E2, P1, P2, phi)
        rows.append(dict(idx=len(rows) + 1, draw=drawn, E1x=E1[0], E1y=E1[1], E2x=E2[0], E2y=E2[1],
                         P1x=P1[0], P1y=P1[1], P2x=P2[0], P2y=P2[1], phi1=phi[0], phi2=phi[1],
                         VS=VS, VSa=VSa, VSb=VSb, J_delayed=J, T_delayed=T, pairing=pairing,
                         gap=J - VS, violation=int(J - VS > 1e-4), balanced=int(abs(VSa - VSb) < 1e-3)))
        if len(rows) % 25 == 0:
            print("%d configurations done (%d drawn), %.0f s" % (len(rows), drawn, time.time() - t0), flush=True)

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    viol = [r for r in rows if r["violation"]]
    print("%d configurations kept out of %d drawn" % (len(rows), drawn))
    print("balanced at phi* (|V_S,a - V_S,b| < 1e-3): %d" % sum(r["balanced"] for r in rows))
    print("delayed capture above V_S (gap > 1e-4): %d" % len(viol))
    for r in sorted(viol, key=lambda r: -r["gap"]):
        E1, E2 = np.array([r["E1x"], r["E1y"]]), np.array([r["E2x"], r["E2y"]])
        P1, P2 = np.array([r["P1x"], r["P1y"]]), np.array([r["P2x"], r["P2y"]])
        phi, VS = stackelberg_headings(E1, E2, P1, P2, DENSE)
        J = best_delayed_capture(E1, E2, P1, P2, phi)[0]
        print("  config %3d: V_S = %.4f, delayed J = %.4f, gap = %+.4f, balanced = %d;"
              " dense recheck: V_S = %.4f, gap = %+.4f"
              % (r["idx"], r["VS"], r["J_delayed"], r["gap"], r["balanced"], VS, J - VS))
    print("wrote %s (%.0f s)" % (args.out, time.time() - t0))


if __name__ == "__main__":
    main()
