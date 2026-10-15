"""Tier 1, Pass 1 sprint P3: Huygens's own figure for the fall, read from *De vi centrifuga*, is
the one the preset uses for g (DATA.md; simulation/datasets/huygens_centrifuga.py).
"""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
G_MODERN = 9.80665  # m/s², the standard value of gravity (standard gravity, exact by definition)


def test_the_huygens_preset_writes_no_literal_g():
    text = (ROOT / "simulation/presets/tier1_curvilinear.py").read_text(encoding="utf-8")
    body = text[text.index("def huygens_centrifuga"):text.index("def s_bend")]
    assert "9.8" not in body


def test_huygens_printed_fall_in_one_second_gives_g_within_its_range_of_the_modern_value():
    from engine.tier0_kinematics_scalar.quantity import METRE
    from simulation.datasets.huygens_centrifuga import HUYGENS_FALL, HUYGENS_G

    assert HUYGENS_FALL.value.dimension == METRE
    # 15 Rhineland feet and 7 1/2 inches: 15 5/8 feet, at 0.3139 m each
    assert HUYGENS_FALL.value.value == pytest.approx(15.625 * 0.3139, rel=1e-12)
    assert HUYGENS_G.lower <= G_MODERN <= HUYGENS_G.upper
    assert abs(HUYGENS_G.value - G_MODERN) / G_MODERN < 0.01
