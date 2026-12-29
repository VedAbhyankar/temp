"""Tier 1, Pass 1 sprint P4, redone: folio 116v's balls leave the table under the planet's pull. The rolling speed is
derived from energy with the moment of inertia of Tier 6's ball (k = I/(m r²) = 2/5); the sliding row carries the
rotation it omits as its model error; the verdicts are the comparison's, read from readings.evidence; none is written
here (DATA.md, item 72; simulation/datasets/galileo.py).
"""

import pytest

from simulation import presets
from simulation.observables import readings
from simulation.presets.tier1_folio import rolling_factor


def _preset():
    return next(p for p in presets.ALL if p.key == "GALILEOS_FOLIO_116V_FLIGHTS")


def test_the_rolling_factor_is_two_fifths_from_tier_six_and_not_typed():
    assert rolling_factor().value == pytest.approx(0.4, rel=1e-12)


def test_the_sliding_rows_carry_the_rotation_they_omit_and_the_rolling_rows_carry_none():
    preset = _preset()
    rows = readings.evidence(presets.load(preset), preset)
    assert len(rows) == 10
    sliding, rolling = rows[:5], rows[5:]
    for row in sliding:
        assert row["theory"].startswith("Slides") and "rotation omitted" in row["theory"]
        assert row["model basis"] == "first omitted term"  # the model error is carried with the row
        assert row["prediction"]["radius"] == pytest.approx(0.0, abs=1e-9)
        assert row["combined sigma"]["value"] > row["sigma"]["value"]  # combined in quadrature (item 72)
    for row in rolling:
        assert row["theory"].startswith("Rolls") and "groove and slipping" in row["theory"]
        assert row["prediction"]["radius"] == pytest.approx(0.0, abs=1e-9)
        assert row["model error"] is None


def test_each_row_has_its_verdict_from_the_comparison_in_standard_deviations():
    preset = _preset()
    rows = readings.evidence(presets.load(preset), preset)
    for row in rows:
        assert row["verdict"] in ("agrees", "in tension", "disagrees")
        assert row["least"] >= 0.0 and row["separation"] >= row["least"]
    for row in rows[5:]:  # the rolling law, the sharper model: each within 5 sigma
        assert row["least"] < 5.0, row["theory"]
