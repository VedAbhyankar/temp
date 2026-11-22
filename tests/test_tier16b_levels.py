"""Tier 16b: Dirac's levels of hydrogen, their expansion to order alpha^4, the n = 2 doublet and the
Lamb shift as the residual. Derivation: physics/quantum/fine_structure/dirac.py and fine_structure.py.
"""

import inspect
import math

import pytest

from physics.quantum.fine_structure.constants import ALPHA, ELECTRON_ANOMALY
from simulation.datasets.hydrogen_lines import (
    LAMB_SHIFT_MHZ,
    LAMB_SHIFT_SIGMA_MHZ,
    LEVEL_2P12_CM,
    LEVEL_2S12_CM,
    NIST_SPLITTING_CM,
    NIST_SPLITTING_SIGMA_CM,
)
from physics.quantum.fine_structure.dirac import (
    energy_above_rest,
    expansion_above_rest,
    splitting_3_2_minus_1_2,
)
from physics.quantum.fine_structure.fine_structure import (
    anomaly_splitting_cm,
    cm_to_mhz,
    dirac_splitting_cm,
    lamb_residual_mhz,
    recoil_scale_cm,
    qed_scale_cm,
    reduced_mass_rest_cm,
    residual_after_anomaly_cm,
    residual_after_anomaly_sigma,
    splitting_residual_cm,
    splitting_residual_sigma,
)

# m c^2 / h c in cm^-1 with the reduced mass, and with the bare electron mass for the closed forms.
MC2_E = 2.0 * 10973731.568160 / ALPHA**2 * 0.01  # cm^-1, electron (infinite proton)


def test_the_expansion_to_order_alpha_four_gives_m_c_squared_alpha_four_over_thirty_two():
    # The n = 2 doublet at order alpha^4: (mc^2 alpha^4 / 2n^3)(3/(4n) - ...) difference, n = 2,
    # j = 3/2 minus j = 1/2 gives mc^2 alpha^4 / 32 (module docstring).
    expansion = expansion_above_rest(2, 1.5, MC2_E) - expansion_above_rest(2, 0.5, MC2_E)
    # The two levels are each about 2e4 cm^-1; their difference cancels to 0.365, so 1e-8 relative.
    assert math.isclose(expansion, MC2_E * ALPHA**4 / 32.0, rel_tol=1e-8)


def test_exact_dirac_agrees_with_the_alpha_four_expansion_within_alpha_squared():
    # The next term of the expansion is of relative order alpha^2, so the difference between the
    # exact splitting and the alpha^4 expansion is at most alpha^2 of the splitting.
    for n in (2, 3):
        exact = splitting_3_2_minus_1_2(MC2_E, n=n)
        expansion = expansion_above_rest(n, 1.5, MC2_E) - expansion_above_rest(n, 0.5, MC2_E)
        assert abs(exact - expansion) <= ALPHA**2 * abs(expansion), f"n = {n}"


def test_the_ground_state_is_minus_half_alpha_squared_mc_squared():
    # E_1 - mc^2 = -(alpha^2 / 2) mc^2 at leading order; the next term is of relative size alpha^2 / 4.
    level = energy_above_rest(1, 0.5, MC2_E)
    assert math.isclose(level, -MC2_E * ALPHA**2 / 2.0, rel_tol=ALPHA**2)


def test_two_s_and_two_p_one_half_are_one_dirac_level():
    # A16b.2: the function takes n and j alone; the orbital number is not an argument.
    assert set(inspect.signature(energy_above_rest).parameters) == {"n", "j", "mc2_cm", "alpha"}
    # Their measured shift is the residual the lamb_residual_mhz carries: the Dirac part is zero.
    assert lamb_residual_mhz(LAMB_SHIFT_MHZ) == pytest.approx(LAMB_SHIFT_MHZ, abs=1e-9)


def test_the_doublet_splits_by_a_positive_amount_with_2p32_above_2p12():
    assert splitting_3_2_minus_1_2(reduced_mass_rest_cm(), n=2) > 0.0
    assert 0.3650 < dirac_splitting_cm() < 0.3653  # cm^-1, the reduced-mass Dirac value


def test_the_residual_after_the_anomaly_lies_within_the_recoil_and_qed_scales():
    # A16b.1 and A16b.3: recoil (m/M)^2 alpha^4 m c^2 = 3.46e-6 cm^-1 and alpha^7 m c^2 / 8 = 5.7e-7 cm^-1.
    assert 3.4e-6 < recoil_scale_cm() < 3.5e-6
    assert 5.6e-7 < qed_scale_cm() < 5.8e-7
    assert abs(residual_after_anomaly_cm(NIST_SPLITTING_CM)) < recoil_scale_cm() + qed_scale_cm()


@pytest.mark.xfail(
    strict=True,
    reason="Dirac's reduced-mass splitting alone is 1692 sigma below NIST's 0.3658881(5) cm^-1 (-25.36 MHz): "
    "the electron's anomaly (A16b.3) is not in Dirac's levels; the number is pinned below",
)
def test_the_n_equals_two_splitting_agrees_with_nist_within_three_sigma():
    assert abs(splitting_residual_sigma(NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM)) <= 3.0


def test_the_splitting_residual_in_nist_sigmas_is_pinned_at_its_measured_value():
    # Dirac minus NIST: -8.4596e-4 cm^-1 = -25.361 MHz, in NIST's 5e-7 cm^-1 about -1692.
    assert splitting_residual_cm(NIST_SPLITTING_CM) == pytest.approx(-8.4596e-4, abs=1e-8)
    assert cm_to_mhz(splitting_residual_cm(NIST_SPLITTING_CM)) == pytest.approx(-25.361, abs=1e-3)
    assert -1700 < splitting_residual_sigma(NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM) < -1680
    assert NIST_SPLITTING_CM == pytest.approx(0.3658881, abs=1e-9)  # the float of 82259.2850014 - 82258.9191133


def test_the_anomaly_is_two_a_e_of_the_spin_orbit_splitting():
    # A16b.3: g_s - 1 = 1 + 2 a_e on the spin-orbit term, which is the whole order-alpha^4 splitting at l = 1.
    mu_over_m = reduced_mass_rest_cm() / MC2_E
    leading = reduced_mass_rest_cm() * ALPHA**4 / 32.0
    assert anomaly_splitting_cm() == pytest.approx(2 * ELECTRON_ANOMALY * mu_over_m**2 * leading, rel=1e-12)
    assert cm_to_mhz(anomaly_splitting_cm()) == pytest.approx(25.353, abs=1e-3)


def test_dirac_with_the_anomaly_agrees_with_nist_within_one_sigma():
    # The budget: -25.361 MHz less the anomaly's 25.353 MHz leaves -7.9 kHz, -0.53 sigma (sigma 15 kHz).
    assert cm_to_mhz(residual_after_anomaly_cm(NIST_SPLITTING_CM)) == pytest.approx(-0.0079, abs=2e-4)
    assert abs(residual_after_anomaly_sigma(NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM)) < 1.0


def test_the_lamb_residual_is_the_measured_shift_in_mhz_and_cm():
    assert lamb_residual_mhz(LAMB_SHIFT_MHZ) == pytest.approx(1057.845, abs=1e-9)
    cm = lamb_residual_mhz(LAMB_SHIFT_MHZ) / 29979.2458  # MHz to cm^-1, c exact
    assert 0.0352 < cm < 0.0353


def test_the_lamb_shift_agrees_with_the_asd_levels():
    # The ASD's 2S1/2 - 2P1/2, 0.0352859821 cm^-1 with 3e-7 cm^-1 (9 kHz), against 1057.845(9) MHz.

    asd_mhz = cm_to_mhz(LEVEL_2S12_CM - LEVEL_2P12_CM)
    assert abs(asd_mhz - LAMB_SHIFT_MHZ) < 3 * math.hypot(LAMB_SHIFT_SIGMA_MHZ, 0.009)
