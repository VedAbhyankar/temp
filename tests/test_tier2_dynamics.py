"""Tier 2: Newtonian dynamics, force as the cause of acceleration, F = ma.

The same 200 N push for 2 s speeds a 20 kg cart to 20 m/s and a 1000 kg car to 0.4 m/s:
Tier 1's trigger, in Tier 2's words. A 1 kg block under 5 N for 2 s reaches 10 m/s. A
2 kg and a 10 kg ball dropped from 20 m land together, since m g over m is g whatever
m is. A cannonball launched by a push lasting one step flies as Tier 1's ball does.
With no net force a body keeps its velocity exactly (the first law). Each step is Tier
1's, axis by axis, on the acceleration the forces give.
"""

import pytest

from engine.tier0_kinematics_scalar.enforcement import IndeterminateError
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    agrees,
    decimal,
)
from engine.tier1_vectors import closed_form as kinematics
from engine.tier1_vectors.angles import degrees, polar
from engine.tier1_vectors.particle import Particle as KinematicParticle
from engine.tier1_vectors.vector import AxisCountError, Vector2, Vector3
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics import closed_form, frames, pairs
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM, NEWTON

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
DT = decimal("0.01", SECOND)
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))


def origin():
    return Vector2(0.0 * METRE, 0.0 * METRE)


def at_rest():
    return Vector2(0.0 * MS, 0.0 * MS)


def newtons(x, y):
    return Vector2(decimal(x, NEWTON), decimal(y, NEWTON))


def pushed(body, force, steps):
    for _ in range(steps):
        body.apply_force(force)
        body.step(DT)


def test_the_same_200N_push_for_2s_speeds_a_20kg_cart_to_20m_per_s_and_a_1000kg_car_to_0_4():
    cart = Particle(x=origin(), v=at_rest(), mass=decimal("20", KILOGRAM))
    car = Particle(x=origin(), v=at_rest(), mass=decimal("1000", KILOGRAM))
    for body in (cart, car):
        pushed(body, newtons("200", "0"), 200)

    assert agrees(cart.v[0], 20.0 * MS) and agrees(car.v[0], decimal("0.4", MS))
    assert agrees(cart.a[0], 10.0 * MS2) and agrees(car.a[0], decimal("0.2", MS2))
    # 50 times the mass, a fiftieth of the acceleration: the push is the same
    assert agrees(cart.a[0] * cart.mass, car.a[0] * car.mass)


def test_a_1kg_block_under_5N_for_2s_reaches_10m_per_s_and_10m():
    block = Particle(x=origin(), v=at_rest(), mass=decimal("1", KILOGRAM))
    pushed(block, newtons("5", "0"), 200)

    assert agrees(block.v[0], 10.0 * MS)
    calculator = kinematics.position_at(
        origin(), at_rest(), closed_form.acceleration(newtons("5", "0"), block.mass), 2.0 * SECOND
    )
    assert vectors_agree(block.x, calculator) and agrees(calculator[0], 10.0 * METRE)


def test_a_2kg_and_a_10kg_ball_dropped_from_20m_land_together_their_weights_over_their_masses():
    start = Vector2(0.0 * METRE, decimal("20", METRE))
    light = Particle(x=start, v=at_rest(), mass=decimal("2", KILOGRAM))
    heavy = Particle(x=start, v=at_rest(), mass=decimal("10", KILOGRAM))
    assert agrees(closed_form.weight(light.mass, EARTH)[1], decimal("-19.6", NEWTON))
    assert agrees(closed_form.weight(heavy.mass, EARTH)[1], decimal("-98", NEWTON))
    landed = {}
    for name, body in (("light", light), ("heavy", heavy)):
        for step in range(1, 1000):
            body.apply_force(closed_form.weight(body.mass, EARTH))
            body.step(DT)
            if body.x[1].value < 0.0:
                landed[name] = step
                break
        assert vectors_agree(body.a, EARTH)  # m g over m: g, whatever m

    assert landed["light"] == landed["heavy"] == 203  # 2.02 s, as Tier 0's dropped ball
    assert vectors_agree(light.x, heavy.x) and vectors_agree(light.v, heavy.v)


def test_a_cannonball_pushed_for_one_step_then_falling_flies_as_tier_1s_launched_ball():
    # 5 kg, given 20 m/s at 45 degrees by a push lasting one step: F = m dv / dt
    ball = Particle(x=origin(), v=at_rest(), mass=decimal("5", KILOGRAM))
    launch = polar(decimal("20", MS), degrees(decimal("45", METRE / METRE)))
    ball.apply_force(launch * (ball.mass * (1 / DT)))  # kg m/s / s: newtons
    ball.step(DT)
    # The push is over and cleared. In its step the ball moved at the velocity the step
    # began with, none, so it leaves the origin now at the launch velocity.
    assert vectors_agree(ball.v, launch) and vectors_agree(ball.x, origin())
    assert vectors_agree(ball.net_force, newtons("0", "0"))
    for _ in range(100):
        ball.apply_force(closed_form.weight(ball.mass, EARTH))
        ball.step(DT)

    assert vectors_agree(ball.x, kinematics.position_at(origin(), launch, EARTH, 1.0 * SECOND))
    assert vectors_agree(ball.v, kinematics.velocity_at(launch, EARTH, 1.0 * SECOND))


def test_with_no_net_force_a_body_keeps_its_velocity_exactly():
    puck = Particle(
        x=origin(), v=Vector2(decimal("3", MS), decimal("-2", MS)), mass=decimal("0.17", KILOGRAM)
    )
    for _ in range(500):
        puck.apply_force(newtons("40", "10"))
        puck.apply_force(newtons("-40", "-10"))  # balanced: the net force is zero
        puck.step(DT)
    for _ in range(500):
        puck.step(DT)  # no force at all

    assert puck.v[0].value == 3.0 and puck.v[0].radius < 1e-15
    assert agrees(puck.v[1], decimal("-2", MS)) and puck.v[1].radius < 1e-15
    assert vectors_agree(puck.x, Vector2(decimal("30", METRE), decimal("-20", METRE)))


def test_forces_add_as_vectors_3N_east_and_4N_north_give_a_1kg_body_5m_per_s2():
    body = Particle(x=origin(), v=at_rest(), mass=decimal("1", KILOGRAM))
    body.apply_force(newtons("3", "0"))
    body.apply_force(newtons("0", "4"))
    assert vectors_agree(body.net_force, newtons("3", "4"))
    body.step(DT)

    assert vectors_agree(body.a, Vector2(decimal("3", MS2), decimal("4", MS2)))
    assert agrees(body.a.magnitude(), decimal("5", MS2))


def test_a_force_acts_for_one_step_and_is_then_cleared():
    body = Particle(x=origin(), v=at_rest(), mass=decimal("2", KILOGRAM))
    body.apply_force(newtons("4", "0"))
    body.step(DT)
    assert agrees(body.v[0], decimal("0.02", MS)) and agrees(body.a[0], decimal("2", MS2))
    assert agrees(body.net_force_acting[0], decimal("4", NEWTON))
    body.step(DT)  # nothing applied this time

    assert agrees(body.v[0], decimal("0.02", MS)) and body.a[0].value == 0.0
    assert body.net_force_acting[0].value == 0.0


def test_a_step_is_tier_1s_step_on_the_acceleration_the_forces_give():
    body = Particle(
        x=origin(), v=Vector2(decimal("1", MS), decimal("2", MS)), mass=decimal("3", KILOGRAM)
    )
    force = newtons("7", "-5")
    acceleration = closed_form.acceleration(force, body.mass)
    twin = KinematicParticle(x=origin(), v=body.v, a=acceleration)
    for _ in range(50):
        body.apply_force(force)
        body.step(DT)
        twin.step(DT)
        for mine, theirs in zip((*body.x, *body.v), (*twin.x, *twin.v)):
            assert (mine.value, mine.radius) == (theirs.value, theirs.radius)


def test_a_mass_is_a_surely_positive_number_of_kilograms():
    for wrong in (decimal("2", METRE), 2.0):
        with pytest.raises((DimensionError, TypeError)):
            Particle(x=origin(), v=at_rest(), mass=wrong)
    for not_positive in (0.0 * KILOGRAM, decimal("-1", KILOGRAM)):
        with pytest.raises(ValueError):
            Particle(x=origin(), v=at_rest(), mass=not_positive)
    from engine.tier0_kinematics_scalar.quantity import Quantity

    with pytest.raises(IndeterminateError, match="A2.2"):  # may be zero within its range (A0.11)
        Particle(x=origin(), v=at_rest(), mass=Quantity(0.1, KILOGRAM, radius=0.2))


def test_a_mass_never_changes_and_an_acceleration_is_never_set():
    body = Particle(x=origin(), v=at_rest(), mass=decimal("1", KILOGRAM))
    with pytest.raises(AttributeError):
        body.mass = decimal("2", KILOGRAM)
    with pytest.raises(AttributeError):
        body.a = Vector2(decimal("1", MS2), 0.0 * MS2)


def test_a_force_is_a_vector_of_newtons_with_the_bodys_number_of_axes():
    body = Particle(x=origin(), v=at_rest(), mass=decimal("1", KILOGRAM))
    with pytest.raises(DimensionError):
        body.apply_force(Vector2(decimal("1", MS2), 0.0 * MS2))  # an acceleration is no force
    with pytest.raises(AxisCountError):
        body.apply_force(Vector3(*(decimal("1", NEWTON) for _ in range(3))))
    with pytest.raises(TypeError):
        body.apply_force(decimal("1", NEWTON))  # a force has a direction


def test_a_newton_is_a_kilogram_metre_per_second_squared_and_weight_is_mass_times_the_field():
    assert NEWTON == KILOGRAM * MS2 and str(NEWTON) == "kg m/s^2" and str(KILOGRAM) == "kg"
    moon = Vector2(0.0 * MS2, decimal("-1.62", MS2))
    crate = decimal("10", KILOGRAM)
    assert agrees(closed_form.weight(crate, EARTH)[1], decimal("-98", NEWTON))
    assert agrees(closed_form.weight(crate, moon)[1], decimal("-16.2", NEWTON))
    # the same crate, the same push, the same acceleration anywhere: mass is not weight
    push = newtons("50", "0")
    assert vectors_agree(
        closed_form.acceleration(push, crate), Vector2(decimal("5", MS2), 0.0 * MS2)
    )


def test_a_body_reports_its_mass_and_the_net_force_on_it_besides_tier_1s_readings():
    body = Particle(x=origin(), v=at_rest(), mass=decimal("2", KILOGRAM))
    body.apply_force(newtons("6", "8"))
    body.step(DT)
    readings = body.telemetry()

    # Tier 1's readings, then Tier 2's; later tiers add theirs after (A1.12)
    assert list(readings)[:6] == [
        "position",
        "velocity",
        "acceleration",
        "speed",
        "mass",
        "net force",
    ]
    assert agrees(readings["mass"], decimal("2", KILOGRAM))
    assert vectors_agree(readings["net force"], newtons("6", "8"))


def test_a_push_returns_its_reaction_and_a_pair_sums_to_zero_within_its_ranges():
    push = Vector2(decimal("0.1", NEWTON), decimal("-9.8", NEWTON))  # neither exact in binary64
    back = pairs.reaction(push)
    assert vectors_agree(back, newtons("-0.1", "9.8")) and pairs.balanced(push, back)
    assert [part.value for part in pairs.imbalance(push, back)] == [0.0, 0.0]
    # a pair whose second end is 1 uN short is no pair: the third law, broken (A2.18)
    short = back + newtons("0.000001", "0")
    assert not pairs.balanced(push, short)
    with pytest.raises(TypeError):
        pairs.reaction(decimal("1", NEWTON))  # a push is a vector
    with pytest.raises(DimensionError):
        pairs.balanced(push, Vector2(1.0 * MS, 0.0 * MS))  # a pair is of one dimension


def test_a_body_at_rest_read_in_turning_coordinates_breaks_the_first_law_until_its_terms_count():
    """A2.10, restated in Tier 10: the scene's frame is inertial, and turning coordinates are
    a choice of coordinates. A 3 kg body at rest at (2, 0) m, with no force, read in axes
    turning at 0.5 rad/s, sits at x' = 2 m (cos, -sin)(0.5 t): it moves on a circle, so the
    first law, with no force counted, fails there. Counting the centrifugal force
    m Omega^2 x' and the Coriolis force -2 m Omega k x v' (v' = -Omega k x x') explains it:
    their sum is -m Omega^2 x', the acceleration seen."""
    mass, rate = decimal("3", KILOGRAM), decimal("0.5", DIMENSIONLESS / SECOND)
    for seconds in ("0", "1", "2.5", "7"):
        turned = -(rate * decimal(seconds, SECOND))
        place = polar(decimal("2", METRE), turned)
        across = Vector2(-place[1], place[0])  # k x x', a quarter turn exactly
        velocity = -rate * across
        seen = -(rate * rate) * place
        nothing = Vector2(decimal("0", NEWTON), decimal("0", NEWTON))
        assert not frames.holds(frames.unexplained(seen, nothing, mass))  # A2.10: not inertial
        centrifugal = mass * rate * rate * place
        coriolis = -2.0 * mass * rate * Vector2(-velocity[1], velocity[0])
        assert frames.holds(frames.unexplained(seen, centrifugal + coriolis, mass))


# The rigour sweep, docs/rigor/tier2_4_audit.md, sprints 2 to 4.


def test_aristotles_law_checks_its_medium():
    """Sprint 2 (D2): R's dimension, the bend's bounds and our universe's zero, each A2.3."""
    from engine.tier0_kinematics_scalar.quantity import Quantity

    force = Vector2(decimal("1", NEWTON), decimal("0", NEWTON))
    with pytest.raises(DimensionError):
        closed_form.aristotle_velocity(force, decimal("2", DIMENSIONLESS))
    for medium in (Quantity(1e9, closed_form.RESISTANCE), closed_form.NEWTONS):
        with pytest.raises(ValueError, match="A2.3"):
            closed_form.aristotle_velocity(force, medium)
    with pytest.raises(IndeterminateError, match="A2.3"):  # its range holds zero (A0.11)
        closed_form.aristotle_velocity(force, Quantity(0.5, closed_form.RESISTANCE, 1.0))
    v = closed_form.aristotle_velocity(force, decimal("2", closed_form.RESISTANCE))
    assert v[0].lower <= 0.5 <= v[0].upper


def test_the_anisotropy_is_checked_where_it_is_used():
    """Sprint 3 (D3): δ = -0.9 is refused naming A2.21; δ = 0.5 gives a_y = F_y / (1.5 m)."""
    from engine.tier0_kinematics_scalar.quantity import Quantity

    force = Vector2(decimal("0", NEWTON), decimal("1", NEWTON))
    mass = decimal("1", KILOGRAM)
    with pytest.raises(ValueError, match="A2.21"):
        closed_form.acceleration(force, mass, anisotropy=Quantity(-0.9))
    with pytest.raises(IndeterminateError, match="A2.21"):  # the range straddles -0.5 (A0.11)
        closed_form.acceleration(force, mass, anisotropy=Quantity(-0.4, DIMENSIONLESS, 0.2))
    a = closed_form.acceleration(force, mass, anisotropy=decimal("0.5", DIMENSIONLESS))
    assert a[1].lower <= 1 / 1.5 <= a[1].upper and a[1].upper - a[1].lower < 1e-14


def test_the_frames_vectors_keep_their_dimensions():
    """Sprint 4 (D4): a velocity passed as the frame's acceleration, or two dimensions in
    one difference, raise DimensionError (A2.20)."""
    velocity = Vector2(decimal("1", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND))
    with pytest.raises(DimensionError):
        frames.frame_force(decimal("1", KILOGRAM), velocity)
    place = Vector2(decimal("1", METRE), decimal("0", METRE))
    with pytest.raises(DimensionError, match="A2.20"):
        frames.seen(place, velocity)


def test_the_anisotropic_acceleration_holds_each_input_once_within_one_point_oh_one_of_the_hull():
    """Sprint 9 (G1, A2.21): a_y = F_y / ((1 + δ) m), each input once. Its exact hull is that
    of the corners of F_y / ((1 + δ) m) over F_y in 2 ± 0.1 N (F_y = 2.0 is the binary64
    value, the radius 0.1 is binary64 too), δ in 0.5 ± 0.01, m in 2 ± 0.01 kg, the ends taken
    exactly in Fraction; the function is monotone in each input, so the corners are the hull.
    Proof: docs/rigor/tier2_4_audit.md section 4.1."""
    from fractions import Fraction
    from itertools import product

    from engine.tier0_kinematics_scalar.quantity import Quantity

    force = Vector2(Quantity(3.0, NEWTON, radius=0.1), Quantity(2.0, NEWTON, radius=0.1))
    mass = Quantity(2.0, KILOGRAM, radius=0.01)
    share = Quantity(0.5, DIMENSIONLESS, radius=0.01)
    a = closed_form.acceleration(force, mass, anisotropy=share)
    corners = []
    for fy, d, m in product(
        (Fraction(2.0) - Fraction(0.1), Fraction(2.0) + Fraction(0.1)),
        (Fraction(0.5) - Fraction(0.01), Fraction(0.5) + Fraction(0.01)),
        (Fraction(2.0) - Fraction(0.01), Fraction(2.0) + Fraction(0.01)),
    ):
        corners.append(fy / ((1 + d) * m))
    low, high = min(corners), max(corners)
    assert Fraction(a[1].lower) <= low and Fraction(a[1].upper) >= high
    assert Fraction(a[1].upper) - Fraction(a[1].lower) <= Fraction("1.01") * (high - low)
    # a_x is the force's x part over m, bit for bit as before the rewrite
    plain = force[0] * (1 / mass)
    assert a[0].lower == plain.lower and a[0].upper == plain.upper
