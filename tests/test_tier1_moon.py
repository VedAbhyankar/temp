"""Tier 1, Pass 1 sprint P1: the Moon's figures are read from the modern record and held in the
preset's source by no literal (DATA.md; the NASA fact sheet of simulation/datasets/moon_test.py).
"""

from pathlib import Path

import pytest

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


def test_newtons_moon_has_its_normal_acceleration_within_one_percent_of_the_modern_run():
    # Pass 1, P2: the circle at Newton's distance, the 60 Earth semidiameters Prop. IV computes with,
    # and Newton's period 27 d 7 h 43 min. Both normal
    # accelerations are Tier 1's intrinsic split of the same circle, read from the record alone.
    from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity
    from engine.tier1_vectors import curvilinear
    from engine.tier1_vectors.angles import PI
    from engine.tier1_vectors.vector import Vector2
    from simulation.datasets.moon_test import (
        MOON_MEAN_DISTANCE,
        MOON_SIDEREAL_PERIOD,
        newton_distance,
        newton_period,
        picard_radius,
    )

    origin = Vector2(0.0 * METRE, 0.0 * METRE)

    def normal(radius, period):
        track = curvilinear.circle(origin, radius, Quantity(0.0), 2.0 * PI / period)
        return curvilinear.intrinsic(track.state(Quantity(0.0, SECOND))).normal.value

    modern = normal(MOON_MEAN_DISTANCE, MOON_SIDEREAL_PERIOD)
    newton = normal(newton_distance(), newton_period())
    assert modern == pytest.approx(2.72333e-3, rel=1e-5)
    assert abs(newton / modern - 1.0) < 0.01
    assert newton_distance().value == 60.0 * picard_radius().value  # Prop. IV's assumed 60
