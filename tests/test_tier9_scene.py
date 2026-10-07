"""Tier 9 in the Scene: a block on a spring, damped and driven, beside its closed form.

The bodies a spring holds are stepped by Tier 9's SpringWorld (A9.17); a body held alone on
one line carries the oscillator's closed form, checked every step (A9.25); the springs'
energy, the dashpots' heat and the drives' work keep the energy account (A9.18).
"""

import csv
import io

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier9_oscillation.units import DAMPING, PER_SECOND, STIFFNESS
from simulation import readings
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
    scene.stop_at_time(decimal(until, SECOND))
    scene.run()
    return scene, block


def test_a_block_on_a_spring_in_the_earths_pull_follows_its_closed_form():
    scene, block = _block()
    reading = scene.reading(block.id)
    assert reading.calculator_x is not None
    assert scene.agrees_with_calculator(block.id)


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


def test_the_history_leaves_the_calculator_blank_for_a_body_with_no_closed_form_and_says_so():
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
    text = readings.history_csv(scene)
    first, body = text.split("\n", 1)
    assert first == "# calculator cells blank for: Star, Planet (no closed form there)"
    rows = list(csv.DictReader(io.StringIO(body)))
    assert len(rows) == 4 and {r["calculator_x_m"] for r in rows} == {""}
    assert all(r["x_m"] != "" for r in rows)  # the simulation's own cells stay
