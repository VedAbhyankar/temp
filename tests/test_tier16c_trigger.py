"""Tier 16c's trigger, in the vocabulary of Tiers 16b and 13b: an electron's spin in hydrogen precesses, in its
rest frame, under the magnetic field it sees, (v/c) x E. Joining 13b's boosts with 14c's spins in a plain sum
gives a spin-orbit splitting of the 2P doublet twice the measured one; nothing in that sum supplies the half
that Thomas precession takes away (A16c.2).
"""

import pytest

from engine.tier16b_fine_structure.fine_structure import dirac_splitting_cm
from engine.tier16c_thomas.spin_orbit import doublet_cm, residual_cm
from engine.tier16c_thomas.thomas import thomas_factor
from simulation.datasets.hydrogen_lines import NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM


def test_the_plain_sum_of_boosts_and_spins_doubles_the_measured_doublet():
    plain = doublet_cm(thomas=False)
    # The plain sum is the Dirac splitting's twin: 2 x (the measured doublet), up to the anomaly's 2.3e-3.
    assert plain / NIST_SPLITTING_CM == pytest.approx(2.0, rel=5e-3)
    assert abs(plain - NIST_SPLITTING_CM) > 1e4 * NIST_SPLITTING_SIGMA_CM


def test_the_thomas_half_brings_the_doublet_to_the_measured_one_at_leading_order():
    half = doublet_cm(thomas=True)
    assert half / NIST_SPLITTING_CM == pytest.approx(1.0, rel=5e-3)  # the anomaly's 2a_e is 2.3e-3
    assert half == pytest.approx(dirac_splitting_cm(), rel=5e-3)


def test_the_thomas_factor_at_low_speed_is_one_half_and_the_plain_rate_is_twice_it():
    assert thomas_factor(0.0) == pytest.approx(0.5, rel=1e-12)
    assert residual_cm(NIST_SPLITTING_CM, thomas=False) > 0.3  # the plain sum is off by a whole doublet
