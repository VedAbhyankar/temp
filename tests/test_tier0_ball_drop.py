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

The vocabulary is Tier 0's alone: a Particle1D holding a position x (m), a
velocity v (m/s) and a constant acceleration a (m/s^2) along one axis, moved by
a forward (explicit) Euler step(dt): x += v*dt; v += a*dt; and the calculator's
closed forms. Up is +x and the ground is x = 0. There is no Vector, mass, force
or energy at this tier.

The step-size measurements are logged at INFO level:
    python3 -m pytest tests/test_tier0_ball_drop.py --log-cli-level=INFO
"""

import logging
import math

import pytest

from engine.tier0_kinematics_scalar import Particle1D, closed_form

log = logging.getLogger(__name__)

DROP_HEIGHT_M = 20.0
FALL_ACCELERATION_M_PER_S2 = -9.8  # up is +x, so falling is negative

# The calculator's answer: solve 0 = x0 + v0*t + 0.5*a*t**2 with v0 = 0.
CALCULATOR_LANDING_TIME_S = math.sqrt(-2.0 * DROP_HEIGHT_M / FALL_ACCELERATION_M_PER_S2)
CALCULATOR_LANDING_VELOCITY_M_PER_S = FALL_ACCELERATION_M_PER_S2 * CALCULATOR_LANDING_TIME_S


def drop_ball(dt_s):
    """Step a ball dropped from rest at 20 m until it reaches the ground.

    Returns (landing_time_s, landing_velocity_m_per_s). Landing is noticed at
    the end of the first step that leaves the ball at x <= 0. The clock is
    counted here, one for the whole scenario: a Particle1D keeps no time of
    its own.
    """
    ball = Particle1D(x=DROP_HEIGHT_M, v=0.0, a=FALL_ACCELERATION_M_PER_S2)
    max_steps = round(10.0 / dt_s)  # a correct drop lands long before 10 s
    for steps in range(1, max_steps + 1):
        ball.step(dt_s)
        if ball.x <= 0.0:
            return steps * dt_s, ball.v
    pytest.fail(f"ball dropped from {DROP_HEIGHT_M} m is still in the air after 10 s")


def test_ball_dropped_from_20m_hits_ground_at_2_02s_falling_at_19_8m_per_s():
    dt_s = 0.001
    landing_time_s, landing_velocity_m_per_s = drop_ball(dt_s)

    # Forward Euler carries the ball through each step at the speed it had when
    # the step began, too slow for a ball that is speeding up, so it lands about
    # half a step late, plus up to one more step because landing is only
    # noticed at a step's end. Two steps' worth of tolerance covers both.
    assert math.isclose(landing_time_s, CALCULATOR_LANDING_TIME_S, abs_tol=2 * dt_s)
    assert math.isclose(
        landing_velocity_m_per_s,
        CALCULATOR_LANDING_VELOCITY_M_PER_S,
        abs_tol=2 * abs(FALL_ACCELERATION_M_PER_S2) * dt_s,
    )
    # The figures the spec quotes, to the digits it quotes them.
    assert math.isclose(landing_time_s, 2.02, abs_tol=0.005)
    assert math.isclose(landing_velocity_m_per_s, -19.8, abs_tol=0.05)


def test_car_accelerating_from_rest_at_2m_per_s2_for_10s_reaches_20m_per_s_after_100m():
    acceleration_m_per_s2 = 2.0
    duration_s = 10.0
    dt_s = 0.001

    car = Particle1D(x=0.0, v=0.0, a=acceleration_m_per_s2)
    for _ in range(round(duration_s / dt_s)):
        car.step(dt_s)

    # Velocity carries no step-size error: under constant acceleration every
    # step adds the same a*dt, so only floating-point rounding remains.
    assert math.isclose(car.v, 20.0, rel_tol=1e-6)
    # Position lags the calculator by exactly 0.5*a*t*dt, because each step
    # moves the car at the speed it had when the step began: 0.01 m here.
    # The tolerance is twice that lag.
    assert math.isclose(car.x, 100.0, abs_tol=acceleration_m_per_s2 * duration_s * dt_s)


def test_halving_dt_changes_when_the_dropped_ball_lands():
    coarse_dt_s, fine_dt_s = 0.1, 0.05
    coarse_time_s, coarse_velocity_m_per_s = drop_ball(coarse_dt_s)
    fine_time_s, fine_velocity_m_per_s = drop_ball(fine_dt_s)

    log.info(
        "calculator: lands at t = %.4f s, v = %.4f m/s",
        CALCULATOR_LANDING_TIME_S,
        CALCULATOR_LANDING_VELOCITY_M_PER_S,
    )
    for dt_s, time_s, velocity_m_per_s in (
        (coarse_dt_s, coarse_time_s, coarse_velocity_m_per_s),
        (fine_dt_s, fine_time_s, fine_velocity_m_per_s),
    ):
        log.info(
            "dt = %.2f s: lands at t = %.4f s (%+.4f s late), v = %.4f m/s",
            dt_s,
            time_s,
            time_s - CALCULATOR_LANDING_TIME_S,
            velocity_m_per_s,
        )

    assert not math.isclose(coarse_time_s, fine_time_s, rel_tol=1e-6)
    # Both land late, as forward Euler must for a ball that is speeding up.
    # Tier 0 records the error and leaves it in place.
    assert coarse_time_s > CALCULATOR_LANDING_TIME_S
    assert fine_time_s > CALCULATOR_LANDING_TIME_S


def test_calculator_puts_the_ball_dropped_from_20m_on_the_ground_at_2_0203s():
    landing_times_s = closed_form.times_at_position(x0=20.0, v0=0.0, a=-9.8, x=0.0)

    # Two roots, +-sqrt(2h/g): the later is the landing; the earlier is when a
    # ball on the same arc, rising, would have passed the ground.
    assert len(landing_times_s) == 2
    assert math.isclose(landing_times_s[0], -2.0203050891044216, rel_tol=1e-12)
    assert math.isclose(landing_times_s[1], 2.0203050891044216, rel_tol=1e-12)
    assert math.isclose(closed_form.velocity_at(v0=0.0, a=-9.8, t=landing_times_s[1]), -19.79898987322333, rel_tol=1e-12)
    assert math.isclose(closed_form.position_at(x0=20.0, v0=0.0, a=-9.8, t=landing_times_s[1]), 0.0, abs_tol=1e-12)


def test_calculator_lands_a_ball_thrown_up_from_a_9_8m_ledge_at_4_9m_per_s_after_2s():
    assert closed_form.times_at_position(x0=9.8, v0=4.9, a=-9.8, x=0.0) == [
        pytest.approx(-1.0, abs=1e-12),  # when a ball on this arc would have left the ground
        pytest.approx(2.0, abs=1e-12),
    ]
    assert math.isclose(closed_form.velocity_at(v0=4.9, a=-9.8, t=2.0), -14.7, rel_tol=1e-12)


def test_calculator_stops_a_ball_thrown_up_at_14_7m_per_s_after_1_5s_at_11_025m():
    apex_time_s = closed_form.time_at_velocity(v0=14.7, a=-9.8, v=0.0)

    assert math.isclose(apex_time_s, 1.5, rel_tol=1e-12)
    assert math.isclose(closed_form.position_at(x0=0.0, v0=14.7, a=-9.8, t=apex_time_s), 11.025, rel_tol=1e-12)


def test_calculator_stops_a_car_braking_from_30m_per_s_at_6m_per_s2_after_5s_and_75m():
    stop_time_s = closed_form.time_at_velocity(v0=30.0, a=-6.0, v=0.0)

    assert math.isclose(stop_time_s, 5.0, rel_tol=1e-12)
    assert math.isclose(closed_form.position_at(x0=0.0, v0=30.0, a=-6.0, t=stop_time_s), 75.0, rel_tol=1e-12)


def test_calculator_says_a_car_at_constant_velocity_never_changes_speed():
    assert closed_form.time_at_velocity(v0=5.0, a=0.0, v=0.0) is None


def test_calculator_has_a_police_car_from_rest_at_3m_per_s2_catch_a_30m_per_s_speeder_after_20s_600m_on():
    meeting_times_s = closed_form.meeting_times(x1=0.0, v1=0.0, a1=3.0, x2=0.0, v2=30.0, a2=0.0)

    # t = 0 is the moment the speeder passes the parked police car.
    assert meeting_times_s == [pytest.approx(0.0, abs=1e-12), pytest.approx(20.0, rel=1e-12)]
    assert math.isclose(closed_form.position_at(x0=0.0, v0=0.0, a=3.0, t=20.0), 600.0, rel_tol=1e-12)


def test_calculator_meets_two_trains_300m_apart_closing_at_20_and_10m_per_s_after_10s():
    assert closed_form.meeting_times(x1=0.0, v1=20.0, a1=0.0, x2=300.0, v2=-10.0, a2=0.0) == [pytest.approx(10.0, rel=1e-12)]


def test_calculator_gives_a_ball_thrown_up_at_5m_per_s_no_moment_on_a_shelf_2m_up():
    # It rises 5**2 / (2 * 9.8) = 1.276 m and turns back below the shelf.
    assert closed_form.times_at_position(x0=0.0, v0=5.0, a=-9.8, x=2.0) == []


def test_calculator_gives_a_cart_at_rest_no_moment_of_reaching_anywhere():
    assert closed_form.times_at_position(x0=0.0, v0=5.0, a=0.0, x=100.0) == [pytest.approx(20.0, rel=1e-12)]
    assert closed_form.times_at_position(x0=0.0, v0=0.0, a=0.0, x=100.0) == []
    # Parked on the mark, it is there at every moment and arrives at none.
    assert closed_form.times_at_position(x0=100.0, v0=0.0, a=0.0, x=100.0) == []
