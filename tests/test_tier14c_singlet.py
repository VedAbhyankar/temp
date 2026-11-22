"""Tier 14c: two spin-one-half particles. The tensor product of two states, the singlet, the
correlation E(a, b) derived from the joint state, and CHSH at the standard angles.

The correlation is derived from the joint probabilities of the four outcome pairs, and checked
against -a . b (the singlet's correlation) at several angles, to 1e-12.
"""

import math
import random

import pytest

from physics.quantum.spin.pauli import in_plane, on_sphere
from physics.quantum.spin.spinor import Spinor
from physics.quantum.spin.two_spin import (
    chsh,
    correlation,
    measure_pair,
    singlet,
    standard_directions,
    tensor,
)

TOLERANCE = 1e-12
SEED = 1935
PAIRS = 20000
UP = Spinor(1.0, 0.0)
DOWN = Spinor(0.0, 1.0)
ANGLES = (0.0, 0.3, math.pi / 4, 1.1, math.pi / 2, 2.5, 3 * math.pi / 4)


def test_the_tensor_product_of_two_spins_holds_the_four_products_of_amplitudes():
    state = tensor(UP, DOWN)
    assert state.amplitudes == (0j, 1 + 0j, 0j, 0j)


def test_the_tensor_product_of_two_unit_states_is_a_unit_state():
    state = tensor(Spinor(0.6, 0.8j), Spinor(0.28, 0.96))
    norm = sum(abs(amplitude) ** 2 for amplitude in state.amplitudes)
    assert norm == pytest.approx(1.0, abs=TOLERANCE)


def test_the_singlet_is_a_unit_state_with_no_aligned_pair_in_it():
    amplitudes = singlet().amplitudes
    norm = sum(abs(amplitude) ** 2 for amplitude in amplitudes)
    assert norm == pytest.approx(1.0, abs=TOLERANCE)
    assert abs(amplitudes[0]) < TOLERANCE and abs(amplitudes[3]) < TOLERANCE


def test_the_correlation_derived_from_the_singlet_is_minus_a_dot_b_at_several_angles():
    for theta_a in ANGLES:
        for theta_b in ANGLES:
            a, b = in_plane(theta_a), in_plane(theta_b)
            assert correlation(singlet(), a, b) == pytest.approx(-a.dot(b).value, abs=TOLERANCE)


def test_the_correlation_is_minus_a_dot_b_for_directions_out_of_the_plane():
    rng = random.Random(SEED)
    for _ in range(10):
        a = on_sphere(rng.random(), rng.random())
        b = on_sphere(rng.random(), rng.random())
        assert correlation(singlet(), a, b) == pytest.approx(-a.dot(b).value, abs=TOLERANCE)


def test_chsh_at_the_standard_angles_reaches_two_root_two():
    a, a_prime, b, b_prime = standard_directions()
    assert chsh(singlet(), a, a_prime, b, b_prime) == pytest.approx(2 * math.sqrt(2), abs=TOLERANCE)


def test_the_joint_measurement_samples_the_correlation_within_three_sigma():
    a, _, b, _ = standard_directions()
    exact = correlation(singlet(), a, b)
    rng = random.Random(SEED)
    products = []
    for _ in range(PAIRS):
        s, t = measure_pair(singlet(), a, b, rng.random())
        products.append(s * t)
    mean = sum(products) / PAIRS
    sigma = math.sqrt((1.0 - exact * exact) / PAIRS)  # each product is +1 or -1
    assert abs(mean - exact) < 3.0 * sigma
