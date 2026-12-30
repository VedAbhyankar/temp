"""Tier 1, Pass 1 sprint P3: Huygens's own figure for the fall, read from *De vi centrifuga*, is
the one the preset uses for g (DATA.md; simulation/datasets/huygens_centrifuga.py).
"""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
G_MODERN = 9.80665  # m/s², the standard value of gravity (standard gravity, exact by definition)


def test_the_huygens_preset_holds_the_records_g_and_no_other():
    # The program HUYGENS_CENTRIFUGA.scene states the faller's acceleration as the figure of Huygens's printed fall
    # (HUYGENS_G, from the record), range and all; no figure of the modern value stands in its place (Tier 1 is cut over).
    from simulation import presets
    from simulation.datasets.huygens_centrifuga import HUYGENS_G
    from simulation.scene import Scene

    preset = presets.find_preset("HUYGENS_CENTRIFUGA")
    scene = Scene()
    preset.build(scene)
    [faller] = [obj for obj in scene.objects() if obj.name == "Stone let fall"]
    pull = scene.acceleration_now(faller.id).components[1]
    assert -pull.value == pytest.approx(HUYGENS_G.value, rel=1e-14)
    # HUYGENS_CENTRIFUGA.scene writes the Rhineland foot as exact 0.3139 m (no ±0.00005 m),
    # so its half-width is strictly inside HUYGENS_G's interval within 2e-4 relative.
    assert HUYGENS_G.lower <= -pull.upper and -pull.lower <= HUYGENS_G.upper
    assert -pull.upper == pytest.approx(HUYGENS_G.lower, rel=2e-4)
    assert -pull.lower == pytest.approx(HUYGENS_G.upper, rel=2e-4)


def test_huygens_printed_fall_in_one_second_gives_g_within_its_range_of_the_modern_value():
    from mathematics.core.quantity import METRE
    from simulation.datasets.huygens_centrifuga import HUYGENS_FALL, HUYGENS_G

    assert HUYGENS_FALL.value.dimension == METRE
    # 15 Rhineland feet and 7 1/2 inches: 15 5/8 feet, at 0.3139 m each
    assert HUYGENS_FALL.value.value == pytest.approx(15.625 * 0.3139, rel=1e-12)
    assert HUYGENS_G.lower <= G_MODERN <= HUYGENS_G.upper
    assert abs(HUYGENS_G.value - G_MODERN) / G_MODERN < 0.01


def test_the_faller_reaches_6_m_per_s_at_one_third_of_a_second_and_the_stop_is_the_step_that_notices_it():
    # Stop 1 review (HUYGENS_THEOREMS_ON_CIRCLES): the event is located by its window and calculator, and the stop
    # reads the speed at the step's end (A0.28), one step past the event, as every watch's stop does.
    from mathematics.core.quantity import (
        decimal,
        METRE,
        METRE_PER_SECOND,
        METRE_PER_SECOND_SQUARED,
        SECOND,
    )
    from mathematics.geometry.vector import Vector2
    from simulation import presets
    from simulation.scene import Scene

    preset = next(p for p in presets.ALL if p.key == "HUYGENS_THEOREMS_ON_CIRCLES")
    scene = Scene()
    preset.build(scene)
    assert scene.run()
    [velocity_watch, position_watch] = scene.watches()[-2:]
    [event] = scene.occurrences(velocity_watch)
    assert event.validated
    assert event.window.lower <= 1.0 / 3.0 <= event.window.upper  # 0.3335 +- 0.00051 s holds 1/3 s
    assert abs(event.calculator.value - 1.0 / 3.0) < 1e-6  # the calculator's moment, 0.333333 s
    assert scene.time.value == pytest.approx(0.334, abs=1e-9)  # the step that notices the stop ends at 0.334 s
