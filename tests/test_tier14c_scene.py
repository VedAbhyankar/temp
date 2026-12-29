"""Tier 14c in the Scene: a beam and a pair run drawn from a seed, their counts and S agree with
the engine's functions for the same seed, and their sigmas are binomial (A14c.3, A14c.4)."""

import math
import random

import pytest

from mathematics.core.quantity import SECOND, Quantity
from mathematics.geometry.vector import Vector3
from physics.quantum.spin import local
from physics.quantum.spin.beam import measure_beam
from physics.quantum.spin.pauli import on_sphere
from physics.quantum.spin.spinor import Spinor, from_uniform
from physics.quantum.spin.two_spin import measure_pair, singlet, standard_directions
from simulation.scene import Scene
from simulation.observables.spin_readings import spin_beam_readings, spin_pair_readings

Z = Vector3(Quantity(0.0), Quantity(0.0), Quantity(1.0))
FOREVER = Quantity(1e9, SECOND)  # far past the last batch: the run draws every atom and pair
ROOT_TWO = math.sqrt(2.0)


def _run(scene, name):
    scene.system(name).advance_to(FOREVER)


def test_a_seeded_unpolarised_beam_counts_what_the_engine_measures_from_the_same_draws():
    rng = random.Random(7)
    states = [from_uniform(rng.random(), rng.random()) for _ in range(64)]
    draws = [rng.random() for _ in range(64)]
    engine = measure_beam(7, states, Z, draws).outcomes
    scene = Scene()
    scene.add_spin_beam("beam", n_atoms=64, seed=7, magnet_axis=Z, batch=64)
    _run(scene, "beam")
    found = spin_beam_readings(scene, "beam")
    assert found["up"] == sum(1 for o in engine if o > 0)
    assert found["down"] == sum(1 for o in engine if o < 0)
    assert found["seed"] == 7


def test_a_fixed_spinor_along_x_splits_evenly_along_z_as_the_engine_says():
    s = 1.0 / math.sqrt(2.0)
    spinor = Spinor(s, s)
    rng = random.Random(9)
    draws = [rng.random() for _ in range(40)]
    engine = measure_beam(9, [spinor] * 40, Z, draws).outcomes
    scene = Scene()
    scene.add_spin_beam("beam", n_atoms=40, seed=9, state=spinor, magnet_axis=Z, batch=40)
    _run(scene, "beam")
    assert spin_beam_readings(scene, "beam")["up"] == sum(1 for o in engine if o > 0)


def test_the_beam_sigma_is_binomial_in_its_count():
    scene = Scene()
    scene.add_spin_beam("beam", n_atoms=400, seed=2, magnet_axis=Z, batch=100)
    _run(scene, "beam")
    found = spin_beam_readings(scene, "beam")
    fraction = found["up"] / 400
    assert math.isclose(found["sigma up"], math.sqrt(400 * fraction * (1 - fraction)))
    assert found["atoms"] == 400


def test_a_seeded_singlet_run_counts_and_sums_what_the_engine_measures_from_the_same_draws():
    a, a_prime, b, b_prime = standard_directions()
    pairs_of = ((a, b), (a, b_prime), (a_prime, b), (a_prime, b_prime))
    rng = random.Random(3)
    counts, sums = [0, 0, 0, 0], [0, 0, 0, 0]
    state = singlet()
    for _ in range(50):
        k = min(int(rng.random() * 4), 3)
        first, second = pairs_of[k]
        s, t = measure_pair(state, first, second, rng.random())
        counts[k] += 1
        sums[k] += s * t
    scene = Scene()
    scene.add_spin_pairs("bell", n_pairs=50, seed=3, a=a, a_prime=a_prime, b=b, b_prime=b_prime,
                         model="singlet", batch=50)
    _run(scene, "bell")
    found = spin_pair_readings(scene, "bell")
    assert list(found["counts"].values()) == counts
    for k, label in enumerate(found["correlations"]):
        if counts[k]:
            assert math.isclose(found["correlations"][label][0], sums[k] / counts[k])


def test_a_seeded_local_model_run_matches_the_engine_local_outcomes():
    a, a_prime, b, b_prime = standard_directions()
    pairs_of = ((a, b), (a, b_prime), (a_prime, b), (a_prime, b_prime))
    rng = random.Random(5)
    counts, sums = [0, 0, 0, 0], [0, 0, 0, 0]
    for _ in range(50):
        k = min(int(rng.random() * 4), 3)
        first, second = pairs_of[k]
        hidden = on_sphere(rng.random(), rng.random())
        counts[k] += 1
        sums[k] += local.alice(first, hidden) * local.bob(second, hidden)
    scene = Scene()
    scene.add_spin_pairs("bell", n_pairs=50, seed=5, a=a, a_prime=a_prime, b=b, b_prime=b_prime,
                         model="local", batch=50)
    _run(scene, "bell")
    found = spin_pair_readings(scene, "bell")
    assert list(found["counts"].values()) == counts
    assert found["model"] == "local"


def test_a_large_singlet_run_gives_s_at_two_root_two_within_four_sigma():
    a, a_prime, b, b_prime = standard_directions()
    scene = Scene()
    scene.add_spin_pairs("bell", n_pairs=4000, seed=11, a=a, a_prime=a_prime, b=b, b_prime=b_prime,
                         model="singlet", batch=500)
    _run(scene, "bell")
    found = spin_pair_readings(scene, "bell")
    assert abs(found["S"] - 2.0 * ROOT_TWO) < 4.0 * found["sigma S"]


def test_a_large_local_run_keeps_s_within_its_bound_of_two_at_four_sigma():
    a, a_prime, b, b_prime = standard_directions()
    scene = Scene()
    scene.add_spin_pairs("bell", n_pairs=4000, seed=11, a=a, a_prime=a_prime, b=b, b_prime=b_prime,
                         model="local", batch=500)
    _run(scene, "bell")
    found = spin_pair_readings(scene, "bell")
    assert abs(found["S"]) < 2.0 + 4.0 * found["sigma S"]


def test_a_reset_run_reproduces_the_same_counts_from_its_seed():
    scene = Scene()
    scene.add_spin_beam("beam", n_atoms=120, seed=4, magnet_axis=Z, batch=30)
    _run(scene, "beam")
    first = spin_beam_readings(scene, "beam")
    scene.system("beam").reset()
    _run(scene, "beam")
    assert spin_beam_readings(scene, "beam")["up"] == first["up"]


def test_a_non_unit_axis_a_wrong_model_and_a_bad_state_are_refused():
    scene = Scene()
    with pytest.raises(ValueError):
        scene.add_spin_beam("beam", n_atoms=10, seed=1, magnet_axis=Vector3(Quantity(0.0), Quantity(0.0), Quantity(2.0)))
    with pytest.raises(ValueError):
        scene.add_spin_pairs("bell", n_pairs=10, seed=1, a=Z, a_prime=Z, b=Z, b_prime=Z, model="bell")
    with pytest.raises(ValueError):
        scene.add_spin_beam("beam", n_atoms=10, seed=1, state=3, magnet_axis=Z)
