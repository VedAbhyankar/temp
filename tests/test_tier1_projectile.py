"""Tier 1 - vector kinematics: the thrown ball, at last.

A ball launched at 20 m/s, 45 degrees above level ground, lands 40.8 m away, at
the textbook range R = v^2 sin(2 theta) / g, after 2.886 s. Its position is now
one object with two numbers, along and up, moved by forward Euler axis by axis,
each axis declaring its own error; its landing is validated in a window the
simulation proves, as in Tier 0. Its path is a parabola: points sampled from
the run fit y = a x^2 + b x + c, with a = -g / (2 v_x^2).

The axes do not interfere, Galileo's insight: two balls launched with the same
upward speed and different speeds along land together, and each axis of a
two- or three-axis particle moves bit for bit as a Tier 0 particle on that
axis would. The number of axes is a choice of the scenario: the same throw in
three axes, with nothing sideways, lands exactly where the two-axis throw does;
a kick turned 30 degrees to the side lands at the same distance, 30 degrees
round.

Velocities add: a boat heading across a 100 m river at 4 m/s, in a 3 m/s
current, moves at 5 m/s over the ground, reaches the far bank after 25 s, and
lands 75 m downstream. Rain falling straight down at 8 m/s, seen from a car
doing 6 m/s, slants toward the windscreen at 10 m/s.

Every particle reports its telemetry, position, velocity, acceleration and
speed, from a registry each tier adds to and none removes from.
"""

import random
from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar import Particle1D
from engine.tier0_kinematics_scalar import closed_form as calculator_1d
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    Quantity,
    between,
    decimal,
    quoted,
)
from engine.tier1_vectors import closed_form
from engine.tier1_vectors.angles import degrees, polar, sin, spherical
from engine.tier1_vectors.particle import Particle
from engine.tier1_vectors.telemetry import TELEMETRY
from engine.tier1_vectors.vector import AxisCountError, Vector, Vector2, Vector3, agrees

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
G = decimal("-9.8", MS2)
SPEED = decimal("20", MS)
FORTY_FIVE = degrees(decimal("45", DIMENSIONLESS))


def origin(axes):
    return Vector(*([0.0 * METRE] * axes))


def falling(axes):
    return Vector(*([0.0 * MS2, G] + [0.0 * MS2] * (axes - 2)))


def fly(ball, dt=decimal("0.001", SECOND)):
    """Step a ball until its height is surely below the ground. Returns the
    proven landing window and the ball's horizontal positions at its ends."""
    surely_above_at, surely_above_x = 0.0 * SECOND, ball.x[0]
    for steps in range(1, 100_000):
        ball.step(dt)
        if ball.x[1].lower > 0.0:
            surely_above_at, surely_above_x = steps * dt, ball.x[0]
        if ball.x[1].upper < 0.0:
            return between(surely_above_at, steps * dt), between(surely_above_x, ball.x[0])
    pytest.fail("the ball never landed")


def test_a_ball_launched_at_20m_per_s_45_degrees_up_lands_40_8m_away_after_2_886s():
    launch = polar(SPEED, FORTY_FIVE)
    ball = Particle(x=origin(2), v=launch, a=falling(2))
    landing, along = fly(ball)

    # The calculator: up-component reaches 0 at T = 2 v sin(theta) / g, and x(T) = R.
    _, flight = closed_form.times_at(origin(2), launch, falling(2), axis=1, value=0.0 * METRE)
    at_landing = closed_form.position_at(origin(2), launch, falling(2), flight)
    textbook_range = SPEED * SPEED * sin(2.0 * FORTY_FIVE) / -G
    assert agrees(at_landing[0], textbook_range) and agrees(at_landing[1], 0.0 * METRE)
    # Validated: the calculator's landing lies inside the windows the run proves.
    assert agrees(landing, flight) and agrees(along, at_landing[0])
    assert agrees(along, quoted("40.8", METRE)) and agrees(landing, quoted("2.886", SECOND))
    assert landing.radius <= 0.0015 + 1e-12  # a step and a half, and rounding


def test_its_path_is_a_parabola():
    launch = polar(SPEED, FORTY_FIVE)
    ball = Particle(x=origin(2), v=launch, a=falling(2))
    points = []
    for steps in range(1, 2801):
        ball.step(decimal("0.001", SECOND))
        if steps % 100 == 0:
            points.append((Fraction(ball.x[0].value), Fraction(ball.x[1].value)))

    # The parabola through the first, middle and last points...
    (x1, y1), (x2, y2), (x3, y3) = points[0], points[len(points) // 2], points[-1]
    a = ((y3 - y1) / (x3 - x1) - (y2 - y1) / (x2 - x1)) / (x3 - x2)
    b = (y2 - y1) / (x2 - x1) - a * (x1 + x2)
    c = y1 - a * x1 * x1 - b * x1
    # ... holds every other sampled point, to rounding,
    assert max(abs(a * x * x + b * x + c - y) for x, y in points) < Fraction(1, 10**9)
    # and its curvature is the calculator's, -g / (2 v_x^2).
    expected = G / (2.0 * launch[0] * launch[0])
    assert abs(a - Fraction(expected.value)) < Fraction(1, 10**12)


def test_two_balls_with_the_same_upward_speed_land_together_whatever_their_speed_along():
    slow = Particle(x=origin(2), v=Vector2(5.0 * MS, decimal("14.7", MS)), a=falling(2))
    fast = Particle(x=origin(2), v=Vector2(25.0 * MS, decimal("14.7", MS)), a=falling(2))
    for _ in range(3001):
        slow.step(decimal("0.001", SECOND))
        fast.step(decimal("0.001", SECOND))
        up_slow, up_fast = slow.x[1], fast.x[1]
        assert (up_slow.value, up_slow.radius) == (up_fast.value, up_fast.radius)  # bit for bit
    assert slow.x[1] < 0.0 * METRE and fast.x[1] < 0.0 * METRE  # both down, on the same step


def test_each_axis_moves_bit_for_bit_as_a_tier_0_particle_on_that_axis():
    rng = random.Random(1609)  # Kepler's Astronomia nova
    for _ in range(20):
        axes = rng.choice([2, 3])
        starts = [[rng.uniform(-50, 50) for _ in range(axes)] for _ in range(3)]
        x, v, a = (
            Vector(*(value * unit for value in row)) for row, unit in zip(starts, (METRE, MS, MS2))
        )
        ball = Particle(x=x, v=v, a=a)
        lines = [Particle1D(x=x[i], v=v[i], a=a[i]) for i in range(axes)]
        dt = Quantity(rng.uniform(0.001, 0.1), SECOND)
        for _ in range(200):
            ball.step(dt)
            for line in lines:
                line.step(dt)
        for i, line in enumerate(lines):
            assert (ball.x[i].value, ball.x[i].radius) == (line.x.value, line.x.radius)
            assert (ball.v[i].value, ball.v[i].radius) == (line.v.value, line.v.radius)


def test_the_same_throw_in_three_axes_with_nothing_sideways_lands_as_in_two():
    flat = Particle(x=origin(2), v=polar(SPEED, FORTY_FIVE), a=falling(2))
    launch = polar(SPEED, FORTY_FIVE)
    solid = Particle(x=origin(3), v=Vector3(launch[0], launch[1], 0.0 * MS), a=falling(3))
    for _ in range(2900):
        flat.step(decimal("0.001", SECOND))
        solid.step(decimal("0.001", SECOND))
    for i in (0, 1):
        assert (flat.x[i].value, flat.x[i].radius) == (solid.x[i].value, solid.x[i].radius)
    assert (solid.x[2].value, solid.x[2].radius) == (0.0, 0.0)  # nothing happens sideways


def test_a_kick_turned_30_degrees_to_the_side_lands_40_8m_away_30_degrees_round():
    kick = spherical(SPEED, FORTY_FIVE, degrees(decimal("30", DIMENSIONLESS)))
    ball = Particle(x=origin(3), v=kick, a=falling(3))
    landing, _ = fly(ball)

    _, flight = closed_form.times_at(origin(3), kick, falling(3), axis=1, value=0.0 * METRE)
    at_landing = closed_form.position_at(origin(3), kick, falling(3), flight)
    level = Vector2(at_landing[0], at_landing[2])
    assert agrees(level.magnitude(), quoted("40.8163", METRE))
    assert agrees(at_landing[2] / at_landing[0], quoted("0.57735", DIMENSIONLESS))  # tan 30
    assert agrees(landing, flight)


def test_a_boat_crossing_a_100m_river_at_4m_per_s_in_a_3m_per_s_current_lands_75m_down():
    current = Vector2(decimal("3", MS), 0.0 * MS)
    heading = Vector2(0.0 * MS, decimal("4", MS))  # relative to the water, straight across
    over_ground = heading + current
    boat = Particle(x=origin(2), v=over_ground, a=Vector2(0.0 * MS2, 0.0 * MS2))

    assert agrees(over_ground.magnitude(), 5.0 * MS)
    assert agrees(closed_form.relative_velocity(of=over_ground, seen_from=current), heading)
    [crossing] = closed_form.times_at(boat.x, boat.v, boat.a, axis=1, value=decimal("100", METRE))
    assert agrees(crossing, 25.0 * SECOND)
    landed = closed_form.position_at(boat.x, boat.v, boat.a, crossing)
    assert agrees(landed, Vector2(75.0 * METRE, 100.0 * METRE))
    for _ in range(2500):
        boat.step(decimal("0.01", SECOND))
    assert agrees(boat.x, landed)  # no acceleration: Euler is exact, to rounding


def test_rain_falling_at_8m_per_s_slants_at_10m_per_s_seen_from_a_car_doing_6():
    rain, car = Vector2(0.0 * MS, decimal("-8", MS)), Vector2(decimal("6", MS), 0.0 * MS)
    seen = closed_form.relative_velocity(of=rain, seen_from=car)

    assert agrees(seen, Vector2(-6.0 * MS, -8.0 * MS))
    assert agrees(seen.magnitude(), 10.0 * MS)
    assert agrees(closed_form.relative_position(of=Vector2(3.0 * METRE, 4.0 * METRE),
                                                seen_from=Vector2(1.0 * METRE, 1.0 * METRE)),
                  Vector2(2.0 * METRE, 3.0 * METRE))  # fmt: skip


def test_every_step_holds_the_exact_motion_on_every_axis():
    kick = Vector3(decimal("12.5", MS), decimal("14.7", MS), decimal("-3.25", MS))
    ball = Particle(x=Vector3(1.0 * METRE, 2.0 * METRE, 3.0 * METRE), v=kick, a=falling(3))
    dt = 0.01 * SECOND
    start = [Fraction(1), Fraction(2), Fraction(3)]
    speed = [Fraction("12.5"), Fraction("14.7"), Fraction("-3.25")]
    pull = [Fraction(0), Fraction("-9.8"), Fraction(0)]
    for steps in range(1, 401):
        ball.step(dt)
        t = steps * Fraction(dt.value)
        for i in range(3):
            exact_x = start[i] + speed[i] * t + pull[i] * t * t / 2
            exact_v = speed[i] + pull[i] * t
            assert abs(Fraction(ball.x[i].value) - exact_x) <= Fraction(ball.x[i].radius)
            assert abs(Fraction(ball.v[i].value) - exact_v) <= Fraction(ball.v[i].radius)


def test_a_particle_holds_vectors_of_its_roles_and_of_one_number_of_axes():
    with pytest.raises(AxisCountError):
        Particle(x=origin(2), v=Vector3(0.0 * MS, 0.0 * MS, 0.0 * MS), a=falling(2))
    with pytest.raises(DimensionError):
        Particle(x=origin(2), v=falling(2), a=falling(2))
    with pytest.raises(TypeError):
        Particle(x=0.0 * METRE, v=0.0 * MS, a=G)
    ball = Particle(x=origin(2), v=polar(SPEED, FORTY_FIVE), a=falling(2))
    with pytest.raises(AxisCountError):
        ball.v = Vector3(0.0 * MS, 0.0 * MS, 0.0 * MS)
    with pytest.raises(ValueError):
        ball.step(0.0 * SECOND)
    with pytest.raises(DimensionError):
        ball.step(0.01 * METRE)
    assert ball.axes == 2


def test_a_particle_reports_its_position_velocity_acceleration_and_speed():
    launch = polar(SPEED, FORTY_FIVE)
    ball = Particle(x=origin(2), v=launch, a=falling(2))
    for _ in range(1000):
        ball.step(decimal("0.001", SECOND))
    readout = ball.telemetry()

    assert list(readout) == ["position", "velocity", "acceleration", "speed"]
    assert agrees(readout["position"], ball.x) and agrees(readout["velocity"], ball.v)
    assert agrees(readout["acceleration"], ball.a)
    assert agrees(readout["speed"], ball.v.magnitude())
    exact_speed = closed_form.velocity_at(launch, falling(2), 1000 * decimal("0.001", SECOND))
    assert agrees(readout["speed"], exact_speed.magnitude())
    assert {(entry.name, entry.tier) for entry in TELEMETRY.entries(Particle)} == {
        ("position", 1),
        ("velocity", 1),
        ("acceleration", 1),
        ("speed", 1),
    }


def test_the_telemetry_registry_only_grows():
    with pytest.raises(ValueError):
        TELEMETRY.register("speed", 1, Particle, "a second speed", lambda particle: particle.v)


def test_a_body_at_rest_has_speed_zero_within_a_range_that_never_goes_below_zero():
    still = Vector2(Quantity(0.0, MS, radius=1e-12), Quantity(0.0, MS, radius=1e-12))
    speed = still.magnitude()
    assert speed.lower >= 0.0 and agrees(speed, 0.0 * MS) and speed.upper >= 1.4e-12


def test_the_calculator_answers_one_axis_with_tier_0s_own_closed_form():
    launch = polar(SPEED, FORTY_FIVE)
    roots = closed_form.times_at(origin(2), launch, falling(2), axis=1, value=0.0 * METRE)
    tier0 = calculator_1d.times_at_position(0.0 * METRE, launch[1], G, 0.0 * METRE)
    assert [(r.value, r.radius) for r in roots] == [(r.value, r.radius) for r in tier0]
