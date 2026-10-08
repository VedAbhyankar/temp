"""Tier 8: friction that grips and lets go, joints that hold, a pendulum's exact period.

Each test runs a scene by its public calls, for as few steps as show the result, and
compares the run with the formula derived in docs/tier_notes/tier8.md.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier8_constraints.friction import checked_friction
from engine.tier8_constraints.pendulum import simple_period, small_angle_error
from simulation.scene import Scene

ZERO_V = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def _block_on_a_slope(degrees, static, kinetic):
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    tilt = angles.degrees(decimal(degrees, DIMENSIONLESS))
    across = Vector2(-angles.sin(tilt), angles.cos(tilt))
    slope = scene.add_static_body("Slope", Vector2(0.0 * METRE, 0.0 * METRE),
                                  shapes.Box(decimal("4", METRE), decimal("1", METRE)),
                                  orientation=tilt)  # fmt: skip
    block = scene.add_rigid_body("Block", decimal("0.55", METRE) * across, ZERO_V,
                                 decimal("1", KILOGRAM),
                                 shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
                                 orientation=tilt)  # fmt: skip
    scene.set_surface(slope.id, "mild steel")
    scene.set_surface(block.id, "mild steel")
    scene.set_friction("mild steel", "mild steel", decimal(static, DIMENSIONLESS),
                       decimal(kinetic, DIMENSIONLESS))  # fmt: skip
    return scene, block, tilt


def test_a_steel_block_on_a_40_degree_slope_slides_at_g_times_sin_less_mu_k_cos():
    """tan 40 = 0.839 exceeds mu_s = 0.74, so the block slides, and kinetic friction
    leaves a = g (sin 40 - 0.57 cos 40) = 2.02437 m/s^2 along the slope (A8.1, A8.2)."""
    scene, block, tilt = _block_on_a_slope("40", "0.74", "0.57")
    scene.stop_at_time(decimal("0.2", SECOND))
    assert scene.run()
    g = 9.82022
    a = g * (math.sin(math.radians(40)) - 0.57 * math.cos(math.radians(40)))
    speed = block.particle.v.magnitude()
    assert abs(speed.value - a * 0.2) < 1e-5 * a * 0.2  # 0.404874 m/s, read 0.404872
    assert speed.lower <= a * 0.2 <= speed.upper


def test_checked_friction_refuses_a_kinetic_coefficient_above_the_static():
    """A8.3: mu_k <= mu_s; a point that slid with more friction than held it would stick."""
    try:
        checked_friction(decimal("0.3", DIMENSIONLESS), decimal("0.4", DIMENSIONLESS))
    except ValueError as reason:
        assert "A8.3" in str(reason)
    else:
        raise AssertionError("mu_k > mu_s accepted")


def test_a_pendulum_swung_to_90_degrees_takes_2_36661_s():
    """A8.11: T = 2 pi sqrt(L / g) / M(1, cos 45); the small-angle period, 2.00502 s,
    misses it by 18 %."""
    period = simple_period(decimal("1", METRE), decimal("9.82022", METRE_PER_SECOND_SQUARED),
                           angles.degrees(decimal("90", DIMENSIONLESS)))  # fmt: skip
    assert abs(period.value - 2.36661) < 1e-5 and period.radius < 1e-9


def test_the_small_angle_error_at_5_degrees_lies_within_its_proven_bounds():
    """A8.11: k^2 / 4 <= T / T_0 - 1 <= k^2 / (4 (1 - k^2)), k = sin 2.5 degrees."""
    low, high = small_angle_error(angles.degrees(decimal("5", DIMENSIONLESS)))
    exact = 1.0 / _agm(1.0, math.cos(math.radians(2.5))) - 1.0
    assert low.upper <= exact <= high.lower
    assert abs(high.value - 4.77e-4) < 1e-6


def _agm(a, b):
    for _ in range(30):
        a, b = (a + b) / 2.0, math.sqrt(a * b)
    return a


def test_a_disc_on_a_distance_joint_keeps_its_length():
    """A8.4, A8.5: a disc held 1 m from a fixed point, released level, swings with the
    joint's length kept within the step's drift and the joint doing no work."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    disc = scene.add_rigid_body(
        "Bob",
        Vector2(decimal("1", METRE), 0.0 * METRE),
        ZERO_V,
        decimal("1", KILOGRAM),
        shapes.Disc(decimal("0.05", METRE)),
    )
    pivot = Vector2(0.0 * METRE, 0.0 * METRE)
    scene.add_distance_joint("Rod", disc.id, disc.particle.x, anchor_second=pivot)
    scene.set_position_correction("projection")  # A8.7: the drift moved back, declared
    scene.stop_at_time(decimal("0.2", SECOND))
    assert scene.run()
    length = (disc.particle.x - pivot).magnitude()
    assert abs(length.value - 1.0) < 1e-6
    assert disc.particle.x[1].value < -0.15  # it fell and swung, about g t^2 / 2 = 0.196 m


class _Built(Exception):
    """Raised once the solver has built its first contact, to end the run there."""


def test_a_bend_of_a7_6_reaches_tier_8s_contact_and_ours_still_holds_without_it(monkeypatch):
    """BALL_BOUNCES_HIGHER bends A7.6 to 0 to 2 and sets e = 1.2. Under Tier 8's solver its
    contact takes the universe's range (simulation.contacts.restitution_rule), so e = 1.2 is
    accepted at the first impact; a contact given no range keeps ours and refuses it (A7.6).
    The run stops at that contact: past it, Tier 8's bounce is a question of its own."""
    import pytest

    from engine.tier7_collision.impulse import OURS
    from engine.tier8_constraints import contact as tier8_contact
    from simulation import constraints, contacts, presets

    scene = presets.load(presets.find_preset("BALL_BOUNCES_HIGHER"))
    scene.set_solver("tier 8")
    within, bent = contacts.restitution_rule(scene)
    assert within == (0.0, 2.0) and "A7.6" in bent
    built = []

    class Recorded(tier8_contact.ContactConstraint):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            built.append(self)
            raise _Built

    monkeypatch.setattr(constraints, "ContactConstraint", Recorded)
    with pytest.raises(_Built):
        for _ in range(3000):  # the ball meets the floor at t = 0.4514 s, step 2257
            scene.step()
    [first] = built
    assert first.e.value == 1.2 and first.within == (0.0, 2.0)
    with pytest.raises(ValueError, match="A7.6"):
        tier8_contact.ContactConstraint(first.a, first.b, first.manifold, first.e, within=OURS)
