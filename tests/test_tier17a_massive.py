"""Tier 17a, slice 24: the massive field on a chain with Dirichlet or periodic ends, its regulated Casimir energy, its
continuum limit, and the proximity-force sphere (engine/tier17a_fields/massive.py and sphere_plate.py; A17a.2 to A17a.5).

The trigger scenarios are in tests/test_tier17a_massive_and_plates.py. These check the regulated lattice sum against
the continuum, the tail, the refusals, the dispersion bound and the sphere's force.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, Quantity
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier9_oscillation.units import LIGHT
from engine.tier17a_fields import casimir, massive, sphere_plate
from engine.tier17a_fields.units import HBAR


def _mass(mu):
    """The mass whose inverse Compton wavelength m c / hbar is mu (1/m), in kg."""
    return Quantity(mu * HBAR.value / LIGHT.value, KILOGRAM)


def test_the_lattice_casimir_energy_with_a_small_mass_is_17a_casimir_energy_plus_the_linear_term():
    # N = 200 sites, a = 1 m, L = 201 m, mu L = 1e-3: the regulated lattice sum against 17a's closed form; the
    # observed agreement is 5e-6, the lattice's (a/L)^2 and the mass's (mu L)^2 ln(mu L) together
    spacing = Quantity(1.0, METRE)
    mass = _mass(1e-3 / 201.0)
    lattice = massive.lattice_casimir_energy(200, spacing, mass, "dirichlet").value
    linear = massive.linear_mass_term(mass, "dirichlet").value
    reference = casimir.casimir_energy(200, spacing).value
    assert abs((lattice - linear) / reference - 1.0) < 1e-4


@pytest.mark.parametrize("ends", ["dirichlet", "periodic"])
def test_the_lattice_casimir_energy_converges_to_the_continuum_at_the_second_order_in_a_over_L(ends):
    # mu L = 1 at N = 50, 100, 200, 400: the deviation falls by four as N doubles, and stays below the order
    # (a / L)^2 + (a mu)^2 (observed ratios 0.13 and 0.21)
    deviations = []
    for count in (50, 100, 200, 400):
        spacing = Quantity(1.0 / (count + 1) if ends == "dirichlet" else 1.0 / count, METRE)
        mass = _mass(1.0)
        lattice = massive.lattice_casimir_energy(count, spacing, mass, ends).value
        length = massive.lattice_length(count, spacing, ends)
        continuum = massive.casimir_energy(length, mass, ends).value
        order = massive.continuum_limit(count, spacing, mass, ends)[2]
        deviation = abs(lattice / continuum - 1.0)
        assert deviation < 0.3 * order
        deviations.append(deviation)
    for before, after in zip(deviations, deviations[1:]):
        assert 3.5 < before / after < 4.5


def test_the_dirichlet_casimir_energy_falls_as_exp_minus_2_m_L_at_large_m_L():
    # the two-term asymptotic series of K_1 at z = 2 mu L = 10: the next term is 1e-4 relative
    length = Quantity(1.0, METRE)
    mass = _mass(5.0)
    exact = massive.casimir_energy(length, mass, "dirichlet").value
    asymptote = massive.dirichlet_tail_asymptote(length, mass).value
    assert abs(exact / asymptote - 1.0) < 2e-4


def test_the_logarithmic_slope_of_each_tail_between_mu_L_5_and_6_is_its_asymptotic_slope():
    # E ~ mu exp(-z) z^(-1/2) (1 + 3/(8z)) with z = k mu L, k = 2 (Dirichlet) or 1 (periodic): the log ratio
    # between mu L = 5 and 6 is ln(6/5) - ln(6/5)/2 - k + ln((1 + 3/(8 z6)) / (1 + 3/(8 z5))); the p = 2 term of
    # the sum, at e^(-z) of the first, is the residual, below 2e-3 at z = 5
    length = Quantity(1.0, METRE)
    for ends, factor in (("dirichlet", 2.0), ("periodic", 1.0)):
        low = massive.casimir_energy(length, _mass(5.0), ends).value
        high = massive.casimir_energy(length, _mass(6.0), ends).value
        slope = math.log(high / low)
        z5, z6 = factor * 5.0, factor * 6.0
        predicted = (
            math.log(6.0 / 5.0)
            - 0.5 * math.log(6.0 / 5.0)
            - factor
            + math.log((1.0 + 3.0 / (8.0 * z6)) / (1.0 + 3.0 / (8.0 * z5)))
        )
        assert abs(slope - predicted) < 2e-3


def test_the_periodic_chain_has_its_zero_mode_at_omega_and_every_mode_above_it():
    spacing = Quantity(1.0, METRE)
    mass = _mass(0.3)
    omega_mass = massive.mass_frequency(mass)
    modes = [w.value for w in massive.mode_frequencies(8, spacing, mass, "periodic")]
    assert modes[0] == pytest.approx(omega_mass, rel=1e-15)
    assert all(w >= omega_mass for w in modes)
    dirichlet = [w.value for w in massive.mode_frequencies(8, spacing, mass, "dirichlet")]
    assert all(w > omega_mass for w in dirichlet)


def test_the_lattice_dispersion_lies_within_the_bound_k_a_squared_over_12_of_the_continuum():
    # massless, Dirichlet, N = 20: omega_lattice^2 <= c^2 k^2 and the gap is at most (k a)^2 / 12 of it
    spacing = Quantity(1.0, METRE)
    modes = [w.value for w in massive.mode_frequencies(20, spacing, _mass(0.0), "dirichlet")]
    for n, omega in enumerate(modes, start=1):
        wavenumber = n * math.pi / 21.0  # k = n pi / L with L = 21 a
        continuum = LIGHT.value * wavenumber
        gap = (continuum * continuum - omega * omega) / (continuum * continuum)
        bound = massive.dispersion_error_bound(wavenumber, spacing)
        assert -1e-15 <= gap <= bound + 1e-15


def test_a_negative_mass_is_refused_by_assumption_a17a_2():
    with pytest.raises(ValueError, match="A17a.2"):
        massive.casimir_energy(Quantity(1.0, METRE), Quantity(-1e-30, KILOGRAM), "dirichlet")


def test_a_periodic_chain_with_one_site_or_an_unknown_end_is_refused_by_assumption_a17a_3():
    spacing = Quantity(1.0, METRE)
    with pytest.raises(ValueError, match="A17a.3"):
        massive.mode_frequencies(1, spacing, _mass(0.1), "periodic")
    with pytest.raises(ValueError, match="A17a.3"):
        massive.mode_frequencies(4, spacing, _mass(0.1), "mixed")


def test_a_spacing_at_or_above_the_compton_wavelength_is_refused_by_assumption_a17a_5():
    with pytest.raises(ValueError, match="A17a.5"):
        massive.continuum_limit(10, Quantity(1.0, METRE), _mass(2.0), "dirichlet")


def test_a_sphere_at_or_beyond_its_radius_is_refused_by_assumption_a17a_4():
    with pytest.raises(ValueError, match="A17a.4"):
        sphere_plate.pfa_force(Quantity(1.0, METRE), Quantity(1.0, METRE))


def test_the_pfa_force_is_the_negative_slope_of_the_sphere_energy():
    radius = Quantity(0.113, METRE)
    distance = 1.0e-6
    step = 1e-11  # the central difference's error is (step / d)^2 relative, 1e-10 here
    left = sphere_plate.sphere_plate_energy(radius, Quantity(distance - step, METRE)).value
    right = sphere_plate.sphere_plate_energy(radius, Quantity(distance + step, METRE)).value
    slope = (right - left) / (2.0 * step)
    force = sphere_plate.pfa_force(radius, Quantity(distance, METRE)).value
    assert abs(force + slope) <= 1e-6 * abs(slope)


def test_the_plate_energy_per_area_at_one_micrometre_is_the_figure_of_the_tier_notes():
    # docs/tier_notes/tier17a.md: E/A = -4.33375e-10 J/m^2 at d = 1 um (the electromagnetic field)
    energy = sphere_plate.plate_energy_per_area(Quantity(1e-6, METRE)).value
    assert abs(energy / -4.33375e-10 - 1.0) < 1e-5


def test_the_pfa_force_at_lamoreaux_s_closest_approach_with_its_order_of_model_error():
    # R = 0.113 m (Lamoreaux 1997's lens, its printed radius of curvature), d = 0.6 um: F = -1.4245e-9 N, and the
    # relative model error is of order d / R = 5.3e-6 (the coefficient is not read)
    radius = Quantity(0.113, METRE)
    distance = Quantity(0.6e-6, METRE)
    assert abs(sphere_plate.pfa_force(radius, distance).value / -1.4245e-9 - 1.0) < 1e-4
    assert abs(sphere_plate.model_order(radius, distance) - 5.31e-6) < 1e-8
