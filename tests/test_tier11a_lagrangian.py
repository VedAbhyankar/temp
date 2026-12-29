"""Tier 11a: the Lorentz force from Tier 10's Euler-Lagrange equations of the charged L."""

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, agrees, decimal
from mathematics.geometry.vector import Vector2
from physics.electromagnetism.charge import lorentz
from physics.electromagnetism.charge.lagrangian import canonical_momentum, charged_lagrangian
from physics.electromagnetism.charge.units import (
    ELEMENTARY_CHARGE,
    PROTON_MASS,
    TESLA,
    VOLT_PER_METRE,
)

E, B = decimal("1000", VOLT_PER_METRE), decimal("1", TESLA)


def _system():
    """A proton in E = 1000 V/m along x and B = 1 T across the plane, A = (1/2) B x r."""
    return charged_lagrangian(
        PROTON_MASS, ELEMENTARY_CHARGE,
        lambda x, p: -E * x[0],
        lambda x, p: [-0.5 * B * x[1], 0.5 * B * x[0]],
    )  # fmt: skip


def _state(vx, vy):
    q = [Quantity(0.01, METRE), Quantity(0.02, METRE)]
    return q, [Quantity(vx, METRE_PER_SECOND), Quantity(vy, METRE_PER_SECOND)]


def test_the_euler_lagrange_equations_of_the_charged_lagrangian_give_the_lorentz_force():
    q, v = _state(1e6, 3e5)
    a = _system().accelerations(q, v, Quantity(0.0, SECOND))
    zero = 0.0 * E
    force = lorentz.lorentz_force(ELEMENTARY_CHARGE, Vector2(*v), Vector2(E, zero), B)
    expected = force * (1.0 / PROTON_MASS)
    assert all(agrees(x, y) for x, y in zip(a, expected))


def test_two_protons_leaving_one_place_with_opposite_velocities_curve_to_opposite_sides():
    # Tier 10's trigger, answered in its own terms: L = T - U(q) bends both the same way.
    system = charged_lagrangian(
        PROTON_MASS, ELEMENTARY_CHARGE,
        lambda x, p: 0.0 * E * x[0],
        lambda x, p: [-0.5 * B * x[1], 0.5 * B * x[0]],
    )  # fmt: skip
    q, forward = _state(1e6, 0.0)
    _, backward = _state(-1e6, 0.0)
    ahead = system.accelerations(q, forward, Quantity(0.0, SECOND))
    behind = system.accelerations(q, backward, Quantity(0.0, SECOND))
    assert ahead[1].upper < 0.0 < behind[1].lower  # each turns clockwise, to opposite sides


def test_the_conjugate_momentum_is_m_v_plus_q_a():
    q, v = _state(1e6, 3e5)
    p = canonical_momentum(_system(), q, v, Quantity(0.0, SECOND))
    a_x = -0.5 * B * q[1]
    assert agrees(p[0], PROTON_MASS * v[0] + ELEMENTARY_CHARGE * a_x)
