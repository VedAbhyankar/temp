"""Tier 15a's presets: each is built by the Scene's public calls, runs to its stop, has an explainer
with its sections in order, and sets its figures beside the data in the verdicts the data allow."""

import ast
import inspect

import pytest

from simulation import presets
from simulation.epistemic.data import compare
from simulation.presets.tier15a import TIER15A_PRESETS

SECTIONS = ("### The question", "### The calculator's answer", "### In the scene", "### Look",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip


def run(key):
    scene = presets.load(presets.find_preset(key))
    scene.run()
    return scene


def evidence_of(key):
    scene = run(key)
    preset = presets.find_preset(key)
    return {theory: (prediction, measurement)
            for theory, prediction, measurement in preset.evidence(scene)}  # fmt: skip


@pytest.mark.parametrize("preset", TIER15A_PRESETS, ids=lambda preset: preset.key)
def test_each_preset_is_built_by_public_calls_and_explained_in_its_sections(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            assert not (node.value.id == "scene" and node.attr.startswith("_")), preset.key
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key


@pytest.mark.parametrize("preset", TIER15A_PRESETS, ids=lambda preset: preset.key)
def test_each_preset_runs_to_its_stop_with_every_event_validated(preset):
    scene = run(preset.key)
    assert scene.stopped
    assert all(o.validated for o in scene.occurrences()), preset.key


def test_pound_rebka_weak_field_agrees_and_special_relativity_alone_is_zero_within_its_bound():
    """A15a.2, A15a.3: both ways together, 4.9169 × 10^-15 against (5.13 ± 0.51) × 10^-15 agrees,
    0.42σ. Special relativity alone gives zero with the scene's clock bound, ± 4.44 × 10^-15 (two clocks of 1 × 10^-15 s each through the ratio, doubled both ways), which
    holds the measurement, so the verdict reads "agrees" at 1.2σ: the bound is the width, and no
    shift enters it (open: the scene's clock bound, see the explainer)."""
    evidence = evidence_of("POUND_REBKA_1960")
    flat, flat_measure = evidence["Tier 13b, the scene's clocks: no shift either way"]
    weak, weak_measure = evidence["Tier 15a, the weak field both ways: 2 (Φ_top - Φ_bottom)/c^2"]
    assert flat.value == 0 and abs(flat.radius - 4.44e-15) < 1e-17
    assert compare("13b", flat, flat_measure).verdict == "agrees"
    assert compare("15a", weak, weak_measure).verdict == "agrees"
    assert abs(weak.value - 4.9169e-15) < 1e-19  # twice the one-way 2.45845 × 10^-15
    run, run_measure = evidence["Tier 15a, the scene's clocks both ways, read from their run"]
    assert abs(run.value - weak.value) < 1e-20  # A15a.5: the run's clocks at R and R + h, as the closed form
    assert compare("15a", run, run_measure).verdict == "agrees"
    assert weak.radius >= 2.0 * 1.4e-18  # the first-order bound is in the range (A15a.3)


def test_pound_rebka_and_pound_snider_ratios_agree_with_one():
    """The 1960 ratio, 1.05 ± 0.10, and the 1965 ratio, 0.9990 ± 0.0076, lie within 3σ of 1."""
    evidence = evidence_of("POUND_REBKA_1960")
    for row in ("Tier 15a, Pound and Rebka's ratio to the prediction, expected 1",
                "Tier 15a, Pound and Snider's ratio to the prediction, expected 1"):  # fmt: skip
        one, ratio = evidence[row]
        assert compare("15a", one, ratio).verdict == "agrees"


def test_gps_speed_alone_is_7_21_microseconds_a_day_and_the_net_is_38_54():
    """A15a.4: the path integrals' net, 38.543 μs a day for a ground clock on the turning equator,
    against Ashby's 38.575 μs (equation 35), which carries no uncertainty. The gap, 0.032 μs a day,
    is the quadrupole's 3.764 × 10^-13 of Ashby's equation (18), 0.0325 μs a day."""
    evidence = evidence_of("GPS_CLOCKS")
    speed, offset = evidence["Tier 13b, the speed alone, from the path integrals"]
    net, net_offset = evidence["Tier 15a, the height and the speed, from the path integrals"]
    assert abs(speed.value * 86400.0 * 1e6 - 7.11) < 0.01  # μs a day: the speeds alone, the ground turning (7.21 held at rest)
    assert abs(-net.value * 86400.0 * 1e6 - 38.543) < 0.001  # μs a day, the gain
    gap = net.value - offset.value.value
    assert abs(gap - 3.764e-13) < 0.1e-13  # the quadrupole term; 4.4647 is printed to 5e-15
    assert compare("15a", net, net_offset).verdict == "undecided"  # no σ in Ashby's figure
