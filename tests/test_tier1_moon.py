"""Tier 1, Pass 1 sprint P1: the Moon's figures are read from the modern record and held in the
preset's source by no literal (DATA.md; the NASA fact sheet of simulation/datasets/moon_test.py).
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_the_moon_preset_writes_no_literal_figure_of_the_moon_or_of_the_day():
    text = (ROOT / "simulation/presets/tier1_curvilinear.py").read_text(encoding="utf-8")
    assert "384399000" not in text
    assert "27.321661" not in text
    assert "86400.0" not in text


def test_the_moon_record_holds_the_fact_sheets_figures_with_their_least_counts():
    from engine.tier0_kinematics_scalar.quantity import METRE, SECOND
    from simulation.datasets.moon_test import MOON_MEAN_DISTANCE, MOON_SIDEREAL_PERIOD

    # the fact sheet prints 0.3844 x 10^6 km and 27.3217 d: least counts 10^5 m and 10^-4 d, so
    # each figure carries half its least count either side, and the day is 86 400 s by definition
    assert MOON_MEAN_DISTANCE.dimension == METRE
    assert MOON_MEAN_DISTANCE.value == 3.844e8
    assert abs(MOON_MEAN_DISTANCE.radius - 5.0e4) <= 1e-9 * 5.0e4
    assert MOON_SIDEREAL_PERIOD.dimension == SECOND
    assert MOON_SIDEREAL_PERIOD.value == 27.3217 * 86400.0
    assert abs(MOON_SIDEREAL_PERIOD.radius - 5.0e-5 * 86400.0) <= 1e-9 * 5.0e-5 * 86400.0
