"""Tier 13b: a light clock ticks every γ 2L/c, its flash at c in the frame where it moves, and a
clock whose mirrors are not across its motion is refused (A13.28)."""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    IndeterminateError,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier13b_relativity.light_clock import LightClock
from engine.tier13b_relativity.spacetime import C
from simulation import presets, readings

ORIGIN = Vector2(0.0 * METRE, 0.0 * METRE)
ACROSS = Vector2(0.0 * METRE, decimal("1", METRE))


def along(fraction):
    return Vector2(decimal(fraction, DIMENSIONLESS) * C, 0.0 * METRE_PER_SECOND)


def test_a_metre_light_clock_ticks_in_six_point_six_seven_ns_at_rest_and_eight_point_three_four_at_six_tenths_of_c():
    rest, moving = LightClock(ORIGIN, ACROSS, along("0")), LightClock(ORIGIN, ACROSS, along("0.6"))
    assert abs(rest.tick.value - 6.67128190396e-9) < 1e-19
    assert moving.tick.lower <= 2.5 / 299792458 <= moving.tick.upper  # 8.33910 ns
    assert abs((moving.tick / rest.tick).value - 1.25) < 1e-14
    assert moving.ticks(decimal("100e-9", SECOND)) == 11
    assert rest.ticks(decimal("100e-9", SECOND)) == 14


def test_the_moving_clocks_flash_runs_at_c_and_meets_each_mirror():
    clock = LightClock(ORIGIN, ACROSS, along("0.6"))
    for share in ("0.1", "0.3", "0.7", "1.9"):
        t = decimal(share, DIMENSIONLESS) * clock.tick
        speed = clock.flash_velocity(t).magnitude()
        assert speed.lower <= C.value <= speed.upper
    half = 0.5 * clock.tick
    gap = clock.flash(half) - clock.mirrors(half)[1]
    assert all(abs(q.value) < 1e-12 for q in gap.components)
    back = clock.flash(clock.tick) - clock.mirrors(clock.tick)[0]
    assert all(abs(q.value) < 1e-12 for q in back.components)


def test_a_clock_whose_mirrors_lie_along_its_motion_is_refused_and_an_undecided_count_raises():
    with pytest.raises(ValueError, match="A13.28"):
        LightClock(ORIGIN, Vector2(decimal("1", METRE), 0.0 * METRE), along("0.6"))
    clock = LightClock(ORIGIN, ACROSS, along("0"))
    with pytest.raises(IndeterminateError):
        clock.ticks(clock.tick)


def test_the_light_clock_preset_ticks_eight_times_at_rest_and_six_moving_in_fifty_five_ns():
    scene = presets.load(presets.find_preset("LIGHT_CLOCK"))
    scene.run()
    rows = {r["name"]: r for r in readings.relativity(scene)["light_clocks"]}
    assert rows["At rest"]["ticks"] == 8 and rows["At 0.6 c"]["ticks"] == 6
    (watch,) = scene.watches()
    moment = scene.calculator_moments(watch)[0][0]
    assert moment.lower <= 6 * 2.5 / 299792458 <= moment.upper  # the sixth tick, 50.0346 ns


def test_the_scenes_clock_follows_its_mirrors_and_light_and_is_refused_when_they_part():
    scene = presets.load(presets.find_preset("LIGHT_CLOCK"))
    scene.set_speed_of_light(decimal("4e8", METRE_PER_SECOND))  # a what-if universe (A13.25)
    assert abs(scene.light_clock("At rest").tick.value - 5e-9) < 1e-23
    second = scene.light_clocks()["At 0.6 c"][1]
    scene.set_velocity(second, Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND))
    with pytest.raises(ValueError, match="A13.28"):
        scene.light_clock("At 0.6 c")
    rows = {r["name"]: r for r in readings.relativity(scene)["light_clocks"]}
    assert "move apart" in rows["At 0.6 c"]["refused"] and rows["At rest"]["refused"] is None
