"""Data of Fig. 10, i.e., the payoffs as x_E2 varies from 2.0 to 5.0.

For each x_E2, with E1 = [2, 3], E2 = [x_E2, 5], P1 = [0, 0] and P2 = [4, 0], the
script computes the following quantities.
  V_FA                fixed-assignment value max(V_a, V_b) at the initial state
  joint_closed_loop   payoff of the joint assignment-following closed loop (both teams IAS)
  stackelberg_vs_ias  payoff when the evaders hold phi* and the pursuers play the IAS
  V_S                 Stackelberg bound, min over phi of max(V_{S,a}, V_{S,b})
The script runs in about 10 seconds and writes data/payoff_sweep.csv.
"""
import csv
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from as3.closed_loop import ias_closed_loop  # noqa: E402
from as3.configs import SWEEP_X, sweep_state  # noqa: E402
from as3.model import delta_s, value_max  # noqa: E402
from as3.plotting import data_path  # noqa: E402
from as3.stackelberg import committed_vs_ias, stackelberg_headings  # noqa: E402

FIELDS = ["x_E2", "Delta_S", "V_FA", "joint_closed_loop", "stackelberg_vs_ias", "V_S", "phi1", "phi2"]


def main():
    rows = []
    t0 = time.time()
    print("  x_E2     V_FA   joint CL   Stack/IAS      V_S")
    for x in SWEEP_X:
        E1, E2, P1, P2 = sweep_state(x)
        phi, VS = stackelberg_headings(E1, E2, P1, P2)
        row = dict(x_E2=x, Delta_S=delta_s(E1, E2, P1, P2), V_FA=value_max(E1, E2, P1, P2),
                   joint_closed_loop=ias_closed_loop(E1, E2, P1, P2),
                   stackelberg_vs_ias=committed_vs_ias(E1, E2, P1, P2, phi),
                   V_S=VS, phi1=phi[0], phi2=phi[1])
        rows.append(row)
        print("%6.2f %8.4f %10.4f %11.4f %8.4f" % (x, row["V_FA"], row["joint_closed_loop"],
                                                  row["stackelberg_vs_ias"], row["V_S"]))
    path = data_path("payoff_sweep.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("%.10g" % v) for k, v in r.items()})
    print("wrote %s (%.0f s)" % (path, time.time() - t0))


if __name__ == "__main__":
    main()
