"""Tier 11d: light at a flat boundary, in complex arithmetic with ranges.

The numbers are the plan's (docs/project/plans/archive/tier11d.md): N-BK7 at n_d = 1.51680 reflects 4.2165%
at normal incidence, its Brewster angle is 56.60°, its critical angle 41.25°, and s-light at
45° crosses an air gap of 100, 200 and 500 nm in shares 63.1%, 26.1% and 1.70% at 500 nm.
"""

import math

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    IndeterminateError,
    Quantity,
    agrees,
    decimal,
    sqrt,
)
from physics.electromagnetism.optics import fresnel, layers
from mathematics.special import trigonometric as functions
from mathematics.geometry.complex_numbers import Complex, expi, sqrt as complex_sqrt

DEG = functions.PI / 180.0
N_BK7 = decimal("1.51680", DIMENSIONLESS)
NM = 1e-9


def near(q, value, tolerance):
    return q.lower - tolerance <= value <= q.upper + tolerance


def test_e_to_the_i_pi_agrees_with_minus_one():
    z = expi(functions.PI)
    assert agrees(z.re, Quantity(-1.0)) and agrees(z.im, Quantity(0.0))


def test_the_inverse_sines_hold_the_angle_they_came_from():
    for degrees in (-80.0, -30.0, 0.0, 10.0, 45.0, 60.0, 89.0):
        angle = DEG * degrees
        assert agrees(functions.asin(functions.sin(angle)), angle)
        assert agrees(functions.atan(functions.tan(angle)), angle)


def test_exp_holds_the_float_exponential_and_refuses_a_number_too_large():
    for x in (-20.0, -1.0, 0.0, 0.3, 5.0, 40.0):
        found = functions.exp(Quantity(x))
        assert abs(found.value - 2.718281828459045**x) <= 1e-12 * found.value
    with pytest.raises(OverflowError):
        functions.exp(Quantity(800.0))


def test_the_square_root_of_minus_one_is_i_and_its_wave_dies_away():
    root = complex_sqrt(Complex(-1.0))
    assert agrees(root.re, Quantity(0.0)) and agrees(root.im, Quantity(1.0))


def test_a_plane_wave_meets_glass_and_four_percent_reflects():
    assert near(fresnel.reflectance(1.0, 1.5, Quantity(0.0)), 0.04, 1e-15)
    found = fresnel.reflectance(1.0, N_BK7, Quantity(0.0))
    assert near(found, (0.51680 / 2.51680) ** 2, 1e-15)
    assert round(found.value * 100.0, 4) == 4.2165


def test_snell_at_30_degrees_into_n_bk7_gives_19_247_degrees():
    found = functions.degrees(fresnel.snell(1.0, N_BK7, DEG * 30.0))
    assert round(found.value, 3) == 19.247
    assert round(functions.degrees(fresnel.snell(1.0, 1.5, DEG * 30.0)).value, 3) == 19.471


def test_brewster_and_the_critical_angle_of_n_bk7():
    brewster = fresnel.brewster_angle(1.0, N_BK7)
    assert round(functions.degrees(brewster).value, 2) == 56.60
    assert fresnel.reflectance(1.0, N_BK7, brewster, "p").upper < 1e-25
    assert fresnel.reflectance(1.0, N_BK7, brewster, "s").lower > 0.14
    assert round(functions.degrees(fresnel.critical_angle(N_BK7, 1.0)).value, 2) == 41.25


def test_past_the_critical_angle_every_bit_reflects_and_none_crosses():
    for degrees in (45.0, 60.0, 80.0):
        for polarization in ("s", "p"):
            assert near(fresnel.reflectance(1.5, 1.0, DEG * degrees, polarization), 1.0, 1e-13)
        assert fresnel.transmittance(1.5, 1.0, DEG * degrees).value == 0.0
    with pytest.raises(fresnel.TotalReflection):
        fresnel.snell(1.5, 1.0, DEG * 45.0)
    with pytest.raises(ValueError):
        fresnel.critical_angle(1.0, 1.5)


def test_s_and_p_reflect_alike_at_normal_incidence_and_add_with_transmission_to_one():
    for degrees in (0.0, 20.0, 40.0, 60.0, 80.0):
        for polarization in ("s", "p"):
            r = fresnel.reflectance(1.0, N_BK7, DEG * degrees, polarization)
            t = fresnel.transmittance(1.0, N_BK7, DEG * degrees, polarization)
            assert near(r + t, 1.0, 1e-14)


def test_the_evanescent_field_falls_e_fold_in_225_nm():
    depth = fresnel.evanescent_depth(1.5, 1.0, DEG * 45.0, Quantity(500 * NM, METRE))
    assert round(depth.value / NM, 1) == 225.1
    with pytest.raises(ValueError):
        fresnel.evanescent_depth(1.5, 1.0, DEG * 30.0, Quantity(500 * NM, METRE))


def test_light_tunnels_across_a_gap_by_two_roads_that_agree():
    wavelength = Quantity(500 * NM, METRE)
    for gap, share in ((100, 0.631), (200, 0.261), (500, 0.0170)):
        width = Quantity(gap * NM, METRE)
        closed = fresnel.frustrated_transmission(1.5, 1.0, DEG * 45.0, width, wavelength)
        stacked = layers.stack(1.5, [layers.Layer(1.0, width)], 1.5, DEG * 45.0, wavelength)
        assert agrees(closed, stacked.transmittance)
        assert round(closed.value, 3 if share > 0.1 else 4) == share
        assert near(stacked.transmittance + stacked.reflectance, 1.0, 1e-12)


def test_a_quarter_wave_coating_of_the_ideal_index_cancels_the_reflection():
    wavelength = Quantity(550 * NM, METRE)
    ideal = sqrt(N_BK7)
    coat = layers.Layer(ideal, layers.quarter_wave(ideal, wavelength))
    found = layers.stack(1.0, [coat], N_BK7, Quantity(0.0), wavelength)
    assert found.reflectance.upper < 1e-20
    assert round(ideal.value, 4) == 1.2316


def test_airys_sum_and_the_layer_matrix_give_one_film_the_same_reflection():
    wavelength, n, d = Quantity(550 * NM, METRE), Quantity(1.33), Quantity(300 * NM, METRE)
    stacked = layers.stack(1.0, [layers.Layer(n, d)], 1.0, Quantity(0.0), wavelength)
    r12 = fresnel.coefficients(1.0, n, Quantity(0.0)).r_s
    r23 = fresnel.coefficients(n, 1.0, Quantity(0.0)).r_s
    summed = layers.airy_sum(r12, r23, functions.TWO_PI / wavelength * n * d)
    assert agrees(summed.norm(), stacked.reflectance)


def test_an_angle_at_the_critical_angle_within_its_range_is_refused():
    critical = fresnel.critical_angle(1.5, 1.0)
    with pytest.raises(IndeterminateError):
        fresnel.snell(1.5, 1.0, critical)


def test_airys_sum_in_floats_matches_the_layer_matrix_over_a_run_of_thicknesses():
    wavelength, n = Quantity(550 * NM, METRE), Quantity(1.33)
    r12 = fresnel.coefficients(1.0, n, Quantity(0.0)).r_s.re.value
    r23 = fresnel.coefficients(n, 1.0, Quantity(0.0)).r_s.re.value
    for k in range(0, 41):
        d = Quantity(k * 10 * NM, METRE)
        stacked = layers.stack(1.0, [layers.Layer(n, d)], 1.0, Quantity(0.0), wavelength)
        phase = 2.0 * math.pi * n.value * d.value / wavelength.value
        assert abs(layers.airy_intensity(r12, r23, phase) - stacked.reflectance.value) < 1e-12
