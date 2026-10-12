"""Tier 17b's Klein-Nishina cross-section for Compton scattering, in Tier 11c's vocabulary
(a photon is a field that moves at c) and Tier 13b's (the electron's energy in m_e c^2).

Klein and Nishina (1929), Z. Phys. 52, 853, doi:10.1007/BF01366453. With k = E / m_e c^2,
sigma / sigma_T = 1 - 2k + (26/5) k^2 + ... at low energy, and sigma tends to
pi r_e^2 (ln 2k + 1/2) / k at high energy. The Thomson value is sigma_T = 8 pi r_e^2 / 3.
"""

import math

import pytest

from engine.tier17b_qed.constants import (
    CLASSICAL_ELECTRON_RADIUS_FM,
    ELECTRON_REST_ENERGY_MEV,
)
from engine.tier17b_qed.klein_nishina import klein_nishina_cross_section, thomson_cross_section


def ratio_to_thomson(photon_energy_mev):
    return klein_nishina_cross_section(photon_energy_mev) / thomson_cross_section()


def test_the_thomson_limit_is_reached_at_low_energy_to_1e_minus_12():
    # 1e-13 m_e c^2: the first correction is -2k = -2e-13, inside the 1e-12 bound
    assert abs(ratio_to_thomson(1e-13 * ELECTRON_REST_ENERGY_MEV) - 1) < 1e-12


def test_the_first_two_terms_of_the_low_energy_series_are_minus_two_k_and_26_over_5_k_squared():
    k = 1e-6
    residual = ratio_to_thomson(k * ELECTRON_REST_ENERGY_MEV) - 1 + 2 * k
    assert residual / k**2 == pytest.approx(26 / 5, rel=1e-3)


def test_the_high_energy_limit_is_the_logarithmic_form():
    k = 1e4
    r_e_squared = thomson_cross_section() * 3 / (8 * math.pi)
    sigma_over_re2 = klein_nishina_cross_section(k * ELECTRON_REST_ENERGY_MEV) / r_e_squared
    assert sigma_over_re2 == pytest.approx(math.pi * (math.log(2 * k) + 0.5) / k, rel=2e-3)


def test_the_cross_section_falls_as_the_photon_energy_rises():
    energies = [1e-3, 1e-1, 1.0, 10.0, 1e3]
    values = [klein_nishina_cross_section(e) for e in energies]
    assert all(a > b for a, b in zip(values, values[1:]))


def test_the_classical_electron_radius_is_the_codata_2022_value():
    assert CLASSICAL_ELECTRON_RADIUS_FM == pytest.approx(2.8179403205, rel=1e-9)


def test_the_thomson_cross_section_is_8_pi_r_e_squared_over_3_in_square_metres():
    # 8 pi r_e^2 / 3 with r_e in metres: 6.6524587e-29 m^2
    assert thomson_cross_section() == pytest.approx(6.6524587e-29, rel=1e-7)
