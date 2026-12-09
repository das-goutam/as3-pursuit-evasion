"""Stackelberg evader strategy with constant headings in phase I.

The evaders commit to constant headings phi = (phi_1, phi_2) in [-pi, 0]^2. For each
assignment, the first capture happens at the earliest interception time t_1, and the
pursuer of the remaining pair moves for t_1 to the point of its reachable disk that
maximizes the value of the one-versus-one game played in phase II. The bound V_S is the
minimum over phi of the larger of the two assignment values.
"""
import numpy as np
from scipy.optimize import minimize, minimize_scalar

from .model import ALPHA, BETA, GAMMA, NU, capture_point, pair_distances, unit, value_1v1, value_a, value_b

# Search settings. DEFAULT is used for the payoff sweep (Fig. 10), and FINE is used for the
# delayed-capture counterexample and the 200-configuration study (supplementary material).
DEFAULT = dict(phase2_grid=721, phase2_bracket=0.02, phase2_xtol=1e-12,
               grid=25, starts=1, xatol=1e-9, maxiter=4000)
FINE = dict(phase2_grid=4001, phase2_bracket=0.005, phase2_xtol=1e-13,
            grid=61, starts=6, xatol=1e-10, maxiter=3000)


def heading_vector(phi):
    return np.array([np.cos(phi), np.sin(phi)])


def interception_time(E, P, phi):
    """Time at which P intercepts an evader E moving with the constant heading phi."""
    d = np.linalg.norm(E - P)
    if d < 1e-12:
        return 0.0
    cs = np.clip(np.dot(unit(P - E), heading_vector(phi)), -1, 1)
    return d * (-GAMMA * cs + np.sqrt(GAMMA**2 * cs**2 + ALPHA))


def phase2_best(P0, Ej, t1, opts=DEFAULT):
    """Largest one-versus-one value that the free pursuer secures by moving for t1 from P0.

    Ej is the remaining evader's position at t1. The maximizer lies on the boundary
    of the reachable disk, so the search is over the pursuer heading.
    Returns (value, heading).
    """
    g = np.linspace(-np.pi, np.pi, opts["phase2_grid"])
    Pg = P0 + t1 * np.stack([np.cos(g), np.sin(g)], 1)
    vals = -(ALPHA * Ej[1] - BETA * Pg[:, 1] - GAMMA * np.linalg.norm(Ej - Pg, axis=1))
    i = int(np.argmin(vals))

    def neg(a):
        return -value_1v1(P0 + t1 * heading_vector(a), Ej)

    h = opts["phase2_bracket"]
    r = minimize_scalar(neg, bracket=(g[i] - h, g[i], g[i] + h), method="brent",
                        options={"xtol": opts["phase2_xtol"]})
    if r.fun < vals[i]:
        return -r.fun, float(r.x)
    return -vals[i], float(g[i])


def phase2_value(P0, Ej, t1, opts=DEFAULT):
    return phase2_best(P0, Ej, t1, opts)[0]


def vs_assignment(E1, E2, P1, P2, phi, assignment, opts=DEFAULT):
    """V_{S,a} or V_{S,b}, i.e., the payoff of the committed headings phi under one assignment."""
    Es = [E1, E2]
    Ps = [P1, P2] if assignment == "a" else [P2, P1]   # Ps[i] is paired with E_{i+1}
    t = [interception_time(Es[i], Ps[i], phi[i]) for i in (0, 1)]
    i = int(np.argmin(t))
    j = 1 - i
    t1 = t[i]
    first = (Es[i] + NU * t1 * heading_vector(phi[i]))[1]
    second = phase2_value(Ps[j], Es[j] + NU * t1 * heading_vector(phi[j]), t1, opts)
    return first + second


def vs_objective(E1, E2, P1, P2, phi, opts=DEFAULT):
    phi = np.clip(phi, -np.pi, 0.0)
    return max(vs_assignment(E1, E2, P1, P2, phi, "a", opts),
               vs_assignment(E1, E2, P1, P2, phi, "b", opts))


def stackelberg_headings(E1, E2, P1, P2, opts=DEFAULT):
    """Minimize max(V_{S,a}, V_{S,b}) over [-pi, 0]^2.

    A grid search picks the best starting points, and Nelder-Mead refines each.
    Returns (phi_star, V_S).
    """
    def obj(p):
        return vs_objective(E1, E2, P1, P2, p, opts)

    g = np.linspace(-np.pi, 0, opts["grid"])
    G = np.array([[obj(np.array([a, b])) for b in g] for a in g])
    if opts["starts"] == 1:
        flat = [np.unravel_index(int(np.argmin(G)), G.shape)]
    else:
        flat = np.dstack(np.unravel_index(np.argsort(G, axis=None), G.shape))[0][:opts["starts"]]
    ia, ib = flat[0]
    best_val, best_phi = float(G.min()), np.array([g[ia], g[ib]])
    for ia, ib in flat:
        r = minimize(obj, np.array([g[ia], g[ib]]), method="Nelder-Mead",
                     options={"xatol": opts["xatol"], "fatol": 1e-12, "maxiter": opts["maxiter"]})
        if r.fun < best_val:
            best_val, best_phi = float(r.fun), np.clip(r.x, -np.pi, 0.0)
    return best_phi, best_val


def stackelberg_construction(E1, E2, P1, P2, phi, assignment, opts=DEFAULT):
    """Agent paths behind V_{S,k} for committed headings phi and assignment k.

    In phase I, every agent moves on a straight line. The evaders hold phi, the
    pursuer of the earlier interception heads to the interception point, and the
    free pursuer heads to the point of its reachable disk that maximizes the
    phase-II value. In phase II, the remaining pair moves straight to its
    one-versus-one capture point. Returns a dict of start and end points, whose
    'value' equals vs_assignment(E1, E2, P1, P2, phi, assignment, opts).
    """
    Es = [np.asarray(E1, float), np.asarray(E2, float)]
    pidx = [0, 1] if assignment == "a" else [1, 0]       # pursuer paired with E_{i+1}
    Ps = [np.asarray(P1, float), np.asarray(P2, float)]
    t = [interception_time(Es[i], Ps[pidx[i]], phi[i]) for i in (0, 1)]
    i = int(np.argmin(t))
    j = 1 - i
    t1 = t[i]
    xE = [Es[k] + NU * t1 * heading_vector(phi[k]) for k in (0, 1)]
    value2, head = phase2_best(Ps[pidx[j]], xE[j], t1, opts)
    xP = [None, None]
    xP[pidx[i]] = xE[i]                                    # interception point
    xP[pidx[j]] = Ps[pidx[j]] + t1 * heading_vector(head)
    B = capture_point(xP[pidx[j]], xE[j])
    return dict(t1=t1, captured_evader=i + 1, capturing_pursuer=pidx[i] + 1,
                start=dict(E1=Es[0], E2=Es[1], P1=Ps[0], P2=Ps[1]),
                end_phase1=dict(E1=xE[0], E2=xE[1], P1=xP[0], P2=xP[1]),
                capture_point_phase2=B, value=xE[i][1] + value2)


def committed_vs_ias(E1, E2, P1, P2, phi, dt=2e-4, record=False, max_steps=2_000_000):
    """Payoff when the evaders hold the headings phi and the pursuers play the IAS feedback.

    Phase I ends at the first capture. The payoff adds the one-versus-one value of the
    remaining pair, which is the outcome of equilibrium play in phase II. With record
    set to True, the function also returns the positions at every step, the assignment
    on each step (0 for a, 1 for b), and the phase-II capture point.
    """
    E1, E2, P1, P2 = (np.array(v, dtype=float) for v in (E1, E2, P1, P2))
    v1, v2 = NU * heading_vector(phi[0]), NU * heading_vector(phi[1])
    tol = 3 * dt
    if record:
        rec = {"E1": [E1.copy()], "E2": [E2.copy()], "P1": [P1.copy()], "P2": [P2.copy()],
               "assignment": []}
    for step in range(max_steps):
        if value_a(E1, E2, P1, P2) >= value_b(E1, E2, P1, P2):
            k = 0
            dP1, dP2 = unit(capture_point(P1, E1) - P1), unit(capture_point(P2, E2) - P2)
        else:
            k = 1
            dP2, dP1 = unit(capture_point(P2, E1) - P2), unit(capture_point(P1, E2) - P1)
        E1 = E1 + dt * v1
        E2 = E2 + dt * v2
        P1 = P1 + dt * dP1
        P2 = P2 + dt * dP2
        if record:
            for name, v in (("E1", E1), ("E2", E2), ("P1", P1), ("P2", P2)):
                rec[name].append(v.copy())
            rec["assignment"].append(k)
        d = pair_distances(E1, E2, P1, P2)
        pair = min(d, key=d.get)
        if d[pair] < tol:
            i, j = pair
            Ec, Eo = (E1, E2) if i == 1 else (E2, E1)
            Po = P2 if j == 1 else P1
            payoff = Ec[1] + value_1v1(Po, Eo)
            if not record:
                return payoff
            traj = {key: np.array(val) for key, val in rec.items()}
            traj["t"] = dt * np.arange(len(traj["E1"]))
            traj["captured_pair"] = np.array(pair)
            traj["t1"] = (step + 1) * dt
            traj["capture_point_phase2"] = capture_point(Po, Eo)
            traj["payoff"] = payoff
            return payoff, traj
    raise RuntimeError("the committed-heading simulation did not reach a capture")


def best_delayed_capture(E1, E2, P1, P2, phi, tmax=25.0, n=200_000):
    """Best payoff when both captures happen together at a common time T.

    The pursuers may delay the earlier capture. For each pairing, T is admissible
    when both pursuers can reach their evaders by T. Returns (payoff, T, pairing)
    over a grid of T in (0, tmax].
    """
    v = [heading_vector(a) for a in phi]
    T = np.linspace(0.01, tmax, n)[:, None]
    A = E1 + NU * T * v[0]
    B = E2 + NU * T * v[1]
    best = (-1e18, None, None)
    for label, (Pa, Pb) in (("a", (P1, P2)), ("b", (P2, P1))):
        ok = (np.linalg.norm(A - Pa, axis=1) <= T[:, 0]) & (np.linalg.norm(B - Pb, axis=1) <= T[:, 0])
        if ok.any():
            y = np.where(ok, A[:, 1] + B[:, 1], -np.inf)
            k = int(y.argmax())
            if y[k] > best[0]:
                best = (float(y[k]), float(T[k, 0]), label)
    return best
