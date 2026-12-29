"""The weak-field metric of a static Newtonian potential (A15a.1, A15a.2).

    ds^2 = -(1 + 2 Φ/c^2) c^2 dt^2 + (1 - 2 Φ/c^2) dx^2

The potential Φ is Tier 5's Newtonian potential of a fixed mass at the origin, -G M / r, in m^2/s^2.
The metric holds to the first order in Φ/c^2; its two components below are exact for the given Φ.

Derivation: docs/notes/tier_notes/tier15a.md, "The weak-field metric".
"""

TIER = (15, "a")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, Dimension, decimal, require
from physics.gravitation.units import GM as GM_DIMENSION
from mathematics.geometry.spacetime import C

POTENTIAL = Dimension(length=2, time=-2)  # m^2/s^2: a potential energy per kilogram (A15a.2)
HALF = decimal("0.5", DIMENSIONLESS)  # the edge of the weak field: |Φ|/c^2 below one half (A15a.1)


def newtonian_potential(gm, r):
    """The potential Φ = -G M / r of a fixed mass at the origin, in m^2/s^2 (A15a.2).

    gm: the product G M, Tier 5's gravitational parameter in m^3/s^2.
    r: the distance from the mass, above zero (A15a.2).
    """
    require(gm, GM_DIMENSION, "a gravitational parameter G M")
    require(r, METRE, "a distance from the source")
    if r.lower <= 0.0:  # A15a.2: the mass is a point at the origin, a distance from it
        raise ValueError("a distance from a point source is above zero (A15a.2)")
    return -(gm / r)


def weak_field_ratio(phi, c=C):
    """Φ/c^2, dimensionless, whose range must lie inside (-1/2, 1/2) (A15a.1).

    At the edge, 1 + 2 Φ/c^2 reaches zero, and the metric's square root has no value there.
    """
    require(phi, POTENTIAL, "a potential Φ")
    u = phi / (c * c)
    if u.upper >= HALF.value or u.lower <= -HALF.value:  # A15a.1: the edge of the weak field
        raise ValueError(f"the weak field holds for |Φ|/c^2 below 1/2, here {u} (A15a.1)")
    return u


def next_order(gm, r, c=C):
    """(G M / (r c^2))^2 at the distance r from a fixed mass: the term the first-order metric
    leaves out (A15a.3), dimensionless. The weak field's own check runs first, so a field past
    A15a.1's edge is refused here by name (A15a.1, A15a.2)."""
    u = weak_field_ratio(newtonian_potential(gm, r), c)  # Φ/c^2, inside (-1/2, 1/2)
    return u * u


def metric_components(phi, c=C):
    """g_tt and g_xx at a place, dimensionless: -(1 + 2u) and 1 - 2u, with u = Φ/c^2 (A15a.1).

    At Φ = 0 both give Tier 13b's flat metric: -1 and 1 (A13.2).
    """
    u = weak_field_ratio(phi, c)
    return -(1.0 + 2.0 * u), 1.0 - 2.0 * u
