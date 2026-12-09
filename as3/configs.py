"""Initial conditions used in the paper (nu = 0.7 throughout)."""
import numpy as np

# Figs. 2 and 4, with P1, P2 and E1 fixed and E2 varying over the (x_E2, y_E2) plane
PROJECTION = dict(P1=np.array([0.0, 0.5]), P2=np.array([4.0, -0.9]), E1=np.array([1.7, 3.9]))

# Animation of the three AS3 types, with P1, P2 and E1 as in Figs. 2 and 4 and E2 placed in
# D_b next to an attraction-, transition- or divergence-type point of the AS3 curve
AS3_TYPE_STARTS = dict(attraction=np.array([1.598, 2.168]), transition=np.array([1.151, -0.26]),
                       divergence=np.array([0.687, -1.147]))

# Fig. 5, inverse-T configuration on AS3
GUARANTEED_LOSS = dict(E1=np.array([2.0, 2.5]), E2=np.array([2.0, 4.5]),
                       P1=np.array([0.0, 0.0]), P2=np.array([4.0, 0.0]))

# Section VIII (Figs. 8 to 10), where E2 = [x_E2, 5] with x_E2 in [2, 5] and x_E2 = 2 lies on AS3
SWEEP = dict(E1=np.array([2.0, 3.0]), P1=np.array([0.0, 0.0]), P2=np.array([4.0, 0.0]), y_E2=5.0)
SWEEP_X = [2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.2, 3.5, 4.0, 4.5, 5.0]


def sweep_state(x_e2):
    """(E1, E2, P1, P2) of the parametric study for a given x_E2."""
    return SWEEP["E1"], np.array([x_e2, SWEEP["y_E2"]]), SWEEP["P1"], SWEEP["P2"]


# Section VIII-A, initial state z = [x_E1, x_E2, x_P1, x_P2] near attraction-type AS3
SLIDING_Z0 = np.array([-2.44, 5.16, -1.17, 2.07, 1.55, 0.16, -1.92, -1.99])

# Supplementary material, delayed-capture counterexample
COUNTEREXAMPLE = dict(E1=np.array([-1.3221, 0.9308]), E2=np.array([-1.0887, 5.3830]),
                      P1=np.array([2.5567, 2.1149]), P2=np.array([-3.9864, -1.2909]))
