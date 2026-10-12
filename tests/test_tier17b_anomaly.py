"""Tier 17b's trigger: the electron's magnetic moment, in the vocabulary of Tiers 11c and 13b.

A spinning charge carries a magnetic moment mu = g (q / 2m) S, and the electron's g is
what the Dirac equation of the relativistic electron (Tier 13b's speeds, at any v below c)
fixes as 2, taken here as given. The anomaly a = (g - 2)/2 is then zero. The field the
electron makes as it moves (Tier 11c's fields that move) is what the measurement sees.

Measured: a_e = 0.001 159 652 180 59 (13), Fan, Myers, Sukra and Gabrielse, Phys. Rev. Lett.
130, 071801 (2023), doi:10.1103/PhysRevLett.130.071801; arXiv:2209.13084, its eq. (6), read
as g/2 = 1.001 159 652 180 59 (13) [0.13 ppt]. The (13) is 1.3e-13 in a_e.

Schwinger (1948) gave the one-loop term alpha/2 pi; alpha is CODATA 2018's
alpha^-1 = 137.035 999 084 (21), Tiesinga et al., Rev. Mod. Phys. 93, 025010 (2021).
"""

import math

import pytest

from engine.tier17b_qed.anomaly import DIRAC_ANOMALY, qed_anomaly
from engine.tier17b_qed.constants import ALPHA

MEASURED = 0.00115965218059
MEASURED_SIGMA = 1.3e-13


def gap_in_sigma(prediction):
    return abs(MEASURED - prediction) / MEASURED_SIGMA


def test_dirac_gives_no_anomaly_and_the_measurement_lies_far_outside_it():
    assert DIRAC_ANOMALY == 0.0
    # about 8.9e9 sigma: Dirac's g = 2 disagrees with the measurement far beyond 5 sigma
    assert gap_in_sigma(DIRAC_ANOMALY) > 1e9


def test_schwinger_one_loop_agrees_with_the_measurement_to_about_0_15_percent():
    schwinger = qed_anomaly(ALPHA, 1)
    assert schwinger == pytest.approx(ALPHA / (2 * math.pi), rel=1e-15)
    relative = abs(schwinger - MEASURED) / MEASURED
    assert 0.0014 < relative < 0.0016


def test_schwinger_one_loop_is_still_outside_the_measured_sigma():
    # about 1.35e7 sigma: the remaining gap is the higher orders, which the one-loop term omits
    assert 1.0e7 < gap_in_sigma(qed_anomaly(ALPHA, 1)) < 1.7e7


def test_each_order_closes_the_gap_but_order_alpha_cubed_still_disagrees():
    gaps = [gap_in_sigma(qed_anomaly(ALPHA, n)) for n in (1, 2, 3)]
    assert gaps[0] > gaps[1] > gaps[2]
    assert 1.0e5 < gaps[1] < 1.3e5
    # about 4e2 sigma: the alpha^4 and alpha^5 terms, and the hadronic and weak ones, close it
    assert 300 < gaps[2] < 500


def test_the_second_and_third_coefficients_are_petermann_sommerfield_and_laporta_remiddi():
    x = ALPHA / math.pi
    assert qed_anomaly(ALPHA, 2) - qed_anomaly(ALPHA, 1) == pytest.approx(-0.328478965579 * x**2, rel=1e-10)
    assert qed_anomaly(ALPHA, 3) - qed_anomaly(ALPHA, 2) == pytest.approx(1.181241456 * x**3, rel=1e-9)


def test_orders_beyond_the_known_coefficients_are_refused_by_assumption_a17b_1():
    with pytest.raises(ValueError, match="A17b.1"):
        qed_anomaly(ALPHA, 4)
