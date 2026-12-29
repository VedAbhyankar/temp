"""Tier 13a.2's presets: TAYLOR_GREEN_PROJECTED, whose divergence before and after the projection the explainer quotes
from the run, and LID_DRIVEN_CAVITY, whose centreline minimum at N = 24 the explainer sets beside Ghia's table.

The cavity's reference is Ghia, Ghia and Shin (1982), Table I, UNVERIFIED as the notes say; its three-grid limit is the
record of tests/test_tier13a_cavity.py.
"""

import re

import pytest

from mathematics.core import quantity
from physics.continuum import projection
from simulation import presets
from simulation.datasets import cavity_ghia
from simulation.presets.tier13a_flow import TIER13A_FLOW_PRESETS
from simulation.scene import Scene

GHIA_MIN_U = cavity_ghia.least_u()  # Ghia, Ghia and Shin (1982), Table I, Re = 100, UNVERIFIED: the dataset record
SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
)


def _run_to(scene, seconds):
    while scene.time.value < seconds - 1e-9:
        scene.step()
    return scene


def _built_by_code(preset):
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    scene = Scene()
    namespace = {"scene": scene, **{name: getattr(quantity, name) for name in quantity.__all__}}
    exec(code, namespace)
    return scene


def test_the_presets_are_registered_and_in_the_tier_13a_list():
    names = [preset.key for preset in TIER13A_FLOW_PRESETS]
    assert names[:2] == ["TAYLOR_GREEN_PROJECTED", "LID_DRIVEN_CAVITY"]
    for name in names:
        assert presets.find_preset(name) in TIER13A_FLOW_PRESETS


def test_the_vortex_is_divergence_free_at_the_start_and_only_to_the_residual_after_each_projected_step():
    scene = _run_to(presets.load(presets.find_preset("TAYLOR_GREEN_PROJECTED")), 2.0)
    flow = scene.system("Taylor-Green vortex")
    assert flow.ticks == 20
    h = 2.0 * 3.141592653589793 / 32
    assert projection.max_divergence(projection.taylor_green(32, h), h) < 1e-12  # the start (A13a.2.1)
    assert flow.predicted == pytest.approx(0.16618, rel=1e-3)  # before the projection, read from the run
    assert flow.divergence < 1e-10  # after it: the solver's residual (A13a.2.1)


def test_the_vortex_explainer_quotes_the_runs_divergences():
    preset = presets.find_preset("TAYLOR_GREEN_PROJECTED")
    scene = _run_to(presets.load(preset), 2.0)
    flow = scene.system("Taylor-Green vortex")
    assert f"{flow.predicted:.3f}" in preset.explainer  # 0.166 s^-1 at 1.964 s
    assert "9.4 × 10⁻¹³" in preset.explainer  # the divergence after the projection


def test_the_cavity_reaches_the_steady_criterion_and_its_minimum_is_0_0241_above_ghia():
    preset = presets.find_preset("LID_DRIVEN_CAVITY")
    scene = _run_to(presets.load(preset), 7.7)
    flow = scene.system("Lid-driven cavity, Re = 100")
    assert flow.steady and flow.ticks == 607
    from physics.continuum import cavity

    u_min, y_min = cavity.centreline_minimum(flow.state)
    assert u_min == pytest.approx(-0.18678, abs=2e-5)  # the run's minimum at N = 24 (recorded)
    assert y_min == pytest.approx(0.485, abs=2e-3)
    assert u_min - GHIA_MIN_U == pytest.approx(0.0241, abs=2e-4)  # first order: about 11 % of the minimum
    assert "−0.18678" in preset.explainer and "0.0241" in preset.explainer
    assert "−0.21369" in preset.explainer  # the three-grid limit of the record (tests/test_tier13a_cavity.py)


def test_the_explainers_have_their_sections_in_order_and_a_moment_by_moment_look():
    for preset in TIER13A_FLOW_PRESETS:
        positions = [preset.explainer.find(section) for section in SECTIONS]
        assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
        if preset.key == "TAYLOR_GREEN_COURANT_TWO":  # refused at the call: its explainer reads the refusal, no moment
            assert "A13a.1.1" in preset.explainer, preset.key
            continue
        assert re.search(r"^At t = [0-9.]+ s", preset.explainer, re.MULTILINE), preset.key


@pytest.mark.parametrize("name", ["TAYLOR_GREEN_PROJECTED", "LID_DRIVEN_CAVITY"])
def test_the_explainers_code_builds_the_same_flow_as_the_preset(name):
    preset = presets.find_preset(name)
    built_by_hand = _built_by_code(preset)
    built_by_preset = presets.load(preset)
    assert built_by_hand.flow_names() == built_by_preset.flow_names()
    assert built_by_hand.system(built_by_hand.flow_names()[0]).n == built_by_preset.system(
        built_by_preset.flow_names()[0]).n  # fmt: skip
