"""Tier 6: a rigid body in a plane, with an orientation, a spin, a torque and an inertia.

A spinning disc with no torque keeps its spin and its angular momentum. A torque on a
free wheel for a time changes its spin by τ dt / I. A rod falling with no torque does
not turn. A rod released level, held at one end, turns at first with α = 3 g / 2 L.
Tier 5's asteroid, a dumbbell, is turned by the planet and keeps its angular momentum
about it. The turning, like the moving, declares its error.
"""

import pytest
from fractions import Fraction

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier6_rotation import closed_form, shapes
from engine.tier6_rotation.body import RigidBody
from engine.tier6_rotation.units import (
    KILOGRAM_METRE_SQUARED,
    NEWTON_METRE,
    RADIAN_PER_SECOND,
    RADIAN_PER_SECOND_SQUARED,
)

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))


def at(x="0", y="0"):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def still():
    return Vector2(0.0 * MS, 0.0 * MS)


def test_moments_of_inertia_of_a_disc_a_box_and_a_rod_and_the_parallel_axis():
    two_kg = decimal("2", KILOGRAM)
    disc = shapes.Disc(decimal("0.5", METRE))
    assert agrees(disc.inertia(two_kg), decimal("0.25", KILOGRAM_METRE_SQUARED))  # 1/2 m r^2
    ball = shapes.Ball(decimal("0.5", METRE))
    assert agrees(ball.inertia(two_kg), decimal("0.2", KILOGRAM_METRE_SQUARED))  # 2/5 m r^2
    ring = shapes.Ring(decimal("0.5", METRE))
    assert agrees(ring.inertia(two_kg), decimal("0.5", KILOGRAM_METRE_SQUARED))  # m r^2
    box = shapes.Box(decimal("3", METRE), decimal("4", METRE))
    assert agrees(box.inertia(decimal("12", KILOGRAM)), decimal("25", KILOGRAM_METRE_SQUARED))
    rod = shapes.Box(decimal("1.2", METRE), 0.0 * METRE)
    end = closed_form.parallel_axis(rod.inertia(two_kg), two_kg, decimal("0.6", METRE))
    assert agrees(end, decimal("0.96", KILOGRAM_METRE_SQUARED))  # m L^2 / 3
    with pytest.raises(ValueError):
        shapes.Disc(decimal("-1", METRE))


def test_a_spinning_disc_with_no_torque_keeps_its_spin_and_its_angular_momentum():
    disc = RigidBody(at(), still(), decimal("2", KILOGRAM), shapes.Disc(decimal("0.5", METRE)),
                     omega=decimal("3", RADIAN_PER_SECOND))  # fmt: skip
    start = disc.angular_momentum()
    for _ in range(1000):
        disc.step(decimal("0.001", SECOND))
    assert agrees(disc.omega, decimal("3", RADIAN_PER_SECOND))
    assert agrees(disc.angular_momentum(), start)
    assert agrees(disc.orientation, decimal("3", DIMENSIONLESS))  # 3 rad in 1 s
    assert start.dimension == KILOGRAM_METRE_SQUARED / SECOND


def test_a_torque_for_a_time_changes_the_spin_by_tau_dt_over_i():
    wheel = RigidBody(at(), still(), decimal("4", KILOGRAM), shapes.Disc(decimal("0.5", METRE)))
    # 10 N pushing sideways at the rim: tau = r x F = 0.5 m x 10 N = 5 N m
    for _ in range(200):
        wheel.apply_force_at(at("0.5"), Vector2(0.0 * NEWTON, decimal("10", NEWTON)))
        wheel.step(decimal("0.01", SECOND))
    i = wheel.inertia  # 1/2 x 4 x 0.25 = 0.5 kg m^2
    assert agrees(i, decimal("0.5", KILOGRAM_METRE_SQUARED))
    assert agrees(wheel.omega, decimal("20", RADIAN_PER_SECOND))  # 5 N m x 2 s / 0.5
    assert agrees(wheel.orientation, closed_form.orientation_at(
        0.0 * DIMENSIONLESS, 0.0 * RADIAN_PER_SECOND, decimal("10", RADIAN_PER_SECOND_SQUARED),
        decimal("2", SECOND)))  # fmt: skip
    assert vectors_agree(wheel.v, Vector2(0.0 * MS, decimal("5", MS)))  # the force moves it too
    assert NEWTON_METRE == NEWTON * METRE


def test_a_rod_falling_with_no_torque_does_not_turn():
    rod = RigidBody(at("0", "20"), still(), decimal("2", KILOGRAM),
                    shapes.Box(decimal("1.2", METRE), 0.0 * METRE))  # fmt: skip
    for _ in range(100):
        rod.apply_force(EARTH * rod.mass)  # the weight acts at the centre of mass
        rod.step(decimal("0.01", SECOND))
    assert agrees(rod.omega, 0.0 * RADIAN_PER_SECOND)
    assert agrees(rod.orientation, 0.0 * DIMENSIONLESS)


def test_a_rod_released_held_at_one_end_turns_at_first_with_three_g_over_two_l():
    mass, length = decimal("2", KILOGRAM), decimal("1.2", METRE)
    rod = shapes.Box(length, 0.0 * METRE)
    i_end = closed_form.parallel_axis(rod.inertia(mass), mass, length * 0.5)
    # level, held at its left end: the weight at the centre, L/2 out, turns it about the end
    tau = closed_form.torque(Vector2(length * 0.5, 0.0 * METRE), EARTH * mass)
    alpha = closed_form.angular_acceleration(tau, i_end)
    assert agrees(alpha, -(decimal("9.8", MS2) * 1.5) / length)  # clockwise, 3 g / 2 L
    assert agrees(alpha, decimal("-12.25", RADIAN_PER_SECOND_SQUARED))


def test_a_rigid_body_turns_only_in_a_plane():
    with pytest.raises(ValueError):
        RigidBody(
            Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
            Vector3(0.0 * MS, 0.0 * MS, 0.0 * MS),
            decimal("1", KILOGRAM),
            shapes.Disc(decimal("1", METRE)),
        )


def test_tier_5s_asteroid_has_its_spin_changed_by_the_pull_and_keeps_its_angular_momentum():
    # Tier 5's trigger: two 1e9 kg lumps 100 m apart, on a circular orbit 10 000 km from a
    # planet, at 45 degrees to the line to it. The planet turns the asteroid toward that line
    # and leaves a disc of the same mass unturned. Spin and orbit together keep L.
    from engine.tier1_vectors.angles import degrees
    from engine.tier5_gravitation import gravity
    from engine.tier6_rotation import turning

    planet, centre = decimal("6e24", KILOGRAM), at()
    r = decimal("1e7", METRE)
    speed = gravity.circular_speed(planet, r)

    def tumbler(shape):
        body = RigidBody(Vector2(r, 0.0 * METRE), Vector2(0.0 * MS, speed),
                         decimal("2e9", KILOGRAM), shape,
                         orientation=degrees(decimal("45", DIMENSIONLESS)))  # fmt: skip
        return body, turning.Tumbling(body, [(planet, centre)])

    asteroid, run = tumbler(shapes.Dumbbell(decimal("100", METRE)))
    disc, disc_run = tumbler(shapes.Disc(decimal("50", METRE)))
    start = asteroid.angular_momentum(about=centre)
    for _ in range(600):
        run.step(decimal("1", SECOND))
        disc_run.step(decimal("1", SECOND))

    assert asteroid.omega.upper < 0.0  # surely turned, clockwise, toward the planet's line
    assert agrees(asteroid.angular_momentum(about=centre), start)
    assert agrees(disc.omega, 0.0 * RADIAN_PER_SECOND)


def test_a_push_at_one_end_of_a_rod_moves_its_far_end_in_the_same_step():
    # A6.14: a rigid rod 1 m long has no speed of sound; its far end moves at once
    rod = RigidBody(at(), still(), decimal("1", KILOGRAM), shapes.Box(decimal("1", METRE),
                    0.0 * METRE))  # fmt: skip
    far = Vector2(decimal("0.5", METRE), 0.0 * METRE)
    before = rod.point(far)
    for _ in range(3):  # forward Euler moves the place a step after the velocity
        rod.apply_force_at(Vector2(decimal("-0.5", METRE), 0.0 * METRE),
                           Vector2(decimal("1000", NEWTON), 0.0 * NEWTON))  # fmt: skip
        rod.step(decimal("0.000001", SECOND))
    moved = rod.point(far) - before
    assert agrees(rod.v[0], decimal("0.003", MS)) and rod.omega.value == 0.0
    assert moved[0].lower > 0.0  # steel would hold it still for 192 microseconds (A9.14)


def test_a_ball_inertia_holds_exactly_two_fifths():
    # Sprint 1: a ball's moment of inertia must be exactly 2/5 m r² (D1, A6.2)
    # The binary64 number 0.4 is not 2/5, so division is required
    ball = shapes.Ball(Quantity(1.0, METRE))
    inertia = ball.inertia(Quantity(1.0, KILOGRAM))
    # Check that 2/5 is within the inertia's range
    exact_two_fifths = Fraction(2, 5)
    assert Fraction(inertia.lower) <= exact_two_fifths <= Fraction(inertia.upper)
