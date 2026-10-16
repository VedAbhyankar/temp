"""Tier 5 - historical batch B3: Newton's moon test as Book III, Prop. IV prints it, reduced
and set beside the law with Newton's figures and with today's (A0.40)."""

import math

import pytest

from simulation import presets, readings
from simulation.datasets import find
from simulation.datasets.moon_test import astronomers_distances, picard_radius, sun_augmentation
from simulation.presets.tier5_newton_2 import (
    distance_his_figures_ask,
    distance_today,
    versed_sine_of_a_minute,
)

FOOT = 4500 / 13853


def _rows(key):
    preset = presets.find_preset(key)
    return readings.evidence(presets.load(preset), preset)


def _rows_after_run(key):
    preset = presets.find_preset(key)
    scene = presets.load(preset)
    scene.run()
    return readings.evidence(scene, preset)


def test_prop_iv_figures_as_printed():
    data = find("PROP_IV")
    where = data["Prop. IV: the Moon's sidereal revolution, 27 d 7 h 43 min"].source.where
    assert "60 1/3" in where and "60 2/5" in where and "56 1/2" in where and "123249600" in where
    assert "178 29/40" in where and "177 29/40" in where
    assert [round(d.value, 4) for d in astronomers_distances()] == [59, 60, 60.3333, 60.4, 56.5]
    assert data["Prop. IV: the Moon's sidereal revolution, 27 d 7 h 43 min"].value.value == 2360580
    # Picard's degree, 57 060 toises of 6 feet, times 360, is Newton's circumference
    assert 57060 * 6 * 360 == 123249600
    assert abs(picard_radius().value - 123249600 * FOOT / (2 * math.pi)) < 1e-6


def test_the_printed_fall_is_the_versed_sine_raised_by_newtons_sun():
    printed = find("NEWTON_MOON")["Newton's moon test, the Moon's fall in one minute"].value.value
    bare = versed_sine_of_a_minute().value / sun_augmentation().value
    assert abs(bare - 4.87551) < 1e-5  # 15.0090 Paris feet
    assert abs(versed_sine_of_a_minute().value - printed) < 3e-5  # 0.027 mm


def test_the_law_with_newtons_figures_asks_for_60_1_radii_and_agrees_with_the_astronomers():
    assert abs(distance_his_figures_ask().value - 60.1153) < 1e-4
    rows = _rows("NEWTONS_MOON_TEST")
    assert [r["verdict"] for r in rows] == ["agrees", "agrees", "undecided", "undecided",
                                            "undecided"]  # fmt: skip
    assert abs(rows[0]["separation"] - 1.188) < 1e-3 and abs(rows[1]["separation"] - 0.250) < 1e-3


def test_today_two_bodies_and_the_suns_mean_pull_place_the_moon_within_its_estimate():
    r = distance_today()
    assert abs(r.value - 384390.2e3) < 1e3 and r.radius < 1.7e5
    assert r.value - r.radius < 384400e3 < r.value + r.radius


def test_maskelynes_twenty_results_give_11_6_seconds_and_huttons_common_stone_fails():
    data = find("SCHIEHALLION")
    found = data["Maskelyne 1774: the sum of the two deflections, seconds"]
    assert abs(found.value.value - 11.62) < 1e-9 and abs(found.sigma.value - 0.2871) < 1e-4
    assert "54,1, 54,7" in found.source.where and "The difference 11,6" in found.source.where
    ratio = data["Hutton 1778: the Earth's mean density over the hill's"]
    assert abs(ratio.value.value - 17804 / 9933) < 1e-12 and abs(ratio.sigma.value - 0.0489) < 1e-4
    assert "17804 to 9933" in ratio.source.where
    # A0.40: the 4 1/2 rests on common stone's 2 1/2, printed with no uncertainty
    assert data["Hutton 1778: the Earth's mean density over water's"].sigma is None
    rows = _rows("SCHIEHALLION")
    assert [r["verdict"] for r in rows] == ["disagrees", "undecided"]
    assert 7.7 < rows[0]["separation"] < 7.9 and 6.9 < rows[0]["least"] < 7.1


def test_the_hemisphere_pulls_across_with_g_m_a_over_2_r_cubed_and_tilts_the_line_78_seconds():
    from simulation.presets.tier5_newton_2 import hemisphere_deflection, hemisphere_pulls

    across, up = hemisphere_pulls()
    from engine.tier5_gravitation.units import EARTH_GM  # the geocentric figure, TT-compatible (item 107)

    from engine.tier5_gravitation.units import EARTH_RADIUS

    assert abs(across.value - EARTH_GM.value * 4828.032 / (2 * EARTH_RADIUS.value**3)) < 1e-12
    assert 0.002368 < up.value < 0.00237
    assert 78.17 < hemisphere_deflection().value < 78.18
    assert [r["verdict"] for r in _rows("NEWTONS_MOUNTAIN")] == ["allowed", "undecided"]


def test_galileos_periods_as_printed_with_the_grain_and_the_timing():
    from simulation.datasets.galileo_moons import galileo_period, hourly_period

    data = find("GALILEOS_MOONS")
    io = data["Galileo 1612: Io's period"]
    assert "ore 18 e quasi meza" in io.source.where and "16, or. 18" in io.source.where
    assert io.value.value == 42.5 * 3600 and abs(io.sigma.value / 60 - 8.77) < 0.01
    assert abs(galileo_period("Callisto").sigma.value / 60 - 33.03) < 0.01
    assert abs(hourly_period("Callisto").value / 3600 - 396.33) < 0.01
    callisto = data["Galileo, 1610 Jan. 15 +3 h: Callisto"]
    assert "one or two minutes" in callisto.source.where
    assert abs(callisto.sigma.value - 2.0 * 2.0 / math.sqrt(3.0)) < 1e-9  # four intervals summed
    assert abs(data["Galileo, 1610 Jan. 15 +3 h: Io"].sigma.value - 2.0 / math.sqrt(3.0)) < 1e-9


@pytest.mark.slow
def test_galileos_moons_his_periods_are_synodic_and_his_dots_fit_the_run():
    rows = _rows_after_run("GALILEOS_MOONS_1610")
    periods = rows[:8]
    synodic, sidereal = periods[0::2], periods[1::2]
    assert all(r["verdict"] == "agrees" and r["separation"] < 0.35 for r in synodic)
    assert abs(sidereal[3]["separation"] - 2.66) < 0.01  # Callisto against the sidereal month
    assert all(r["verdict"] == "agrees" and r["separation"] < 0.25 for r in rows[8:12])
    assert [r["verdict"] for r in rows[12:16]] == ["agrees"] * 4  # the third law today
    assert rows[16]["verdict"] == "undecided"  # "half a month"
    dots = rows[17:]
    assert len(dots) == 18 and all(r["verdict"] == "agrees" for r in dots)
