"""The electron double slit: de Broglie's wavelength of a beam at a given kinetic energy, both
non-relativistic and relativistic, and Tier 11d's two-slit intensity at that wavelength.

The probability of an arrival at place x on a screen a distance L from two slits a distance d
apart is the two-slit intensity (A11.69) normalised to its mean, with sin(theta) = x / sqrt(x^2 + L^2).
The sampling of arrivals, one electron at a time from a recorded seed, is the simulation's
(simulation/mechanics/wave_runs.py), since the engine draws nothing (A8).

Derivation: docs/notes/tier_notes/tier14a.md, "The electron double slit".
"""

TIER = (14, "a")  # the tier that introduced this module

import math

from physics.quantum.waves.constants import ELECTRON_MASS, PLANCK
from physics.electromagnetism.charge.units import SPEED_OF_LIGHT


def wavelength_nonrelativistic(kinetic_energy, mass=ELECTRON_MASS.value):
    """h / sqrt(2 m E), m, for a kinetic energy E in joules (A14a.5)."""
    return PLANCK.value / math.sqrt(2.0 * mass * kinetic_energy)


def wavelength_relativistic(kinetic_energy, mass=ELECTRON_MASS.value):
    """h / p with p^2 = 2 m E (1 + E / 2 m c^2), the relativistic momentum, m (A14a.5)."""
    rest = mass * SPEED_OF_LIGHT.value * SPEED_OF_LIGHT.value
    momentum_squared = 2.0 * mass * kinetic_energy * (1.0 + kinetic_energy / (2.0 * rest))
    return PLANCK.value / math.sqrt(momentum_squared)


def two_slit_intensity(x, separation, wavelength, distance):
    """cos^2(pi d sin(theta) / lambda), the two-slit intensity of lines (A11.69), normalised to
    1 at its maxima, at place x on a screen a distance `distance` from the slits; all in metres."""
    sin_theta = x / math.hypot(x, distance)
    return math.cos(math.pi * separation * sin_theta / wavelength) ** 2


def fringe_spacing(separation, wavelength, distance):
    """The spacing of the bright fringes near the axis, lambda L / d, m (small angles)."""
    return wavelength * distance / separation
