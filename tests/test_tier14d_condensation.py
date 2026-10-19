"""Tier 14d, slice 7 (14d.2): Bose-Einstein condensation of an ideal gas of atoms (Einstein 1924, 1925;
Anderson et al. 1995, Science 269, 198).

Trigger, in Tier 14d's vocabulary: the photon counting of section 2 sets the chemical potential to zero (A14d.1).
Photons are not conserved, so that is right for them. Atoms are conserved: N of them must be counted into the
states, so the chemical potential mu must be found from N. The mean numbers of bosons at mu = 0 hold at most
zeta(3/2) per cell of volume lambda_T^3 (n lambda_T^3 = zeta(3/2) in a box). A denser gas has no chemical potential
at or below zero, so the counting finds no answer, and the atoms that the excited states cannot hold are the
condensate.
"""

import math

import pytest

from engine.tier12_thermodynamics.units import BOLTZMANN
from engine.tier14d_statistics.condensation import chemical_potential_for_density
from engine.tier14d_statistics.photons import bose_einstein_occupation
from engine.tier14d_statistics.units import PLANCK

# zeta(3/2) to 16 figures, the standard value (Sprague's table; Zucker's tables of the Riemann zeta function).
ZETA_THREE_HALVES = 2.612375348685488


def _integral_sqrt_x_over_bose_occupation(upper_u=8.0, intervals=4000):
    """int_0^inf sqrt(x) / (e^x - 1) dx by Simpson's rule in u with x = u^2: the integrand becomes 2 u^2 / (e^(u^2) - 1),
    whose limit at u = 0 is 2. Each value is Tier 14d's Bose occupation at mu = 0, at 1 K and nu = x k / h, so that
    h nu / (k t) = x."""

    def integrand(u):
        if u == 0.0:
            return 2.0
        nu = u * u * BOLTZMANN.value / PLANCK.value
        return 2.0 * u * u * bose_einstein_occupation(nu, 1.0)

    step = upper_u / intervals
    total = integrand(0.0) + integrand(upper_u)
    for i in range(1, intervals):
        total += (4.0 if i % 2 else 2.0) * integrand(i * step)
    return total * step / 3.0


def test_the_zero_chemical_potential_counting_holds_zeta_three_halves_per_cell_of_lambda_cubed():
    phase_space_density_at_mu_zero = 2 / math.sqrt(math.pi) * _integral_sqrt_x_over_bose_occupation()
    assert math.isclose(phase_space_density_at_mu_zero, ZETA_THREE_HALVES, rel_tol=1e-6)


def test_above_zeta_three_halves_no_chemical_potential_at_or_below_zero_holds_the_atoms():
    with pytest.raises(ValueError, match="no chemical potential"):
        chemical_potential_for_density(4.0)  # n lambda^3 = 4 > zeta(3/2): the excited states hold 65 % of N at most


def test_below_zeta_three_halves_the_counting_finds_a_negative_chemical_potential():
    mu_over_kt = chemical_potential_for_density(2.0)  # n lambda^3 = 2 < zeta(3/2)
    assert mu_over_kt < 0.0
