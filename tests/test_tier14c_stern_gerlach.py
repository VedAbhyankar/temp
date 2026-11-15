"""Tier 14c's trigger: the Stern and Gerlach beam (Gerlach and Stern, Zeitschrift fur Physik 9,
349, 1922), and the tests that the spin-one-half model must pass against it.

In Tier 6's vocabulary, a silver atom is a magnetic moment of fixed length mu, pointing in any
direction. Its component along the field gradient is mu cos(theta), and cos(theta) is uniform
on [-1, 1] for a uniformly random direction (Archimedes), so the classical beam smears into a
continuous band. The observed beam has two spots. The test asks the model for two.
"""

import math
import random

from physics.quantum.spin.beam import measure_beam
from physics.quantum.spin.measurement import HBAR, outcome_value
from physics.quantum.spin.pauli import AXIS_Z
from physics.quantum.spin.spinor import from_uniform

SEED = 1922
ATOMS = 4000


def classical_deflections(count, rng):
    """The z-component of each classical moment, in units of mu: cos(theta), uniform on [-1, 1]."""
    return [2.0 * rng.random() - 1.0 for _ in range(count)]


def unpolarised_run(seed, count):
    """Each atom starts in a state uniform on the Bloch sphere, then is measured along z.

    One stream of seeded draws makes the preparations and the outcomes, so the run is
    reproduced from its seed alone.
    """
    rng = random.Random(seed)
    states = [from_uniform(rng.random(), rng.random()) for _ in range(count)]
    uniforms = [rng.random() for _ in range(count)]
    return measure_beam(seed, states, AXIS_Z, uniforms)


def test_a_classical_moment_smears_the_beam_into_a_continuous_band():
    values = classical_deflections(ATOMS, random.Random(SEED))
    assert len(set(values)) > 3000  # nearly every atom at its own value
    assert min(values) < -0.99 and max(values) > 0.99  # the band fills [-mu, mu]


def test_the_observed_beam_splits_into_exactly_two_spots():
    run = unpolarised_run(SEED, ATOMS)
    spots = {outcome_value(sign) for sign in run.outcomes}
    assert len(spots) == 2
    assert spots == {HBAR / 2.0, -HBAR / 2.0}


def test_the_unpolarised_fractions_agree_with_one_half_within_three_sigma():
    run = unpolarised_run(SEED, ATOMS)
    up = run.outcomes.count(1) / ATOMS
    sigma = math.sqrt(0.5 * 0.5 / ATOMS)  # binomial spread of a fraction at p = 1/2
    assert abs(up - 0.5) < 3.0 * sigma


def test_the_same_seed_reproduces_the_run_and_records_its_seed():
    first = unpolarised_run(SEED, ATOMS)
    second = unpolarised_run(SEED, ATOMS)
    assert first.seed == SEED
    assert first.outcomes == second.outcomes
    assert unpolarised_run(SEED + 1, ATOMS).outcomes != first.outcomes
