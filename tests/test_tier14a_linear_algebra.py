"""Tier 14a's linear algebra over complex discs (M2, audit 14a D1, D3): a state is a vector of discs,
its inner product and norm are discs and ranges that hold every exact value of the vectors they
enclose, and an operator is a matrix of discs with the products, adjoints, commutators, tensor
products and tests the theory uses (A14a.8). The checks are exact, in Fraction."""

import math
import random
from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, DimensionError
from engine.tier14a_waves_of_matter.complex_disc import ComplexDisc
from engine.tier14a_waves_of_matter.complex_vector import (
    ComplexVector,
    add_vectors,
    inner,
    norm_range,
    scale_vector,
)


def _exact_point(rng, disc):
    """A rational point inside the disc, exactly."""
    while True:
        p = Fraction(rng.uniform(-1.0, 1.0))
        q = Fraction(rng.uniform(-1.0, 1.0))
        if p * p + q * q <= 1:
            break
    return (
        Fraction(disc.re) + Fraction(disc.radius) * p,
        Fraction(disc.im) + Fraction(disc.radius) * q,
    )


def _in(point, disc):
    dr = point[0] - Fraction(disc.re)
    di = point[1] - Fraction(disc.im)
    return dr * dr + di * di <= Fraction(disc.radius) ** 2


def test_the_inner_product_of_two_stored_states_holds_the_exact_sum():
    # <u, v> = dx sum conj(u_j) v_j, for 64 exact complex components each
    rng = random.Random(5)
    dx = 0.25
    u = ComplexVector([ComplexDisc(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(64)])
    v = ComplexVector([ComplexDisc(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(64)])
    product = inner(u, v, dx)
    exact_re = Fraction(0)
    exact_im = Fraction(0)
    for a, b in zip(u, v):
        ar, ai, br, bi = Fraction(a.re), Fraction(a.im), Fraction(b.re), Fraction(b.im)
        exact_re += ar * br + ai * bi  # conj(a) b, real part
        exact_im += ar * bi - ai * br  # conj(a) b, imaginary part
    exact_re *= Fraction(dx)
    exact_im *= Fraction(dx)
    assert _in((exact_re, exact_im), product)
    assert product.radius < 1e-13  # about 64 products and sums, each a few u of the terms' size


def test_the_norm_range_holds_the_norm_of_every_state_the_components_enclose():
    rng = random.Random(6)
    discs = [ComplexDisc(rng.uniform(-1, 1), rng.uniform(-1, 1), 1e-7) for _ in range(40)]
    u = ComplexVector(discs)
    dx = 0.5
    band = norm_range(u, dx)
    for _ in range(50):
        point = [_exact_point(rng, z) for z in discs]
        exact_sq = sum(x * x + y * y for x, y in point) * Fraction(dx)
        # the norm is the square root of exact_sq: it must lie between the square roots of the ends
        assert Fraction(band.lower) ** 2 <= exact_sq <= Fraction(band.upper) ** 2
    assert band.lower > 0.0 and band.upper > band.lower


def test_a_scaled_state_multiplies_each_component_and_keeps_the_enclosure():
    u = ComplexVector([ComplexDisc(1.0, 0.0), ComplexDisc(0.0, 2.0, 0.5)])
    out = scale_vector(1j, u)  # multiply by i
    assert (out[0].re, out[0].im, out[0].radius) == (0.0, 1.0, 0.0)
    assert (out[1].re, out[1].im) == (-2.0, 0.0)
    assert out[1].radius == pytest.approx(0.5, abs=1e-15)


def test_states_of_different_lengths_or_dimensions_are_not_added():
    u = ComplexVector([ComplexDisc(1.0)])
    v = ComplexVector([ComplexDisc(1.0), ComplexDisc(2.0)])
    with pytest.raises(ValueError):
        add_vectors(u, v)
    w = ComplexVector([ComplexDisc(1.0, 0.0, 0.0, METRE)])
    with pytest.raises(DimensionError):
        add_vectors(u, w)
    with pytest.raises(DimensionError):
        ComplexVector([ComplexDisc(1.0, 0.0, 0.0, METRE), ComplexDisc(1.0, 0.0, 0.0, SECOND)])


def test_the_norm_of_a_unit_state_is_one_when_its_components_are_exact():
    # (1, i, 0, 0) / sqrt(2) with dx = 1: sum |u_j|^2 = 1/2 + 1/2 = 1, so the norm is 1
    value = 1 / math.sqrt(2.0)
    u = ComplexVector([ComplexDisc(value), ComplexDisc(0.0, value), ComplexDisc(0.0), ComplexDisc(0.0)])
    band = norm_range(u, 1.0)
    assert band.lower <= 1.0 <= band.upper
    assert band.upper - band.lower < 1e-15
