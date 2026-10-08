"""Tier 11c's historical presets (B11): the Courant blow-up past 1/sqrt(d) under a bend of
A11.36, Fizeau's toothed wheel, and Maxwell's charging capacitor."""

import math
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, decimal
from engine.tier11c_fields_that_move.units import VOLT_PER_METRE
from engine.tier11c_fields_that_move.yee import CourantError
from simulation import readings
from simulation.presets import tier11c_history
from simulation.presets.tier11c_history import TIER11C_HISTORY_PRESETS
from simulation.scene import Scene


def _line(scene, name, courant):
    scene.add_field_grid(name, cells=(200,), cell=decimal("0.01", METRE), courant=courant)
    scene.paint_field(name, "E", 1, (1.0,), 0.04, decimal("1", VOLT_PER_METRE))
    scene.release_field(name)


def test_a_courant_number_past_the_limit_is_refused_in_ours_and_grows_without_bound_when_bent():
    ours = Scene()
    with pytest.raises(CourantError, match="A11.36"):
        _line(ours, "line", 1.1)
    bent = Scene()
    bent.bend("A11.36", "allowed")
    _line(bent, "past", 1.1)
    _line(bent, "under", 0.99)
    bent.set_step_size(decimal("0.00000000001", SECOND))
    bent.stop_at_time(decimal("0.000000003", SECOND))
    bent.run()
    past, under = bent.moving_fields.grids["past"], bent.moving_fields.grids["under"]
    assert under.largest() <= 1.0 + 1e-9  # A11.36 kept: no wave grows
    assert past.largest() > 1e6  # A11.36 bent: the shortest wave grows 2.43 times a step
    assert math.isinf(past.rounding.radius())  # no energy bounds the rounding past the limit
    assert not math.isinf(under.rounding.radius())


def _preset(key):
    return next(p for p in TIER11C_HISTORY_PRESETS if p.key == key)


SECTIONS = ("**The question.**", "**The calculator's answer.**", "**In the scene.**",
            "**Look.**", "**What it shows.**", "**Try.**", "**Build it yourself.**",
            "**Sources.**")  # fmt: skip


@pytest.mark.parametrize("preset", TIER11C_HISTORY_PRESETS, ids=lambda p: p.key)
def test_each_history_preset_has_every_section_and_its_code_builds_the_same_scene(preset):
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions)
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    by_hand, by_preset = Scene(), Scene()
    exec(code, {**vars(tier11c_history), **vars(quantity), "scene": by_hand})
    preset.build(by_preset)
    assert readings.snapshot(by_hand) == readings.snapshot(by_preset)


def test_fizeaus_wheel_all_but_eclipses_the_light_at_12_6_turns_and_at_c_eclipses_at_12_06():
    scene = Scene()
    _preset("FIZEAUS_WHEEL").build(scene)
    scene.run()
    meeting, back = scene.occurrences()
    assert back.window.lower <= 2 * 8633 / 299792458 <= back.window.upper
    assert meeting.window.lower <= 8633 / 299792458 <= meeting.window.upper
    theta, share, eclipse = tier11c_history.fizeau_reading(scene)
    assert theta.lower <= 2 * math.pi * 12.6 * 2 * 8633 / 299792458 <= theta.upper
    assert 0.04 < share.lower and share.upper < 0.046  # a tooth all but covers the gap
    assert abs(eclipse.value - 12.0578) < 1e-4  # f = c / (4 N L)


def test_the_courant_preset_grows_2_41_a_step_past_the_limit_and_keeps_the_pulse_under_it():
    scene = Scene()
    _preset("COURANT_BLOWS_UP").build(scene)
    scene.run()
    growth = tier11c_history.courant_growth(scene)
    assert abs(growth["S = 1.1"][1] - 2.42817) < 1e-5
    assert growth["S = 1.1"][2] > 1e14 and growth["S = 0.99"][2] < 0.5
    assert growth["S = 0.99"][1] == 1.0


def test_b_curls_round_the_gap_as_maxwells_term_asks_and_ampere_alone_asks_zero():
    scene = Scene()
    _preset("THE_CHARGING_CAPACITOR").build(scene)
    scene.run()
    loops = tier11c_history.capacitor_loops(scene)
    for row in loops.values():  # A11.33: the half-step is Maxwell's law on every patch
        assert abs(row["circulation"] - row["maxwell"]) <= 1e-9 * abs(row["maxwell"])
    gap, wire = loops["gap"], loops["wire"]
    assert abs(gap["current"]) < 1e-15 and gap["ampere"] < 1e-21
    assert abs(gap["circulation"] - 9.307e-7) < 1e-10 and abs(gap["displacement"] - 0.7406) < 1e-3
    assert abs(wire["current"] - 1.0) < 1e-4 and abs(wire["circulation"] - 1.1813e-6) < 1e-10
