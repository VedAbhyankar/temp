"""Tier 19's Saha ionisation of hydrogen in a stellar atmosphere, as the Balmer lines' trigger.

The trigger, in Tier 12's vocabulary: the Balmer lines are strongest near class A (about 10 000 K), and Boltzmann's
excitation alone keeps rising with T. Saha's ionisation takes neutral hydrogen away above that peak, so the share of
hydrogen atoms in n = 2, N_2 / N_total = (Boltzmann's n = 2 share) x (Saha's neutral fraction), must peak between
9000 and 11 000 K at the electron pressure P_e = 20 N/m² (illustrative, the explainer's label), where Boltzmann alone
does not peak. Saha (1920, 1921) and Payne (1925) are the sources of the equation and of the abundance.
"""

import math

import pytest

from physics.thermodynamics.units import BOLTZMANN
from physics.quantum.statistics.saha import (
    HYDROGEN_LEVEL_CUT,
    hydrogen_partition_function,
    level_cut_change,
    neutral_fraction,
    saha_factor,
)
from physics.stars.saha import (
    PAYNE_1925_LOG_A_R,
    balmer_n2_fraction,
    balmer_peak,
    boltzmann_n2_share,
)

P_E = 20.0  # N/m²: the electron pressure of the trigger, illustrative (labelled in the explainer)


def test_the_balmer_n2_share_peaks_between_9000_and_11000_K_at_the_trigger_pressure():
    temperature, share = balmer_peak(P_E, 8000.0, 11000.0, 10.0)
    assert 9000.0 <= temperature <= 11000.0
    assert share > balmer_n2_fraction(8000.0, P_E)
    assert share > balmer_n2_fraction(11000.0, P_E)


def test_boltzmann_alone_does_not_peak_in_the_window():
    temperatures = [9000.0 + 100.0 * i for i in range(21)]
    shares = [boltzmann_n2_share(t) for t in temperatures]
    assert all(b > a for a, b in zip(shares, shares[1:]))


def test_saha_s_neutral_fraction_falls_with_temperature_across_the_window():
    assert neutral_fraction(9000.0, P_E) > neutral_fraction(10000.0, P_E) > neutral_fraction(11000.0, P_E)
    assert 0.0 < neutral_fraction(11000.0, P_E) < 1.0


def test_the_n2_share_is_the_boltzmann_share_times_the_saha_neutral_fraction():
    for t in (8000.0, 9850.0, 11000.0):
        product = boltzmann_n2_share(t) * neutral_fraction(t, P_E)
        assert math.isclose(balmer_n2_fraction(t, P_E), product, rel_tol=1e-12)


def test_the_saha_factor_is_the_thermal_prefactor_times_the_boltzmann_factor():
    # (2 pi m_e k T / h^2)^(3/2) = 2.4147e21 T^(3/2) m^-3 (the standard constant); the factor is 2 g+ / U0 with g+ = 1
    t = 10000.0
    prefactor = 2.4147e21 * t**1.5
    chi = 13.5982887 * 1.602176634e-19
    expected = (2.0 / hydrogen_partition_function(t)) * prefactor * math.exp(-chi / (BOLTZMANN.value * t))
    assert math.isclose(saha_factor(t), expected, rel_tol=2e-4)


def test_the_partition_cut_is_at_ten_and_its_effect_is_bounded_by_a19_3():
    assert HYDROGEN_LEVEL_CUT == 10
    assert level_cut_change(9850.0) < 2e-3  # doubling the cut from 10 to 20 at the peak
    assert math.isclose(hydrogen_partition_function(9850.0), hydrogen_partition_function(9850.0, level_cut=10))
    assert level_cut_change(9850.0, level_cut=20) > 2e-3  # the cut at 20 is not negligible at 9850 K


def test_a19_3_refuses_a_temperature_where_the_cut_is_not_negligible():
    with pytest.raises(ValueError, match="A19.3"):
        hydrogen_partition_function(12000.0)


def test_the_peak_moves_up_with_the_electron_pressure():
    peaks = [balmer_peak(p, 4000.0, 11000.0, 10.0)[0] for p in (10.0, 20.0, 50.0)]
    assert peaks[0] < peaks[1] < peaks[2]
    assert 9000.0 <= peaks[1] <= 11000.0


def test_payne_1925_printed_hydrogen_and_silicon_values_are_recorded_as_printed():
    # Payne (1925), Table XXVIII, p. 184: the logarithm of the relative abundance a_r, as printed.
    assert PAYNE_1925_LOG_A_R["H"] == 11.0
    assert PAYNE_1925_LOG_A_R["Si"] == 4.8
    assert PAYNE_1925_LOG_A_R["He"] == 8.3


def test_an_electron_pressure_that_is_not_positive_is_refused():
    with pytest.raises(ValueError):
        neutral_fraction(10000.0, 0.0)


def test_a_largest_share_at_the_scan_s_end_is_refused_as_no_peak():
    # At P_e = 200 N/m² the peak lies near 11 230 K, above the scan's end of 11 000 K (and above A19.3's limit).
    with pytest.raises(ValueError, match="scan's end"):
        balmer_peak(200.0, 4000.0, 11000.0, 10.0)


def test_the_peak_at_two_and_twenty_newtons_per_square_metre():
    assert balmer_peak(2.0, 4000.0, 11000.0, 10.0)[0] == pytest.approx(8790.0, abs=10.0)
    assert balmer_peak(20.0, 4000.0, 11000.0, 10.0)[0] == pytest.approx(9870.0, abs=10.0)
