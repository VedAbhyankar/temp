"""Tier 12 - the gas's presets: each built by the Scene's public calls alone, each explainer
with its sections, its moments and code that builds the very same gases, and Boyle's
evidence set beside hard discs."""

import ast
import inspect
import math
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier0_kinematics_scalar.quantity import decimal
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics.units import KELVIN
from simulation import presets
from simulation.data import compare
from simulation.presets.tier12_gas import TIER12_GAS_PRESETS
from simulation.scene import Scene

SECTIONS = (
    "### The question", "### The calculator's answer", "### In the scene", "### Look",
    "### What it shows", "### Try", "### Build it yourself", "### Sources",
)  # fmt: skip


def settings(scene):
    return [
        (g.name, g.count, g.low, g.size, g.temperature.value, g.mass.value, g.diameter.value,
         g.seed, g.start, g.walls_kind, g.settle, g.snapshot_spacing)
        for g in scene.gases()
    ] + [scene.step_size.value, scene.stop.value]  # fmt: skip


@pytest.mark.parametrize("preset", TIER12_GAS_PRESETS, ids=lambda preset: preset.key)
def test_each_gas_preset_is_built_by_public_calls_and_its_explainer_builds_the_same(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and getattr(node.value, "id", None) == "scene":
            assert not node.attr.startswith("_"), f"{preset.key} reaches into scene.{node.attr}"
    text = preset.explainer
    if "### The question" in text:  # sections as ### headings, moments as "At t = ..." lines
        positions = [text.find("### " + section.strip("*.")) for section in SECTIONS]
        assert re.search(r"^At t = [0-9.]+", text, re.MULTILINE)
        assert "**" not in text.split("```python")[0], preset.key  # no emphasis markers
    else:
        positions = [text.find(section) for section in SECTIONS]
        assert re.search(r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE)
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    names = {name: getattr(quantity, name) for name in quantity.__all__}
    exec(
        code, {"scene": by_hand, "Vector": Vector, "KILOGRAM": KILOGRAM, "KELVIN": KELVIN, **names}
    )
    assert settings(by_hand) == settings(presets.load(preset))


def test_boyles_rows_agree_with_hard_discs_at_the_runs_packing():
    scene = presets.load(presets.find_preset("BOYLES_J_TUBE"))
    rows = presets.find_preset("BOYLES_J_TUBE").evidence(scene)
    verdicts = [
        compare(theory, prediction, measured).verdict for theory, prediction, measured in rows
    ]
    assert len(rows) == 5 and verdicts.count("agrees") >= 4, verdicts


def test_the_selectors_factor_of_v_makes_the_beam_follow_miller_and_kusch_and_v_cubed_fails():
    preset = presets.find_preset("MILLER_KUSCH_1955")
    scene = presets.load(preset)
    rows = [(t, compare(t, p, m)) for t, p, m in preset.evidence(scene)]
    selector = [c for t, c in rows if "selector whose window" in t]
    flux = [c for t, c in rows if "no selector" in t]
    assert len(selector) == len(flux) == 7
    assert [c.verdict for c in selector] == ["agrees"] * 7 and max(c.separation for c in selector) < 2.1
    assert [c.verdict for c in flux].count("disagrees") == 5
    assert abs(selector[0].prediction.value - 20 * 0.484**4 * math.exp(2 * (1 - 0.484**2))) < 1e-9


def test_the_temperature_drops_out_and_a_slit_past_the_free_path_is_refused():
    preset = presets.find_preset("MILLER_KUSCH_1955")
    cold = presets.load(preset)
    hot = presets.load(preset)
    hot.set_gas_walls("Thallium", "thermal", decimal("1200", KELVIN))
    for (_, one, _), (_, other, _) in zip(preset.evidence(cold), preset.evidence(hot)):
        assert math.isclose(one.value, other.value, rel_tol=1e-12)  # to the rounding
    small = Scene()  # the same 400 atoms in a box 9.4 nm across: the free path 3.62 nm
    small.set_axes(3)
    side = decimal("9.4e-9", quantity.METRE)
    small.add_gas(
        "Thallium", 400, Vector(side, side, side), decimal("870", KELVIN),
        decimal("3.3938e-25", KILOGRAM), decimal("0.34e-9", quantity.METRE), seed=7,
        walls_kind="thermal", wall_temperature=decimal("870", KELVIN),
    )  # fmt: skip
    small.set_gas_hole(
        "Thallium", "right wall",
        Vector(decimal("2.7e-9", quantity.METRE), decimal("0.7e-9", quantity.METRE)),
        Vector(decimal("6.7e-9", quantity.METRE), decimal("8.7e-9", quantity.METRE)),
    )  # fmt: skip
    with pytest.raises(ValueError, match="A12.39"):  # a slit 4 nm wide, past 3.62 nm
        preset.evidence(small)


def test_all_51_points_lie_within_3_sigma_of_v_to_the_fourth_and_35_beyond_it_of_v_cubed():
    from simulation.datasets.miller_kusch import POINTS, point

    curves = (
        lambda v: 20 * v**4 * math.exp(2 * (1 - v * v)),  # A12.40: peak 20 at V = 1
        lambda v: 20 * v**3 * math.exp(1.5 * (1 - v * v)),
    )
    found = []
    for curve in curves:
        gaps = [(point(r, v).value.value - curve(float(v)), point(r, v).sigma.value)
                for r, v, _ in POINTS]  # fmt: skip
        beyond = sum(abs(d) > 3 * s for d, s in gaps)
        rms = math.sqrt(math.fsum(d * d for d, _ in gaps) / len(gaps))
        found.append((beyond, round(rms, 2)))
    assert found == [(0, 0.30), (35, 1.52)]
