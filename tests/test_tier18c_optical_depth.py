"""Tier 18c's optical depth to Thomson scattering: last scattering where tau = 1, a labelled estimate (A18.6).

The trigger, in Tier 19's vocabulary: Saha's x_e (Tier 18c) with Thomson scattering gives tau = 1 at z near 1291, against
Planck's z_* = 1089.92 +- 0.25 (Table 2): Saha's last scattering is earlier than the measured one, as its half-ionisation
is (test_tier18c_recombination.py). The visibility peak and the threshold tau = 1 are different definitions; both are
set against z_* in the presets.
"""

import math

import pytest

from physics.cosmology.recombination.optical_depth import (
    cosmic_time,
    hubble_rate,
    last_scattering_range,
    optical_depth,
    redshift_tau_one,
)
from physics.cosmology.recombination.recombination import OMEGA_B_H2, T0_FIRAS, Y_P

GYR = 3.15576e16  # s


def test_saha_puts_tau_one_well_above_planck_z_star_at_planck_inputs():
    lo, hi = redshift_tau_one(OMEGA_B_H2[0], T0_FIRAS[0], 1.0 - Y_P[0])
    assert lo > 1200.0  # Planck's z_* is 1089.92 +- 0.25 (to be compared in the presets)
    assert hi - lo < 1e-6


def test_the_range_over_the_box_contains_the_centre_and_is_a_few_units_wide():
    lo, hi, error = last_scattering_range()
    centre_lo, _ = redshift_tau_one(OMEGA_B_H2[0], T0_FIRAS[0], 1.0 - Y_P[0])
    assert lo < centre_lo < hi
    assert hi - lo < 10.0
    assert error < 1e-4  # Richardson's quadrature error at the centre, in tau


def test_the_optical_depth_rises_with_redshift_and_is_tiny_at_recombination_heights_before_ionisation():
    values = [optical_depth(z) for z in (600.0, 1100.0, 1291.0, 1400.0)]
    assert all(b > a for a, b in zip(values, values[1:]))
    assert values[0] < 1e-9


def test_the_cosmic_time_at_redshift_zero_is_planck_age_within_a_percent():
    assert math.isclose(cosmic_time(0.0) / GYR, 13.795, rel_tol=1e-2)


def test_a18_6_refuses_a_bracket_without_tau_one_and_an_open_lambda():
    # a cold gas (T0 = 1 K) is neutral at every redshift in the bracket: x_e never reaches the tau = 1 threshold
    with pytest.raises(ValueError, match="A18.6"):
        redshift_tau_one(OMEGA_B_H2[0], 1.0, 1.0 - Y_P[0])
    with pytest.raises(ValueError, match="A18.6"):
        hubble_rate(1.0, 1.0, omega_m=1.2)  # Omega_Lambda below zero: not the flat family


def test_tau_falls_as_h0_and_omega_m_rise_so_two_corners_bound_the_range():  # A18.6
    from physics.cosmology.recombination.optical_depth import H0_KM_PER_S_PER_MPC, OMEGA_M

    z = 1291.0
    centre = optical_depth(z)
    assert optical_depth(z, h0_km=H0_KM_PER_S_PER_MPC + 1.62) < centre < optical_depth(z, h0_km=H0_KM_PER_S_PER_MPC - 1.62)
    assert optical_depth(z, omega_m=OMEGA_M + 0.0219) < centre < optical_depth(z, omega_m=OMEGA_M - 0.0219)
