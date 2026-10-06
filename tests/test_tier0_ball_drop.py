"""Tier 0 - scalar kinematics (Galilean, 1D).

A ball is held 20 m above the ground and let go from rest. It falls, gaining
9.8 m/s of downward speed every second, as Galileo found every falling body
does whatever it weighs. A calculator says it reaches the ground 2.02 s later,
moving at 19.8 m/s. A simulated ball, stepped forward a millisecond at a time,
should land at the same moment and speed.

A car pulls away from a standstill, gaining 2 m/s of speed every second. After
10 s it is moving at 20 m/s and has covered 100 m.

Drop the ball again with coarse steps, 0.1 s and then 0.05 s: the landing time
the simulation reports changes with the step size. Tier 0 measures this, logs
it, and leaves it alone.

The calculator answers such questions exactly, from the closed form of motion
under constant acceleration, x(t) = x0 + v0*t + 0.5*a*t**2 and v(t) = v0 + a*t.
The dropped ball lands at 2.0203 s. A ball thrown up at 4.9 m/s from a 9.8 m
ledge lands 2 s later; the equation's other root, -1 s, is when a ball on the
same arc would have left the ground. A ball thrown up at 14.7 m/s stops rising
after 1.5 s, 11.025 m up. A car braking from 30 m/s at 6 m/s^2 stops after 5 s
and 75 m. A police car starting from rest at 3 m/s^2 catches a speeder that
passes it at 30 m/s after 20 s, 600 m on. Two trains 300 m apart, closing at
20 m/s and 10 m/s, meet after 10 s. A ball thrown up at 5 m/s never reaches a
shelf 2 m above, and the calculator gives it no moment of arrival.

Every number is a quantity with its unit and its error range, and a position
given in seconds is refused. Forward Euler declares its own error: each step
moves the position at the velocity the step began with, which misses the exact
motion by 0.5*a*dt**2, and the particle adds that much to its position's range;
the velocity, gaining a*dt a step, carries rounding alone. A landing is
validated when the calculator's moment lies inside the window the simulation
proves: after the last step at which the ball was surely above the ground, and
before the first at which it was surely below.

The vocabulary is Tier 0's alone: a Particle1D holding a position x (m), a
velocity v (m/s) and a constant acceleration a (m/s^2) along one axis, moved by
a forward (explicit) Euler step(dt): x += v*dt; v += a*dt; and the calculator's
closed forms. Up is +x and the ground is x = 0. There is no Vector, mass, force
or energy at this tier.

The step-size measurements are logged at INFO level:
    python3 -m pytest tests/test_tier0_ball_drop.py --log-cli-level=INFO
"""

import logging
import random
from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar import Particle1D, closed_form
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    IndeterminateError,
    Quantity,
    agrees,
    between,
    decimal,
    quoted,
)

log = logging.getLogger(__name__)

DROP_HEIGHT = decimal("20", METRE)
FALL_ACCELERATION = decimal("-9.8", METRE_PER_SECOND_SQUARED)  # up is +x, so falling is negative
AT_REST = 0.0 * METRE_PER_SECOND
GROUND = 0.0 * METRE


def calculator_landing():
    """The calculator's landing: the later root of x(t) = 0, and v there."""
    landing = closed_form.times_at_position(
        x0=DROP_HEIGHT, v0=AT_REST, a=FALL_ACCELERATION, x=GROUND
    )[-1]
    return landing, closed_form.velocity_at(v0=AT_REST, a=FALL_ACCELERATION, t=landing)


def drop_ball(dt):
    """Step a ball dropped from rest at 20 m until it is surely below the ground.

    Returns (noticed_time, noticed_velocity, landing_window, velocity_window).
    The simulation notices the landing at the end of the first step that leaves
    its nominal height at or below 0. The true landing lies after the last step
    at which the whole range of the ball's height was above the ground and
    before the first at which all of it was below: by continuity, inside that
    window. Its velocity then lies between the velocities at the window's ends,
    since the velocity only falls. The clock is counted here, one for the whole
    scenario: a Particle1D keeps no time of its own.
    """
    ball = Particle1D(x=DROP_HEIGHT, v=AT_REST, a=FALL_ACCELERATION)
    surely_above_at, surely_above_velocity = 0.0 * SECOND, ball.v
    noticed = None
    for steps in range(1, round(10.0 / dt.value) + 1):
        ball.step(dt)
        now = steps * dt
        if ball.x.lower > 0.0:
            surely_above_at, surely_above_velocity = now, ball.v
        if noticed is None and ball.x <= GROUND:
            noticed = (now, ball.v)
        if ball.x.upper < 0.0:
            return (*noticed, between(surely_above_at, now), between(ball.v, surely_above_velocity))
    pytest.fail("ball dropped from 20 m is still in the air after 10 s")


def test_ball_dropped_from_20m_hits_ground_at_2_02s_falling_at_19_8m_per_s():
    dt = 0.001 * SECOND
    noticed_time, noticed_velocity, landing_window, velocity_window = drop_ball(dt)
    calculator_time, calculator_velocity = calculator_landing()

    # Validated: the calculator's landing lies in the window the simulation proves.
    assert agrees(landing_window, calculator_time)
    assert agrees(velocity_window, calculator_velocity)
    # And so do the spec's figures, to the digits it quotes.
    assert agrees(landing_window, quoted("2.02", SECOND))
    assert agrees(velocity_window, quoted("-19.8", METRE_PER_SECOND))
    # A window worth having: no more than three steps wide.
    assert landing_window.radius <= 1.5 * dt.value
    assert velocity_window.radius <= 1.5 * 9.8 * dt.value + 1e-9
    # The simulation notices the landing at a step's end, after it happened.
    assert noticed_time > calculator_time


def test_car_accelerating_from_rest_at_2m_per_s2_for_10s_reaches_20m_per_s_after_100m():
    acceleration = decimal("2", METRE_PER_SECOND_SQUARED)
    dt = 0.001 * SECOND
    car = Particle1D(x=0.0 * METRE, v=AT_REST, a=acceleration)
    steps = 10_000
    for _ in range(steps):
        car.step(dt)
    elapsed = steps * dt

    assert agrees(car.v, closed_form.velocity_at(v0=AT_REST, a=acceleration, t=elapsed))
    assert agrees(
        car.x, closed_form.position_at(x0=0.0 * METRE, v0=AT_REST, a=acceleration, t=elapsed)
    )
    assert agrees(car.v, quoted("20", METRE_PER_SECOND))
    assert agrees(car.x, quoted("100", METRE))
    # Euler's declared error is its true error: the position lags the calculator
    # by 0.5*a*t*dt = 0.01 m, and its range is that wide plus rounding.
    assert 0.01 <= car.x.radius < 0.01 + 1e-9
    assert car.x < closed_form.position_at(x0=0.0 * METRE, v0=AT_REST, a=acceleration, t=elapsed)
    # Under constant acceleration the velocity carries rounding alone.
    assert car.v.radius < 1e-9


def test_halving_dt_changes_when_the_dropped_ball_lands():
    calculator_time, calculator_velocity = calculator_landing()
    log.info(
        "calculator: lands at t = %s, v = %s",
        format(calculator_time, ".4f"),
        format(calculator_velocity, ".4f"),
    )
    runs = {}
    for dt in (0.1 * SECOND, 0.05 * SECOND):
        noticed_time, noticed_velocity, window, _ = drop_ball(dt)
        runs[dt.value] = (noticed_time, window)
        log.info(
            "dt = %.2f s: noticed at t = %.4f s (%+.4f s after the calculator), v = %.4f m/s;"
            " proven window %.4f s to %.4f s",
            dt.value,
            noticed_time.value,
            (noticed_time - calculator_time).value,
            noticed_velocity.value,
            window.lower,
            window.upper,
        )
    (coarse_time, coarse_window), (fine_time, fine_window) = runs[0.1], runs[0.05]

    assert not agrees(coarse_time, fine_time)  # halving dt moved the answer
    # Both runs still hold the calculator's landing inside their proven windows,
    assert agrees(coarse_window, calculator_time) and agrees(fine_window, calculator_time)
    # and both notice it late, as forward Euler must for a ball that is speeding up.
    assert coarse_time > calculator_time and fine_time > calculator_time


def test_eulers_declared_error_holds_the_exact_motion_at_every_step():
    # A ball thrown up at 14.7 m/s, stepped every 0.01 s for 3 s: at each step,
    # its exact position and velocity, worked out in rationals from the closed
    # form, lie inside the ranges the particle declares.
    v0, a, dt = decimal("14.7", METRE_PER_SECOND), FALL_ACCELERATION, 0.01 * SECOND
    ball = Particle1D(x=0.0 * METRE, v=v0, a=a)
    for steps in range(1, 301):
        ball.step(dt)
        t = steps * Fraction(dt.value)
        exact_x = Fraction("14.7") * t + Fraction("-9.8") * t * t / 2
        exact_v = Fraction("14.7") + Fraction("-9.8") * t
        assert abs(Fraction(ball.x.value) - exact_x) <= Fraction(ball.x.radius)
        assert abs(Fraction(ball.v.value) - exact_v) <= Fraction(ball.v.radius)


def test_a_particle_refuses_a_position_in_seconds_and_a_time_step_in_metres():
    with pytest.raises(DimensionError):
        Particle1D(x=20.0 * SECOND, v=AT_REST, a=FALL_ACCELERATION)
    with pytest.raises(DimensionError):
        Particle1D(x=DROP_HEIGHT, v=AT_REST, a=-9.8 * METRE_PER_SECOND)
    with pytest.raises(TypeError):
        Particle1D(x=20.0, v=AT_REST, a=FALL_ACCELERATION)
    ball = Particle1D(x=DROP_HEIGHT, v=AT_REST, a=FALL_ACCELERATION)
    with pytest.raises(DimensionError):
        ball.step(0.001 * METRE)
    with pytest.raises(DimensionError):
        ball.a = 2.0 * METRE_PER_SECOND


def test_time_only_steps_forward():
    ball = Particle1D(x=DROP_HEIGHT, v=AT_REST, a=FALL_ACCELERATION)
    with pytest.raises(ValueError):
        ball.step(0.0 * SECOND)
    with pytest.raises(ValueError):
        ball.step(-0.001 * SECOND)
    with pytest.raises(ValueError):
        ball.step(Quantity(0.001, SECOND, radius=0.002))  # might be backward


def test_calculator_puts_the_ball_dropped_from_20m_on_the_ground_at_2_0203s():
    times = closed_form.times_at_position(x0=DROP_HEIGHT, v0=AT_REST, a=FALL_ACCELERATION, x=GROUND)

    # +-sqrt(2h/g): the later is the landing; the earlier is when a ball on the
    # same arc, rising, would have passed the ground.
    assert len(times) == 2
    exact_square = Fraction(40) / Fraction("9.8")
    for root, sign in zip(times, (-1, 1)):
        assert root.dimension == SECOND
        nearest, farthest = sorted((abs(Fraction(root.lower)), abs(Fraction(root.upper))))
        assert sign * root.value > 0 and nearest**2 <= exact_square <= farthest**2
    assert agrees(times[1], quoted("2.0203", SECOND))
    assert agrees(
        closed_form.velocity_at(v0=AT_REST, a=FALL_ACCELERATION, t=times[1]),
        quoted("-19.799", METRE_PER_SECOND),
    )


def test_calculator_lands_a_ball_thrown_up_from_a_9_8m_ledge_at_4_9m_per_s_after_2s():
    times = closed_form.times_at_position(
        x0=decimal("9.8", METRE), v0=decimal("4.9", METRE_PER_SECOND), a=FALL_ACCELERATION, x=GROUND
    )

    assert len(times) == 2
    assert agrees(times[0], -1.0 * SECOND)  # when a ball on this arc would have left the ground
    assert agrees(times[1], 2.0 * SECOND)
    assert agrees(
        closed_form.velocity_at(
            v0=decimal("4.9", METRE_PER_SECOND), a=FALL_ACCELERATION, t=times[1]
        ),
        decimal("-14.7", METRE_PER_SECOND),
    )


def test_calculator_stops_a_ball_thrown_up_at_14_7m_per_s_after_1_5s_at_11_025m():
    v0 = decimal("14.7", METRE_PER_SECOND)
    apex = closed_form.time_at_velocity(v0=v0, a=FALL_ACCELERATION, v=AT_REST)

    assert agrees(apex, 1.5 * SECOND)
    assert agrees(
        closed_form.position_at(x0=GROUND, v0=v0, a=FALL_ACCELERATION, t=apex),
        decimal("11.025", METRE),
    )


def test_calculator_stops_a_car_braking_from_30m_per_s_at_6m_per_s2_after_5s_and_75m():
    v0, a = decimal("30", METRE_PER_SECOND), decimal("-6", METRE_PER_SECOND_SQUARED)
    stop = closed_form.time_at_velocity(v0=v0, a=a, v=AT_REST)

    assert agrees(stop, 5.0 * SECOND)
    assert agrees(closed_form.position_at(x0=0.0 * METRE, v0=v0, a=a, t=stop), 75.0 * METRE)


def test_calculator_says_a_car_at_constant_velocity_never_changes_speed():
    assert (
        closed_form.time_at_velocity(
            v0=5.0 * METRE_PER_SECOND, a=0.0 * METRE_PER_SECOND_SQUARED, v=AT_REST
        )
        is None
    )


def test_calculator_has_a_police_car_from_rest_at_3m_per_s2_catch_a_30m_per_s_speeder_at_20s():
    a = decimal("3", METRE_PER_SECOND_SQUARED)
    times = closed_form.meeting_times(
        x1=0.0 * METRE,
        v1=AT_REST,
        a1=a,
        x2=0.0 * METRE,
        v2=decimal("30", METRE_PER_SECOND),
        a2=0.0 * METRE_PER_SECOND_SQUARED,
    )

    # t = 0 is the moment the speeder passes the parked police car.
    assert len(times) == 2
    assert agrees(times[0], 0.0 * SECOND) and agrees(times[1], 20.0 * SECOND)
    assert agrees(
        closed_form.position_at(x0=0.0 * METRE, v0=AT_REST, a=a, t=times[1]), 600.0 * METRE
    )


def test_calculator_meets_two_trains_300m_apart_closing_at_20_and_10m_per_s_after_10s():
    still = 0.0 * METRE_PER_SECOND_SQUARED
    times = closed_form.meeting_times(
        x1=0.0 * METRE,
        v1=20.0 * METRE_PER_SECOND,
        a1=still,
        x2=300.0 * METRE,
        v2=-10.0 * METRE_PER_SECOND,
        a2=still,
    )

    assert len(times) == 1 and agrees(times[0], 10.0 * SECOND)


def test_calculator_gives_a_ball_thrown_up_at_5m_per_s_no_moment_on_a_shelf_2m_up():
    # It rises 5**2 / (2 * 9.8) = 1.276 m and turns back below the shelf.
    assert (
        closed_form.times_at_position(
            x0=GROUND, v0=5.0 * METRE_PER_SECOND, a=FALL_ACCELERATION, x=2.0 * METRE
        )
        == []
    )


def test_calculator_gives_a_cart_at_rest_no_moment_of_reaching_anywhere():
    still = 0.0 * METRE_PER_SECOND_SQUARED
    rolling = closed_form.times_at_position(
        x0=0.0 * METRE, v0=5.0 * METRE_PER_SECOND, a=still, x=100.0 * METRE
    )
    assert len(rolling) == 1 and agrees(rolling[0], 20.0 * SECOND)
    assert closed_form.times_at_position(x0=0.0 * METRE, v0=AT_REST, a=still, x=100.0 * METRE) == []
    # Parked on the mark, it is there at every moment and arrives at none.
    assert (
        closed_form.times_at_position(x0=100.0 * METRE, v0=AT_REST, a=still, x=100.0 * METRE) == []
    )


def test_calculator_refuses_arguments_of_the_wrong_dimension():
    with pytest.raises(DimensionError):
        closed_form.position_at(x0=20.0 * SECOND, v0=AT_REST, a=FALL_ACCELERATION, t=1.0 * SECOND)
    with pytest.raises(DimensionError):
        closed_form.times_at_position(
            x0=DROP_HEIGHT, v0=AT_REST, a=FALL_ACCELERATION, x=0.0 * SECOND
        )


def test_calculator_will_not_guess_when_an_acceleration_may_be_zero():
    # Is it a parabola or a line? Within this range the calculator cannot say.
    uncertain = Quantity(0.0, METRE_PER_SECOND_SQUARED, radius=0.1)
    with pytest.raises(IndeterminateError):
        closed_form.times_at_position(x0=DROP_HEIGHT, v0=AT_REST, a=uncertain, x=GROUND)
    with pytest.raises(IndeterminateError):
        closed_form.time_at_velocity(v0=AT_REST, a=uncertain, v=5.0 * METRE_PER_SECOND)


def test_calculator_moments_hold_the_exact_moments_of_a_thousand_motions():
    # For each motion, each moment the calculator gives must bracket a change of
    # sign of the exact (rational) x(t) - x; and where it gives none, the exact
    # discriminant must be negative.
    rng = random.Random(1638)  # the year of Galileo's Two New Sciences
    for _ in range(1000):
        x0, v0 = rng.uniform(-100, 100), rng.uniform(-50, 50)
        a, x = rng.choice([-1, 1]) * rng.uniform(0.1, 20), rng.uniform(-100, 100)
        moments = closed_form.times_at_position(
            x0=x0 * METRE, v0=v0 * METRE_PER_SECOND, a=a * METRE_PER_SECOND_SQUARED, x=x * METRE
        )

        def exact_offset(t):
            t = Fraction(t)
            return Fraction(x0) + Fraction(v0) * t + Fraction(a) * t * t / 2 - Fraction(x)

        if not moments:
            assert Fraction(v0) ** 2 - 2 * Fraction(a) * (Fraction(x0) - Fraction(x)) < 0
        for moment in moments:
            assert exact_offset(moment.lower) * exact_offset(moment.upper) <= 0


def test_a_body_whose_acceleration_may_be_zero_within_its_range_steps_on_and_holds_its_motion():
    # Re-opened at Tier 2: forces that balance, 19.6 N up against a 2 kg body's weight,
    # leave an acceleration whose range straddles zero. Euler's error bound, 0.5|a|dt²,
    # then reaches below zero within rounding, though no error is ever negative; the
    # step must go on, declaring the bound's upper end, and hold the exact motion for
    # every acceleration the range allows.
    from engine.tier0_kinematics_scalar.quantity import Quantity

    a = Quantity(0.0, METRE_PER_SECOND_SQUARED, radius=1e-12)
    body = Particle1D(x=decimal("5", METRE), v=decimal("0.5", METRE_PER_SECOND), a=a)
    dt = decimal("0.01", SECOND)
    for steps in range(1, 101):
        body.step(dt)
        t = steps * Fraction(dt.value)
        for edge in (Fraction(-1e-12), Fraction(0), Fraction(1e-12)):
            exact_x = Fraction(5) + Fraction(0.5) * t + edge * t * t / 2
            assert abs(Fraction(body.x.value) - exact_x) <= Fraction(body.x.radius)
            assert abs(Fraction(body.v.value) - (Fraction(0.5) + edge * t)) <= Fraction(
                body.v.radius
            )
