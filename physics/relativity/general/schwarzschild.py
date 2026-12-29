"""The exact static clock rate of a Schwarzschild field, √(1 - r_s/r), beside the weak-field rate (A15a.1).

The Schwarzschild radius is r_s = 2 G M / c^2. For a static clock at r, the exact rate is √(1 - r_s/r).
With Φ = -G M / r, 1 + 2Φ/c^2 = 1 - r_s/r, so the weak-field rate and this one are the same function
of r; the forms differ in the spatial part of the metric, at the order Φ/c^2 (A15a.3).

Derivation: docs/notes/tier_notes/tier15a.md, "The exact form beside the weak field".
"""

TIER = (15, "a")  # the tier that introduced this module

from mathematics.core.quantity import METRE, require, sqrt
from mathematics.geometry.spacetime import C
from physics.gravitation.units import GM as GM_DIMENSION


def schwarzschild_radius(gm, c=C):
    """r_s = 2 G M / c^2, in metres: 8.87 mm for the Earth (A15a.1).

    gm: the product G M in m^3/s^2 (Tier 5)."""
    require(gm, GM_DIMENSION, "a gravitational parameter G M")
    return 2.0 * gm / (c * c)


def schwarzschild_rate(gm, r, c=C):
    """dτ/dt of a static clock at r in the exact Schwarzschild field: √(1 - r_s/r) (A15a.1).

    The clock stands outside its radius: r > r_s, so the square root has a value (A15a.1)."""
    require(r, METRE, "a radius r")
    r_s = schwarzschild_radius(gm, c)
    if (r_s / r).lower >= 1.0:  # A15a.1: the clock stands outside the Schwarzschild radius
        raise ValueError("a static clock stands outside its Schwarzschild radius (A15a.1)")
    return sqrt(1.0 - r_s / r)
