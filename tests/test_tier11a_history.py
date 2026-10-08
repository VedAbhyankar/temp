"""Tier 11a re-opened for its history: Stokes's drag with Cunningham's slip on a charged drop
(A11.88), and the charge two equal balls share when they touch (A11.89)."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier11a_charge.units import COULOMB, TESLA, VOLT_PER_METRE
from simulation.scene import Scene, ValidationError

M, MS = METRE, Dimension(length=1, time=-1)
VISCOSITY = Dimension(mass=1, length=-1, time=-1)


def _holds(q, x):
    """Whether the range q holds x, within rounding of x's own float sum."""
    return abs(q.value - x) <= q.radius + 1e-12 * abs(x)


def _drop(scene, charge="0"):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.05", SECOND))
    drop = scene.add_body("Drop", Vector2(decimal("0", M), decimal("0", M)),
                          Vector2(decimal("0", MS), decimal("0", MS)),
                          decimal("8.1e-14", KILOGRAM))  # fmt: skip
    scene.set_charge(drop.id, decimal(charge, COULOMB))
    return drop


def test_a_charged_drop_falls_at_stokess_speed_with_cunninghams_slip():
    scene = Scene()
    drop = _drop(scene)
    scene.set_force(drop.id, "Weight", Vector2(decimal("0", NEWTON), decimal("-7.9e-13", NEWTON)))
    radius, viscosity = decimal("2.76e-6", M), decimal("1.824e-5", VISCOSITY)
    scene.set_stokes_drag(drop.id, radius, viscosity, decimal("0.029716", DIMENSIONLESS))
    scene.stop_at_time(decimal("2", SECOND))
    scene.run()
    zeta = 6.0 * math.pi * 1.824e-5 * 2.76e-6 / 1.029716  # A11.88
    v = scene.get_object(drop.id).particle.v[1]
    assert _holds(v, -7.9e-13 / zeta)
    assert abs(v.value + 7.9e-13 / zeta) < 1e-12 * 7.9e-13 / zeta + 1e-18
    assert not scene.laws()["energy"][0]  # A11.88: the drag heats the air


def test_stokess_drag_is_refused_where_a_magnetic_field_acts_or_with_a_slip_below_zero():
    scene = Scene()
    drop = _drop(scene)
    with pytest.raises((ValidationError, ValueError)):  # A11.88: a slip term is not negative
        scene.set_stokes_drag(drop.id, decimal("1e-6", M), decimal("1.8e-5", VISCOSITY),
                              decimal("-0.1", DIMENSIONLESS))  # fmt: skip
    scene.set_stokes_drag(drop.id, decimal("1e-6", M), decimal("1.8e-5", VISCOSITY))
    scene.add_uniform_magnetic_field("B", decimal("1e-3", TESLA))
    with pytest.raises((ValidationError, ValueError)):  # A11.88: Boris's turn has no drag
        scene.step()


def test_two_equal_balls_that_touch_share_their_charge_and_keep_the_total():
    scene = Scene()
    scene.set_axes(2)
    first = _drop(scene, "4e-9")
    second = scene.add_body("Second", Vector2(decimal("0.1", M), decimal("0", M)),
                            Vector2(decimal("0", MS), decimal("0", MS)),
                            decimal("1e-3", KILOGRAM))  # fmt: skip
    scene.set_charge(second.id, decimal("0", COULOMB))
    scene.share_charge(first.id, second.id)  # A11.89
    assert _holds(scene.charge_of(first.id), 2e-9)
    assert _holds(scene.charge_of(second.id), 2e-9)
    total = scene.charge_of(first.id) + scene.charge_of(second.id)
    assert _holds(total, 4e-9)
    scene.set_charge(second.id, None)
    with pytest.raises((ValidationError, ValueError)):  # A11.89: both balls carry a charge
        scene.share_charge(first.id, second.id)


def test_a_drop_in_a_field_rises_at_the_speed_its_net_force_over_the_drag_gives():
    scene = Scene()
    drop = _drop(scene, "2.88e-18")  # 18 e
    radius, viscosity = decimal("2.76e-6", M), decimal("1.824e-5", VISCOSITY)
    scene.set_stokes_drag(drop.id, radius, viscosity)
    scene.add_uniform_electric_field(
        "Plates", Vector2(decimal("0", VOLT_PER_METRE), decimal("318050", VOLT_PER_METRE))
    )
    scene.stop_at_time(decimal("1", SECOND))
    scene.run()
    zeta = 6.0 * math.pi * 1.824e-5 * 2.76e-6
    v = scene.get_object(drop.id).particle.v[1]
    assert _holds(v, 2.88e-18 * 318050 / zeta)
    assert isinstance(v, Quantity)
