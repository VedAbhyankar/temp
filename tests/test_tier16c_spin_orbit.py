"""Tier 16c: the spin-orbit term with the Thomas half, and hydrogen's 2P doublet against 16b's Dirac value and the
record HYDROGEN_LEVELS (spin_orbit.py)."""

import math

import pytest

from engine.tier16b_fine_structure.constants import ALPHA
from engine.tier16b_fine_structure.fine_structure import reduced_mass_rest_cm
from engine.tier16c_thomas.spin_orbit import (
    doublet_cm,
    doublet_with_anomaly_cm,
    model_error_cm,
    next_order_cm,
    r_minus_three_closed,
    residual_cm,
    residual_sigma,
    spin_orbit_factor,
)
from simulation.datasets.hydrogen_lines import NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM


def test_the_orbital_expectation_of_r_to_the_minus_three_for_2p_is_one_twenty_fourth():
    assert r_minus_three_closed(2, 1) == pytest.approx(1.0 / 24.0, rel=1e-15)


def test_the_closed_form_matches_the_2p_radial_quadrature():
    # R_21(r) = (1/sqrt 24) (r/a) e^(-r/2a) a^(-3/2) in units a = 1; <1/r^3> = integral of R^2 / r dr
    n = 200000
    top = 60.0
    h = top / n
    total = 0.0
    for k in range(1, n):
        r = k * h
        radial_squared = (r * r) * math.exp(-r) / 24.0
        total += radial_squared / r * h * (1.0 if k < n else 0.5)
    assert total == pytest.approx(1.0 / 24.0, rel=1e-6)


def test_the_thomas_half_gives_alpha_four_mu_c_squared_over_thirty_two():
    mu_c2 = reduced_mass_rest_cm()
    assert spin_orbit_factor(thomas=True) == 0.5
    assert doublet_cm(thomas=True) == pytest.approx(mu_c2 * ALPHA**4 / 32.0, rel=1e-12)


def test_without_the_half_the_doublet_is_alpha_four_mu_c_squared_over_sixteen():
    assert spin_orbit_factor(thomas=False) == 1.0
    assert doublet_cm(thomas=False) == pytest.approx(2.0 * doublet_cm(thomas=True), rel=1e-15)


def test_the_doublet_with_the_half_and_the_anomaly_agrees_with_the_record_within_the_model_error():
    residual = residual_cm(NIST_SPLITTING_CM, anomaly=True)
    assert abs(residual) < model_error_cm()
    # In sigma alone it is many sigma out; the remainder is the leading order's error, which the model error bounds.
    assert abs(residual) / NIST_SPLITTING_SIGMA_CM > 3.0


def test_the_next_order_is_within_alpha_squared_of_the_leading_term():
    assert abs(next_order_cm()) <= ALPHA**2 * doublet_cm(thomas=True)


def test_the_anomaly_on_the_doublet_is_the_sixteen_b_part():
    from engine.tier16b_fine_structure.fine_structure import anomaly_splitting_cm

    assert doublet_with_anomaly_cm(thomas=True) == pytest.approx(
        doublet_cm(thomas=True) + anomaly_splitting_cm(), rel=1e-15
    )


def test_the_plain_sum_is_off_by_a_whole_doublet_from_the_record():
    plain = residual_sigma(NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM, thomas=False)
    assert plain > 1e5  # sigma units: the factor 2 is about 7e5 sigma
