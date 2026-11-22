"""Tier 14e.3: the Sun's proton-proton chain (Gamow 1928; Bethe 1939; Adelberger et al. 2011).

Tier 14e gives a tunnelling rate for one nucleus. It cannot say whether the Sun's centre burns hydrogen fast enough to
shine at L = 3.828 x 10^26 W: a rate for one pair of protons is not an energy per second for a star. This file states
the facts the slice must hold: the Gamow peak of the pp reaction at the centre, the reactivity as an integral over
the peak with its quadrature checked, the net energy of the chain from the atomic masses, and the luminosity that an
n = 3 polytrope's centre gives, which falls short of the Sun's.
"""

import pytest

from physics.quantum.nuclei import solar


def test_the_gamow_peak_of_the_pp_reaction_at_the_standard_centre_is_near_six_kev():
    # Bahcall, Pinsonneault and Basu (2001), Table 5 row "Standard": T_c = 15.696 MK
    e_g = solar.gamow_energy_kev(1, 1, mu_c2_mev=solar.PROTON_MEV / 2.0)
    e0 = solar.gamow_peak_kev(e_g, solar.kt_kev(15.696e6))
    assert e_g == pytest.approx(493.1, rel=1e-3)
    assert e0 == pytest.approx(6.09, rel=1e-2)


def test_the_reactivity_is_the_gamow_integral_and_its_quadrature_is_converged():
    result = solar.reactivity_cm3_per_s(15.696e6, with_error=True)
    assert result.value > 0.0
    assert result.error / result.value < 1e-6  # Richardson's estimate of the Simpson sum over N and 2N intervals (A14e.6)


def test_the_net_energy_of_the_chain_comes_from_the_atomic_masses():
    assert solar.net_energy_mev() == pytest.approx(26.731, abs=1e-3)


def test_the_eddington_centre_shines_below_the_sun_and_the_disagreement_is_a_statement():
    model = solar.polytrope_luminosity_w(mu=0.6135)
    assert model.value < 3.828e26  # the centre at 1.2026e7 K burns too slowly for the Sun's output
    assert model.value > 0.0


def test_the_first_omitted_s_factor_term_moves_the_centre_reactivity_by_seven_tenths_per_cent():  # A14e.6
    assert solar.quadratic_model_error(15.696e6) == pytest.approx(0.00688, abs=1e-4)


def test_a_nonpositive_temperature_is_refused():  # A14e.6
    with pytest.raises(ValueError, match="A14e.6"):
        solar.reactivity_cm3_per_s(-1.0)


def test_a_centre_hot_enough_for_a_peak_above_thirty_kev_is_refused():  # A14e.6: the linear S-factor's domain
    with pytest.raises(ValueError, match="A14e.6"):
        solar.reactivity_cm3_per_s(1.0e9)


def test_the_luminosity_constraint_gives_the_pp_flux_range_of_the_photon_power():  # A14e.7
    low, high = solar.pp_neutrino_flux_range(3.828e26)
    assert low == pytest.approx(6.357e10, rel=1e-3)  # cm^-2 s^-1: two neutrinos per 26.731 MeV of photons
    assert high == pytest.approx(6.564e10, rel=1e-3)  # with each neutrino taking the endpoint 0.4202 MeV
    assert solar.NEUTRINO_ENDPOINT_MEV == pytest.approx(0.42025, abs=1e-4)
