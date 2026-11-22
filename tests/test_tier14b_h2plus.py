"""Tier 14b.5: H2+ by a linear combination of two 1s orbitals (LCAO), against the calculated exact values.

The trigger, in 14b's vocabulary: the radial run has one proton, so its levels cannot hold one electron between two
protons; the LCAO energy at R = 2 a0 must lie below the atom's -1/2 hartree for the ion to bind.

The three integrals of physics/quantum/atom/h2plus.py are checked against a quadrature in elliptic coordinates. That
passage (a Simpson sum in mu, Gauss-Legendre in nu) stands for the integral over space; its error is the Richardson
estimate of the Simpson sum in mu (A14b.12), so the tolerance is derived from the method.
"""

import math

import pytest

from physics.quantum.atom import h2plus
from physics.quantum.atom.angular import gauss_legendre
from physics.quantum.atom.constants import HARTREE_EV
from simulation.datasets import h2plus as record


def _simpson(f, a, b, n):
    """Simpson's rule on [a, b] with n (even) intervals."""
    step = (b - a) / n
    total = f(a) + f(b)
    for i in range(1, n):
        total += (4.0 if i % 2 else 2.0) * f(a + i * step)
    return total * step / 3.0


def _elliptic(integrand, R, n_mu):
    """The integral over mu in [1, 1 + 60/R] and nu in [-1, 1] of integrand(mu, nu): Simpson in mu with n_mu intervals,
    Gauss-Legendre with 24 nodes in nu. The tail beyond 60/R is below e^-60 (A14b.12)."""
    nodes, weights = gauss_legendre(24)
    length = 60.0 / R
    return _simpson(
        lambda mu: sum(w * integrand(mu, x) for x, w in zip(nodes, weights)), 1.0, 1.0 + length, n_mu
    )


def _quadrature_with_estimate(integrand, R):
    """The quadrature's value and its Richardson error estimate, from n_mu = 400 and 800 (A14b.11)."""
    coarse = _elliptic(integrand, R, 400)
    fine = _elliptic(integrand, R, 800)
    return fine, 16.0 * abs(coarse - fine) / 15.0


@pytest.mark.parametrize("R", [1.0, 2.0, 3.5])
def test_the_overlap_is_the_elliptic_integral_within_its_richardson_estimate(R):
    value, estimate = _quadrature_with_estimate(
        lambda mu, nu: (R**3 / 4.0) * math.exp(-R * mu) * (mu * mu - nu * nu), R
    )
    assert abs(value - h2plus.overlap(R)) <= estimate + 1e-12


@pytest.mark.parametrize("R", [1.0, 2.0, 3.5])
def test_the_exchange_is_the_elliptic_integral_within_its_richardson_estimate(R):
    value, estimate = _quadrature_with_estimate(lambda mu, nu: (R**2 / 2.0) * math.exp(-R * mu) * (mu - nu), R)
    assert abs(value - h2plus.exchange(R)) <= estimate + 1e-12


@pytest.mark.parametrize("R", [1.0, 2.0, 3.5])
def test_the_coulomb_integral_is_the_elliptic_integral_within_its_richardson_estimate(R):
    value, estimate = _quadrature_with_estimate(
        lambda mu, nu: (R**2 / 2.0) * (mu + nu) * math.exp(-R * (mu + nu)), R
    )
    assert abs(value - h2plus.coulomb(R)) <= estimate + 1e-12


def test_the_trigger_two_protons_bind_an_electron_below_the_atoms_minus_one_half():
    assert h2plus.total(2.0) < -0.5


def test_the_lcao_minimum_is_a_minimum_and_the_variational_bound_holds():
    r_e, e_e = h2plus.minimum()
    assert h2plus.total(r_e - 0.05) > e_e and h2plus.total(r_e + 0.05) > e_e
    # the variational principle: a trial energy lies above the exact one, here the calculated value (record, A14b.12)
    exact = -0.5 - record.D_E_CALCULATED[0]
    assert e_e >= exact


def test_the_lcao_figures_are_the_engine_s_and_the_gaps_to_the_calculated_values_are_the_model_error():
    r_e, e_e = h2plus.minimum()
    d_e = h2plus.dissociation_energy(r_e)
    assert r_e == pytest.approx(2.4928305, abs=2e-7)  # the minimum's own tolerance is TOL_R = 1e-9 bohr
    assert d_e == pytest.approx(0.0648310, abs=1e-7)
    assert d_e * HARTREE_EV == pytest.approx(1.764141, abs=1e-5)
    # the gap to Wind's calculated values, a model error of the single-exponent basis (A14b.12); far above rounding
    r_calc, _, _ = record.R_E_CALCULATED
    d_calc, _, _ = record.D_E_CALCULATED
    assert abs(r_e - r_calc) > 10 * record.R_E_CALCULATED[1]
    assert abs(d_e - d_calc) > 10 * record.D_E_CALCULATED[1]
