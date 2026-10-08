"""Tier 4: momentum, impulse, and two point masses colliding.

A 0.17 kg billiard ball rolling at 2 m/s into an identical ball at rest stops dead, and
the other leaves at 2 m/s: Tier 2's trigger, answered. A force acting for a time gives an
impulse, F dt, which is the change of momentum. Equal masses in one dimension exchange
velocities. A 2 kg body at 3 m/s sticking to a 1 kg body at rest moves on at 2 m/s, its
kinetic energy down from 9 J to 6 J. Equal masses meeting off centre in a plane leave at
right angles. Every conservation is checked by agreement of ranges.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    DimensionError,
    Quantity,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier3_energy import energy
from engine.tier3_energy.units import JOULE
from engine.tier4_momentum import collisions, momentum
from engine.tier4_momentum.units import NEWTON_SECOND

MS = METRE_PER_SECOND


def at(x, y="0"):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def moving(x, y="0"):
    return Vector2(decimal(x, MS), decimal(y, MS))


def ball(x, v, mass="0.17", y="0", vy="0"):
    return Particle(x=at(x, y), v=moving(v, vy), mass=decimal(mass, KILOGRAM))


def test_a_billiard_ball_at_2m_per_s_stops_dead_and_sends_an_identical_ball_off_at_2():
    cue, target = ball("0", "2"), ball("0.057", "0")
    radius = decimal("0.0285", METRE)
    assert collisions.touching(cue.x, radius, target.x, radius)
    assert collisions.closing(cue.x, cue.v, target.x, target.v)
    v_cue, v_target = collisions.elastic(cue.mass, cue.x, cue.v, target.mass, target.x, target.v)

    assert vectors_agree(v_cue, moving("0")) and vectors_agree(v_target, moving("2"))


def test_momentum_is_mass_times_velocity_and_an_impulse_is_the_change_it_makes():
    cart = ball("0", "3", mass="20")
    assert NEWTON_SECOND == KILOGRAM * MS and str(NEWTON_SECOND) == "kg m/s"
    assert vectors_agree(
        momentum.momentum(cart), Vector2(decimal("60", NEWTON_SECOND), 0.0 * NEWTON_SECOND)
    )
    push = Vector2(decimal("200", NEWTON), 0.0 * NEWTON)
    kick = momentum.impulse(push, decimal("2", SECOND))
    before = momentum.momentum(cart)
    for _ in range(200):
        cart.apply_force(push)
        cart.step(decimal("0.01", SECOND))
    assert vectors_agree(momentum.momentum(cart) - before, kick)
    assert agrees(kick[0], decimal("400", NEWTON_SECOND))


def test_equal_masses_in_one_dimension_exchange_velocities_and_keep_momentum_and_energy():
    left, right = ball("0", "3", mass="1"), ball("0.1", "-1", mass="1")
    v_left, v_right = collisions.elastic(left.mass, left.x, left.v, right.mass, right.x, right.v)

    assert vectors_agree(v_left, moving("-1")) and vectors_agree(v_right, moving("3"))
    before = momentum.total_momentum([(left.mass, left.v), (right.mass, right.v)])
    after = momentum.total_momentum([(left.mass, v_left), (right.mass, v_right)])
    assert vectors_agree(before, after)
    kinetic_before = energy.kinetic(left.mass, left.v) + energy.kinetic(right.mass, right.v)
    kinetic_after = energy.kinetic(left.mass, v_left) + energy.kinetic(right.mass, v_right)
    assert agrees(kinetic_before, kinetic_after) and agrees(kinetic_after, decimal("5", JOULE))


def test_a_2kg_body_at_3m_per_s_sticking_to_1kg_at_rest_moves_on_at_2_its_energy_down_9_to_6_J():
    heavy, light = ball("0", "3", mass="2"), ball("0.1", "0", mass="1")
    together = collisions.stuck(heavy.mass, heavy.v, light.mass, light.v)

    assert vectors_agree(together, moving("2"))  # (m1 v1 + m2 v2) / (m1 + m2)
    before = momentum.total_momentum([(heavy.mass, heavy.v), (light.mass, light.v)])
    after = momentum.total_momentum([(heavy.mass, together), (light.mass, together)])
    assert vectors_agree(before, after)
    kinetic_before = energy.kinetic(heavy.mass, heavy.v) + energy.kinetic(light.mass, light.v)
    kinetic_after = energy.kinetic(heavy.mass + light.mass, together)
    assert agrees(kinetic_before, decimal("9", JOULE)) and agrees(
        kinetic_after, decimal("6", JOULE)
    )
    assert not agrees(kinetic_before, kinetic_after)  # the diagnostic catches the loss


def test_equal_masses_meeting_off_centre_in_a_plane_leave_at_right_angles():
    # The moving ball strikes the resting one with their centres 0.03 m apart sideways.
    cue, target = ball("0", "2"), ball("0.04", "0", y="0.03")
    v_cue, v_target = collisions.elastic(cue.mass, cue.x, cue.v, target.mass, target.x, target.v)

    assert agrees(v_cue.dot(v_target), 0.0 * MS * MS)  # perpendicular
    assert vectors_agree(v_cue + v_target, cue.v)  # momentum kept, equal masses
    assert agrees(v_cue.dot(v_cue) + v_target.dot(v_target), cue.v.dot(cue.v))  # energy kept
    # The target leaves along the line of centres, (4, 3)/5: at 2 x 4/5 = 1.6 m/s
    assert agrees(v_target.magnitude(), decimal("1.6", MS))
    assert vectors_agree(v_target, moving("1.28", "0.96"))


def test_bodies_touch_when_their_centres_are_nearer_than_their_radii_and_collide_when_closing():
    radius = decimal("0.5", METRE)
    assert collisions.touching(at("0"), radius, at("0.9"), radius)
    assert not collisions.touching(at("0"), radius, at("1.1"), radius)
    assert collisions.closing(at("0"), moving("1"), at("1"), moving("0"))
    assert not collisions.closing(at("0"), moving("-1"), at("1"), moving("0"))  # parting
    with pytest.raises(DimensionError):
        collisions.touching(at("0"), decimal("1", SECOND), at("1"), radius)


def test_a_body_with_a_mass_reports_its_momentum():
    cart = ball("0", "3", mass="20")
    cart.step(decimal("0.01", SECOND))
    readings = cart.telemetry()
    assert "momentum" in readings
    assert vectors_agree(
        readings["momentum"], Vector2(decimal("60", NEWTON_SECOND), 0.0 * NEWTON_SECOND)
    )


# --- Re-opened at Tier 11c: an isolated system's momentum includes its field's (A4.3) -------


def test_two_charges_at_half_light_keep_their_momentum_only_with_the_fields():
    # THIRD_LAW_FAILS_AND_THE_FIELD_PAYS at t = 0: two 1 uC charges at c/2, at right angles,
    # 1 m apart. The bodies' share and the field's are computed apart. Each body's momentum
    # changes by its impulse over 1 ps, m dv = F dt (A4.2), F from the retarded field with
    # its proven range: (-10.37793, -2.59448) mN and (6.74066, 0) mN. The field's interaction
    # momentum, eps0 times the integral of E1 x B2 + E2 x B1, is integrated over all space by
    # quadrature, its rate (3.63729, 2.59450) mN found from the fields alone, its error
    # estimated by refinement at 1e-4 mN and not proven (A11.45). The sum of the two shares
    # agrees with zero within the forces' range and three times that estimate. Tier 4's m v
    # is the slow body's momentum; at c/2 a body's own is gamma m v, so changes are summed
    from engine.tier11c_fields_that_move import retarded
    from engine.tier11c_fields_that_move.field_momentum import interaction_momentum_rate

    v, q = 0.5 * retarded.LIGHT, 1e-6
    one = ((-1.0, 0.0, 0.0), (v, 0.0, 0.0))
    two = ((0.0, 0.0, 0.0), (0.0, v, 0.0))
    forces = []
    for (here, velocity), (there, its) in ((one, two), (two, one)):
        field = retarded.lienard_wiechert(q, retarded.Uniform(there, its), here, 0.0)
        F = retarded.force(q, *field, velocity)
        forces.append(Vector2(*(Quantity(f.value, NEWTON, f.radius) for f in F[:2])))
    ps = decimal("0.000000000001", SECOND)
    kg = decimal("1", KILOGRAM)
    changes = [(kg, (1.0 / kg) * momentum.impulse(force, ps)) for force in forces]
    rate, estimate = interaction_momentum_rate((q, *one), (q, *two))
    field = Vector2(
        *(Quantity(r * ps.value, NEWTON_SECOND, 3.0 * estimate * ps.value) for r in rate[:2])
    )  # the quadrature's share: its range three times the estimate, an estimate itself
    bodies_alone = momentum.total_momentum(changes)
    assert not vectors_agree(bodies_alone, momentum.zero(2))  # the pushes do not pair
    assert vectors_agree(momentum.total_momentum(changes, field=field), momentum.zero(2))  # A4.3
    assert estimate < 2e-7 and abs(rate[0] - 3.63729e-3) < 1e-8  # N: a part in 10^4 of it


def test_a_fields_momentum_is_a_momentum_in_the_bodies_own_space():
    kg = decimal("1", KILOGRAM)
    with pytest.raises(DimensionError):
        momentum.total_momentum([(kg, moving("1"))], field=moving("1"))  # a velocity is no momentum
    flat = Vector2(decimal("1", NEWTON_SECOND), decimal("0", NEWTON_SECOND))
    with pytest.raises(ValueError):
        momentum.total_momentum([(kg, moving("1"))], field=momentum.zero(3))
    assert momentum.total_momentum([(kg, moving("1"))], field=flat).components[0].value == 2.0
