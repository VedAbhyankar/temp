"""Tier 5 - the tide presets: the ring of drops starts with the tidal field, the Sun, Earth
and Moon start at a spring tide of 0.781 m, Newton's Bristol figures stand beside the modern
masses, and the inverse cube leaves the Sun 14 micrometres of tide (A5.41, A5.42)."""

import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier1_vectors import vector
from simulation import presets, readings, tide_readings
from simulation.presets.tier5_tides import TIER5_TIDE_PRESETS
from simulation.scene import Scene

SECTIONS = (
    "**The question.**",
    "**The calculator's answer.**",
    "**In the scene.**",
    "**Look.**",
    "**What it shows.**",
    "**Try.**",
    "**Build it yourself.**",
    "**Sources.**",
)


def _scene(key):
    return presets.load(presets.find_preset(key))


def _rows(key, scene):
    return {r["label"]: r for r in readings.evidence(scene, presets.find_preset(key))}


def test_the_ring_of_drops_feels_the_tidal_field_outward_on_the_line_and_inward_across_it():
    scene = _scene("TIDAL_FIELD_ROUND_THE_EARTH")
    by_name = {obj.name: scene.reading(obj.id) for obj in scene.objects()}
    under, across = by_name["Drop 0 deg"].a, by_name["Drop 90 deg"].a
    assert 1.127e-6 < under[0].value < 1.129e-6  # 2 G M r / d^3 and the next terms
    assert -5.51e-7 < across[1].value < -5.49e-7  # -G M r / d^3
    assert abs(by_name["Earth's centre"].a[0].value) < 1e-12


def test_the_month_starts_at_new_moon_on_a_spring_tide_of_0_781_m():
    scene = _scene("SPRING_AND_NEAP_TIDES")
    found = tide_readings.tides_now(scene)
    assert 0.780 < found["combined"].lower and found["combined"].upper < 0.782
    assert found["cosine"].lower > 0.9999


def test_the_bay_of_fundys_mouth_reads_ten_times_the_equilibrium_range():
    # A5.42: the equilibrium tide leaves out the sea's motion and the basins' resonance.
    scene = _scene("SPRING_AND_NEAP_TIDES")
    rows = _rows("SPRING_AND_NEAP_TIDES", scene)
    eastport = rows["Eastport: mean range of tide"]
    assert eastport["verdict"] == "undecided"  # NOAA prints no uncertainty
    assert eastport["measured"]["value"] / eastport["prediction"]["value"] > 10.0
    honolulu = rows["Honolulu: mean range of tide"]
    assert 0.7 < honolulu["measured"]["value"] / honolulu["prediction"]["value"] < 0.75


def test_newtons_moon_is_twice_too_strong_and_his_sun_right_to_one_percent():
    scene = _scene("NEWTONS_SUN_TO_MOON")
    rows = _rows("NEWTONS_SUN_TO_MOON", scene)
    ratio = rows["Newton: the Moon's force to the Sun's"]
    assert 2.17 < ratio["prediction"]["value"] < 2.19
    assert 4.48 < ratio["measured"]["value"] < 4.49
    sun = rows["Newton: gravity to the Sun's force"]
    assert abs(sun["prediction"]["value"] / sun["measured"]["value"] - 1.0) < 0.01


def test_under_an_inverse_cube_the_moon_raises_1_2_cm_and_the_sun_14_micrometres():
    scene = _scene("TIDES_IN_AN_INVERSE_CUBE_UNIVERSE")
    found = {name: height for name, _, height in tide_readings.tides_now(scene)["sources"]}
    assert 0.0118 < found["Moon"].value < 0.0119
    assert 1.39e-5 < found["Sun"].value < 1.40e-5


@pytest.mark.parametrize("preset", TIER5_TIDE_PRESETS, ids=lambda preset: preset.key)
def test_each_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions)
    assert re.search(r"^\*t = [0-9.]+", text, re.MULTILINE)
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    built_by_hand = Scene()
    namespace = {
        "scene": built_by_hand,
        **{name: getattr(quantity, name) for name in quantity.__all__},
        **{name: getattr(vector, name) for name in ("Vector", "Vector2", "Vector3")},
    }
    exec(code, namespace)
    built_by_preset = presets.load(preset)
    assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset)
    assert readings.environment(built_by_hand) == readings.environment(built_by_preset)
    assert built_by_hand.stop.value == built_by_preset.stop.value
