"""Tier 13a: the strong point blast of Taylor and Sedov.

A sudden release of energy E at a point in a gas of uniform density rho drives a shock whose
radius, while the shock is strong (the gas ahead of it at rest and cold beside the gas behind),
depends on E, rho and t alone. Dimensional analysis leaves one combination with the units of a
length:

    R(t) = xi (E t^2 / rho)^(1 / (d + 2))

in d axes, rho a mass per unit length, area or volume, E the energy released (per unit length
across a plane's gas: a plane's disc is a line through it). The exponent 2 / (d + 2) is exact
for the self-similar strong blast; the constant xi depends on the gas's ratio of heats and
comes from the self-similar solution's integrals (Sedov 1946, 1959, chapter IV; Taylor 1950,
Proc. R. Soc. A 201, 159, for d = 3 and gamma = 1.4, xi = 1.033). This module gives the
exponent and the scale; xi is read from a run or a table, labelled as such where it is used.

The law holds while the shock is strong: once the shock's speed nears the gas's speed of
sound the blast becomes a sound wave and R grows like t (A13a.4.1).
"""

TIER = (13, "a")  # the tier that introduced this module

AXES = (1, 2, 3)


def exponent(axes):
    """The strong blast's exponent of t: 2 / (d + 2), exact (A13a.4.1)."""
    if axes not in AXES:
        raise ValueError(f"a blast spreads along 1, 2 or 3 axes, not {axes!r}")
    return 2.0 / (axes + 2.0)


def scale(energy, density, t, axes):
    """(E t^2 / rho)^(1 / (d + 2)), in metres: the strong blast's radius at time t over xi.

    energy in joules (per metre across a plane's gas), density a mass per unit length, area or
    volume, t in seconds since the release; plain numbers, all positive (A13a.4.1)."""
    if axes not in AXES:
        raise ValueError(f"a blast spreads along 1, 2 or 3 axes, not {axes!r}")
    if not (energy > 0.0 and density > 0.0 and t >= 0.0):
        raise ValueError("a blast's energy and the gas's density are positive, its time not negative")
    return (energy * t * t / density) ** (1.0 / (axes + 2.0))
