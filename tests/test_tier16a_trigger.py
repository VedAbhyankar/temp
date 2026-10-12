"""Tier 16a's trigger, in Tier 14a's vocabulary: Schrodinger's dispersion for a 1 MeV electron.

Schrodinger's energy is E = p^2 / 2m (A14a.5, the non-relativistic branch). The relativistic
kinetic energy at the same wavenumber is sqrt((ck)^2 + (mc^2/hbar)^2) - mc^2/hbar, the rest energy
removed so that both are energies of motion. At 1 MeV of kinetic energy the two dispersions differ
by the factor 1 + E / 2 m c^2, and the group velocity Schrodinger gives the packet, sqrt(2E/m),
exceeds c, against the bound v < c (A13.4).
"""

import math

import pytest

from engine.tier11a_charge.units import SPEED_OF_LIGHT
from engine.tier14a_waves_of_matter import diffraction
from engine.tier14a_waves_of_matter.constants import ELECTRON_MASS, HBAR

C = SPEED_OF_LIGHT.value  # m/s, exact (A11.2)
M = ELECTRON_MASS.value  # kg, CODATA 2018
HBAR_J = HBAR.value  # J s, exact by the SI of 2019 (A14a.4)
MEV = 1.0e6 * diffraction.ELECTRON_VOLT.value  # J


def schrodinger_omega(k):
    """omega(k) = hbar k^2 / 2m, rad/s: Schrodinger's dispersion (A14a.2)."""
    return HBAR_J * k * k / (2.0 * M)


def relativistic_kinetic_omega(k):
    """omega(k) = sqrt((ck)^2 + (mc^2/hbar)^2) - mc^2/hbar, rad/s: the relativistic dispersion
    with its rest energy removed."""
    rest = M * C * C / HBAR_J
    return math.sqrt((C * k) ** 2 + rest * rest) - rest


def relativistic_momentum(kinetic_energy):
    """p = sqrt(E^2 + 2 E m c^2) / c, kg m/s: the momentum of kinetic energy E."""
    return math.sqrt(kinetic_energy * kinetic_energy + 2.0 * kinetic_energy * M * C * C) / C


def test_at_one_mev_schrodinger_dispersion_departs_by_one_plus_e_over_two_m_c_squared():
    # The wavenumber whose relativistic kinetic energy is 1 MeV; the ratio of the two dispersions
    # there is 1 + E / 2 m c^2 = 1.978 for a 1 MeV electron (A14a.5 says the same, for p^2).
    k = relativistic_momentum(MEV) / HBAR_J
    factor = schrodinger_omega(k) / relativistic_kinetic_omega(k)
    assert math.isclose(factor, 1.0 + MEV / (2.0 * M * C * C), rel_tol=1e-6)
    assert 1.977 < factor < 1.979


@pytest.mark.xfail(
    strict=True,
    reason="the trigger stays red by design: Schrodinger's E = p^2/2m gives 1.978 c at 1 MeV; "
    "it turns green when the relativistic dispersion replaces it (tier 16a's klein_gordon)",
)
def test_the_schrodinger_packet_at_one_mev_moves_below_the_speed_of_light():
    # Schrodinger assigns the packet E = hbar^2 k^2 / 2m = 1 MeV, so k = sqrt(2 m E) / hbar and the
    # group velocity is d omega / dk = hbar k / m = sqrt(2E / m), by a central difference of the
    # dispersion (exact for a quadratic up to rounding).
    k = math.sqrt(2.0 * M * MEV) / HBAR_J
    h = 1e-6 * k
    group = (schrodinger_omega(k + h) - schrodinger_omega(k - h)) / (2.0 * h)
    assert math.isclose(group / C, math.sqrt(2.0 * MEV / (M * C * C)), rel_tol=1e-6)
    # A13.4: no body moves at or above the speed of light. The Schrodinger packet at 1 MeV
    # moves at about 1.978 c, so this bound is broken.
    assert group < C
