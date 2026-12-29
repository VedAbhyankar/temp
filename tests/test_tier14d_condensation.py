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

from mathematics.core.quantity import Dimension, Quantity
from physics.electromagnetism.charge.units import (
    ATOMIC_MASS_UNIT,
    ELEMENTARY_CHARGE,
    SPEED_OF_LIGHT,
)
from physics.thermodynamics.units import BOLTZMANN
from physics.quantum.statistics.condensation import (
    chemical_potential_for_density,
    condensate_fraction_box,
    condensate_fraction_trap,
    critical_temperature_box,
    critical_temperature_trap,
    critical_temperature_trap_discrete,
    trap_model_error,
)
from physics.quantum.statistics.photons import bose_einstein_occupation
from physics.quantum.statistics.units import HBAR, PLANCK
from simulation.datasets.nuclei import ame_rows

# zeta(3/2) to 16 figures, the standard value (Sprague's table; Zucker's tables of the Riemann zeta function).
ZETA_THREE_HALVES = 2.612375348685488
ZETA_THREE = 1.2020569031595942
OMEGA_TRAP = 2 * math.pi * 100.0  # rad/s, a mean trap frequency of 100 Hz


def rb87_atomic_mass():
    """The atomic mass of 87Rb, read from the AME 2020 table saved in simulation/datasets/files (nuclei.ame_rows): its
    mass excess in keV and one-sigma uncertainty as printed, converted to kg with the exact SI relation, plus 87 atomic
    mass units with the unit's own range. Its range is three standard uncertainties either side (A0.40)."""
    rows = [r for r in ame_rows() if (r[0], r[2]) == (37, 87)]
    assert len(rows) == 1 and rows[0][6], "the table must hold one measured row for 87Rb"
    excess_text, spread_text = rows[0][4], rows[0][5]
    kev_to_kg = 1e3 * ELEMENTARY_CHARGE.value / SPEED_OF_LIGHT.value**2  # exact SI relation (A11.2)
    excess = Quantity(float(excess_text) * kev_to_kg, Dimension(mass=1), radius=3 * float(spread_text) * kev_to_kg)
    return ATOMIC_MASS_UNIT * 87 + excess


RB87 = rb87_atomic_mass()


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


def test_the_rb87_atomic_mass_is_read_from_the_ame_record():
    u = ATOMIC_MASS_UNIT.value
    assert abs(RB87.value / u - 86.909180529) < 1e-9  # the table prints 86 909180.529 micro-u for 87Rb
    # The radius is the unit's own range times 87 (about 1e-7 u, the repo's CODATA range for the dalton) plus three
    # sigma of the table's 0.006 micro-u (1.8e-8 u), so the bound is set by the unit's range.
    assert RB87.radius / u < 2e-7


def test_the_box_critical_temperature_scales_as_the_density_to_the_two_thirds():
    t1 = critical_temperature_box(1e20, RB87.value)
    t2 = critical_temperature_box(8e20, RB87.value)
    assert math.isclose(t2.value / t1.value, 4.0, rel_tol=1e-12)  # 8^(2/3) = 4


def test_the_box_critical_temperature_for_rb87_at_1e20_per_cubic_metre_is_398_nk_with_its_range():
    t = critical_temperature_box(1e20, RB87)
    assert 3.98e-7 < t.value < 3.99e-7  # 398.33 nK, a computed leading-order value
    assert t.lower < t.value < t.upper


def test_the_box_critical_temperature_range_is_zeta_three_halves_and_mass_range_carried_through_the_powers():
    t = critical_temperature_box(1e20, RB87)
    assert (t.upper - t.lower) / t.value < 1e-7


def test_the_trap_critical_temperature_is_hbar_omega_times_n_over_zeta_three_to_the_third_power():
    t = critical_temperature_trap(1e5, OMEGA_TRAP)
    expected = HBAR * OMEGA_TRAP * (1e5 / ZETA_THREE) ** (1.0 / 3.0) / BOLTZMANN.value
    assert math.isclose(t.value, expected, rel_tol=1e-12)
    assert t.lower < t.value < t.upper


def test_the_trap_refuses_too_few_atoms_for_the_continuum_limit():
    with pytest.raises(ValueError, match="A14d.4"):
        critical_temperature_trap(5, OMEGA_TRAP)  # hbar omega / kT_c = (zeta(3)/5)^(1/3) = 0.62, above 0.4872


def test_the_trap_accepts_eleven_atoms_at_the_edge_of_the_expansion():
    assert critical_temperature_trap(11, OMEGA_TRAP).value > 0.0  # ratio 0.478, below the bound 0.4872


def test_the_trap_model_error_is_the_finite_size_shift_zeta_two_over_two_zeta_three_two_thirds_times_n_to_the_minus_a_third():
    t0 = critical_temperature_trap(1e5, OMEGA_TRAP)
    error = trap_model_error(1e5, OMEGA_TRAP)
    ratio = error.value / t0.value
    assert 0.7275 < ratio / 1e5 ** (-1.0 / 3.0) < 0.7276  # zeta(2) / (2 zeta(3)^(2/3)) = 0.727504
    assert error.lower < error.value < error.upper


def test_the_discrete_trap_critical_temperature_lies_within_the_model_error_of_the_leading_order():
    t0 = critical_temperature_trap(1e5, OMEGA_TRAP).value
    error = trap_model_error(1e5, OMEGA_TRAP).value
    discrete = critical_temperature_trap_discrete(1e5, OMEGA_TRAP)
    assert discrete < t0  # the level sum with its degeneracies lowers T_c, as the shift says
    assert abs(discrete - (t0 - error)) < error  # the next order is smaller than the carried model error


def test_the_box_condensate_is_one_minus_t_over_tc_to_the_three_halves_below_tc_and_none_above():
    assert math.isclose(condensate_fraction_box(0.5, 1.0), 1 - 0.5**1.5, rel_tol=1e-15)
    assert condensate_fraction_box(1.2, 1.0) == 0.0  # A14d.3: no condensate above T_c


def test_the_trap_condensate_is_one_minus_t_over_tc_cubed_below_tc_and_none_above():
    assert math.isclose(condensate_fraction_trap(0.5, 1.0), 0.875, rel_tol=1e-15)
    assert condensate_fraction_trap(1.0, 1.0) == 0.0


def test_the_box_condensate_fraction_at_half_tc_is_0_646_with_a_range_from_the_critical_temperature():
    tc = critical_temperature_box(1e20, RB87)
    fraction = condensate_fraction_box(0.5 * tc.value, tc)  # the ratio's range is that of T_c and the mass
    assert fraction.lower < 1 - 0.5**1.5 < fraction.upper
    assert abs(fraction.value - (1 - 0.5**1.5)) < 1e-7
