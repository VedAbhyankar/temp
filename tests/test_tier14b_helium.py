"""Tier 14b.4: helium by a variational estimate, in the vocabulary of Tier 14b.

The trigger: Tier 14b's one-electron atom cannot hold two electrons, so helium's ground-state energy has no value in the
engine. The variational estimate with the product of two hydrogenic 1s orbitals of exponent zeta gives

    E(zeta) = zeta^2 - 2 Z zeta + (5/8) zeta   (hartree),

whose minimum at zeta = Z - 5/16 = 27/16 is -(27/16)^2 = -2.8477 hartree, against the first-order value -2.75 at zeta = Z.

The term (5/8) zeta is the Coulomb integral <1/r12> of the product, checked here by a quadrature in the orbitals module's
Simpson rule with its Richardson estimate (A14b.11) and the inner sum's refinement (A14b.20).
"""

import math

import pytest

from physics.quantum.atom import helium
from physics.quantum.atom.constants import HARTREE_EV
from simulation.datasets.helium import IE1_EV, IE1_SIGMA_EV, IE2_EV, IE2_SIGMA_EV


def test_the_trigger_one_electron_atom_has_no_helium_energy_and_the_estimate_has_one():
    # the one-electron levels hold one electron only; the product of two 1s orbitals holds two, and the repulsion raises
    # the non-interacting -Z^2 = -4 hartree to -(27/16)^2 = -2.8477 hartree
    assert helium.energy_minimum(2) == pytest.approx(-(27.0 / 16.0) ** 2, abs=1e-15)
    assert -4.0 < helium.energy_minimum(2) < -2.0


def test_the_three_terms_are_the_kinetic_nuclear_and_repulsion_energies():
    z = 1.3
    assert helium.kinetic(z) == pytest.approx(z * z, abs=1e-15)  # two electrons, each z^2 / 2
    assert helium.nuclear(z, 2) == pytest.approx(-4.0 * z, abs=1e-15)  # two electrons, each -Z z
    assert helium.repulsion(z) == pytest.approx(5.0 * z / 8.0, abs=1e-15)
    assert helium.energy(z, 2) == pytest.approx(z * z - 4.0 * z + 5.0 * z / 8.0, abs=1e-15)


def test_the_minimum_is_at_zeta_equal_z_minus_five_sixteenths():
    assert helium.zeta_minimum(2) == pytest.approx(27.0 / 16.0, abs=1e-15)
    # the derivative 2 zeta - 2 Z + 5/8 vanishes there, and the curvature 2 is positive
    eps = 1e-6
    z0 = helium.zeta_minimum(2)
    assert helium.energy(z0 - eps, 2) > helium.energy(z0, 2) < helium.energy(z0 + eps, 2)


def test_the_first_order_estimate_at_zeta_equal_z_is_minus_two_point_seven_five_hartree():
    assert helium.first_order_energy(2) == pytest.approx(-2.75, abs=1e-15)
    assert helium.first_order_energy(2) > helium.energy_minimum(2)  # the minimum lies lower


def test_the_minimum_in_electron_volts_is_minus_77_point_49_with_its_rounding_range():
    value_ev = helium.energy_ev(helium.energy_minimum(2))
    assert value_ev == pytest.approx(-(27.0 / 16.0) ** 2 * HARTREE_EV, abs=1e-9)
    assert -77.49 < value_ev < -77.48


def test_the_repulsion_is_five_eighths_zeta_by_quadrature_within_its_estimate():
    for zeta in (1.0, 27.0 / 16.0):
        value, error = helium.repulsion_quadrature(zeta)
        assert abs(value - 5.0 * zeta / 8.0) <= error  # the estimate bounds the deviation; no tolerance is chosen (A14b.20)


def test_the_quadrature_error_estimate_falls_as_the_fourth_power_of_the_step():
    # Simpson's remainder is proportional to h^4, so halving both steps should divide the estimate by 16. At these steps
    # the observed ratio is about 33 (the estimate is conservative and falls faster than the leading order), so the test
    # asserts only a fall at least as fast as h^3, a choice labelled here (A14b.20)
    _, coarse = helium.repulsion_quadrature(1.0, n=200, m=100)
    _, fine = helium.repulsion_quadrature(1.0, n=400, m=200)
    assert coarse / fine > 8.0


def test_the_quadrature_refuses_a_nonpositive_exponent():
    with pytest.raises(ValueError):
        helium.repulsion_quadrature(0.0)
    with pytest.raises(ValueError):
        helium.energy(-1.0, 2)


def test_the_variational_estimate_is_the_rayleigh_quotient_and_its_minimum_is_least():
    # the Ritz principle: among the family, the least energy is the best estimate; a grid of zeta never beats it
    best = helium.energy_minimum(2)
    grid = [0.5 + 0.01 * i for i in range(300)]
    assert all(helium.energy(z, 2) >= best - 1e-15 for z in grid)
    assert not math.isnan(best)


def test_the_model_lies_above_the_measured_total_binding_energy_and_the_gap_is_the_model_error():
    # the total binding energy is IE1 + IE2, from NIST's ASD (read 2026-10-20, simulation/datasets/helium.py); the
    # variational energy is an upper bound on the ground energy, so its binding lies below the measured one
    total_ev = float(IE1_EV + IE2_EV)
    sigma_ev = math.sqrt(float(IE1_SIGMA_EV) ** 2 + float(IE2_SIGMA_EV) ** 2)
    model_ev = helium.energy_ev(helium.energy_minimum(2))
    assert model_ev > -total_ev
    gap = model_ev + total_ev  # eV, the model error: the electrons' correlation, with the recoil and the relativistic terms
    assert gap == pytest.approx(1.51648, abs=1e-4)
    assert sigma_ev < 1e-7  # the measured sum's standard uncertainty is far below the gap, so the gap is the model's
