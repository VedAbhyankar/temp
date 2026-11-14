"""Tier 10 - a pull as r^-n, the turning apse, and the vector only the inverse square keeps.

A 1 kg body about a centre that pulls 1 N at 1 m, released at 1 m going sideways at
1.02 m/s, 2% above the circular speed: a nearly circular orbit with its perihelion at
phi = 0. At n = 2 the next perihelion is at 360 degrees and the eccentricity vector has
not moved. At n = 2.1 the next perihelion lies 19.473 degrees further on, the formula
2 pi / sqrt(3 - n) - 2 pi (the plan's 19.474 rounds 19.4733 the wrong way), and the eccentricity vector has turned with it. The Poisson
bracket of e with H, worked in quantities, holds zero at n = 2 and surely excludes it at
n = 2.1 (A10.13, A10.16), checked at r = 1.2 m: {e, H} is a multiple of the gap between
the pull and the inverse square's, F(r) - F0 a^2 / r^2, which is zero at r = a.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity, decimal
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier10_analytical import brackets, integrators
from engine.tier10_analytical.central import CentralPower, eccentricity_vector, orbit
from engine.tier10_analytical.coordinates import State

DT = 0.002


def body(exponent):
    force = CentralPower(decimal("1", NEWTON), decimal("1", METRE), exponent)
    return orbit(force, decimal("1", KILOGRAM))


def perihelia(system, turns):
    """The angle phi at each perihelion after the start, where r_dot turns from - to +."""
    state = State([1.0, 0.0], [0.0, 1.02], 0.0)
    found, last = [], state
    while len(found) < turns:
        state = integrators.rk4(system, last, DT)
        a, b = last.q_dot[0], state.q_dot[0]
        if a < 0.0 <= b:
            share = -a / (b - a)
            found.append(last.q[1] + share * (state.q[1] - last.q[1]))
        last = state
    return found, state


def direction(system, state):
    phase = system.to_phase(state)
    e = eccentricity_vector(system, phase.q, phase.p)
    return math.atan2(e[1], e[0]), math.hypot(e[0], e[1])


def test_the_inverse_square_closes_its_orbit_and_keeps_its_eccentricity_vector():
    system = body(2.0)
    (phi,), state = perihelia(system, 1)
    assert abs(math.degrees(phi) - 360.0) < 1e-3
    angle, size = direction(system, state)
    start_angle, start_size = direction(system, State([1.0, 0.0], [0.0, 1.02], 0.0))
    assert abs(start_size - (1.02**2 - 1.0)) < 1e-12 and start_angle == 0.0
    assert abs(angle - start_angle) < 1e-5 and abs(size - start_size) < 1e-6


def test_at_n_2_point_1_the_axis_turns_19_473_degrees_an_orbit():
    system = body(2.1)
    expected = math.degrees(system.force.apse_turn())
    assert abs(expected - 19.4733) < 1e-4  # the plan's 19.474 is a slip of rounding
    (phi,), state = perihelia(system, 1)
    assert abs(math.degrees(phi) - 360.0 - expected) < 0.02  # nearly circular: e^2 aside
    angle, _ = direction(system, state)
    assert abs(math.degrees(angle) - expected) < 0.05  # e turns with the apse


def bracket_with_h(system):
    dims = system.coordinates.momentum_dimensions()
    q = [Quantity(1.2, METRE), Quantity(0.3)]  # at r = a both laws pull alike
    p = [Quantity(0.05, dims[0]), Quantity(1.02, dims[1])]

    def e_x(q, p, t):
        return eccentricity_vector(system, q, p)[0]

    def h(q, p, t):
        return system.hamiltonian(q, p, t)

    return brackets.poisson_bracket(e_x, h, q, p, 0.0 * SECOND)


def test_the_bracket_of_e_with_h_holds_zero_at_n_2_and_excludes_it_at_n_2_point_1():
    kept = bracket_with_h(body(2.0))
    assert brackets.verdict(kept) == "agrees with zero" and kept.radius < 1e-12
    turned = bracket_with_h(body(2.1))
    assert brackets.verdict(turned) == "surely nonzero"


def test_an_exponent_of_one_is_refused_and_any_other_but_two_is_a_what_if():
    with pytest.raises(ValueError, match="A10.16"):
        CentralPower(decimal("1", NEWTON), decimal("1", METRE), 1.0)
    assert body(2.1).force.what_if and not body(2.0).force.what_if
