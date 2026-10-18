"""Tier 14a's complex discs (M1, audit 14a D1): a complex amplitude holds its value in a disc, and
the sums, products and norms of discs hold every exact value of their operands.

The checks are exact: the enclosures are compared with Fraction values of the stored binary64
numbers, so no test relies on a tolerance for the enclosure itself.
"""

import math
import random
from decimal import Decimal, getcontext
from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, DimensionError
from engine.tier14a_waves_of_matter.complex_disc import (
    ComplexDisc,
    add,
    conjugate,
    multiply,
    norm_squared,
    squared_modulus,
    subtract,
)


def _inside(point, disc):
    """Whether the exact complex point (a pair of Fractions) lies in the disc, exactly."""
    dr = point[0] - Fraction(disc.re)
    di = point[1] - Fraction(disc.im)
    return dr * dr + di * di <= Fraction(disc.radius) ** 2


def _point_in(rng, disc):
    """A rational point inside the disc, exactly: a rational point of the unit disc, scaled."""
    while True:
        p = Fraction(rng.uniform(-1.0, 1.0))
        q = Fraction(rng.uniform(-1.0, 1.0))
        if p * p + q * q <= 1:
            break
    return (Fraction(disc.re) + Fraction(disc.radius) * p, Fraction(disc.im) + Fraction(disc.radius) * q)


def test_the_norm_of_a_gaussian_wave_packet_taken_in_discs_holds_the_exact_sum():
    # The stored amplitudes of a 301-point packet with momentum: binary64 floats, each exact.
    # The norm dx sum |psi_j|^2 has no proven range in binary64 arithmetic (audit 14a, D1); in discs
    # it is a range that holds the exact value of the stored numbers, and the 60-digit decimal value.
    dx = 0.1
    sigma = 1.0
    k = 0.7
    psi = []
    for j in range(301):
        x = (j - 150) * dx
        g = math.exp(-(x * x) / (2.0 * sigma * sigma))
        psi.append(ComplexDisc(g * math.cos(k * x), g * math.sin(k * x)))
    norm = norm_squared(psi, dx, METRE)
    exact = sum(Fraction(z.re) ** 2 + Fraction(z.im) ** 2 for z in psi) * Fraction(dx)
    getcontext().prec = 60
    decimal_value = sum(Decimal(z.re) ** 2 + Decimal(z.im) ** 2 for z in psi) * Decimal(dx)
    assert Fraction(norm.lower) <= exact <= Fraction(norm.upper)
    assert Decimal(norm.lower) <= decimal_value <= Decimal(norm.upper)
    assert norm.dimension == METRE
    # the width is some ten roundings per term over 301 terms: about 3300 u in relative terms
    assert (norm.upper - norm.lower) / float(exact) < 1e-11


def test_two_hundred_random_products_and_sums_of_discs_hold_the_exact_products_and_sums():
    rng = random.Random(14)
    for _ in range(200):
        z = ComplexDisc(rng.uniform(-3, 3), rng.uniform(-3, 3), rng.uniform(0, 1))
        w = ComplexDisc(rng.uniform(-3, 3), rng.uniform(-3, 3), rng.uniform(0, 1))
        product = multiply(z, w)
        total = add(z, w)
        difference = subtract(z, w)
        for _ in range(3):
            x, y = _point_in(rng, z), _point_in(rng, w)
            assert _inside(x, z) and _inside(y, w)
            xy = (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])
            assert _inside(xy, product)
            assert _inside((x[0] + y[0], x[1] + y[1]), total)
            assert _inside((x[0] - y[0], x[1] - y[1]), difference)


def test_the_product_of_two_exact_numbers_is_exact_to_the_rounding_of_its_centre():
    # (1 + 2i)(3 - i) = 5 + 5i: the centre rounds, the radius is only the centre's roundings
    out = multiply(ComplexDisc(1.0, 2.0), ComplexDisc(3.0, -1.0))
    assert (out.re, out.im) == (5.0, 5.0)
    assert out.radius < 1e-15


def test_a_product_of_unit_discs_has_the_radius_of_gargantini_and_henrici():
    # |x - 1| <= 1 and |y - i| <= 1: |xy - i| <= |1||1| + |i||1| + 1 = 3, the formula's radius
    out = multiply(ComplexDisc(1.0, 0.0, 1.0), ComplexDisc(0.0, 1.0, 1.0))
    assert out.radius == pytest.approx(3.0, abs=1e-12)
    assert out.radius >= 3.0  # the formula's radius is an upper bound, rounded up


def test_the_conjugate_of_a_disc_is_the_disc_of_the_conjugate_centre():
    out = conjugate(ComplexDisc(0.5, -2.0, 0.25))
    assert (out.re, out.im, out.radius) == (0.5, 2.0, 0.25)


def test_the_squared_modulus_is_a_range_that_holds_every_point_of_the_disc():
    rng = random.Random(2)
    disc = ComplexDisc(0.6, 0.8, 0.3)  # |centre| = 1
    rng_range = squared_modulus(disc)
    for _ in range(100):
        x = _point_in(rng, disc)
        assert Fraction(rng_range.lower) <= x[0] ** 2 + x[1] ** 2 <= Fraction(rng_range.upper)
    assert rng_range.lower <= (1 - 0.3) ** 2 and rng_range.upper >= (1 + 0.3) ** 2


def test_discs_of_different_dimensions_are_not_added_and_products_take_the_product_dimension():
    with pytest.raises(DimensionError):
        add(ComplexDisc(1.0, 0.0, 0.0, METRE), ComplexDisc(1.0, 0.0, 0.0, SECOND))
    out = multiply(ComplexDisc(2.0, 0.0, 0.0, METRE), ComplexDisc(3.0, 0.0, 0.0, METRE))
    assert out.dimension == METRE * METRE
    assert out.re == 6.0


def test_a_disc_cannot_be_changed_and_its_radius_cannot_be_negative():
    disc = ComplexDisc(1.0, 1.0, 0.5)
    with pytest.raises(AttributeError):
        disc.re = 2.0
    with pytest.raises(ValueError):
        ComplexDisc(1.0, 1.0, -0.5)
