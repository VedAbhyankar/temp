"""Tier 10 - Newton's equations are the Euler-Lagrange equations in Cartesian coordinates.

Two bodies, 2 x 10^12 kg and 10^12 kg, pull each other by gravitation. With their
Cartesian places as the coordinates, (x_1, y_1, x_2, y_2), L = 1/2 m_1 |x_1_dot|^2 +
1/2 m_2 |x_2_dot|^2 + G m_1 m_2 / |x_1 - x_2|: the mass matrix is diag(m), the term in
the velocities' time derivative vanishes, and Euler-Lagrange reads m x_ddot = -grad U,
Newton's second law with Tier 5's force. At every step of a run the accelerations the
Lagrangian gives agree, within their ranges, with Tier 5's gravity.acceleration, which
was written force by force: the older model is the Lagrangian's in these coordinates.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    Quantity,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation import gravity
from engine.tier5_gravitation.units import G
from engine.tier10_analytical import integrators
from engine.tier10_analytical.coordinates import Coordinates, State
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier10_analytical.numbers import length, vector


def places(q, t, p):
    return [vector(q[0], q[1]), vector(q[2], q[3])]


def mutual(q, t, p):
    first, second = places(q, t, p)
    return -(p.g * p.m1 * p.m2) / length(first - second)


def test_two_bodies_in_mutual_gravitation_accelerate_as_tier_5s_force_law_says_every_step():
    m1, m2 = decimal("2e12", KILOGRAM), decimal("1e12", KILOGRAM)
    system = LagrangianSystem(
        Coordinates(("x_1", METRE), ("y_1", METRE), ("x_2", METRE), ("y_2", METRE)),
        {"g": G, "m1": m1, "m2": m2},
        mutual,
        places=places,
        masses=("m1", "m2"),
    )
    state = State([0.0, 0.0, 10.0, 0.0], [0.0, -1.0, 0.0, 2.0], 0.0)  # m and m/s
    for _ in range(50):
        q = [Quantity(x, METRE) for x in state.q]
        v = [Quantity(x, METRE_PER_SECOND) for x in state.q_dot]
        a = system.accelerations(q, v, Quantity(state.t, METRE / METRE_PER_SECOND))
        x1, x2 = Vector2(q[0], q[1]), Vector2(q[2], q[3])
        newton = list(gravity.acceleration(m2, x2, x1)) + list(gravity.acceleration(m1, x1, x2))
        for by_lagrange, by_newton in zip(a, newton):
            assert agrees(by_lagrange, by_newton)
        state = integrators.rk4(system, state, 0.05)
    assert abs(state.q[0]) > 0.01  # the bodies moved: 2.5 s of mutual pull
