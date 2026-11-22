"""Tier 18c's recombination, as Tier 19's Saha equation applied to the expanding universe.

The trigger, in Tier 19's vocabulary: Saha's equation (S) in equilibrium, applied to hydrogen at the photon temperature
T = T0 (1 + z), puts half the hydrogen ionised (x_e = 1/2) at a redshift well above the one Planck measures: z_* near
1090, to read from Table 2 (not yet read, so no figure is recorded for it). The Lyman-alpha photons re-excite the atoms,
and the equilibrium has no term for that: the excess is the breakdown this slice shows.
"""

import math

import pytest

from physics.quantum.statistics.saha import PROTON_MASS, saha_factor
from physics.cosmology.recombination.recombination import (
    OMEGA_B_H2,
    T0_FIRAS,
    Y_P,
    critical_density_per_h2,
    free_electron_fraction,
    half_ionised_range,
    hydrogen_density,
    redshift_half_ionised,
)


def test_saha_puts_half_ionisation_well_above_the_planck_redshift_at_planck_inputs():
    lo, hi = redshift_half_ionised(OMEGA_B_H2[0], T0_FIRAS[0], 1.0 - Y_P[0])
    assert lo > 1200.0  # Planck's z_* is near 1090 (to read); Saha's half-ionisation lies well above it
    assert hi - lo < 1e-9


def test_the_quadratic_form_x_equals_2_over_one_plus_root_of_one_plus_four_over_a_solves_saha():
    z = 1100.0
    x = free_electron_fraction(z, OMEGA_B_H2[0], T0_FIRAS[0], 1.0 - Y_P[0])
    a = saha_factor(T0_FIRAS[0] * (1.0 + z)) / hydrogen_density(z, OMEGA_B_H2[0], 1.0 - Y_P[0])
    assert math.isclose(x * x / (1.0 - x), a, rel_tol=1e-12)
    assert 0.0 < x < 1.0


def test_a18_3_refuses_a_hydrogen_fraction_outside_zero_one():
    with pytest.raises(ValueError, match="A18.3"):
        hydrogen_density(1000.0, OMEGA_B_H2[0], 1.2)
    with pytest.raises(ValueError, match="A18.3"):
        hydrogen_density(1000.0, OMEGA_B_H2[0], 0.0)


def test_a18_4_refuses_a_bracket_with_no_half_ionisation():
    with pytest.raises(ValueError, match="A18.4"):
        redshift_half_ionised(OMEGA_B_H2[0], 0.5, 1.0 - Y_P[0])  # a 0.5 K photon gas: never ionised in the bracket


def test_the_half_ionisation_range_is_the_corner_union_and_contains_the_centre():
    lo, hi = half_ionised_range()
    centre_lo, centre_hi = redshift_half_ionised(OMEGA_B_H2[0], T0_FIRAS[0], 1.0 - Y_P[0])
    assert lo < centre_lo <= centre_hi < hi
    assert hi - lo < 10.0  # the 3 sigma box of the three inputs moves z_half by a few units, not tens


def test_the_critical_density_per_h2_is_the_textbook_value():
    # rho_c = 1.87834e-26 h^2 kg/m^3 (PDG 2024, from CODATA 2018 G): the constant is computed here from G and the megaparsec
    assert math.isclose(critical_density_per_h2(), 1.87834e-26, rel_tol=1e-4)


def test_the_proton_mass_used_is_the_tier_14d_value():
    assert math.isclose(PROTON_MASS, 1.67262192369e-27, rel_tol=1e-12)


def test_the_monotone_corners_bound_a_grid_of_the_box():
    lo, hi = half_ionised_range()
    steps = (-1.0, 0.0, 1.0)
    for ds in steps:
        for dt in steps:
            for dy in steps:
                omega = OMEGA_B_H2[0] + ds * 3.0 * OMEGA_B_H2[1]
                t0 = T0_FIRAS[0] + dt * 3.0 * T0_FIRAS[1]
                y_p = Y_P[0] + dy * 3.0 * Y_P[1]
                z_lo, z_hi = redshift_half_ionised(omega, t0, 1.0 - y_p)
                assert lo <= z_lo and z_hi <= hi


def test_a18_5_refuses_a_corner_union_that_misses_the_centre():
    from physics.cosmology.recombination.recombination import corner_union

    with pytest.raises(ValueError, match="A18.5"):
        corner_union([1370.0, 1371.0], [1372.0, 1373.0], (1369.0, 1369.0))
