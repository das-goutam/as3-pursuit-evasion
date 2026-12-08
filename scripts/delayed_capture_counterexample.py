"""Delayed-capture counterexample of the supplementary material.

This counterexample supports the remark on the restriction of the pursuer responses.
For the configuration below with nu = 0.7, the Stackelberg headings phi* give the same
value V_S under both assignments. Within the restricted class of pursuer responses, E2
is captured first under assignment a. If P2 instead delays this capture until P1
captures E1, the payoff exceeds V_S. The script uses the FINE search settings, runs in
a few seconds, and writes data/delayed_capture_counterexample.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402

from as3.configs import COUNTEREXAMPLE as C  # noqa: E402
from as3.model import NU  # noqa: E402
from as3.plotting import data_path  # noqa: E402
from as3.stackelberg import (FINE, best_delayed_capture, heading_vector, interception_time,  # noqa: E402
                             stackelberg_headings, vs_assignment)


def main():
    E1, E2, P1, P2 = C["E1"], C["E2"], C["P1"], C["P2"]
    phi, VS = stackelberg_headings(E1, E2, P1, P2, FINE)
    VSa = vs_assignment(E1, E2, P1, P2, phi, "a", FINE)
    VSb = vs_assignment(E1, E2, P1, P2, phi, "b", FINE)
    t11, t12 = interception_time(E1, P1, phi[0]), interception_time(E2, P2, phi[1])
    # P2 delays the capture of E2 until P1 captures E1 at t = t11
    xE1, xE2 = E1 + NU * t11 * heading_vector(phi[0]), E2 + NU * t11 * heading_vector(phi[1])
    reach = np.linalg.norm(xE2 - P2)
    J, T, pairing = best_delayed_capture(E1, E2, P1, P2, phi)
    out = dict(phi_star=phi.tolist(), V_S=VS, V_Sa=VSa, V_Sb=VSb,
               t1_E1_by_P1=t11, t1_E2_by_P2=t12, delayed_capture_time=t11,
               dist_xE2_to_P2_at_delay=reach, y_E1=xE1[1], y_E2=xE2[1], delayed_payoff=xE1[1] + xE2[1],
               best_delayed=dict(payoff=J, T=T, pairing=pairing, gap_over_VS=J - VS))
    with open(data_path("delayed_capture_counterexample.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("phi* = (%.5f, %.5f)" % tuple(phi))
    print("V_S = %.4f, V_S,a = %.4f, V_S,b = %.4f" % (VS, VSa, VSb))
    print("assignment a capture times: t1(1) = %.4f, t1(2) = %.4f" % (t11, t12))
    print("delay to t = %.4f: ||x_E2(t) - x_P2(0)|| = %.4f < %.4f, y_E1 = %.4f, y_E2 = %.4f, payoff = %.4f"
          % (t11, reach, t11, xE1[1], xE2[1], xE1[1] + xE2[1]))
    print("best common capture time over T: payoff %.4f at T = %.4f (assignment %s), %.4f above V_S"
          % (J, T, pairing, J - VS))


if __name__ == "__main__":
    main()
