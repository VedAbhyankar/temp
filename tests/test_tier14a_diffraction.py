"""Tier 14a's diffraction: de Broglie's wavelength of a 54 eV electron, its relativistic bound, and
the orders of a crystal row by Tier 11d's grating (A14a.5)."""

import math

from engine.tier0_kinematics_scalar.quantity import METRE, Quantity, agrees
from engine.tier14a_waves_of_matter import diffraction
from engine.tier14a_waves_of_matter.constants import ELECTRON_MASS, PLANCK

ANGSTROM = 1e-10
C = 299792458.0


def test_the_de_broglie_wavelength_of_54_ev_electrons_is_1_67_angstrom():
    # A14a.5: lambda = h / sqrt(2 m E) for E = 54 eV, the electron's mass as CODATA 2018 gives it.
    energy = 54.0 * diffraction.ELECTRON_VOLT
    lam = diffraction.wavelength(energy)
    closed = 6.62607015e-34 / math.sqrt(2.0 * ELECTRON_MASS.value * 54.0 * 1.602176634e-19)
    assert agrees(lam, Quantity(closed, METRE))
    assert 1.668 * ANGSTROM < lam.value < 1.670 * ANGSTROM


def test_the_relativistic_correction_stays_below_e_over_four_m_c_squared():
    # A14a.5: the relativistic momentum sqrt(E (E + 2 m c^2)) / c shortens lambda by at most
    # E / (4 m c^2) of itself; for 54 eV that is 2.6 x 10^-5.
    energy = 54.0 * diffraction.ELECTRON_VOLT
    m = ELECTRON_MASS.value
    e = energy.value
    exact = PLANCK.value / (math.sqrt(e * (e + 2.0 * m * C * C)) / C)
    lam = diffraction.wavelength(energy).value
    shortening = (lam - exact) / lam
    assert 0.0 <= shortening <= diffraction.wavelength_bound(energy).value
    assert abs(diffraction.wavelength_bound(energy).value - 2.6e-5) < 1e-6


def test_a_row_of_2_15_angstrom_has_one_order_for_54_ev_electrons_at_about_fifty_degrees():
    # Tier 11d's orders: sin(theta_m) = m lambda / d. The first order lies near 50.9 degrees, and
    # the second is closed (2 lambda / d > 1).
    row = Quantity(2.15 * ANGSTROM, METRE)
    orders = diffraction.beam_orders(row, 54.0 * diffraction.ELECTRON_VOLT)
    first = [theta for m, theta in orders if m == 1]
    assert [m for m, _ in orders] == [-1, 0, 1]
    assert abs(math.degrees(first[0].value) - 50.9) < 0.1
