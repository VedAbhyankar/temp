"""A sphere of radius R beside a plate, at closest separation d, by the proximity-force approximation (A17a.4).

The approximation (Derjaguin 1934, unread for this tier). Each annulus of the sphere, of area 2 pi r dr, sits at
height h = d + r^2 / (2R) above the plate for r much less than R, and holds the plate-plate energy per area E(h).
With dh = r dr / R the energy is

    U(d) = 2 pi R integral from d to infinity of E(h) dh,     F = -dU/dd = 2 pi R E(d).

For the electromagnetic field between perfect conductors, E(h) = -pi^2 hbar c / (720 h^3) per area (Casimir 1948,
the derivation in docs/notes/tier_notes/tier17a.md: two polarisations, each a Dirichlet scalar's -pi^2 hbar c / (1440 h^3),
from the same mode sum as the 1+1 result of 17a). Then

    U(d) = -pi^3 hbar c R / (720 d^2),     F(d) = -pi^3 hbar c R / (360 d^3),

attractive (negative). The expansion is in d / R: the first correction is of relative order d / R, and the order is
reported by model_order; its coefficient is not used here (it is not read for this tier). Refused at d >= R (A17a.4),
where the expansion breaks down.
"""

TIER = (17, "a")  # the tier that introduced this module

import math

from mathematics.core.quantity import METRE, Quantity
from mathematics.core.units_energy import JOULE
from mathematics.core.units_oscillation import LIGHT
from physics.fields.units import HBAR

_PLATE = -math.pi * math.pi / 720.0  # E(d) = _PLATE hbar c / d^3 per area, the electromagnetic field


def _check(radius, distance):
    """A17a.4: the radius and the distance are above zero, and the distance is below the radius, d / R < 1."""
    if not radius.value > 0.0:
        raise ValueError(f"the sphere's radius is above zero, not {radius.value!r} m (A17a.4)")
    if not distance.value > 0.0:
        raise ValueError(f"the sphere's distance from the plate is above zero, not {distance.value!r} m (A17a.4)")
    if not distance.value < radius.value:
        ratio = distance.value / radius.value
        raise ValueError(f"the proximity expansion is in d / R below one, and d / R = {ratio!r} (A17a.4)")


def plate_energy_per_area(distance):
    """E(d) = -pi^2 hbar c / (720 d^3), in J/m^2: the electromagnetic field between two plates (A17a.4 for d > 0)."""
    if not distance.value > 0.0:
        raise ValueError(f"the plates' separation is above zero, not {distance.value!r} m (A17a.4)")
    value = _PLATE * HBAR.value * LIGHT.value / (distance.value**3)
    return Quantity(value, JOULE / (METRE * METRE))


def sphere_plate_energy(radius, distance):
    """U(d) = 2 pi R integral from d of E(h) dh = -pi^3 hbar c R / (720 d^2), in J (A17a.4)."""
    _check(radius, distance)
    value = 2.0 * math.pi * radius.value * _PLATE * HBAR.value * LIGHT.value / (2.0 * distance.value**2)
    return Quantity(value, JOULE)


def pfa_force(radius, distance):
    """F(d) = 2 pi R E(d) = -pi^3 hbar c R / (360 d^3), in N: the sphere drawn toward the plate (A17a.4)."""
    _check(radius, distance)
    value = 2.0 * math.pi * radius.value * _PLATE * HBAR.value * LIGHT.value / (distance.value**3)
    return Quantity(value, JOULE / METRE)


def model_order(radius, distance):
    """d / R: the order of the relative model error of pfa_force (its first correction is of this order, A17a.4).

    An order only: the coefficient of the first correction is not read for this tier."""
    _check(radius, distance)
    return distance.value / radius.value
