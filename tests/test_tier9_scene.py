"""Tier 9 in the Scene: a block on a spring, damped and driven, beside its closed form.

The bodies a spring holds are stepped by Tier 9's SpringWorld (A9.17); a body held alone on
one line carries the oscillator's closed form, checked every step (A9.25); the springs'
energy, the dashpots' heat and the drives' work keep the energy account (A9.18).
"""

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
