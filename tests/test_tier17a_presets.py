"""Tier 17a's calculator preset: it builds by the Scene's public calls, runs to its stop, its
explainer's code builds the same scene, and its explainer's figures are the calculator's."""

import ast
import inspect
import math
import re

import pytest

from mathematics.core import quantity
from simulation.observables import casimir_readings, readings, system_readings
from simulation import presets
from simulation.presets.tier17a import TIER17A_PRESETS
from simulation.scene import Scene

SECTIONS = ("### The question", "### The calculator's answer", "### In the scene",
            "### Look", "### What it shows", "### Try", "### Build it yourself")  # fmt: skip
SUPERSCRIPT = dict(zip("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))


def run(preset):
    scene = presets.load(preset)
    while not scene.stopped:
        scene.step()
    return scene


def sci(value, digits):
    """A figure as the explainer writes it: 1.01784 × 10⁻⁶."""
    mantissa, exponent = f"{value:.{digits - 1}e}".split("e")
    return f"{mantissa} × 10" + "".join(SUPERSCRIPT[c] for c in str(int(exponent)))


@pytest.mark.parametrize("preset", TIER17A_PRESETS, ids=lambda p: p.key)
def test_each_preset_runs_to_its_stop_and_its_explainer_builds_the_same_tables(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Attribute)
            and getattr(node.value, "id", None) == "scene"
        ):
            assert not node.attr.startswith("_"), (
                f"{preset.key} reaches into scene.{node.attr}"
            )
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(
        code, {"scene": by_hand, **{n: getattr(quantity, n) for n in quantity.__all__}}
    )
    built = run(preset)
    while not by_hand.stopped:
        by_hand.step()
    assert system_readings.report_lines(by_hand) == system_readings.report_lines(built)
    assert readings.stop_label(by_hand) == readings.stop_label(built)


def test_CASIMIR_the_lattice_deviation_falls_toward_the_continuum_and_matches_the_prediction():
    rows = casimir_readings.lattice_rows()
    assert [row["N"] for row in rows] == [200, 400, 800]
    for row in rows:
        assert abs(row["deviation"]) < 1e-5
        assert abs(row["deviation"] - row["predicted"]) <= row["radius"]
    deviations = [abs(row["deviation"]) for row in rows]
    assert deviations[0] > deviations[1] > deviations[2]


def test_CASIMIR_the_explainer_quotes_the_calculators_figures():
    text = presets.find_preset("CASIMIR_LATTICE").explainer
    for row in casimir_readings.lattice_rows():
        assert sci(row["deviation"], 6) in text, row["N"]
        assert sci(row["predicted"], 6) in text, row["N"]
    plates = casimir_readings.plate_figures()
    assert sci(-plates["energy_per_area"], 6) in text
    assert sci(-plates["pressure"], 6) in text


def test_CASIMIR_the_plate_pressure_at_one_micrometre_is_pi_squared_hbar_c_over_240_d4():
    hbar = 6.62607015e-34 / (2.0 * math.pi)
    exact = -(math.pi**2) * hbar * 299792458.0 / (240.0 * (1e-6) ** 4)
    found = casimir_readings.plate_figures()["pressure"]
    assert abs(found - exact) <= 1e-12 * abs(exact)


def test_lamoreaux_s_figures_are_records_and_the_notes_print_them():
    from pathlib import Path

    from simulation.datasets import find

    record = find("CASIMIR")
    notes = (Path(__file__).resolve().parents[1] / "docs/notes/tier_notes/tier17a.md").read_text(encoding="utf-8")
    assert record["delta, the fitted excess over the theory"].value.value == 0.01
    assert record["lens radius of curvature"].value.value == 0.113
    assert r"$\delta = 0.01 \pm 0.05$" in notes and "11.3 ± 0.1 cm" in notes

