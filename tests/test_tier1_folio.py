"""Tier 1, Pass 1 sprint P4: folio 116v's balls leave the table under the planet's pull. The sliding idealisation
disagrees with Galileo's distances, which the rolling law (the ball's real motion) agrees with: the verdict names the
cause (DATA.md; simulation/datasets/galileo.py; the rolling speed is Tier 6 and 8's, stated here).
"""

from pathlib import Path

from simulation import presets, readings

ROOT = Path(__file__).resolve().parents[1]


def _preset():
    return next(p for p in presets.ALL if p.key == "GALILEOS_FOLIO_116V_FLIGHTS")


def test_the_flights_are_under_the_planets_pull_and_no_constant_field_is_written():
    text = (ROOT / "simulation/presets/tier1_folio.py").read_text(encoding="utf-8")
    body = text[text.index("def galileos_flights"):text.index("def _landing")]
    assert 'scene.set_planet("earth")' in body
    assert "STANDARD_G" not in text and "9.8" not in text


def test_each_sliding_landing_disagrees_and_each_rolling_landing_does_not():
    preset = _preset()
    scene = presets.load(preset)
    rows = readings.evidence(scene, preset)
    assert len(rows) == 10
    sliding = [row for row in rows if row["theory"].startswith("Slides")]
    rolling = [row for row in rows if row["theory"].startswith("Rolls")]
    assert len(sliding) == 5 and len(rolling) == 5
    for row in sliding:
        assert row["verdict"] == "disagrees", row["theory"]
        assert "the ball rolled" in row["theory"]  # the verdict names its cause
    for row in rolling:
        assert row["verdict"] != "disagrees", row["theory"]
