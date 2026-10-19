"""Tier 17d.2's trigger: can a neutrino change its flavour in flight?

In Tier 17d's vocabulary the standard model counts three light neutrinos, each massless (fermions.py: NEUTRINO_MASS = 0).
A massless state has no phase of its own, so a flavour superposition has the same flavour content at every distance:
the vacuum probability of a flavour change is zero for every L/E. The Daya Bay far hall, however, sees the electron
antineutrino flux drop: R = 0.940 ± 0.011 (stat) ± 0.004 (syst), the observed to expected ratio (Daya Bay, PRL 108,
171803 (2012), arXiv:1203.1669, abstract read), a disappearance of 0.060 with σ = 0.0117 (5.1σ). The massless model
predicts none, a disagreement beyond 5σ. The two-mass-state model of oscillation.py (A17d.8) predicts a disappearance
through sin²2θ sin²(1.267 Δm² L/E).

The test checks that the massless count gives no flavour change, that the measured disappearance lies beyond 5σ of it,
and that the two-mass-state form gives a flavour change for a non-zero Δm² (its value is not fixed here: see the notes).
"""

import cmath
import math

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier17d_standard_model import oscillation

DAYA_BAY_R = oscillation.DAYA_BAY_FAR_HALL_RATIO.value  # the abstract's record
DAYA_BAY_R_SIGMA = oscillation.DAYA_BAY_FAR_HALL_RATIO_SIGMA.value  # stat and syst in quadrature (A0.40)


def test_a_massless_neutrino_does_not_change_flavour_in_flight():  # A17d.8 (the massless limit)
    for length_km, energy_gev in ((1.65, 0.004), (1.0e3, 1.0), (1.0e-3, 10.0)):
        assert oscillation.two_flavour_probability(
            decimal("0.092", DIMENSIONLESS), decimal("0", DIMENSIONLESS), decimal(str(length_km), DIMENSIONLESS),
            decimal(str(energy_gev), DIMENSIONLESS),
        ).value == 0.0


def test_the_observed_far_hall_disappearance_lies_beyond_five_sigma_of_the_massless_count():
    disappearance = 1.0 - DAYA_BAY_R
    sigma = DAYA_BAY_R_SIGMA
    assert abs(disappearance - 0.0) / sigma > 5.0  # the massless prediction is zero: 5.1 sigma


def test_a_non_zero_mass_difference_gives_a_flavour_change_in_flight():  # A17d.8
    p = oscillation.two_flavour_probability(
        decimal("0.092", DIMENSIONLESS), decimal("2.5e-3", DIMENSIONLESS), decimal("1.65", DIMENSIONLESS),
        decimal("0.004", DIMENSIONLESS),
    )
    assert 0.0 < p.value < 0.092  # the amplitude sin²2θ is the ceiling, reached at the half-period


def test_the_phase_constant_is_1_267_from_hbar_and_c_and_not_written_in():  # A17d.8
    k = oscillation.phase_constant().value
    assert abs(k - 1.267) / 1.267 < 1e-3  # the literature's 1.267 is this value to four figures
    assert k == pytest.approx(1.2669326790, rel=1e-9)
    assert oscillation.phase_constant().radius / k < 1e-12  # the exact SI values give a constant with no width


def test_the_closed_form_is_the_direct_superposition_of_the_two_mass_states():  # A17d.8
    """The amplitude A = Σ U_ai U_bi exp(-i phase_i) built from the two mass states, with the phases of A17d.8 in
    complex arithmetic, has |A|² equal to sin²2θ sin²Δ at every L/E tested: the derivation's algebra, checked."""
    sin2_2theta = 0.092
    theta = 0.5 * math.asin(math.sqrt(sin2_2theta))
    for dm2_ev2, length_km, energy_gev in ((2.5e-3, 1.65, 0.004), (7.5e-5, 300.0, 1.0), (2.5e-3, 1000.0, 0.5)):
        phases = (0.0, dm2_ev2 * length_km * 1e3 / (2.0 * energy_gev * 1e9 * oscillation.HBAR_C_EV_M))
        u = ((math.cos(theta), math.sin(theta)), (-math.sin(theta), math.cos(theta)))
        amplitude = sum(u[0][i] * u[1][i] * cmath.exp(-1j * phases[i]) for i in range(2))
        closed = oscillation.two_flavour_probability(
            decimal(str(sin2_2theta), DIMENSIONLESS), decimal(str(dm2_ev2), DIMENSIONLESS),
            decimal(str(length_km), DIMENSIONLESS), decimal(str(energy_gev), DIMENSIONLESS),
        ).value
        assert abs(abs(amplitude) ** 2 - closed) < 1e-12


def test_the_daya_bay_figure_is_the_abstracts_with_its_quadrature_sigma():  # A17d.10
    assert oscillation.DAYA_BAY_SIN2_2THETA13.value == pytest.approx(0.092, rel=1e-12)
    assert oscillation.DAYA_BAY_SIN2_2THETA13_SIGMA.value == pytest.approx(math.sqrt(0.016 ** 2 + 0.005 ** 2), rel=1e-12)
    assert oscillation.DAYA_BAY_FAR_HALL_RATIO.value == pytest.approx(0.940, rel=1e-12)


def test_the_far_hall_survival_is_bracketed_by_its_ranges_and_near_0_91_at_the_atmospheric_splitting():  # A17d.9
    s = oscillation.daya_bay_far_hall_survival(decimal("2.5e-3", DIMENSIONLESS))
    assert s.lower < s.value < s.upper
    assert 0.90 < s.value < 0.93  # at Δm² = 2.5e-3 eV² (illustrative, to read): P_ee = 0.914 at the point (L, E)


def test_the_survival_at_the_far_hall_is_monotone_in_the_mass_splitting_over_the_band():  # A17d.9
    values = [oscillation.daya_bay_far_hall_survival(decimal(x, DIMENSIONLESS)).value
              for x in ("2.0e-3", "2.4e-3", "2.5e-3", "2.6e-3", "3.0e-3")]
    assert values == sorted(values, reverse=True)  # the phase rises with Δm² through the first half-period
