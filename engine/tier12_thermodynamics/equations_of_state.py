"""Equations of state: the ideal gas, and hard discs and spheres that take room.

Z = P V / (N k T). The ideal gas has Z = 1. Hard discs have Z = 1 + 2η + O(η²), and
Henderson's (1 + η²/8) / (1 - η)² beyond; hard spheres Z = 1 + 4η + O(η²), and Carnahan and
Starling's (1 + η + η² - η³) / (1 - η)³. Each closed form past the second virial term is an
estimate with its own model error (A12.19). Plain numbers.

Derivation: docs/tier_notes/tier12.md, "The gas laws as limits".
"""

import math


def packing_fraction(count, radius, size, axes):
    """η, the share of the box the discs (or spheres) cover: N π r² / A, N (4/3) π r³ / V."""
    one = math.pi * radius**2 if axes == 2 else 4.0 / 3.0 * math.pi * radius**3
    return count * one / size


def ideal_pressure(count, temperature, size, boltzmann):
    """P = N k T / V: in a plane a force per length, in space per area."""
    return count * boltzmann * temperature / size


def hard_disc_z(eta):
    """Henderson's compressibility factor for hard discs, (1 + η²/8) / (1 - η)² (A12.19)."""
    return (1.0 + eta * eta / 8.0) / (1.0 - eta) ** 2


def hard_sphere_z(eta):
    """Carnahan and Starling's for hard spheres, (1 + η + η² - η³) / (1 - η)³ (A12.19)."""
    return (1.0 + eta + eta * eta - eta**3) / (1.0 - eta) ** 3


def z_of(axes, eta):
    """The compressibility factor of hard discs (two axes) or hard spheres (three)."""
    if axes == 2:
        return hard_disc_z(eta)
    if axes == 3:
        return hard_sphere_z(eta)
    raise ValueError(f"Z is given for two or three axes, not {axes}")


def second_virial_z(axes, eta):
    """The first correction alone: 1 + 2η in a plane, 1 + 4η in space."""
    return 1.0 + (2.0 if axes == 2 else 4.0) * eta


def contact_value(axes, eta):
    """g(σ), how much more often discs meet than in a gas of points: (Z - 1) / (2η) in a
    plane, (Z - 1) / (4η) in space."""
    return (z_of(axes, eta) - 1.0) / ((2.0 if axes == 2 else 4.0) * eta)


def sound_speed(axes, eta, temperature, mass, boltzmann):
    """The adiabatic speed of sound in hard discs or spheres at packing fraction η.

        c² = (k T / m) [d(η Z)/dη + 2 Z² / d]

    with d the number of axes; for Z = 1 it is (1 + 2/d) k T / m: √(2kT/m) in a plane,
    √(5kT/3m) in space. The slope is a central difference of step 10⁻⁶, its error near
    10⁻¹²."""
    step = 1e-6
    z = z_of(axes, eta)
    slope = ((eta + step) * z_of(axes, eta + step) - (eta - step) * z_of(axes, eta - step)) / (
        2.0 * step
    )
    return math.sqrt(boltzmann * temperature / mass * (slope + 2.0 * z * z / axes))
