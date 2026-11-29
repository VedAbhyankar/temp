"""Fluctuations: how much a quantity of a system in equilibrium wanders about its mean, and
how that wandering is fixed by the system's response.

The count in part of a box. N molecules in a box, each in a part of share p of it. Were they
independent, the count in the part would be binomial: ⟨ΔN_p²⟩ = N p (1 - p). Molecules that
take room crowd one another out and the count wanders less, by the structure factor at long
wavelengths, S(0) = k T (∂n/∂P)_T, the gas's compressibility in units of the ideal gas's
(Ornstein and Zernike 1914; Einstein 1910 for the opalescence it causes):

    ⟨ΔN_p²⟩ = N p (1 - p) S(0),   S(0) = 1 / [d(η Z)/dη],

since n Z = P / k T and η is in proportion to n. For Henderson's discs and Carnahan and
Starling's spheres, S(0) is 0.92 at η = 0.02 in a plane, 0.33 at η = 0.25, and 0.46 at η = 0.1 in space. The formula
holds for a part many molecules wide; its model error, the crowding at the part's edges and
the equation of state's own, is held at MODEL_ERROR (A12.93).

The energy at a temperature. A system that exchanges energy with a bath has
⟨ΔE²⟩ = k T² C, its heat capacity; the Ising lattice's C is read this way.

The relative size of either falls as 1/√N: in a mole, a part in 10¹². Plain numbers.

Derivation: docs/notes/tier_notes/tier12.md, "Fluctuations".
"""

TIER = (12, "")  # the tier that introduced this module

import math

MODEL_ERROR = 0.03  # A12.93: S(0) for a part many molecules wide, within 3 percent


def structure_factor(axes, eta):
    """S(0) = 1 / [d(η Z)/dη] for hard discs (two axes) or spheres (three) (A12.93), the
    slope taken by hand from each closed form:

        Henderson:  d(η Z)/dη = (1 + 3η²/8)/(1 - η)² + 2η (1 + η²/8)/(1 - η)³,
        Carnahan and Starling:  d(η Z)/dη = (1 + 4η + 4η² - 4η³ + η⁴)/(1 - η)⁴.
    """
    if not 0.0 <= eta < 0.5:  # A12.93: a fluid, below where discs and spheres freeze
        raise ValueError(f"a packing within 0 and 0.5, not {eta}")
    if axes == 2:
        slope = (1 + 3 * eta**2 / 8) / (1 - eta) ** 2 + 2 * eta * (1 + eta**2 / 8) / (1 - eta) ** 3
    elif axes == 3:
        slope = (1 + 4 * eta + 4 * eta**2 - 4 * eta**3 + eta**4) / (1 - eta) ** 4
    else:  # A12.93: a fluid of discs or spheres
        raise ValueError(f"S(0) in two or three axes, not {axes}")
    return 1.0 / slope


def part_variance(count, share, axes, eta):
    """⟨ΔN_p²⟩ = N p (1 - p) S(0): the count's variance in a part of share p (A12.93)."""
    if not 0.0 < share < 1.0:  # A12.93: a part, smaller than the box
        raise ValueError(f"a share within 0 and 1, not {share}")
    return count * share * (1.0 - share) * structure_factor(axes, eta)


def energy_variance(heat_capacity, temperature, boltzmann):
    """⟨ΔE²⟩ = k T² C, for a system at the temperature of its bath."""
    return boltzmann * temperature * temperature * heat_capacity
