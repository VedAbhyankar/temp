"""Tier 11c in a scene: grids on the scene's clock, painting that keeps Gauss's law, driven
charges in either formulation, and the what ifs flagged."""

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from physics.electromagnetism.fields_that_move import retarded
from physics.electromagnetism.fields_that_move.units import AMPERE, COULOMB, VOLT_PER_METRE
from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene


def plane_scene():
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0000000001", SECOND))
    scene.add_field_grid("plane", cells=(40, 40), cell=decimal("0.01", METRE))
    scene.paint_field("plane", "B", 2, (0.2, 0.2), 0.03, decimal("1", VOLT_PER_METRE))
    return scene


def test_the_grids_catch_up_with_the_scenes_clock_and_start_again_on_reset():
    scene = plane_scene()
    grid = scene.moving_fields.grids["plane"]
    painted = grid.largest()
    for _ in range(5):
        scene.step()
        assert scene.time.value - grid.dt < grid.time <= scene.time.value
    scene.reset()
    grid = scene.moving_fields.grids["plane"]
    assert grid.steps == 0 and grid.largest() == painted
    reading = readings.moving_fields(scene)
    assert reading["grids"][0]["courant"] == 0.5 and reading["what_ifs"] == []


def test_a_bump_of_e_along_the_grids_axes_is_refused_and_a_swirl_is_kept():
    scene = plane_scene()
    with pytest.raises(ValueError, match="A11.50"):
        scene.paint_field("plane", "E", 0, (0.2, 0.2), 0.03, decimal("1", VOLT_PER_METRE))
    scene.paint_field("plane", "E", 2, (0.1, 0.1), 0.02, decimal("1", VOLT_PER_METRE), swirl=True)
    for _ in range(3):
        scene.step()
    assert readings.moving_fields(scene)["grids"][0]["gauss_residual_V_per_m"] < 1e-12


def test_a_driven_charges_field_is_retarded_or_instantaneous_by_the_scenes_choice():
    scene = Scene()
    path = retarded.Starting((0.0, 0.0, 0.0), (0.0, 0.1 * retarded.LIGHT, 0.0), 1e-9)
    scene.add_driven_charge("q", decimal("0.000000001", COULOMB), path)
    space = scene.moving_fields
    E, _ = space.field_at((1.0, 0.0, 0.0), 2e-9)
    assert E[1].lower <= 0.0 <= E[1].upper  # its news has not arrived
    scene.set_field_formulation("instantaneous")
    E, _ = space.field_at((1.0, 0.0, 0.0), 2e-9)
    assert E[1].upper < 0.0  # Coulomb's field from the present place moves at once
    with pytest.raises(ValueError, match="A11.43"):
        scene.add_driven_charge(
            "too fast", decimal("0.000000001", COULOMB),
            retarded.Uniform((0.0, 0.0, 0.0), (retarded.LIGHT, 0.0, 0.0)),
        )  # fmt: skip


def test_each_what_if_is_flagged_in_the_readings():
    scene = plane_scene()
    scene.set_speed_of_light(decimal("10", METRE_PER_SECOND))
    scene.set_faraday(False)
    scene.set_displacement_current(False)
    flags = readings.moving_fields(scene)["what_ifs"]
    assert len(flags) == 3 and all("A11.51" in flag for flag in flags)
    with pytest.raises(ValueError, match="A11.51"):
        scene.set_field_formulation("grid")
    assert scene.moving_fields.grids["plane"].speed == 10.0


def test_slow_light_reaches_five_metres_at_half_a_second():
    scene = presets.load(presets.find_preset("SLOW_LIGHT_UNIVERSE"))
    probe = scene.moving_fields.probes["5 m away"]
    while not scene.stopped:
        scene.step()
    early = [abs(E[1]) for t, E in zip(probe.times, probe.E) if t < 0.45]
    assert max(early) < 1e-3 * 6.2832e-6  # a precursor, a thousandth of the field at most
    assert probe.E[-1][1] == pytest.approx(-6.2832e-6, rel=0.01)
    assert decimal("1", AMPERE / METRE).value == 1.0
