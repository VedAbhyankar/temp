"""Tier 5's presets on a centred planet: each explainer's code builds its scene, the pad's
speed meets the record, and Eagle's half orbit reaches its pericynthion (A5.45, A5.46)."""

import re

import pytest

from mathematics.core import quantity
from mathematics.geometry import vector
from simulation import presets
from simulation.observables import readings
from simulation.presets import tier5_oblate
from simulation.presets.tier5_oblate import TIER5_OBLATE_PRESETS
from simulation.scene import Scene
from tests.explainer_format import WITH_SOURCES, has_moment, sections_in_order


@pytest.mark.parametrize("preset", TIER5_OBLATE_PRESETS, ids=lambda preset: preset.key)
def test_each_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    assert sections_in_order(text, WITH_SOURCES) and has_moment(text)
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


def test_the_pads_speed_agrees_with_the_liftoff_record():
    scene = presets.load(presets.find_preset("LAUNCH_SITE_SPEED"))
    [(_, model, record)] = tier5_oblate._launch_evidence(scene)
    assert abs(model.value - 408.632) < 0.001
    assert abs(model.value - record.value.value) < 3.0 * record.sigma.value  # 1.5 sigma


def test_the_sun_synchronous_tilt_is_98_19_degrees_at_700_km():
    tilt = tier5_oblate.sun_synchronous_tilt()
    assert abs(tilt.value * 180.0 / 3.141592653589793 - 98.188) < 0.001


@pytest.mark.slow  # 1712 steps, about a minute
def test_eagles_half_orbit_reaches_10_nmi_above_the_mean_sphere_and_disagrees_with_the_record():
    scene = presets.load(presets.find_preset("EAGLES_DESCENT_ORBIT"))
    assert scene.run()
    height = tier5_oblate.pericynthion_height(scene)
    assert abs(height.value - 18572.0) < 30.0  # the impulse's 18 557 m, 15 m lower
    record = tier5_oblate.MISSION_ORBITS["DM.28 pericynthion altitude, three readings"]
    assert abs(height.value - record.value.value) > 5.0 * record.sigma.value  # disagree


def test_the_readings_carry_the_earths_view_beside_the_inertial_one():
    scene = presets.load(presets.find_preset("LAUNCH_SITE_SPEED"))
    [pad] = readings.snapshot(scene)["objects"]
    seen = pad["planet_fixed"]
    assert seen["v"]["magnitude"]["value"] < 1e-3  # at rest on the turning ground
    assert abs(seen["centrifugal"]["magnitude"]["value"] - 0.0298) < 1e-4


def test_the_node_presets_show_no_run_evidence_before_their_run():
    for key in ("SUN_SYNCHRONOUS_ORBIT", "PARKING_ORBIT_NODE_DRIFT"):
        preset = presets.find_preset(key)
        assert readings.evidence(presets.load(preset), preset) == []


@pytest.mark.slow  # 1187 steps, about four minutes
def test_the_sun_synchronous_runs_node_keeps_the_mean_suns_measured_pace():
    preset = presets.find_preset("SUN_SYNCHRONOUS_ORBIT")
    scene = presets.load(preset)
    assert scene.run()
    [row] = readings.evidence(scene, preset)
    assert row["verdict"] == "agrees"  # the run's range holds the Sun's 0.98565 deg/day
    assert abs(row["prediction"]["value"] - 0.98565) < row["prediction"]["radius"]
