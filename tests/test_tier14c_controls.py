"""Tier 14c's Scene calls that choose a spin system's settings: the magnet's axis of a beam, the
four analysers' directions and the model of a pair run. A choice applies before the system draws
its first atom or pair, is refused after it, and a reset replays the run from its seed."""

import math

import pytest

from mathematics.core.quantity import SECOND, Quantity, decimal
from mathematics.geometry.vector import Vector3
from simulation.observables import system_readings
from simulation.scene import Scene
from simulation.mixins.spin_beam import analyser_direction, in_plane_direction

STEP = decimal("1e-3", SECOND)
FOREVER = Quantity(1e9, SECOND)


def _beam_scene(axis=None):
    scene = Scene(step_size=STEP)
    scene.add_spin_beam("beam", n_atoms=200, seed=5, magnet_axis=axis, batch=20)
    return scene


def _pair_scene(model="singlet"):
    scene = Scene(step_size=STEP)
    a, a_prime, b, b_prime = (analyser_direction(d) for d in (0.0, -90.0, 135.0, 45.0))
    scene.add_spin_pairs("pairs", n_pairs=200, seed=9, a=a, a_prime=a_prime, b=b, b_prime=b_prime,
                         model=model, batch=20)  # fmt: skip
    return scene


def test_the_angle_from_z_turns_the_magnet_in_the_x_z_plane():
    up = in_plane_direction(0.0)
    tilted = in_plane_direction(90.0)
    assert [c.value for c in up] == pytest.approx([0.0, 0.0, 1.0], abs=1e-12)
    assert [c.value for c in tilted] == pytest.approx([1.0, 0.0, 0.0], abs=1e-12)
    assert tilted.magnitude().value == pytest.approx(1.0, abs=1e-12)


def test_an_analyser_angle_is_measured_from_x_in_the_x_y_plane_as_the_standard_angles_are():
    assert [c.value for c in analyser_direction(-90.0)] == pytest.approx([0.0, -1.0, 0.0],
                                                                         abs=1e-12)
    assert [c.value for c in analyser_direction(45.0)] == pytest.approx(
        [math.sqrt(0.5), math.sqrt(0.5), 0.0], abs=1e-12)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), True, "90"])
def test_a_non_finite_or_non_numeric_angle_is_refused(bad):
    with pytest.raises(ValueError):
        in_plane_direction(bad)
    with pytest.raises(ValueError):
        analyser_direction(bad)


def test_the_magnet_axis_is_chosen_before_the_beam_draws_an_atom():
    scene = _beam_scene()
    scene.set_beam_axis("beam", in_plane_direction(30.0))
    row = system_readings.spin_beam_row(scene, "beam")
    assert row["axis degrees"] == pytest.approx(30.0, abs=1e-9)


def test_the_magnet_axis_is_refused_once_the_beam_has_drawn_atoms_and_is_left_as_it_was():
    scene = _beam_scene()
    scene.system("beam").advance_to(Quantity(0.001, SECOND))  # one batch of 20 atoms
    before = scene.system("beam").axis
    with pytest.raises(ValueError, match="chosen before a run"):
        scene.set_beam_axis("beam", in_plane_direction(45.0))
    assert scene.system("beam").axis is before


def test_the_magnet_axis_must_be_a_unit_vector_of_three_components():
    scene = _beam_scene()
    with pytest.raises(ValueError, match="unit vector"):
        scene.set_beam_axis("beam", Vector3(Quantity(0.0), Quantity(0.0), Quantity(2.0)))
    with pytest.raises(TypeError):
        scene.set_beam_axis("beam", (0.0, 0.0, 1.0))


def test_a_reset_replays_a_beam_run_from_its_seed_with_the_chosen_axis():
    scene = _beam_scene()
    scene.set_beam_axis("beam", in_plane_direction(60.0))
    scene.system("beam").advance_to(FOREVER)
    first = system_readings.spin_beam_row(scene, "beam")
    scene.reset()
    assert scene.system("beam").drawn == 0
    scene.system("beam").advance_to(FOREVER)
    again = system_readings.spin_beam_row(scene, "beam")
    assert again["spots"] == first["spots"]
    fresh = _beam_scene()
    fresh.set_beam_axis("beam", in_plane_direction(60.0))
    fresh.system("beam").advance_to(FOREVER)
    assert system_readings.spin_beam_row(fresh, "beam")["spots"] == first["spots"]


def test_the_analysers_are_chosen_before_the_pairs_are_drawn():
    scene = _pair_scene()
    angles = [analyser_direction(d) for d in (10.0, -80.0, 100.0, 30.0)]
    scene.set_pair_angles("pairs", *angles)
    row = system_readings.spin_settings(scene, "pairs")
    assert row["angles"] == pytest.approx({"a": 10.0, "a'": -80.0, "b": 100.0, "b'": 30.0})


def test_the_analysers_are_refused_once_pairs_are_drawn_and_the_settings_stay():
    scene = _pair_scene()
    scene.system("pairs").advance_to(Quantity(0.001, SECOND))
    before = system_readings.spin_settings(scene, "pairs")["angles"]
    with pytest.raises(ValueError, match="chosen before a run"):
        scene.set_pair_angles("pairs", *(analyser_direction(0.0),) * 4)
    assert system_readings.spin_settings(scene, "pairs")["angles"] == before


def test_the_model_switches_between_the_singlet_and_the_local_model_before_a_run():
    scene = _pair_scene()
    scene.set_pair_model("pairs", "local")
    assert system_readings.spin_settings(scene, "pairs")["model"] == "local"
    with pytest.raises(ValueError, match="a model of"):
        scene.set_pair_model("pairs", "bell")
    scene.system("pairs").advance_to(Quantity(0.001, SECOND))
    with pytest.raises(ValueError, match="chosen before a run"):
        scene.set_pair_model("pairs", "singlet")
    assert scene.system("pairs").model == "local"


def test_a_reset_replays_a_pair_run_from_its_seed_with_the_chosen_model_and_angles():
    scene = _pair_scene()
    scene.set_pair_model("pairs", "local")
    scene.system("pairs").advance_to(FOREVER)
    first = system_readings.spin_pair_row(scene, "pairs")
    scene.reset()
    scene.system("pairs").advance_to(FOREVER)
    again = system_readings.spin_pair_row(scene, "pairs")
    assert again["correlations"] == first["correlations"]
    assert again["S"] == pytest.approx(first["S"], abs=1e-15)
