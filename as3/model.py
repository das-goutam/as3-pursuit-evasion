"""Geometry and fixed-assignment values of the two-pursuer two-evader game.

The state follows the paper, z = [x_E1, x_E2, x_P1, x_P2] in R^8. The pursuers
move with unit speed and the evaders with speed NU < 1. The payoff is the sum of
the evaders' y-coordinates at capture, which the pursuers try to maximize while the
evaders try to minimize it. Assignment a pairs (E1, P1) and (E2, P2), and
assignment b pairs (E1, P2) and (E2, P1).
"""
import numpy as np

NU = 0.7                        # speed ratio v_E / v_P used throughout the paper
ALPHA = 1.0 / (1.0 - NU**2)     # Apollonius circle center = ALPHA x_E - BETA x_P
BETA = NU**2 * ALPHA
GAMMA = NU * ALPHA              # Apollonius circle radius = GAMMA ||x_E - x_P||
EY = np.array([0.0, 1.0])

# (evader index, pursuer index) pairs of each assignment, 0-based
PAIRS = {"a": ((0, 0), (1, 1)), "b": ((0, 1), (1, 0))}


def unpack(z):
    """Split z = [x_E1, x_E2, x_P1, x_P2] into four positions."""
    z = np.asarray(z, dtype=float)
    return z[0:2], z[2:4], z[4:6], z[6:8]


def pack(E1, E2, P1, P2):
    return np.concatenate([E1, E2, P1, P2]).astype(float)


def unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-14 else np.zeros(2)


def apollonius(E, P):
    """Center and radius of the Apollonius circle (AC) of the pair (E, P)."""
    E, P = np.asarray(E, float), np.asarray(P, float)
    return ALPHA * E - BETA * P, GAMMA * np.linalg.norm(E - P)


def capture_point(P, E):
    """Lowest point B of the AC, which is the one-versus-one equilibrium capture point."""
    center, radius = apollonius(E, P)
    return center - radius * EY


def value_1v1(P, E):
    """One-versus-one value, i.e., the y-coordinate of the capture point B."""
    return ALPHA * E[1] - BETA * P[1] - GAMMA * np.linalg.norm(E - P)


def value_a(E1, E2, P1, P2):
    """Fixed-assignment value under assignment a, V_a."""
    return value_1v1(P1, E1) + value_1v1(P2, E2)


def value_b(E1, E2, P1, P2):
    """Fixed-assignment value under assignment b, V_b."""
    return value_1v1(P2, E1) + value_1v1(P1, E2)


def value_max(E1, E2, P1, P2):
    """V_max = max(V_a, V_b), the fixed-assignment value V_FA at the initial state."""
    return max(value_a(E1, E2, P1, P2), value_b(E1, E2, P1, P2))


def delta_s(E1, E2, P1, P2):
    """Delta_S = d11 + d22 - d12 - d21, so that V_a - V_b = -GAMMA * Delta_S.

    AS3 is the set Delta_S = 0. Assignment a gives the larger value where
    Delta_S < 0 (region D_a) and assignment b where Delta_S > 0 (region D_b).
    """
    d = np.linalg.norm
    return d(E1 - P1) + d(E2 - P2) - d(E1 - P2) - d(E2 - P1)


def delta_s_grid(XE2, YE2, E1, P1, P2):
    """Delta_S on a grid of x_E2 positions with E1, P1, P2 fixed (vectorized)."""
    def dist(X, Y, Q):
        return np.hypot(X - Q[0], Y - Q[1])
    d11 = np.linalg.norm(np.asarray(E1) - np.asarray(P1))
    d12 = np.linalg.norm(np.asarray(E1) - np.asarray(P2))
    return d11 + dist(XE2, YE2, P2) - d12 - dist(XE2, YE2, P1)


def as3_slice(E1, P1, P2, s_max=4.0, n=400):
    """Positions of E2 with Delta_S = 0 when E1, P1 and P2 are fixed.

    The condition is ||x - P2|| - ||x - P1|| = d12 - d11, so the slice is one branch of
    a hyperbola with foci P1 and P2. The state lies on AS3 if and only if E2 lies on
    this curve. Returns n points of the branch, or an empty array if it does not exist.
    """
    E1, P1, P2 = (np.asarray(v, float) for v in (E1, P1, P2))
    c = np.linalg.norm(E1 - P2) - np.linalg.norm(E1 - P1)
    f, a = np.linalg.norm(P2 - P1) / 2, abs(c) / 2
    if a >= f:
        return np.empty((0, 2))
    b = np.sqrt(f**2 - a**2)
    eu = (P2 - P1) / (2 * f)
    ev = np.array([-eu[1], eu[0]])
    s = np.linspace(-s_max, s_max, n)
    u, v = -np.sign(c) * a * np.cosh(s), b * np.sinh(s)
    return (P1 + P2) / 2 + u[:, None] * eu + v[:, None] * ev


def assignment_headings(E1, E2, P1, P2, assignment):
    """Unit headings (E1, E2, P1, P2) when every pair plays its one-versus-one equilibrium.

    Each agent of a pair heads to the capture point B of that pair.
    """
    if assignment == "a":
        B1, B2 = capture_point(P1, E1), capture_point(P2, E2)
        return unit(B1 - E1), unit(B2 - E2), unit(B1 - P1), unit(B2 - P2)
    B1, B2 = capture_point(P2, E1), capture_point(P1, E2)
    return unit(B1 - E1), unit(B2 - E2), unit(B2 - P1), unit(B1 - P2)


def pair_distances(E1, E2, P1, P2):
    """Distances d_ij = ||x_Ei - x_Pj|| keyed by the 1-based pair (i, j)."""
    d = np.linalg.norm
    return {(1, 1): d(E1 - P1), (2, 2): d(E2 - P2), (1, 2): d(E1 - P2), (2, 1): d(E2 - P1)}
