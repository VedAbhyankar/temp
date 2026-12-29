"""Diffraction of matter: de Broglie's wavelength of a beam, and the orders of a crystal row.

The wavelength is lambda = h / p (de Broglie, 1924), with p = sqrt(2 m E) for a kinetic energy E
below the rest energy (A14a.5). The relativistic momentum sqrt(E (E + 2 m c^2)) / c is larger by
the factor sqrt(1 + E / 2 m c^2), so the wavelength is smaller by at most E / (4 m c^2) of itself.
The peaks of a row of scatterers are Tier 11d's orders, sin(theta_m) = m lambda / d, called by name.

Derivation: docs/notes/tier_notes/tier14a.md, "Diffraction of matter".
"""

TIER = (14, "a")  # the tier that introduced this module

from mathematics.core.quantity import Quantity, decimal, require, sqrt
from mathematics.core.units_energy import JOULE
from physics.electromagnetism.charge.units import SPEED_OF_LIGHT
from physics.electromagnetism.optics.interference import orders
from physics.quantum.waves.constants import ELECTRON_MASS, PLANCK

ELECTRON_VOLT = decimal("1.602176634e-19", JOULE)  # exact by the SI of 2019


def momentum(kinetic_energy, mass=ELECTRON_MASS):
    """p = sqrt(2 m E), the momentum of a particle of kinetic energy E, below c (A14a.5)."""
    require(kinetic_energy, JOULE, "a kinetic energy")
    return sqrt(2.0 * mass * kinetic_energy)  # A14a.5: non-relativistic


def relativistic_correction(kinetic_energy, mass=ELECTRON_MASS):
    """E / (2 m c^2), dimensionless: the relative correction to p^2, since the relativistic
    p^2 = 2 m E (1 + E / 2 m c^2) (A14a.5)."""
    require(kinetic_energy, JOULE, "a kinetic energy")
    rest = mass * SPEED_OF_LIGHT * SPEED_OF_LIGHT  # the rest energy, J
    return kinetic_energy / (2.0 * rest)  # A14a.5: the correction's size


def wavelength(kinetic_energy, mass=ELECTRON_MASS):
    """lambda = h / p, the de Broglie wavelength of a particle of kinetic energy E, m (A14a.5).

    The relativistic momentum lowers it by at most E / (4 m c^2) of itself (A14a.5), which
    wavelength_bound gives."""
    return PLANCK / momentum(kinetic_energy, mass)


def wavelength_bound(kinetic_energy, mass=ELECTRON_MASS):
    """The largest fraction by which the relativistic momentum shortens lambda: E / (4 m c^2)
    (A14a.5), dimensionless."""
    return relativistic_correction(kinetic_energy, mass) * 0.5


def beam_orders(spacing, kinetic_energy, mass=ELECTRON_MASS):
    """Every order of a row of spacing d for a beam of kinetic energy E: Tier 11d's orders at
    the de Broglie wavelength, [(m, theta_m)] with theta_m the angle to the row's normal."""
    if not isinstance(spacing, Quantity):
        raise TypeError("a row's spacing is a quantity in metres")
    return orders(spacing, wavelength(kinetic_energy, mass))
