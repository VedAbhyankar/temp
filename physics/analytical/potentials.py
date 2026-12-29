"""Potential energies a system's L uses, written for either arithmetic.

planet_pull is Tier 5's planet (A5.27): a sphere of G M and radius R, its centre straight
below the origin, its potential zero at the ground there. Near the ground r - R is tiny
beside r and R, and r - R worked as written loses about R times the unit roundoff, 1.4 nm
on the Earth, 14 nJ for a kilogram: more than a pendulum's energy is checked to. Written
    r - R = (|x|^2 + 2 R y) / (r + R),
the same number loses nothing to cancellation.

Derivation: docs/notes/tier_notes/tier10.md, "The planet's pull in a Lagrangian".
"""

TIER = (10, "")  # the tier that introduced this module

from mathematics.core.numbers import power, sqrt


def planet_pull(mass, place, gm, radius):
    """U = G M m (r - R) / (r R), r the distance from the planet's centre at depth R below
    the origin, y up (A5.27), with r - R = (|x|^2 + 2 R y) / (r + R)."""
    rise = place.dot(place) + 2.0 * radius * place[1]
    r = sqrt(rise + radius * radius)
    return gm * mass * rise / (radius * r * (r + radius))


def central_power(strength, exponent, r):
    """U = -k r^(1-n) / (n - 1) for a central pull k / r^n, n other than 1 (A10.16); the
    inverse square, n = 2, gives -k / r."""
    if exponent == 2:
        return -strength / r

    return -strength * power(r, 1.0 - exponent) / (exponent - 1.0)
