"""Light scattered by molecules far smaller than its wavelength: why the sky is blue.

Each molecule is a dipole shaken by the passing field; it radiates in proportion to the
square of its acceleration, so the scattered power rises as omega^4, as 1/lambda^4 (Rayleigh,
1871). The cross-section of one molecule follows from the gas's index (A11.74):

    sigma = (24 pi^3 / (lambda^4 N^2)) ((n^2 - 1) / (n^2 + 2))^2 F

N: molecules per cubic metre at which n was measured; F: King's factor for the molecules'
departure from spheres. Sunlight crossing an air mass m keeps e^(-tau m) of each colour; at
sunset m is near 40 and the blue is gone.

Derivation: docs/notes/tier_notes/tier11d.md, "The blue sky and the red Sun".
"""

TIER = (11, "d")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, require, sqrt
from mathematics.special import trigonometric as functions

PER_CUBIC_METRE = DIMENSIONLESS / (METRE * METRE * METRE)
PER_SQUARE_METRE = DIMENSIONLESS / (METRE * METRE)


def cross_section(wavelength, n, density, king=1.0):
    """One molecule's Rayleigh cross-section, from the gas's index at a density (A11.74)."""
    lam = require(wavelength, METRE, "a wavelength")
    require(density, PER_CUBIC_METRE, "a number density")
    ratio = (n * n - 1.0) / (n * n + 2.0)
    pi = functions.PI
    return pi * pi * pi * 24.0 / (lam * lam * lam * lam * density * density) * ratio * ratio * king


def optical_depth(cross, column):
    """tau = sigma times the molecules in a column of unit area (A11.74)."""
    return cross * require(column, PER_SQUARE_METRE, "a column")


def transmitted(depth, air_mass):
    """The share of a beam kept through `air_mass` atmospheres: e^(-tau m) (A11.74)."""
    return functions.exp(-(depth * air_mass))


def air_mass(zenith, radius, thickness):
    """The path through a uniform shell of `thickness` on a sphere of `radius`, in thicknesses,
    for a ray at `zenith` from the vertical (A11.74):

        m = sqrt((R cos z / H)^2 + 2 R / H + 1) - R cos z / H

    1/cos z near the zenith; about 40 at the horizon for H = 8 km."""
    ratio = require(radius, METRE, "a radius") / require(thickness, METRE, "a thickness")
    lean = ratio * functions.cos(zenith)
    return sqrt(lean * lean + ratio * 2.0 + 1.0) - lean


def colour_ratio(short, long):
    """How much more strongly the shorter wavelength scatters: (lambda_long / lambda_short)^4."""
    ratio = require(long, METRE, "a wavelength") / require(short, METRE, "a wavelength")
    return ratio * ratio * ratio * ratio


def scattered_pattern(angle):
    """The power scattered at `angle` from the beam, over its mean, for unpolarized light, and
    the share polarized (A11.74):

        I(theta) ~ (1 + cos^2 theta) / 2,  P = sin^2 theta / (1 + cos^2 theta)

    Wholly polarized at 90°: the sky's band that a polarizer darkens."""
    c, s = functions.cos(angle), functions.sin(angle)
    return (1.0 + c * c) * 0.5, s * s / (1.0 + c * c)
