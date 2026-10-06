"""Tier 9's proven bound on a run of a linear oscillator (A9.6, A9.7).

A 1 kg block on 100 N/m, let go 0.1 m from its balance, is stepped for 10 s at dt = 1 ms by
each of Tier 5's three integrators. At every step the proven bound, carried from the run's
own state, holds the closed form x = 0.1 cos(10 t) m: under velocity Verlet the bound
reaches about 0.2 mm in 10 s, under symplectic Euler and forward Euler some centimetres,
each growing as the steps add up. Damped (4 kg/s) and driven at its own 10 rad/s by 1 N, the
bound holds the closed form too. Verlet's step less the exact flow, on a unit displacement,
is (1 - h^2/2 - cos h, omega (sin h - h + h^3/4)) with h = omega dt, as the per-mode
analysis gives it. A step with omega dt at or past 2 is refused for Verlet and symplectic
Euler, where they are unstable.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier9_oscillation import closed_form, linear
from engine.tier9_oscillation.units import PER_SECOND

OMEGA = decimal("10", PER_SECOND)


def run(method, gamma="0", drive=None, steps=10000):
    """Step u'' = -omega^2 u - 2 gamma u' (+ the drive) from u = 0.1 m at rest, carrying the
    bound; returns the largest ratio of the true error to the bound, and the last bound."""
    gamma = decimal(gamma, PER_SECOND)
    bound = linear.LineBound(method, OMEGA, gamma, drive)
    accelerate = bound.accelerate(True)
    h = decimal("0.001", SECOND)
    u, w, t = decimal("0.1", METRE), Quantity(0.0, METRE_PER_SECOND), Quantity(0.0, SECOND)
    worst, zero = 0.0, Quantity(0.0, DIMENSIONLESS)
    for _ in range(steps):
        u1, w1 = linear.scheme(method, accelerate, u, w, t, h)
        extra_u, extra_w = Quantity(u1.radius, METRE), Quantity(w1.radius, METRE_PER_SECOND)
        bound_u, bound_w = bound.step(u, w, t, h, extra_u, extra_w)
        u, w, t = Quantity(u1.value, METRE), Quantity(w1.value, METRE_PER_SECOND), t + h
        if drive is None:
            exact_u, exact_w = closed_form.damped(decimal("0.1", METRE),
                                                  Quantity(0.0, METRE_PER_SECOND), OMEGA, gamma, t)  # fmt: skip
        else:
            f, rate, _ = drive
            exact_u, exact_w = closed_form.driven(decimal("0.1", METRE),
                                                  Quantity(0.0, METRE_PER_SECOND), OMEGA, gamma, f, rate, zero, t)  # fmt: skip
        worst = max(worst, (abs(u - exact_u).upper - exact_u.radius) / bound_u.value,
                    (abs(w - exact_w).upper - exact_w.radius) / bound_w.value)  # fmt: skip
    return worst, bound_u


@pytest.mark.parametrize("method", ["velocity verlet", "symplectic euler", "explicit euler"])
def test_the_proven_bound_holds_the_closed_form_for_ten_seconds_under_each_integrator(method):
    worst, last = run(method)
    assert worst <= 1.0
    if method == "velocity verlet":
        assert last.value < 3e-4


def test_the_bound_holds_a_damped_and_a_resonantly_driven_swing():
    assert run("velocity verlet", gamma="2", steps=3000)[0] <= 1.0
    drive = (decimal("1", METRE / SECOND / SECOND), OMEGA, Quantity(0.0, DIMENSIONLESS))
    assert run("velocity verlet", drive=drive, steps=3000)[0] <= 1.0


def test_verlets_step_less_the_exact_flow_is_the_per_mode_analysiss():
    bound = linear.LineBound("velocity verlet", decimal("1", PER_SECOND), Quantity(0.0, PER_SECOND),
                             None)  # fmt: skip
    (du, dw), _ = bound.matrices(decimal("0.1", SECOND))
    h = 0.1
    assert du.lower <= 1 - h * h / 2 - math.cos(h) <= du.upper
    assert dw.lower <= math.sin(h) - h + h**3 / 4 <= dw.upper


def test_a_step_past_the_stable_limit_is_refused():
    with pytest.raises(ValueError, match="A9.7"):
        linear.checked_step("velocity verlet", OMEGA, decimal("0.2", SECOND))
    linear.checked_step("explicit euler", OMEGA, decimal("0.2", SECOND))  # runs, and grows
    linear.checked_step("symplectic euler", OMEGA, decimal("0.199", SECOND))
