"""Joint assignment-following closed loop under the instantaneous assignment strategy (IAS).

At every step, the IAS selects the assignment with the larger fixed-assignment value,
and both teams play the one-versus-one equilibrium headings of that assignment. A
switching threshold delta >= 0 keeps the current assignment until the other assignment
is better by more than delta, which is the nonanticipative selection used on AS3.
After the first capture, the remaining pair plays the one-versus-one game, and thus
the payoff is y_Ec(t1) + V_1v1(x_Po(t1), x_Eo(t1)).
"""
import numpy as np

from .model import NU, assignment_headings, capture_point, pair_distances, value_1v1, value_a, value_b


def ias_closed_loop(E1, E2, P1, P2, dt=2e-4, tol=None, delta=0.0, record=False,
                    max_steps=2_000_000):
    """Integrate the joint closed loop with forward Euler until the first capture.

    Returns the payoff, or (payoff, trajectory) when record is True. A capture
    occurs when an evader-pursuer distance drops below tol (default 3 dt).
    """
    E1, E2, P1, P2 = (np.array(v, dtype=float) for v in (E1, E2, P1, P2))
    tol = 3 * dt if tol is None else tol
    k = "a" if value_a(E1, E2, P1, P2) >= value_b(E1, E2, P1, P2) else "b"
    if record:
        rec = {"E1": [E1.copy()], "E2": [E2.copy()], "P1": [P1.copy()], "P2": [P2.copy()],
               "assignment": []}
    for step in range(max_steps):
        va, vb = value_a(E1, E2, P1, P2), value_b(E1, E2, P1, P2)
        if k == "a" and vb > va + delta:
            k = "b"
        elif k == "b" and va > vb + delta:
            k = "a"
        dE1, dE2, dP1, dP2 = assignment_headings(E1, E2, P1, P2, k)
        E1 = E1 + NU * dt * dE1
        E2 = E2 + NU * dt * dE2
        P1 = P1 + dt * dP1
        P2 = P2 + dt * dP2
        if record:
            for name, v in (("E1", E1), ("E2", E2), ("P1", P1), ("P2", P2)):
                rec[name].append(v.copy())
            rec["assignment"].append(0 if k == "a" else 1)
        d = pair_distances(E1, E2, P1, P2)
        pair = min(d, key=d.get)
        if d[pair] < tol:
            i, j = pair                               # E_i captured by P_j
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
    raise RuntimeError("the closed loop did not reach a capture")
