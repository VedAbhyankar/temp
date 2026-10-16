"""Tier 1, Pass 1 sprint P5: a stone let go from a ship's masthead lands at the mast's foot, read in the shore's
frame and in the deck's: its horizontal range relative to the mast holds 0 m. The figures are chosen, and the
explainer states them as chosen (historical_presets.md:64; Galileo's Dialogue, Second Day, gives none).
"""

from simulation import presets
from engine.tier0_kinematics_scalar.quantity import METRE, Quantity, agrees
from simulation.presets.tier1_mast import SHIP_SPEED


def _landing():
    preset = next(p for p in presets.ALL if p.key == "STONE_FROM_THE_MAST")
    scene = presets.load(preset)
    assert scene.run(), f"{preset.key} never reached its stop"
    [landing] = scene.occurrences()
    return landing


def test_the_stone_lands_at_the_mast_foot_in_the_ships_frame():
    landing = _landing()
    stone = landing.watch.object_ids[0]
    x_landing, _ = landing.state_windows[stone]
    # the mast's foot, a point of the ship, is at SHIP_SPEED t at the landing's moment t
    relative = x_landing[0] - SHIP_SPEED * landing.calculator
    assert agrees(relative, Quantity(0.0, METRE))


def test_the_stone_lands_about_ten_metres_ahead_of_the_shores_point_under_the_mast():
    landing = _landing()
    x_landing, _ = landing.state_windows[landing.watch.object_ids[0]]
    assert abs(x_landing[0].value - 10.09) < 0.05
