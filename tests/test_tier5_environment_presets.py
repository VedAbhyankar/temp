"""Tier 5's environment presets: the same moon in Euclidean and taxicab space,
its force a law or a potential's gradient, and a field that acts on its members
alone or is turned off mid-flight. Each explainer's code builds its scene, and
the field presets end where their explainers say."""

import re

import pytest

from mathematics.core import quantity
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from simulation import presets
from simulation.observables import readings
from simulation.presets.tier5 import TIER5_PRESETS
from simulation.scene import Scene

KEYS = (
    "EUCLIDEAN_ORBIT",
    "TAXICAB_ORBIT_BY_POTENTIAL",
    "TAXICAB_ORBIT_BY_FORCE",
    "FIELD_WITH_MEMBERS",
    "FIELD_TURNED_OFF",
)
ENVIRONMENT = [p for p in TIER5_PRESETS if p.key in KEYS]


@pytest.mark.parametrize("preset", ENVIRONMENT, ids=lambda preset: preset.key)
def test_each_environment_explainers_code_builds_its_scene(preset):
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    by_hand = Scene()
    names = {n: getattr(quantity, n) for n in quantity.__all__}
    exec(code, {"scene": by_hand, "Vector2": Vector2, "KILOGRAM": KILOGRAM, **names})
    assert readings.snapshot(by_hand) == readings.snapshot(presets.load(preset))


def test_the_ball_out_of_the_earths_pull_flies_level_and_the_one_in_it_falls_19_64m():
    scene = presets.load(presets.find_preset("FIELD_WITH_MEMBERS"))
    assert scene.run()
    inside, outside = scene.objects()
    assert abs(scene.reading(inside.id).x[1].value - 0.3597) < 1e-4  # A7.1: the action's step, the closed form's figure; Euler's 0.3695 lagged 9.8 mm
    assert abs(scene.reading(inside.id).calculator_x[1].value - 0.3597) < 1e-4
    assert abs(scene.reading(outside.id).x[1].value - 15.0) < 1e-9
    assert [row["verdict"] for row in readings.laws(scene)][0] == "kept"


def test_the_ball_goes_straight_on_once_the_field_is_off_and_every_law_holds_from_then():
    scene = presets.load(presets.find_preset("FIELD_TURNED_OFF"))
    assert scene.run()
    [ball] = scene.objects()
    x, calculated = scene.reading(ball.id).x, scene.reading(ball.id).calculator_x
    assert abs(x[0].value - 10.0) < 1e-5 and abs(x[1].value - 11.0073) < 1e-4  # A7.1: the action's step; Euler's 11.0098 lagged 2.5 mm
    assert abs(calculated[1].value - 11.0073) < 1e-4  # 3.67247 + 1.5 x 4.88989 m
    assert all(row["verdict"] == "kept" for row in readings.laws(scene))
