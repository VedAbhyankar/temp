"""Tier 18a's measured figures, read back from simulation/datasets/cosmology.py, and the exact megaparsec.

The Hubble tension is computed from the records, the age is set beside the engine's t0, and the megaparsec
is checked against the IAU's definitions (IAU 2012 B2, IAU 2015 B2; Prsa et al., arXiv:1605.09788).
"""

import math

from physics.cosmology.expansion.friedmann import age
from physics.cosmology.expansion.units import ASTRONOMICAL_UNIT_M, MEGAPARSEC_M, PARSEC_M
from simulation.datasets.cosmology import GIGAYEAR, KM_PER_S_PER_MPC, PLANCK_AGE, PLANCK_H0, PLANCK_OMEGA_M, SHOES_H0


def test_the_astronomical_unit_and_the_parsec_are_the_iau_definitions():
    assert ASTRONOMICAL_UNIT_M == 149597870700.0
    assert math.isclose(PARSEC_M, 648000.0 / math.pi * ASTRONOMICAL_UNIT_M, rel_tol=1e-15)
    assert math.isclose(PARSEC_M, 3.0856775814913673e16, rel_tol=1e-15)


def test_a_printed_hubble_constant_converts_to_inverse_seconds_exactly():
    # 1 km/s/Mpc = 1000 m/s / (1e6 pc) = 3.2407792894e-20 1/s
    assert math.isclose(KM_PER_S_PER_MPC.value, 1000.0 / MEGAPARSEC_M, rel_tol=1e-15)
    assert math.isclose(PLANCK_H0.value.value / KM_PER_S_PER_MPC.value, 67.36, rel_tol=1e-14)
    assert math.isclose(SHOES_H0.value.value / KM_PER_S_PER_MPC.value, 73.04, rel_tol=1e-14)


def test_the_records_print_the_source_figures():
    assert math.isclose(PLANCK_H0.sigma.value / KM_PER_S_PER_MPC.value, 0.54, rel_tol=1e-12)
    assert math.isclose(SHOES_H0.sigma.value / KM_PER_S_PER_MPC.value, 1.04, rel_tol=1e-12)
    assert math.isclose(PLANCK_OMEGA_M.value.value, 0.3153, rel_tol=1e-15)
    assert math.isclose(PLANCK_AGE.value.value, 13.797 * GIGAYEAR.value, rel_tol=1e-12)


def test_the_hubble_tension_from_the_records_is_about_four_point_nine_sigma():
    difference = SHOES_H0.value.value - PLANCK_H0.value.value
    spread = math.hypot(SHOES_H0.sigma.value, PLANCK_H0.sigma.value)
    sigma = difference / spread
    assert 4.8 < sigma < 4.9, sigma  # with Table 2's 67.36 +- 0.54: 4.85 sigma


def test_the_engine_age_agrees_with_the_planck_record_within_three_sigma():
    t0 = age(H0=67.36, Om=PLANCK_OMEGA_M.value.value, Or=9.1e-5)
    record = PLANCK_AGE.value.value / GIGAYEAR.value
    spread = PLANCK_AGE.sigma.value / GIGAYEAR.value
    assert abs(t0 - record) < 3 * spread, (t0, record)
