"""Tier 17b's trigger: the electron's magnetic moment, in the vocabulary of Tiers 11c and 13b.

A spinning charge carries a magnetic moment mu = g (q / 2m) S, and the electron's g is
what the Dirac equation of the relativistic electron (Tier 13b's speeds, at any v below c)
fixes as 2, taken here as given. The anomaly a = (g - 2)/2 is then zero. The field the
electron makes as it moves (Tier 11c's fields that move) is what the measurement sees.

The measured a_e and its sigma are read from simulation/datasets/electron_anomaly.py (Fan,
Myers, Sukra and Gabrielse, Phys. Rev. Lett. 130, 071801 (2023)). alpha is CODATA 2022's,
and its own uncertainty is carried into the theory's sigma: the gap is measured against
sqrt(sigma_measured^2 + sigma_theory^2).
"""

import math

import pytest

from physics.fields.qed.anomaly import (
    DIRAC_ANOMALY,
    petermann_sommerfield_a2,
    qed_anomaly,
    qed_anomaly_uncertainty,
    zeta3,
)
from physics.fields.qed.constants import ALPHA, ALPHA_UNCERTAINTY
from simulation.datasets.electron_anomaly import ELECTRON_ANOMALY

MEASURED = ELECTRON_ANOMALY["a_e"].value.value
MEASURED_SIGMA = ELECTRON_ANOMALY["a_e"].sigma.value


def theory_sigma(order):
    return qed_anomaly_uncertainty(ALPHA, ALPHA_UNCERTAINTY, order)


def gap_in_sigma(prediction, sigma_theory=0.0):
    return abs(MEASURED - prediction) / math.hypot(MEASURED_SIGMA, sigma_theory)


def test_dirac_gives_no_anomaly_and_the_measurement_lies_far_outside_it():
    assert DIRAC_ANOMALY == 0.0
    # Dirac's g = 2 has no alpha in it, so no theory sigma: about 8.9e9 sigma
    assert gap_in_sigma(DIRAC_ANOMALY) > 1e9


def test_schwinger_one_loop_agrees_with_the_measurement_to_about_0_15_percent():
    schwinger = qed_anomaly(ALPHA, 1)
    assert schwinger == pytest.approx(ALPHA / (2 * math.pi), rel=1e-15)
    relative = abs(schwinger - MEASURED) / MEASURED
    assert 0.0014 < relative < 0.0016


def test_the_one_loop_sigma_is_alphas_own_uncertainty_times_alpha_over_two_pi():
    # d(alpha/2pi)/d alpha = 1/2pi, so the inherited sigma is (alpha/2pi)(delta alpha / alpha)
    assert theory_sigma(1) == pytest.approx((ALPHA / (2 * math.pi)) * (ALPHA_UNCERTAINTY / ALPHA), rel=1e-12)


def test_schwinger_one_loop_is_still_outside_the_combined_sigma():
    # the remaining gap is the higher orders, which the one-loop term omits
    assert 5e6 < gap_in_sigma(qed_anomaly(ALPHA, 1), theory_sigma(1)) < 1e7


def test_each_order_closes_the_gap_but_order_alpha_cubed_still_disagrees():
    gaps = [gap_in_sigma(qed_anomaly(ALPHA, n), theory_sigma(n)) for n in (1, 2, 3)]
    assert gaps[0] > gaps[1] > gaps[2]
    assert 5e4 < gaps[1] < 1e5
    # about 2e2 sigma: the alpha^4 and alpha^5 terms, the muon and tau loops, and the hadronic and weak
    # terms close it, none computed here
    assert 150 < gaps[2] < 300


def test_the_second_coefficient_is_the_closed_form_checked_to_the_published_digits():
    assert petermann_sommerfield_a2() == pytest.approx(-0.328478965579193, abs=1e-12)


def test_zeta_of_three_is_the_series_value_with_its_stated_error():
    value, error_bound = zeta3()
    assert value == pytest.approx(1.2020569031595942, abs=1e-15)
    assert error_bound < 1e-18


def test_the_third_coefficient_is_the_printed_decimal_of_laporta_and_remiddi():
    x = ALPHA / math.pi
    assert qed_anomaly(ALPHA, 3) - qed_anomaly(ALPHA, 2) == pytest.approx(1.181241456 * x**3, rel=1e-12)


def test_orders_beyond_the_known_coefficients_are_refused_by_assumption_a17b_1():
    with pytest.raises(ValueError, match="A17b.1"):
        qed_anomaly(ALPHA, 4)
