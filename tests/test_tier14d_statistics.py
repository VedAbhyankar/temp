"""Tier 14d: the photon gas, from Tier 12's equipartition.

Trigger, in Tier 12's vocabulary: equipartition gives each mode of a cavity k T on average (A12.1),
and the cavity holds 8 pi nu^2 / c^3 modes per unit volume and per unit frequency (two polarisations).
The classical energy density is therefore 8 pi nu^2 k T / c^3, which grows without bound as nu rises:
the ultraviolet catastrophe (Rayleigh 1900, Jeans 1905). COBE FIRAS measures the cosmic microwave
background as a black body at T = 2.72548 +/- 0.00057 K (Fixsen 2009, ApJ 707, 916; arXiv:0911.1955),
whose spectrum peaks at nu_peak = 2.821439 k T / h, about 160.2 GHz.
"""

import math

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN
from simulation.datasets import find
from engine.tier14d_statistics.photons import (
    bose_einstein_occupation,
    peak_frequency,
    peak_root,
    photon_energy_density,
    planck_density,
    planck_energy_density_by_quadrature,
    rayleigh_jeans_density,
    rayleigh_jeans_energy_below,
)
from engine.tier14d_statistics.units import PLANCK
from engine.tier11a_charge.units import SPEED_OF_LIGHT

# FIRAS's temperature, read from its dataset record, its range three standard uncertainties either side (A0.40).
_FIRAS = find("FIRAS")["CMB temperature"]
FIRAS_TEMPERATURE = Quantity(_FIRAS.value.value, KELVIN, radius=3 * _FIRAS.sigma.value)


def test_the_firas_record_holds_the_temperature_its_source_prints():
    assert _FIRAS.value.value == 2.72548 and _FIRAS.sigma.value == 0.00057
    assert _FIRAS.source.citation.startswith("D. J. Fixsen")
    assert find("FIRAS").measurements.keys() == {"CMB temperature"}


def test_the_rayleigh_jeans_density_at_the_cmb_temperature_has_no_peak_and_rises_as_nu_squared():
    t = FIRAS_TEMPERATURE.value
    freqs = [1e9 * 10 ** (i / 10) for i in range(40)]  # 1 GHz to about 8 THz
    values = [rayleigh_jeans_density(nu, t) for nu in freqs]
    assert all(later > earlier for earlier, later in zip(values, values[1:]))
    assert math.isclose(rayleigh_jeans_density(1.6e11, t) * 100, rayleigh_jeans_density(1.6e12, t))


def test_the_rayleigh_jeans_energy_below_a_cutoff_diverges_as_the_cube_of_the_cutoff():
    t = FIRAS_TEMPERATURE.value
    energies = [rayleigh_jeans_energy_below(10.0**p, t) for p in (14, 16, 18)]
    assert math.isclose(energies[1] / energies[0], 100.0**3, rel_tol=1e-12)  # cutoff x100: energy x1e6
    assert math.isclose(energies[2] / energies[1], 100.0**3, rel_tol=1e-12)
    assert energies[2] > 1e6 * energies[0]  # no ceiling: the energy keeps rising with the cutoff


def test_the_planck_peak_sits_at_the_root_of_three_one_minus_e_to_minus_x_equals_x():
    x = peak_root()
    assert abs(x.value - 2.821439372122) < 1e-9
    assert abs(3 * (1 - math.exp(-x.value)) - x.value) < 1e-12
    assert x.radius < 1e-9


def test_the_firas_black_body_peaks_near_160_ghz_and_no_rayleigh_jeans_curve_does():
    nu = peak_frequency(FIRAS_TEMPERATURE)
    t = FIRAS_TEMPERATURE.value
    assert 160.1e9 < nu.value < 160.4e9
    assert nu.lower < nu.value < nu.upper
    peak = planck_density(nu.value, t)
    assert peak > planck_density(0.9 * nu.value, t)
    assert peak > planck_density(1.1 * nu.value, t)
    assert rayleigh_jeans_density(1.1 * nu.value, t) > rayleigh_jeans_density(nu.value, t)


def test_bose_einstein_occupation_at_low_frequency_is_the_classical_kt_over_h_nu_less_one_half():
    t = FIRAS_TEMPERATURE.value
    for nu in (1e9, 1e6):
        x = PLANCK.value * nu / (BOLTZMANN.value * t)
        difference = bose_einstein_occupation(nu, t) - (1.0 / x - 0.5)
        assert 0.0 <= difference <= x / 12 * 1.01  # the Bose correction after kT/h nu, stated bound


def test_a_nonzero_chemical_potential_is_refused_by_a14d_1():
    try:
        bose_einstein_occupation(1e11, FIRAS_TEMPERATURE.value, chemical_potential=1e-24)
    except ValueError as error:
        assert "A14d.1" in str(error)
    else:
        raise AssertionError("a photon gas with a chemical potential was accepted")


def test_the_photon_gas_energy_density_is_a_t4_and_matches_the_planck_integral():
    total = photon_energy_density(FIRAS_TEMPERATURE)
    t = FIRAS_TEMPERATURE.value
    k, h, c = BOLTZMANN.value, PLANCK.value, SPEED_OF_LIGHT.value
    a = 8 * math.pi**5 * k**4 / (15 * h**3 * c**3)
    assert math.isclose(total.value, a * t**4, rel_tol=1e-12)
    assert math.isclose(total.value, 4.1747e-14, rel_tol=1e-4)  # J/m^3
    quadrature, error = planck_energy_density_by_quadrature(t, intervals=4000)
    assert abs(quadrature - total.value) <= 3 * error
    assert error < 1e-9 * total.value
