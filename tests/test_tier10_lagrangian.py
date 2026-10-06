"""Tier 10 - a double pendulum from one function, L = T - U.

Tier 9's trigger (tests/test_tier9_double_pendulum.py): two 1 kg bobs on 1 m links in
the Earth's pull, released at rest in the slow normal mode, theta_1 = 2 degrees and
theta_2 = sqrt(2) x 2 degrees. Built from Tier 8's joints it drifts at its joints and
its energy moves with each correction. Here it is two coordinates, the links' angles,
and the places of two masses as functions of them: three lines. The engine writes T
from the places, takes every derivative of L by nested dual numbers, and steps the
Euler-Lagrange equations by classical RK4 at 1 ms for 20 s. The links keep their
lengths exactly, being the coordinates' own; the energy above the resting state,
0.023928 J, is kept within 10^-9 of itself; the first bob crosses the vertical at the
slow mode's frequency, sqrt((2 - sqrt 2) g / L) = 2.39845 rad/s, less the amplitude's
own correction, about 1.04 x 10^-4 of it at 2 degrees.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    agrees,
    decimal,
)
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier10_analytical import integrators
from engine.tier10_analytical.coordinates import Coordinates, State
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier10_analytical.numbers import cos, sin, vector
from engine.tier10_analytical.potentials import planet_pull

G_GROUND = 3.986004418e14 / 6371008.8**2  # 9.82022 m/s^2
SLOW_MODE = math.sqrt((2.0 - math.sqrt(2.0)) * G_GROUND)  # rad/s for 1 m links


def double_pendulum_places(q, t, p):
    first = p.length * vector(sin(q[0]), -cos(q[0]))
    second = first + p.length * vector(sin(q[1]), -cos(q[1]))
    return [first, second]


def in_the_planets_pull(q, t, p):
    first, second = double_pendulum_places(q, t, p)
    return planet_pull(p.mass, first, p.gm, p.radius) + planet_pull(p.mass, second, p.gm, p.radius)


def double_pendulum():
    return LagrangianSystem(
        Coordinates(("theta_1", DIMENSIONLESS), ("theta_2", DIMENSIONLESS)),
        {"length": decimal("1", METRE), "mass": decimal("1", KILOGRAM), "gm": EARTH_GM,
         "radius": EARTH_RADIUS},  # fmt: skip
        in_the_planets_pull,
        places=double_pendulum_places,
        masses=("mass", "mass"),
        name="a double pendulum",
    )


def test_the_double_pendulum_keeps_its_energy_and_its_slow_mode_as_a_lagrangian_system():
    system = double_pendulum()
    first = math.radians(2.0)
    state = State([first, math.sqrt(2.0) * first], [0.0, 0.0], 0.0)
    rest = system.energy_function([0.0, 0.0], [0.0, 0.0], 0.0)
    start = system.energy_function(state.q, state.q_dot, 0.0)
    above_rest = start - rest
    assert abs(above_rest - 0.023928) < 2e-6
    crossings, last, worst = [], math.sin(state.q[0]), 0.0
    dt = 0.001
    for _ in range(20000):
        state = integrators.rk4(system, state, dt)
        worst = max(worst, abs(system.energy_function(state.q, state.q_dot, state.t) - start))
        x = math.sin(state.q[0])
        if last > 0.0 >= x:  # the first bob crosses the vertical going left: interpolate
            crossings.append(state.t - dt * x / (x - last))
        last = x
    assert worst < 1e-9 * above_rest
    frequency = 2.0 * math.pi * (len(crossings) - 1) / (crossings[-1] - crossings[0])
    shortfall = (SLOW_MODE - frequency) / SLOW_MODE
    assert 0.8e-4 < shortfall < 1.3e-4  # the amplitude's own correction at 2 degrees


def test_lagranges_identities_and_the_full_lagrangian_give_one_acceleration():
    system = double_pendulum()
    rate = DIMENSIONLESS / SECOND
    q = [Quantity(0.3), Quantity(-0.7)]
    v = [Quantity(1.1, rate), Quantity(0.4, rate)]
    by_places = system.accelerations(q, v, 0.0 * SECOND, route="places")
    by_lagrangian = system.accelerations(q, v, 0.0 * SECOND, route="lagrangian")
    for a, b in zip(by_places, by_lagrangian):
        assert agrees(a, b) and a.radius < 1e-7  # G M's three sigma, six parts in a billion
    # Newton's equations for the same pendulum in a uniform pull of the ground's g, by hand
    t1, t2, w1, w2 = 0.3, -0.7, 1.1, 0.4
    d, g = t1 - t2, G_GROUND
    den = 3.0 - math.cos(2.0 * d)
    a1 = (-3.0 * g * math.sin(t1) - g * math.sin(t1 - 2.0 * t2)
          - 2.0 * math.sin(d) * (w2 * w2 + w1 * w1 * math.cos(d))) / den  # fmt: skip
    a2 = 2.0 * math.sin(d) * (2.0 * w1 * w1 + 2.0 * g * math.cos(t1) + w2 * w2 * math.cos(d)) / den
    assert abs(by_places[0].value - a1) < 1e-5 and abs(by_places[1].value - a2) < 1e-5
