"""Consistency checks of the model, which run with pytest or as a script."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402

from as3.configs import sweep_state  # noqa: E402
from as3.lie import lie_derivatives, lie_derivatives_fd  # noqa: E402
from as3.model import GAMMA, as3_slice, delta_s, unpack, value_a, value_b  # noqa: E402

RNG = np.random.default_rng(0)
STATES = [RNG.uniform(-4, 4, 8) for _ in range(100)]


def test_value_difference_is_delta_s():
    """V_a - V_b = -gamma * Delta_S for any state."""
    for z in STATES:
        E1, E2, P1, P2 = unpack(z)
        assert abs(value_a(E1, E2, P1, P2) - value_b(E1, E2, P1, P2)
                   + GAMMA * delta_s(E1, E2, P1, P2)) < 1e-12


def test_closed_form_lie_derivatives():
    """The closed form of the supplementary material matches finite differences."""
    for z in STATES:
        closed, fd = np.array(lie_derivatives(z)), np.array(lie_derivatives_fd(z))
        assert np.max(np.abs(closed - fd)) < 1e-6 * max(1.0, np.max(np.abs(fd)))


def test_as3_slice():
    """Every point of the AS3 slice satisfies Delta_S = 0."""
    for z in STATES[:20]:
        E1, _, P1, P2 = unpack(z)
        for E2 in as3_slice(E1, P1, P2, n=50):
            assert abs(delta_s(E1, E2, P1, P2)) < 1e-9


def test_sweep_start_is_on_as3():
    """At x_E2 = 2 the sweep configuration is symmetric and lies on AS3."""
    assert abs(delta_s(*sweep_state(2.0))) < 1e-12


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("passed", name)
