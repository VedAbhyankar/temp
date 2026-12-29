"""The σ gaps of a pair run's CHSH value are computed by the readings; the views only draw them (CLAUDE.md,
rule 1: the view only draws what the readings return).

The gap of S above a bound is (S - bound) / sigma S, a labelled statistical estimate.
"""

import ast
import math
from pathlib import Path

from simulation import presets
from simulation.observables import system_readings
from simulation.observables.spin_readings import ESTIMATE, LOCAL_BOUND, QUANTUM_BOUND, sigma_gaps

ROOT = Path(__file__).resolve().parents[1]
VIEWS = ("viz/views/spin_view.py", "viz/controls/spin_panel.py", "viz/views/systems_view.py")


def test_the_gaps_in_sigma_come_from_the_readings_function():
    gaps = sigma_gaps(2.5, 0.1)
    assert math.isclose(gaps["local"], (2.5 - LOCAL_BOUND) / 0.1)
    assert math.isclose(gaps["quantum"], (2.5 - QUANTUM_BOUND) / 0.1)
    assert gaps["estimate"] == ESTIMATE


def test_a_gap_with_no_sigma_is_not_a_number_rather_than_an_error():
    gaps = sigma_gaps(2.5, 0.0)
    assert math.isnan(gaps["local"]) and math.isnan(gaps["quantum"])


def test_a_pair_run_row_carries_the_gaps_of_its_own_S():
    scene = presets.load(presets.find_preset("BELL_CHSH"))
    scene.run()
    row = system_readings.spin_pair_row(scene, "singlet")
    assert row["gaps"] == sigma_gaps(row["S"], row["sigma S"])


def test_the_views_divide_by_no_sigma():
    # a gap is a quotient whose divisor is a sigma; the views may draw sigmas as bar lengths but
    # must not divide by them (the gap's rule lives in simulation/observables/spin_readings.py)
    for name in VIEWS:
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
                divisor = ast.unparse(node.right)
                assert "sigma" not in divisor, f"{name}:{node.lineno} divides by {divisor}"
