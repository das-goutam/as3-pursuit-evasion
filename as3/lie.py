"""Closed-loop vector fields, cross-assignment Lie derivatives and sliding on AS3.

The vector fields f_a and f_b describe the joint closed loop when both teams play the
one-versus-one equilibrium headings of assignment a or b, respectively. The signs of the
cross-assignment Lie derivatives L_{f_a}V_b and L_{f_b}V_a determine the local type of
AS3, which is attraction when both are positive, divergence when both are negative, and
transition otherwise. On attraction-type AS3, the Filippov solution slides with the
fraction lambda* = L_{f_b}V_a / (L_{f_a}V_b + L_{f_b}V_a) of time under assignment a,
and V_max increases at the rate L_{f_a}V_b L_{f_b}V_a / (L_{f_a}V_b + L_{f_b}V_a).
"""
import numpy as np

from .model import GAMMA, NU, assignment_headings, delta_s, unpack, value_a, value_b


def vector_field(z, assignment):
    """Joint closed-loop velocity dz/dt under assignment a or b."""
    E1, E2, P1, P2 = unpack(z)
    dE1, dE2, dP1, dP2 = assignment_headings(E1, E2, P1, P2, assignment)
    return np.concatenate([NU * dE1, NU * dE2, dP1, dP2])


def _Va(z):
    return value_a(*unpack(z))


def _Vb(z):
    return value_b(*unpack(z))


def gradient(f, z, h=1e-6):
    """Central finite-difference gradient of a scalar function of z."""
    z = np.asarray(z, dtype=float)
    g = np.zeros(z.size)
    for i in range(z.size):
        zp, zm = z.copy(), z.copy()
        zp[i] += h
        zm[i] -= h
        g[i] = (f(zp) - f(zm)) / (2 * h)
    return g


def lie_derivatives_fd(z):
    """(L_{f_a}V_b, L_{f_b}V_a) by finite differences, as a check of the closed form."""
    return gradient(_Vb, z) @ vector_field(z, "a"), gradient(_Va, z) @ vector_field(z, "b")


def lie_derivatives(z, nu=NU):
    """(L_{f_a}V_b, L_{f_b}V_a) from the closed form in the supplementary material."""
    return lie_derivatives_xy(*unpack(z), nu=nu)


def lie_derivatives_xy(E1, E2, P1, P2, nu=NU):
    """Closed-form Lie derivatives for positions given as arrays of shape (..., 2).

    Positions broadcast against each other, so a grid of x_E2 values can be
    evaluated in one call with E1, P1 and P2 fixed.
    """
    E = (np.asarray(E1, float), np.asarray(E2, float))
    P = (np.asarray(P1, float), np.asarray(P2, float))
    u, w, D = {}, {}, {}
    for i in (1, 2):
        for j in (1, 2):
            r = E[i - 1] - P[j - 1]
            d = np.hypot(r[..., 0], r[..., 1])
            with np.errstate(divide="ignore", invalid="ignore"):   # NaN where an evader sits on a pursuer
                u[i, j], w[i, j] = r[..., 0] / d, r[..., 1] / d
            D[i, j] = np.sqrt(1 + nu**2 - 2 * nu * w[i, j])

    def c(p, q):                     # u_p u_q + w_p w_q - 1
        return u[p] * u[q] + w[p] * w[q] - 1

    N1 = nu * (w[1, 1] - w[2, 2]) - nu**2 * c((1, 1), (1, 2)) + c((2, 2), (1, 2))
    N2 = nu * (w[2, 2] - w[1, 1]) - nu**2 * c((2, 2), (2, 1)) + c((1, 1), (2, 1))
    N3 = -nu * (w[2, 1] - w[1, 2]) - nu**2 * c((1, 1), (1, 2)) + c((1, 1), (2, 1))
    N4 = -nu * (w[1, 2] - w[2, 1]) - nu**2 * c((2, 1), (2, 2)) + c((1, 2), (2, 2))
    gamma = nu / (1 - nu**2)
    LfaVb = gamma * (N3 / D[1, 1] + N4 / D[2, 2])
    LfbVa = gamma * (N1 / D[1, 2] + N2 / D[2, 1])
    return LfaVb, LfbVa


def normal_rates(z):
    """Rates of Delta_S under f_a and f_b, given by (L_{f_a}V_b, -L_{f_b}V_a) / gamma."""
    LfaVb, LfbVa = lie_derivatives(z)
    return LfaVb / GAMMA, -LfbVa / GAMMA


def as3_type(LfaVb, LfbVa):
    """Local type of AS3, which is 'attraction', 'divergence' or 'transition'."""
    if LfaVb > 0 and LfbVa > 0:
        return "attraction"
    if LfaVb < 0 and LfbVa < 0:
        return "divergence"
    return "transition"


def sliding_fraction(LfaVb, LfbVa):
    """lambda*, the fraction of time under assignment a during sliding."""
    return LfbVa / (LfaVb + LfbVa)


def sliding_rate(LfaVb, LfbVa):
    """Closed-form rate of V_max during sliding."""
    return LfaVb * LfbVa / (LfaVb + LfbVa)


def simulate_switching(z0, dt, delta, T, lie="closed", record_state=False):
    """Joint closed loop with the IAS switching threshold delta, recorded every step.

    Returns arrays t, ds (Delta_S), La (L_{f_a}V_b), Lb (L_{f_b}V_a), vmax and
    mode (1 under assignment a, 0 under b), and the state z when record_state is True.
    The run stops at time T.
    """
    lie_fn = lie_derivatives if lie == "closed" else lie_derivatives_fd
    z = np.array(z0, dtype=float)
    k = "a" if _Va(z) >= _Vb(z) else "b"
    rec = {key: [] for key in ("t", "ds", "La", "Lb", "vmax", "mode")}
    if record_state:
        rec["z"] = []
    for s in range(int(round(T / dt))):
        va, vb = _Va(z), _Vb(z)
        if k == "a" and vb > va + delta:
            k = "b"
        elif k == "b" and va > vb + delta:
            k = "a"
        La, Lb = lie_fn(z)
        rec["t"].append(s * dt)
        rec["ds"].append(delta_s(*unpack(z)))
        rec["La"].append(La)
        rec["Lb"].append(Lb)
        rec["vmax"].append(max(va, vb))
        rec["mode"].append(1 if k == "a" else 0)
        if record_state:
            rec["z"].append(z.copy())
        z = z + dt * vector_field(z, k)
    return {key: np.array(v) for key, v in rec.items()}
