"""Tier 10 - the quantities Noether's theorem keeps, found and promised.

A bead of 0.1 kg on a hoop of 0.5 m turned at a steady 6 rad/s about its upright diameter,
in the Earth's pull. Its places depend on t, but L does not: Jacobi's integral,
h = 1/2 m R^2 theta_dot^2 - 1/2 m R^2 Omega^2 sin^2 theta + U, is kept, while the bead's
energy T + U rises and falls with the motor's work. Written by its places in the inertial
frame, L's t cancels between cos^2 and sin^2 only within rounding: the shift in time is
evidence at the states checked. Written in the hoop's own coordinates, L has no t at all:
promised by L's form (A10.6).

A body pulled toward a centre as k / r^2, in polar coordinates: L has no phi, so its
momentum, m r^2 phi_dot, is promised, and r's shift is broken. A swing whose length is
pumped, l(t) = l_0 (1 + a cos 2 omega_0 t), has L with t in it: the energy function is not
promised, and it is not kept.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier10_analytical import integrators, noether
from engine.tier10_analytical.coordinates import Coordinates, State
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier10_analytical.numbers import cos, sin, vector
from engine.tier10_analytical.potentials import central_power, planet_pull

PER_SECOND = DIMENSIONLESS / SECOND


def hoop_places(q, t, p):
    turn = p.spin * t
    return [p.hoop * vector(sin(q[0]) * cos(turn), -cos(q[0]), sin(q[0]) * sin(turn))]


def bead_on_a_hoop(in_its_own_coordinates=False):
    parameters = {"hoop": decimal("0.5", METRE), "mass": decimal("0.1", KILOGRAM),
                  "spin": decimal("6", PER_SECOND), "gm": EARTH_GM, "radius": EARTH_RADIUS}  # fmt: skip

    def pull(q, t, p):
        place = p.hoop * vector(sin(q[0]), -cos(q[0]))  # its height: the turn leaves it
        return planet_pull(p.mass, place, p.gm, p.radius)

    def kinetic(q, q_dot, t, p):
        swing = q_dot[0] * q_dot[0] + p.spin * p.spin * sin(q[0]) * sin(q[0])
        return 0.5 * p.mass * p.hoop * p.hoop * swing

    coordinates = Coordinates(("theta", DIMENSIONLESS))
    if in_its_own_coordinates:
        return LagrangianSystem(coordinates, parameters, pull, kinetic=kinetic, name="a bead")
    return LagrangianSystem(coordinates, parameters, pull, places=hoop_places,
                            masses=("mass",), name="a bead on a turning hoop")  # fmt: skip


def central_body(by_places=False):
    parameters = {"mass": decimal("1", KILOGRAM), "k": decimal("1", NEWTON * METRE**2)}

    def potential(q, t, p):
        return central_power(p.k, 2, q[0])

    def kinetic(q, q_dot, t, p):
        return 0.5 * p.mass * (q_dot[0] * q_dot[0] + q[0] * q[0] * q_dot[1] * q_dot[1])

    coordinates = Coordinates(("r", METRE), ("phi", DIMENSIONLESS))
    if by_places:
        return LagrangianSystem(coordinates, parameters, potential, masses=("mass",),
                                places=lambda q, t, p: [q[0] * vector(cos(q[1]), sin(q[1]))])  # fmt: skip
    return LagrangianSystem(coordinates, parameters, potential, kinetic=kinetic)


def pumped_swing():
    parameters = {"length": decimal("2.5", METRE), "mass": decimal("30", KILOGRAM),
                  "depth": decimal("0.05", DIMENSIONLESS), "rate": decimal("3.963", PER_SECOND),
                  "gm": EARTH_GM, "radius": EARTH_RADIUS}  # fmt: skip

    def places(q, t, p):
        length = p.length * (1.0 + p.depth * cos(p.rate * t))
        return [length * vector(sin(q[0]), -cos(q[0]))]

    return LagrangianSystem(
        Coordinates(("theta", DIMENSIONLESS)),
        parameters,
        lambda q, t, p: planet_pull(p.mass, places(q, t, p)[0], p.gm, p.radius),
        places=places,
        masses=("mass",),
    )


STATES = [([0.3], [1.2], 0.0), ([1.1], [-0.4], 0.37), ([2.0], [2.5], 1.9)]


def test_the_hoops_jacobi_integral_is_kept_while_its_energy_is_not():
    system, dt = bead_on_a_hoop(), 0.001
    state = State([math.radians(30.0)], [0.0], 0.0)
    h0 = noether.kept_quantity(system, noether.TimeShift(), state.q, state.q_dot, 0.0)
    energy = []
    worst = 0.0
    for _ in range(2000):
        state = integrators.rk4(system, state, dt)
        h = noether.kept_quantity(system, noether.TimeShift(), state.q, state.q_dot, state.t)
        worst = max(worst, abs(h - h0))
        t_plus_u = system.kinetic_energy(state.q, state.q_dot, state.t) + (
            system.potential_energy(state.q, state.t)
        )
        energy.append(t_plus_u)
    assert worst < 1e-10 and max(energy) - min(energy) > 0.05  # the motor's work, in joules
    assert noether.verdict(system, noether.TimeShift(), STATES) == noether.EVIDENCE
    own = bead_on_a_hoop(in_its_own_coordinates=True)
    assert noether.verdict(own, noether.TimeShift(), STATES) == noether.PROMISED
    assert (
        abs(own.energy_function([0.4], [0.7], 0.0) - system.energy_function([0.4], [0.7], 0.0))
        < 1e-15
    )


def test_a_central_forces_angle_momentum_is_promised_and_its_radius_shift_broken():
    system = central_body()
    states = [([1.0, 0.0], [0.1, 1.0], 0.0), ([1.7, 2.0], [-0.3, 0.4], 3.0)]
    found = dict((repr(s), v) for s, v in noether.promised_quantities(system, states))
    assert found == {"TimeShift()": "promised", "Shift(0)": "broken", "Shift(1)": "promised"}
    momentum = noether.kept_quantity(system, noether.Shift(1), [1.7, 2.0], [-0.3, 0.4], 0.0)
    assert abs(momentum - 1.0 * 1.7**2 * 0.4) < 1e-15  # m r^2 phi_dot
    by_places = central_body(by_places=True)
    assert noether.verdict(by_places, noether.Shift(1), states) == noether.EVIDENCE


def test_a_turn_given_as_a_family_is_noethers_angular_momentum():
    system = central_body(by_places=True)
    turn = noether.Family("a turn about the centre", lambda q, t, eps, p: [q[0], q[1] + eps])
    states = [([1.0, 0.5], [0.1, 1.0], 0.0)]
    assert noether.verdict(system, turn, states) == noether.EVIDENCE
    assert abs(noether.kept_quantity(system, turn, [1.0, 0.5], [0.1, 1.0], 0.0) - 1.0) < 1e-15


def test_the_pumped_swings_energy_function_is_not_promised_and_not_kept():
    system = pumped_swing()
    assert noether.verdict(system, noether.TimeShift(), STATES) == noether.BROKEN
    state = State([math.radians(10.0)], [0.0], 0.0)
    h0 = system.energy_function(state.q, state.q_dot, 0.0)
    for _ in range(4000):
        state = integrators.rk4(system, state, 0.005)
    assert abs(system.energy_function(state.q, state.q_dot, state.t) - h0) > 1.0  # joules
