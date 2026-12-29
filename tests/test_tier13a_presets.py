"""Tier 13a.0's preset, DYE_SPREADS: its scene is the walkers at fluorescein's D, its explainer's
code builds the same scene, and the walkers' numbers in the explainer are the run's numbers.
"""

import ast
import math
import re

import pytest

from mathematics.core import quantity
from physics.thermodynamics.units import KELVIN, PASCAL_SECOND
from simulation import presets
from simulation.observables import readings
from simulation.presets.tier13a_diffusion import TIER13A_PRESETS
from simulation.scene import Scene

D = 4.25e-10


def _run_to(scene, seconds):
    while scene.time.value < seconds - 1e-9:
        scene.step()
    return scene


def _walkers(scene):
    """The scene's Brownian grains: the walkers, beside the dye grid."""
    [walkers] = [s for s in scene.systems() if s.kind == "brownian grains"]
    return walkers


def test_the_preset_is_registered_and_its_walkers_are_fluorescein_at_its_diffusion_constant():
    preset = presets.find_preset("DYE_SPREADS")
    assert preset in TIER13A_PRESETS
    scene = presets.load(preset)
    _run_to(scene, 1000.0)
    walkers = _walkers(scene)
    assert walkers.count == 10000
    assert walkers.axes == 1
    # Stokes-Einstein's radius of D in water at 298.15 K: a = k T / (6 pi eta D), 0.577 nm.
    k = 1.380649e-23
    radius = k * 298.15 / (6 * math.pi * 0.89e-3 * D)
    assert walkers.radius.value == pytest.approx(radius, rel=2e-3)
    assert walkers.radius.value == pytest.approx(0.577e-9, rel=2e-3)


def test_the_walkers_mean_square_is_two_d_t_within_sampling_noise():
    scene = _run_to(presets.load(presets.find_preset("DYE_SPREADS")), 1000.0)
    walkers = _walkers(scene)
    # Each place's mean square over 10 000 walkers: a relative standard error of sqrt(2 / N),
    # 1.4 %, so a 5 % band is 3.5 standard errors.
    assert walkers.record["mean square"][-1] == pytest.approx(2 * D * 1000.0, rel=0.05)


def test_the_explainers_code_builds_the_same_scene_as_the_preset():
    preset = presets.find_preset("DYE_SPREADS")
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    built_by_hand = Scene()
    namespace = {
        "scene": built_by_hand,
        **{name: getattr(quantity, name) for name in quantity.__all__},
        "KELVIN": KELVIN,
        "PASCAL_SECOND": PASCAL_SECOND,
    }
    exec(code, namespace)
    built_by_preset = presets.load(preset)
    assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset)
    assert [(c.time.value, c.acceleration.value) for c in built_by_hand.scheduled_changes()] == [
        (c.time.value, c.acceleration.value) for c in built_by_preset.scheduled_changes()
    ]


def test_the_explainer_has_its_sections_and_a_moment_by_moment_paragraph():
    text = presets.find_preset("DYE_SPREADS").explainer
    sections = [
        "### The question",
        "### The calculator's answer",
        "### In the scene",
        "### Look",
        "### What it shows",
        "### Try",
        "### Build it yourself",
    ]
    positions = [text.find(section) for section in sections]
    assert all(p >= 0 for p in positions) and positions == sorted(positions)
    assert re.search(r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE)


def test_the_worst_bin_the_explainer_quotes_is_the_runs_worst_bin():
    # The explainer quotes 9.7 % at 1000 s for the preset's own walkers (seed 13), the figure a
    # reader of the sandbox would see on the same run; the test's own seed gives 12.1 %.
    scene = _run_to(presets.load(presets.find_preset("DYE_SPREADS")), 1000.0)
    walkers = _walkers(scene)
    pos = [0.0] * walkers.count
    for step in walkers.steps:
        pos = [p + s[0] for p, s in zip(pos, step)]
    sigma = math.sqrt(2 * D * 1000.0)
    edges = [sigma * (j / 4 - 4) for j in range(33)]
    cdf = [0.5 * (1 + math.erf(e / (sigma * math.sqrt(2)))) for e in edges]
    prob = [b - a for a, b in zip(cdf, cdf[1:])]
    counts = [0] * 32
    for x in pos:
        for j in range(32):
            if edges[j] <= x < edges[j + 1]:
                counts[j] += 1
                break
    peak = max(prob)
    worst = max(abs(n / walkers.count - q) / q for n, q in zip(counts, prob) if q >= 0.1 * peak)
    assert worst == pytest.approx(0.0974, abs=0.001)
