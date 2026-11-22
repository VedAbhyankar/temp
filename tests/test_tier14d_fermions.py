"""Tier 14d, slice 2: fermions and the white dwarf (Fermi 1926, Dirac 1926, Chandrasekhar 1931).

Trigger, in Tier 14d's vocabulary: Sirius B, the nearest white dwarf, packs about a solar mass (1.018 +/- 0.011
M_sun, Bond et al. 2017, arXiv:1703.10625) into a radius of about 0.008 R_sun, Earth-sized. Its mean density is
about 7e8 kg/m^3 on the measured radius. A classical (Maxwell-Boltzmann) gas at the temperature of a white dwarf's
core has a pressure far too small to hold the star up against its own gravity: the numbers are computed below.
The Fermi gas's degeneracy pressure, which needs no heat, can hold it up, and the star's relativistic electrons
soften that pressure, which the non-relativistic polytrope overstates.
"""

import math

from physics.gravitation.units import G
from physics.electromagnetism.charge.units import ATOMIC_MASS_UNIT, ELECTRON_MASS, SPEED_OF_LIGHT
from physics.thermodynamics.units import BOLTZMANN
from physics.quantum.statistics.fermions import (
    chandrasekhar_mass,
    classical_pressure,
    degeneracy_pressure_nonrelativistic,
    degeneracy_pressure_ultrarelativistic,
    fermi_dirac_occupation,
    fermi_momentum,
    fermi_pressure_by_quadrature,
    nonrelativistic_polytrope_radius,
    virial_mean_pressure,
)
from physics.quantum.statistics.lane_emden import solve_lane_emden
from physics.quantum.statistics.units import HBAR, PLANCK, SOLAR_MASS, SOLAR_RADIUS
from simulation.datasets import find

MU_E = 2.0  # carbon and oxygen: two nucleons per electron (A14d.2's ions supply the mass)
SIRIUS_B = find("SIRIUS B")
MASS = SIRIUS_B.measurements["mass"].value.value * SOLAR_MASS  # kg
RADIUS = SIRIUS_B.measurements["radius"].value.value * SOLAR_RADIUS  # m, the arXiv v1 figure
MEAN_DENSITY = 3 * MASS / (4 * math.pi * RADIUS**3)  # kg/m^3
ELECTRON_DENSITY = MEAN_DENSITY / (MU_E * ATOMIC_MASS_UNIT.value)  # m^-3, mu_e m_u per electron (A14d.2)
CORE_TEMPERATURE = 1e7  # K, an order of magnitude for a white dwarf's core (a model value, given as an order of magnitude)


def test_the_sirius_b_record_holds_the_mass_and_radius_of_its_source():
    assert SIRIUS_B.measurements["mass"].value.value == 1.018
    assert SIRIUS_B.measurements["mass"].sigma.value == 0.011
    assert SIRIUS_B.measurements["radius"].value.value == 0.008098
    assert SIRIUS_B.measurements["radius"].sigma.value == 0.000046
    assert SIRIUS_B.source.citation.startswith("H. E. Bond")
    assert "10.3847/1538-4357/aa6af8" in SIRIUS_B.source.citation


def test_the_fermi_dirac_occupation_is_one_half_at_the_chemical_potential_and_a_step_at_low_temperature():
    mu = 1e-15  # J, about 6 keV
    t = 1e4
    assert math.isclose(fermi_dirac_occupation(mu, mu, t), 0.5, rel_tol=1e-15)
    assert fermi_dirac_occupation(0.9 * mu, mu, t) > 1 - 1e-12  # below the Fermi level: occupied
    assert fermi_dirac_occupation(1.1 * mu, mu, t) < 1e-12  # above it: empty
    assert 0.0 < fermi_dirac_occupation(mu + 3e-22, mu, 1e7) < 1.0  # a finite temperature smears the step


def test_the_fermi_momentum_counts_two_spin_states_per_planck_cell():
    n = 8.0e35
    p_f = fermi_momentum(n)
    h = PLANCK.value
    states_below = 2 * (4 * math.pi / 3) * p_f**3 / h**3  # two spins, a sphere in momentum space
    assert math.isclose(states_below, n, rel_tol=1e-12)
    assert math.isclose(p_f, HBAR * (3 * math.pi**2 * n) ** (1 / 3), rel_tol=1e-15)


def test_the_nonrelativistic_pressure_is_two_fifths_of_n_times_the_fermi_energy():
    n = ELECTRON_DENSITY
    p_f = fermi_momentum(n)
    fermi_energy = p_f**2 / (2 * ELECTRON_MASS.value)
    assert math.isclose(degeneracy_pressure_nonrelativistic(n), 0.4 * n * fermi_energy, rel_tol=1e-12)


def test_the_ultrarelativistic_pressure_is_a_quarter_of_n_times_p_f_c():
    n = 1e40
    p_f = fermi_momentum(n)
    assert math.isclose(degeneracy_pressure_ultrarelativistic(n), n * p_f * SPEED_OF_LIGHT.value / 4, rel_tol=1e-12)


def test_the_closed_pressure_formulas_are_the_fermi_integral_at_both_limits():
    # P = (8 pi / 3 h^3) integral of p^3 v dp from 0 to p_F, with v = p c^2 / E: the formulas are its two limits.
    n_low = 1e30
    n_high = 1e44
    assert math.isclose(fermi_pressure_by_quadrature(n_low), degeneracy_pressure_nonrelativistic(n_low), rel_tol=1e-3)
    assert math.isclose(
        fermi_pressure_by_quadrature(n_high), degeneracy_pressure_ultrarelativistic(n_high), rel_tol=1e-4
    )


def test_a_classical_gas_at_a_white_dwarf_core_temperature_is_far_too_weak_to_hold_sirius_b_up():
    needed = virial_mean_pressure(MASS, RADIUS)  # Pa, the mean pressure the star's gravity demands
    classical = classical_pressure(ELECTRON_DENSITY, CORE_TEMPERATURE)  # Pa, electrons alone: a lower bound
    assert classical * 100 < needed  # more than two decades short, at 1e7 K
    temperature_needed = needed / (ELECTRON_DENSITY * BOLTZMANN.value)
    assert temperature_needed > 1e9  # the classical gas would need far more heat than any white dwarf holds


def test_the_degeneracy_pressure_at_sirius_bs_mean_density_is_of_the_size_gravity_demands():
    needed = virial_mean_pressure(MASS, RADIUS)
    degenerate = degeneracy_pressure_nonrelativistic(ELECTRON_DENSITY)
    assert 0.5 < degenerate / needed < 2.0  # same order: the relativistic correction is what the next test sees


def test_the_relativistic_parameter_at_sirius_bs_mean_density_is_near_one():
    ratio = fermi_momentum(ELECTRON_DENSITY) / (ELECTRON_MASS.value * SPEED_OF_LIGHT.value)
    assert 0.9 < ratio < 1.2  # p_F of order m_e c: neither limit of the Fermi gas holds exactly


def test_the_lane_emden_constants_for_n_three_match_chandrasekhars_table():
    xi1, omega, error = solve_lane_emden(3.0)
    assert abs(xi1 - 6.89685) < 2e-5
    assert abs(omega - 2.01824) < 2e-5
    assert error < 1e-6


def test_the_lane_emden_constants_for_n_three_halves_match_the_table():
    xi1, omega, error = solve_lane_emden(1.5)
    assert abs(xi1 - 3.65375) < 2e-5
    assert abs(omega - 2.71406) < 2e-5
    assert error < 1e-6


def test_sirius_b_is_below_the_chandrasekhar_mass():
    limit = chandrasekhar_mass(MU_E)
    assert MASS < limit
    assert 1.455 < limit / SOLAR_MASS < 1.457  # 1.456298 M_sun with m_u per electron; the notes give m_H's 1.43377


def test_the_n_three_halves_polytrope_radius_for_sirius_b_is_within_a_factor_of_two_of_the_measured_radius():
    estimate = nonrelativistic_polytrope_radius(MASS, MU_E)
    ratio = estimate / RADIUS
    # The non-relativistic estimate is larger: relativistic electrons give a softer equation of state, so at a
    # given mass the star is more compact. The measured radius is smaller by a factor of about 1.5 (range below).
    assert 1.0 < ratio < 2.0


def test_a14d_2_refuses_a_temperature_that_is_not_small_against_the_fermi_energy():
    try:
        degeneracy_pressure_nonrelativistic(ELECTRON_DENSITY, temperature=1e10)
    except ValueError as error:
        assert "A14d.2" in str(error)
    else:
        raise AssertionError("a hot electron gas was treated as degenerate")
