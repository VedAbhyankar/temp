"""Tier 10 - a pendulum from its Lagrangian, at small angles and at large ones.

The spec's first scenario. A 1 m pendulum in the Earth's pull is one coordinate, its
angle, and one place, l (sin theta, -cos theta). Its period at any amplitude theta_0 is
4 sqrt(l / g) K(sin(theta_0 / 2)), K the complete elliptic integral, found by Gauss's
arithmetic-geometric mean (Tier 8's A8.11): 2.0059769 s at 5 degrees and 2.3666091 s at
90 degrees for g = 9.82022 m/s^2, where the small-angle 2 pi sqrt(l / g) = 2.0050222 s
misses the second by 18%. The Lagrangian pendulum, stepped by RK4 at 1 ms, gives each
within 10^-6 of itself: the bob, a metre below the ground, feels a pull stronger by
2 / R, 3 parts in 10^7, and the rest is the run's own error. Its rod's tension needs no
joint: T = m (l theta_dot^2 + g cos theta), the multiplier of the constraint the
coordinate absorbed, is m g at rest and 3 m g at the bottom of a swing from 90 degrees.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, decimal
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier10_analytical import integrators
from engine.tier10_analytical.coordinates import Coordinates, State
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier10_analytical.numbers import cos, sin, vector
from engine.tier10_analytical.potentials import planet_pull

G_GROUND = 3.986004418e14 / 6371008.8**2


def places(q, t, p):
    return [p.length * vector(sin(q[0]), -cos(q[0]))]


def pull(q, t, p):
    return planet_pull(p.mass, places(q, t, p)[0], p.gm, p.radius)


def pendulum():
    return LagrangianSystem(
        Coordinates(("theta", DIMENSIONLESS)),
        {"length": decimal("1", METRE), "mass": decimal("1", KILOGRAM), "gm": EARTH_GM,
         "radius": EARTH_RADIUS},  # fmt: skip
        pull,
        places=places,
        masses=("mass",),
    )


def agm_period(amplitude, length=1.0, g=G_GROUND):
    """4 sqrt(l / g) K(k), k = sin(theta_0 / 2), K = pi / (2 AGM(1, sqrt(1 - k^2)))."""
    a, b = 1.0, math.cos(0.5 * amplitude)  # sqrt(1 - sin^2) = cos
    for _ in range(8):  # the means agree to rounding after five; eight for margin
        a, b = 0.5 * (a + b), math.sqrt(a * b)
    return 4.0 * math.sqrt(length / g) * math.pi / (2.0 * a)


def half_swing(system, amplitude, dt=0.001):
    """The time from rest at `amplitude` to rest on the far side, where theta_dot next
    turns from below zero to zero, by linear interpolation within the step."""
    state = State([amplitude], [0.0], 0.0)
    previous = None
    while True:
        state = integrators.rk4(system, state, dt)
        v = state.q_dot[0]
        if previous is not None and previous < 0.0 <= v:
            return state.t - dt * v / (v - previous)
        previous = v


def test_the_lagrangian_pendulum_swings_in_the_agm_period_at_5_and_at_90_degrees():
    system = pendulum()
    assert abs(agm_period(math.radians(5.0)) - 2.0059769) < 1e-7
    assert abs(agm_period(math.radians(90.0)) - 2.3666091) < 1e-7
    small_angle = 2.0 * math.pi / math.sqrt(G_GROUND)
    for degrees in (5.0, 90.0):
        amplitude = math.radians(degrees)
        period = 2.0 * half_swing(system, amplitude)
        assert abs(period - agm_period(amplitude)) < 1e-6 * period
    assert (agm_period(math.radians(90.0)) - small_angle) / small_angle > 0.18


def test_the_rods_tension_is_lagranges_multiplier_with_no_joint_to_solve():
    system = pendulum()
    state = State([math.radians(90.0)], [0.0], 0.0)
    while state.q[0] > 0.0:
        bottom = state
        state = integrators.rk4(system, state, 0.0005)
    tension = 1.0 * (1.0 * bottom.q_dot[0] ** 2 + G_GROUND * math.cos(bottom.q[0]))
    assert abs(tension / (3.0 * G_GROUND) - 1.0) < 2e-3  # 3 m g at the bottom, within a step
