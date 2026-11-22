"""Tier 18a - the expansion's history, fitted to the distances, with the Hubble tension stated.

The trigger, in Tier 5's vocabulary: Newton's gravity pulls every body toward every other, and a
universe of matter alone must slow its own expansion. A static Newtonian universe has no expansion at
all, so it has no redshift and no distance-redshift law. Hubble's line, v = H0 d, holds for nearby
galaxies; at z = 0.5 and 1.0 the type Ia supernovae lie fainter than a decelerating matter-only
(Einstein-de Sitter) universe predicts only in the sense that flat LambdaCDM with Omega_m = 0.315 puts
them farther away, so their distance moduli differ by about +0.39 mag at z = 0.5.

Sources: Planck 2018 (Aghanim et al., A&A 641, A6 (2020), DOI 10.1051/0004-6361/201833910): H0 = 67.4 +- 0.5
km/s/Mpc, Omega_m = 0.315 +- 0.007 (abstract), age 13.787 +- 0.020 Gyr (Table 2). SH0ES (Riess et al.,
ApJL 934, L7 (2022), DOI 10.3847/2041-8213/ac5c5b): H0 = 73.04 +- 1.04 km/s/Mpc.
"""

import math

from physics.cosmology.expansion.friedmann import (
    age,
    deceleration_parameter,
    distance_modulus,
    hubble,
    luminosity_distance,
)

PLANCK_H0, PLANCK_H0_SIGMA = 67.4, 0.5
PLANCK_OM, PLANCK_OM_SIGMA = 0.315, 0.007
PLANCK_OR = 9.1e-5  # radiation: photons and three massless neutrinos, Omega_r h^2 = 4.15e-5 at h = 0.674
SHOES_H0, SHOES_H0_SIGMA = 73.04, 1.04


def test_matter_alone_decelerates_the_expansion_at_one_half():
    # Newton's pull from the matter alone: q = Omega_m / 2 - Omega_Lambda = 1/2 for Omega_m = 1
    assert math.isclose(deceleration_parameter(Om=1.0, OL=0.0), 0.5, rel_tol=0, abs_tol=1e-12)


def test_flat_lcdm_and_einstein_de_sitter_distances_differ_at_z_half_and_one():
    for z, expected in ((0.5, 0.3875), (1.0, 0.5787)):
        eds = distance_modulus(z, H0=PLANCK_H0, Om=1.0, OL=0.0)
        lcdm = distance_modulus(z, H0=PLANCK_H0, Om=PLANCK_OM)
        assert math.isclose(lcdm - eds, expected, abs_tol=0.005), (z, lcdm - eds)


def test_the_einstein_de_sitter_luminosity_distance_has_its_closed_form():
    # d_L = (1+z) (2c/H0) (1 - 1/sqrt(1+z)) for Omega_m = 1
    z = 0.5
    closed = (1 + z) * 2 * (1 - 1 / math.sqrt(1 + z)) * 299792.458 / PLANCK_H0
    assert math.isclose(luminosity_distance(z, H0=PLANCK_H0, Om=1.0, OL=0.0), closed, rel_tol=1e-8)


def test_hubble_rate_at_z_zero_is_h0_and_grows_with_redshift():
    assert math.isclose(hubble(0.0, H0=PLANCK_H0, Om=PLANCK_OM), PLANCK_H0, rel_tol=1e-12)
    assert hubble(1.0, H0=PLANCK_H0, Om=PLANCK_OM) > hubble(0.5, H0=PLANCK_H0, Om=PLANCK_OM)


def test_the_age_for_planck_parameters_is_13_8_gyr_within_its_propagated_range():
    t0 = age(H0=PLANCK_H0, Om=PLANCK_OM, Or=PLANCK_OR)
    assert 13.6 <= t0 <= 14.0, t0
    assert abs(t0 - 13.787) < 0.25


def test_the_hubble_tension_is_about_four_point_nine_sigma():
    tension = (SHOES_H0 - PLANCK_H0) / math.sqrt(SHOES_H0_SIGMA**2 + PLANCK_H0_SIGMA**2)
    assert round(tension, 1) == 4.9, tension


def test_the_empty_universe_is_milnes_open_space_with_d_l_as_z_one_plus_half_z():
    # Omega_m = 0 = Omega_Lambda: Omega_k = 1, E(z) = 1 + z, and the open space's transverse distance is
    # (c/H0) sinh(ln(1+z)), so d_L = (c/H0) z (1 + z/2) (Milne; open is Omega_k > 0 by A18.1).
    z = 0.5
    expected = z * (1 + z / 2) * 299792.458 / 70.0
    assert math.isclose(luminosity_distance(z, H0=70.0, Om=0.0, OL=0.0), expected, rel_tol=1e-8)
