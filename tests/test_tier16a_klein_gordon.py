"""Tier 16a's Klein-Gordon scenarios: the leapfrog's stability bound (A16a.1), the lattice group
velocity against its derivative, and a 1 MeV electron packet's group velocity measured from a run
against c^2 k / omega, below c (A13.4)."""

import math

from registry_checks import missing_tests, uncited_enforcers

from engine.tier11a_charge.units import SPEED_OF_LIGHT
from engine.tier14a_waves_of_matter.constants import ELECTRON_MASS
from engine.tier14a_waves_of_matter.diffraction import ELECTRON_VOLT
from engine.tier16a_relativistic import klein_gordon as kg
from engine.tier16a_relativistic.assumptions import ASSUMPTIONS

C = SPEED_OF_LIGHT.value
M = ELECTRON_MASS.value
MEV = 1.0e6 * ELECTRON_VOLT.value

# A 1 MeV electron: the relativistic momentum of 1 MeV of kinetic energy, p c = sqrt(E^2 + 2 E m c^2),
# gives the carrier wavenumber k0 = p / hbar. The grid holds 0.2 of a radian per point (k0 dx =
# 0.2), and the time step is half the Courant bound (s = 0.5).
PC = math.sqrt(MEV * MEV + 2.0 * MEV * M * C * C)
K0 = PC / (C * kg.HBAR_J)
DX = 0.2 / K0
DT = 0.5 * DX / C
SIGMA = 3.0e-12  # m: the envelope's width, 1/(2 sigma k0) = 0.023
X0 = 15.0e-12  # m: five widths from the wall at x = 0
POINTS = 1450
STEPS = 600
WINDOW = (100, 600)


def test_a_leapfrog_step_at_half_the_courant_bound_is_accepted():
    # A16a.1: s = c dt / dx = 0.5 gives (c dt/dx)^2 + (omega_C dt/2)^2 = 0.25 + tiny <= 1.
    assert math.isclose(kg.check_stability(DX, DT), 0.5, rel_tol=1e-12)


def test_a_step_past_the_stability_bound_is_refused():
    # A16a.1: a step of 1.2 dx / c has s = 1.2 > 1, and the bound is broken, so it is refused.
    try:
        kg.check_stability(DX, 1.2 * DX / C)
    except ValueError as error:
        assert "A16a.1" in str(error)
    else:
        raise AssertionError("a step past the stability bound was accepted")


def test_the_lattice_group_velocity_is_the_derivative_of_the_lattice_frequency():
    # The closed form c^2 (dt/dx) sin(k dx) / sin(omega_h dt) against a central difference of
    # omega_h(k) = (2/dt) arcsin(...); both are the scheme's own group velocity (A16a.1).
    h = 1e-6 * K0
    numeric = (kg.lattice_frequency(K0 + h, DX, DT) - kg.lattice_frequency(K0 - h, DX, DT)) / (2 * h)
    assert math.isclose(numeric, kg.lattice_group_velocity(K0, DX, DT), rel_tol=1e-6)


def test_one_mev_klein_gordon_packet_has_group_velocity_below_c():
    # c^2 k / omega at k0 for 1 MeV of kinetic energy: 0.941 c, against the bound v < c (A13.4).
    v = kg.group_velocity(K0)
    assert 0.941 < v / C < 0.942
    assert v < C


def test_the_packet_group_velocity_measured_from_the_run_matches_the_lattice_within_the_estimate():
    # The run: a packet of width 3 pm with the 1 MeV carrier, read between steps 100 and 600. The
    # measured velocity is set against the lattice's closed form. The tolerance is four times the
    # labelled envelope estimate (A16a.2), which is an estimate and not a bound.
    xs = [j * DX for j in range(POINTS)]
    psi, rate = kg.gaussian_packet(xs, X0, SIGMA, K0)
    places = {}
    for k, field in kg.evolve(psi, rate, DX, DT, STEPS):
        if k in WINDOW:
            places[k] = kg.centroid(xs, field)
    measured = (places[WINDOW[1]] - places[WINDOW[0]]) / ((WINDOW[1] - WINDOW[0]) * DT)
    lattice = kg.lattice_group_velocity(K0, DX, DT)
    exact = kg.group_velocity(K0)
    estimate = kg.envelope_error_estimate(K0, SIGMA)
    assert measured < C  # A13.4: the packet's group velocity is below c
    assert abs(measured - lattice) / lattice < 4.0 * estimate
    # The lattice's own shift from c^2 k / omega, which the grid carries and does not hide:
    # the leading term for a massless wave is (k dx)^2 (1 - s^2) / 8.
    assert abs(lattice / exact - 1.0) < 2.0 * (K0 * DX) ** 2 * (1.0 - 0.25) / 8.0


def test_the_assumption_registry_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
