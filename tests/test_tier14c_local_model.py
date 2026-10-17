"""Tier 14c: the local hidden-variable model of a pair (A14c.2) against the CHSH bound.

Each pair carries a hidden unit vector lambda, drawn by the caller from random.Random(seed). The
detector along a gives sign(a . lambda), the detector along b gives -sign(b . lambda). Averaged
over uniform lambda, this model gives E(a, b) = 2 theta / pi - 1, theta the angle between a and
b, so at the standard angles S = 2 exactly: the local bound, which no local model exceeds.
"""

import math
import random

import pytest

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier1_vectors.vector import Vector3
from engine.tier14c_spin.local import alice, bob, local_chsh
from engine.tier14c_spin.pauli import in_plane, on_sphere
from engine.tier14c_spin.two_spin import standard_directions

SEED = 1964
PAIRS = 20000


def hidden_vectors(seed, count):
    rng = random.Random(seed)
    return [on_sphere(rng.random(), rng.random()) for _ in range(count)]


def test_a_local_model_stays_at_or_below_two_within_its_sampling_sigma():
    a, a_prime, b, b_prime = standard_directions()
    s, sigma = local_chsh(hidden_vectors(SEED, PAIRS), a, a_prime, b, b_prime)
    assert s <= 2.0 + 3.0 * sigma
    assert s == pytest.approx(2.0, abs=3.0 * sigma)  # the model's own value at these angles


def test_over_random_angle_sets_the_local_model_stays_at_or_below_two_within_sigma():
    # At the standard angles every sampled pair gives exactly +2, so sigma is zero there and the
    # check is an identity. Random angle sets give sampling spread, and the bound is tested on them.
    rng = random.Random(SEED + 1)
    hidden = hidden_vectors(SEED + 1, 4000)
    for _ in range(12):
        a, a_prime, b, b_prime = (in_plane(2.0 * math.pi * rng.random()) for _ in range(4))
        s, sigma = local_chsh(hidden, a, a_prime, b, b_prime)
        assert s <= 2.0 + 3.0 * sigma


def test_at_the_same_direction_the_local_model_is_perfectly_anticorrelated():
    a, _, _, _ = standard_directions()
    for hidden in hidden_vectors(SEED, 200):
        assert alice(a, hidden) * bob(a, hidden) == -1


def test_a_hidden_vector_that_is_not_a_unit_vector_is_refused():
    a, _, _, _ = standard_directions()
    stretched = Vector3(Quantity(0.0), Quantity(0.0), Quantity(2.0))
    with pytest.raises(ValueError, match="A14c.2"):
        alice(a, stretched)


def test_the_sampled_correlation_matches_the_model_at_a_single_angle():
    a, _, b, _ = standard_directions()
    theta = math.acos(a.dot(b).value)
    expected = -(1.0 - 2.0 * theta / math.pi)
    total = 0.0
    hidden = hidden_vectors(SEED, PAIRS)
    for lam in hidden:
        total += alice(a, lam) * bob(b, lam)
    mean = total / PAIRS
    sigma = math.sqrt((1.0 - expected * expected) / PAIRS)
    assert abs(mean - expected) < 3.0 * sigma
