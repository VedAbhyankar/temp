"""Tier 9 in the Scene: a block on a spring, damped and driven, beside its closed form.

The bodies a spring holds are stepped by Tier 9's SpringWorld (A9.17); a body held alone on
one line carries the oscillator's closed form, checked every step (A9.25); the springs'
energy, the dashpots' heat and the drives' work keep the energy account (A9.18).
"""

import csv
import io
import math

import pytest
from registry_checks import missing_tests, numbered, uncited_enforcers

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.core.units_oscillation import CUBIC_STIFFNESS, DAMPING, PER_SECOND, STIFFNESS
from physics.rotation import shapes
from simulation.observables import readings
from simulation.epistemic.assumptions import TIER9_ASSUMPTIONS
from simulation.scene import Scene


def _block(damping=None, drive=None, planet=True, until="0.2"):
    """1 kg on 100 N/m hung from 1 m, released 0.1 m below its balance in the Earth's pull."""
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    if planet:
        scene.set_planet("earth")
    block = scene.add_body(
        "Block",
        x=Vector2(0.0 * METRE, decimal("-0.1982022", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    top = Vector2(0.0 * METRE, decimal("1", METRE))
    scene.add_spring("Spring", block.id, decimal("100", STIFFNESS), anchor=top,
                     rest_length=decimal("1", METRE))  # fmt: skip
    if damping is not None:
        scene.add_dashpot("Dashpot", block.id, decimal(damping, DAMPING), anchor=top)
    if drive is not None:
        amplitude = Vector2(0.0 * NEWTON, decimal("1", NEWTON))
        scene.set_driving_force(block.id, "Drive", amplitude, decimal(drive, PER_SECOND))
    if until is not None:
        scene.stop_at_time(decimal(until, SECOND))
        scene.run()
    return scene, block


def test_a_block_on_a_spring_in_the_earths_pull_follows_its_closed_form():
    scene, block = _block()
    reading = scene.reading(block.id)
    assert reading.calculator_x is not None
    assert scene.agrees_with_calculator(block.id)


def test_a_block_on_a_cubic_spring_has_no_harmonic_closed_form():
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    block = scene.add_body(
        "Block",
        x=Vector2(decimal("1.1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_spring("Spring", block.id, decimal("100", STIFFNESS),
                     anchor=Vector2(0.0 * METRE, 0.0 * METRE), rest_length=decimal("1", METRE),
                     cubic=decimal("1e4", CUBIC_STIFFNESS))  # fmt: skip
    scene.stop_at_time(decimal("0.01", SECOND))
    scene.run()
    assert scene.reading(block.id).calculator_x is None  # A9.24: no linear form to check


def test_the_dashpots_heat_balances_the_energy_the_block_lost():
    scene, _ = _block(damping="4")
    found = readings.system(scene)
    assert found["heat"]["value"] > 0.0
    assert found["ledger_kept"] is True


def test_a_drive_at_resonance_keeps_to_the_growing_closed_form():
    scene, block = _block(drive="10", planet=False)
    assert scene.agrees_with_calculator(block.id)
    assert readings.system(scene)["ledger_kept"] is True


def test_the_springs_reading_gives_stretch_tension_and_energy():
    scene, _ = _block(until="0.001")
    (row,) = readings.springs(scene)
    assert row["name"] == "Spring" and row["provenance"] == "chosen"
    stretch = row["stretch"]
    assert 0.19 < abs(stretch["value"]) < 0.21


def _changed_midway(change):
    """A block run to 0.1 s, `change` made to the scene, then run on to 0.3 s."""
    scene, block = _block(until="0.1")
    change(scene, block)
    scene.stop_at_time(decimal("0.3", SECOND))
    assert scene.run()
    return scene, block


def _agrees_everywhere(scene, block):
    history = readings.error_history(scene, block.id)
    assert len(history) == len(scene.trace(block.id).time)  # a row for every recorded step
    for row in history:
        for role in ("x_error", "v_error"):
            figure = row[role][1]  # the vertical, where the block moves
            assert abs(figure["value"]) <= figure["radius"]  # the form that held then agrees


def test_a_closed_form_keeps_its_stretches_when_the_forces_change_during_the_run():
    """A9.25: the planet taken away at 0.1 s begins a new stretch; the moments before it read
    the stretch that held then, as a phase is kept (A0.32)."""
    scene, block = _changed_midway(lambda s, b: s.remove_field("planet"))
    _agrees_everywhere(scene, block)
    samples = readings.calculator_samples(scene, block.id, 31)
    assert len(samples) == 31  # no moment is refused
    before = scene.calculator_state(block.id, decimal("0.05", SECOND))
    after = scene.calculator_state(block.id, decimal("0.2", SECOND))
    assert before[0][1].value != after[0][1].value  # the stretches differ in their balance
    assert len(readings.history_csv(scene).splitlines()) == 1 + len(scene.trace(block.id).time)


def test_a_closed_form_keeps_its_stretches_when_a_held_body_is_moved_by_hand():
    def moved(scene, block):
        scene.set_velocity(block.id, Vector2(0.0 * METRE_PER_SECOND,
                                             decimal("0.01", METRE_PER_SECOND)))  # fmt: skip

    scene, block = _changed_midway(moved)
    _agrees_everywhere(scene, block)


def test_a_moment_before_the_first_closed_form_is_refused():
    scene, block = _block()
    with pytest.raises(ValueError, match="began by this moment"):
        scene.calculator_state(block.id, decimal("-1", SECOND))


def test_the_history_leaves_the_calculator_blank_for_a_body_with_no_closed_form():
    scene = Scene(step_size=decimal("1", SECOND))
    scene.set_axes(2)
    zero = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    scene.add_body("Star", x=Vector2(0.0 * METRE, 0.0 * METRE), v=zero,
                   mass=decimal("1e30", KILOGRAM))  # fmt: skip
    scene.add_body("Planet", x=Vector2(decimal("1e11", METRE), 0.0 * METRE),
                   v=Vector2(0.0 * METRE_PER_SECOND, decimal("3e4", METRE_PER_SECOND)),
                   mass=decimal("6e24", KILOGRAM))  # fmt: skip
    scene.set_gravitation(True)
    scene.step()
    rows = list(csv.DictReader(io.StringIO(readings.history_csv(scene))))  # headings first
    assert len(rows) == 4 and {r["calculator_x_m"] for r in rows} == {""}
    assert all(r["x_m"] != "" for r in rows)  # the simulation's own cells stay


def test_a_spring_on_a_body_with_a_shape_is_refused_and_says_why():
    scene = Scene()
    scene.set_axes(2)
    disc = scene.add_rigid_body(
        "Disc",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    )
    with pytest.raises(ValueError, match=r"A9\.17"):
        scene.add_spring("Spring", disc.id, decimal("100", STIFFNESS),
                         anchor=Vector2(0.0 * METRE, decimal("1", METRE)))  # fmt: skip


def test_a_waves_arrival_is_found_within_the_step_it_falls_in():
    # The block rises from 0.1 m below its balance as -0.1 cos 10t m: it has risen 0.05 m
    # when cos 10t = 1/2, at t = pi/30 = 0.104720 s.
    scene, block = _block(until=None)
    scene.watch_arrival(block.id, decimal("0.05", METRE), axis=1)
    scene.stop_at_time(decimal("0.2", SECOND))
    scene.run()
    (row,) = readings.event_rows(scene)
    window = row["window"]
    assert abs(window["value"] - math.pi / 30.0) <= window["radius"] <= 0.001


def test_a_strings_reading_gives_its_energy_and_its_gap_from_dalembert():
    scene = Scene()
    scene.set_axes(2)
    length, speed = decimal("1", METRE), decimal("1", METRE_PER_SECOND)
    scene.set_step_size(decimal("0.05", SECOND))
    scene.add_string("String", length, 20, speed)
    scene.pluck("String", decimal("0.5", METRE), decimal("0.25", METRE), decimal("0.01", METRE))
    scene.stop_at_time(decimal("0.5", SECOND))
    scene.run()
    (row,) = readings.strings(scene)
    assert row["energy"] > 0.0 and row["gap_from_dalembert"] <= row["radius"]
    assert row["small_slopes"] is True


def test_every_tier_9_simulation_assumption_names_code_that_cites_it_and_a_test_that_exists():
    ids = [a.id for a in TIER9_ASSUMPTIONS]
    assert numbered(ids, 9) and ids[0] == "A9.17"
    assert uncited_enforcers(TIER9_ASSUMPTIONS) == []
    assert missing_tests(TIER9_ASSUMPTIONS) == []
