"""Tier 16c: the spin-orbit term with the Thomas half, and hydrogen's 2P doublet against 16b's Dirac value and the record
HYDROGEN_LEVELS, every number a quantity with its range (spin_orbit.py)."""

import math

import pytest

from physics.quantum.fine_structure.constants import ALPHA
from physics.quantum.fine_structure.fine_structure import anomaly_splitting_cm, reduced_mass_rest_cm
from physics.quantum.thomas.spin_orbit import (
    doublet,
    doublet_with_anomaly,
    model_error,
    next_order_si,
    wavenumber_si,
    r_minus_three_closed,
    residual,
    sigma_units,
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
        total += (r * r) * math.exp(-r) / 24.0 / r * h
    assert total == pytest.approx(1.0 / 24.0, rel=1e-6)


def test_the_thomas_half_gives_alpha_four_mu_c_squared_over_thirty_two():
    assert spin_orbit_factor(thomas=True) == 0.5
    leading = doublet(thomas=True)
    assert leading.lower <= wavenumber_si(reduced_mass_rest_cm() * ALPHA**4 / 32.0) <= leading.upper or (
        abs(leading.value - wavenumber_si(reduced_mass_rest_cm() * ALPHA**4 / 32.0)) < 1e-12
    )


def test_without_the_half_the_doublet_is_alpha_four_mu_c_squared_over_sixteen():
    assert spin_orbit_factor(thomas=False) == 1.0
    assert doublet(thomas=False).value == pytest.approx(2.0 * doublet(thomas=True).value, rel=1e-15)


def test_the_doublet_with_the_half_and_the_anomaly_agrees_with_the_record_within_the_model_error():
    # the residual is -1.24e-5 cm^-1, the first omitted term (Dirac's next order) +1.215e-5 cm^-1: -1.02 combined sigma
    assert model_error(anomaly=True).value == pytest.approx(abs(next_order_si()), rel=1e-15)
    combined = sigma_units(NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM, anomaly=True)
    assert abs(combined.value) < 3.0  # 3 sigma agree, with the model error in the denominator
    assert combined.value == pytest.approx(-1.02, abs=0.01)
    alone = sigma_units(NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM, anomaly=True, with_model_error=False)
    assert abs(alone.value) > 3.0  # against the measurement's sigma alone it is many sigma out


def test_the_next_order_is_within_alpha_squared_of_the_leading_term():
    assert abs(next_order_si()) <= ALPHA**2 * doublet(thomas=True).value


def test_the_anomaly_on_the_doublet_is_the_sixteen_b_part():
    assert doublet_with_anomaly(thomas=True).value == pytest.approx(
        doublet(thomas=True).value + wavenumber_si(anomaly_splitting_cm()), rel=1e-15
    )


def test_the_plain_sum_is_off_by_a_whole_doublet_from_the_record_in_sigma():
    plain = sigma_units(NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM, thomas=False, with_model_error=False)
    assert plain.value > 1e5  # about 7.3e5 sigma: the factor 2 against a 5e-7 cm^-1 measurement
