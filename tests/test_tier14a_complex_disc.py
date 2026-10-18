"""Tier 14a's complex discs (M1, audit 14a D1): a complex amplitude holds its value in a disc, and
the sums, products, quotients, moduli and exponentials of discs hold every exact value of their
operands (A14a.7 for a divisor that excludes 0).

The checks are exact: the enclosures are compared with Fraction values of the stored binary64
numbers and of series summed in Fraction, so no test relies on a tolerance for the enclosure itself.
"""

import math
import random
from decimal import Decimal, getcontext
from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    DimensionError,
    IndeterminateError,
    Quantity,
)
from engine.tier14a_waves_of_matter.complex_disc import (
    ComplexDisc,
    add,
    conjugate,
    divide,
    exponential,
    expi,
    modulus,
    multiply,
    norm_range,
    norm_squared,
    reciprocal,
    subtract,
)
from engine.tier14a_waves_of_matter.errors import norm_budget
from engine.tier14a_waves_of_matter.grid import Grid
from engine.tier14a_waves_of_matter.schrodinger import evolve

NM = 1e-9
MASS = 9.1093837015e-31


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
    return (
        Fraction(disc.re) + Fraction(disc.radius) * p,
        Fraction(disc.im) + Fraction(disc.radius) * q,
    )


def _series_exp(x, terms=60):
    """e^x for a Fraction x, its Taylor series summed to `terms` terms (error under x^terms / terms!)."""
    total, term = Fraction(0), Fraction(1)
    for k in range(terms):
        total += term
        term = term * x / (k + 1)
    return total


def _cos_sin(x, terms=60):
    """(cos x, sin x) for a Fraction x, by their Taylor series to `terms` terms each."""
    cos_sum, sin_sum = Fraction(0), Fraction(0)
    term = Fraction(1)
    for k in range(terms):
        if k % 2 == 0:
            cos_sum += term if (k // 2) % 2 == 0 else -term
        else:
            sin_sum += term if (k // 2) % 2 == 0 else -term
        term = term * x / (k + 1)
    return cos_sum, sin_sum


def _pi(terms=60):
    """pi from Machin's formula, pi = 16 arctan(1/5) - 4 arctan(1/239), each arctan by its series."""

    def arctan_inverse(n):
        total, power = Fraction(0), Fraction(1, n)
        for k in range(terms):
            total += (Fraction(1) if k % 2 == 0 else Fraction(-1)) * power / (2 * k + 1)
            power = power / (n * n)
        return total

    return 16 * arctan_inverse(5) - 4 * arctan_inverse(239)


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


def test_two_hundred_random_products_sums_and_differences_hold_the_exact_values():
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
    band = modulus(disc)
    squares = norm_squared([disc], 1.0)  # the square of the modulus, with dx = 1
    for _ in range(100):
        x = _point_in(rng, disc)
        assert Fraction(band.lower) <= (x[0] ** 2 + x[1] ** 2) ** Fraction(1, 2) <= Fraction(band.upper)
        assert Fraction(squares.lower) <= x[0] ** 2 + x[1] ** 2 <= Fraction(squares.upper)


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


def test_the_quotient_one_over_one_plus_iy_holds_the_exact_quotient_for_a_hundred_y():
    # 1 / (1 + i y) = (1 - i y) / (1 + y^2), exactly, for 100 values of y
    for n in range(-50, 50):
        y = n / 4.0 + 0.125
        out = divide(ComplexDisc(1.0), ComplexDisc(1.0, y))
        yf = Fraction(y)
        exact = (1 / (1 + yf * yf), -yf / (1 + yf * yf))
        assert _inside(exact, out)
        assert out.radius < 1e-14


def test_random_quotients_hold_the_exact_quotients_of_their_points():
    rng = random.Random(7)
    for _ in range(200):
        z = ComplexDisc(rng.uniform(-3, 3), rng.uniform(-3, 3), rng.uniform(0, 1))
        w = ComplexDisc(rng.uniform(1.5, 3), rng.uniform(-3, 3) * 0.5, rng.uniform(0, 0.5))
        out = divide(z, w)
        for _ in range(2):
            x, y = _point_in(rng, z), _point_in(rng, w)
            d = y[0] * y[0] + y[1] * y[1]
            exact = ((x[0] * y[0] + x[1] * y[1]) / d, (x[1] * y[0] - x[0] * y[1]) / d)
            assert _inside(exact, out)


def test_a_divisor_disc_that_holds_zero_or_touches_it_is_refused_naming_a_14a_7():
    with pytest.raises(ZeroDivisionError, match="A14a.7"):
        divide(ComplexDisc(1.0), ComplexDisc(0.0, 0.0, 1.0))
    with pytest.raises(ZeroDivisionError, match="A14a.7"):
        reciprocal(ComplexDisc(1.0, 0.0, 1.0))  # |c| = r exactly: R = 0


def test_a_divisor_whose_range_straddles_zero_is_undecided_and_refused():
    # |c|^2 - r^2 = 1 + 1e-18 - 1 lies within rounding of 0: the ranges cannot decide (A0.11)
    with pytest.raises(IndeterminateError):
        reciprocal(ComplexDisc(1.0, 1e-9, 1.0))


def test_the_reciprocal_of_a_disc_holds_the_exact_reciprocal_of_each_point():
    rng = random.Random(3)
    for _ in range(100):
        w = ComplexDisc(rng.uniform(1, 3), rng.uniform(-1, 1), rng.uniform(0, 0.5))
        out = reciprocal(w)
        y = _point_in(rng, w)
        d = y[0] * y[0] + y[1] * y[1]
        assert _inside((y[0] / d, -y[1] / d), out)
        assert out.dimension == DIMENSIONLESS / DIMENSIONLESS


def test_the_quotient_carries_the_dimension_of_its_operands():
    out = divide(ComplexDisc(6.0, 0.0, 0.0, METRE), ComplexDisc(2.0, 0.0, 0.0, SECOND))
    assert out.dimension == METRE / SECOND
    assert out.re == 3.0


def test_the_exponential_of_one_holds_e_to_forty_digits():
    out = exponential(ComplexDisc(1.0))
    e_partial = _series_exp(Fraction(1), terms=40)  # within 10^-48 of e
    assert _inside((e_partial, Fraction(0)), out)
    assert out.radius < 1e-14


def test_the_exponential_of_i_times_the_binary64_pi_holds_minus_one_and_the_error_of_pi():
    # exp(i p) with p = pi + delta: exp(i pi) exp(i delta) = -(cos delta + i sin delta), delta = p - pi
    p = math.pi
    out = exponential(ComplexDisc(0.0, p))
    delta = Fraction(p) - _pi()
    exact = (-(1 - delta * delta / 2), -delta)  # cos and sin to the orders that matter here
    assert _inside(exact, out)
    assert out.radius < 1e-14


def test_the_exponential_of_a_real_disc_scales_its_radius_by_e_to_the_radius_minus_one():
    # |exp(c)| (e^r - 1) with c = 1 and r = 0.5: the radius is e (e^0.5 - 1), about 1.7
    out = exponential(ComplexDisc(1.0, 0.0, 0.5))
    expected = math.e * (math.exp(0.5) - 1.0)
    assert out.radius == pytest.approx(expected, rel=1e-14)
    assert out.radius >= expected  # rounded up


def test_the_exponential_refuses_an_exponent_with_a_dimension():
    with pytest.raises(DimensionError):
        exponential(ComplexDisc(1.0, 0.0, 0.0, METRE))


def test_expi_of_a_range_holds_the_phase_at_each_end_of_the_range():
    theta = Quantity(0.5, DIMENSIONLESS, 1e-9)
    out = expi(theta)
    for x in (Fraction(0.5) - Fraction(1e-9), Fraction(0.5), Fraction(0.5) + Fraction(1e-9)):
        cos_x, sin_x = _cos_sin(x)
        assert _inside((cos_x, sin_x), out)
    assert 1e-9 <= out.radius < 1e-9 + 1e-14


def test_the_modulus_of_a_disc_is_the_range_of_its_distances_from_zero():
    band = modulus(ComplexDisc(3.0, 4.0, 0.5))  # |c| = 5 and r = 0.5: the range [4.5, 5.5]
    assert band.lower <= 4.5 and band.upper >= 5.5
    assert abs((band.upper - band.lower) - 1.0) < 1e-14  # twice the radius, up to rounding


def test_the_norm_of_a_packet_after_a_thousand_crank_nicolson_steps_holds_its_stored_squares():
    # The trigger of M1 (phase_a_rest.md, row M1): the stored amplitudes after 1000 steps of the
    # packet, as discs, give a norm range holding the exact sum of their squares times dx. The
    # drift from the exact unitary evolution is the declared estimate of errors.norm_budget.
    grid = Grid(-15.0 * NM, 0.15 * NM, 201)
    potential = [1e-22 * (grid.position(j) / NM) ** 2 for j in range(grid.n)]
    sigma = 1.0 * NM
    norm = (2.0 * math.pi * sigma * sigma) ** -0.25
    psi = [norm * math.exp(-(x * x) / (4.0 * sigma * sigma)) + 0j for x in grid.points()]
    dt = 2.0 * MASS * sigma * sigma / 1.054571817e-34 / 400.0
    last = None
    for _, last in evolve(grid, psi, potential, MASS, dt, 1000):
        pass
    proven = norm_range(last, grid.dx)
    exact = sum(Fraction(z.real) ** 2 + Fraction(z.imag) ** 2 for z in last) * Fraction(grid.dx)
    assert Fraction(proven.lower) <= exact <= Fraction(proven.upper)
    assert abs(float(exact) - 1.0) <= 1000 * norm_budget(grid.n)  # the estimate, which is no proof
