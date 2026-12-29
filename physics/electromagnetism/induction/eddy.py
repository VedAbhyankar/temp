"""Eddy currents in a copper tube as a stack of rings: the brake a falling magnet feels.

A point magnet of moment p moves at v along the axis of a tube (inner radius a1, outer a2,
conductivity sigma). By symmetry the eddy currents run in circles round the axis, so the wall
is a stack of rings, each of height dz and thickness dr (A11.29). A ring at radius r and
height z from the magnet has the EMF v |dPhi/dz| and the resistance 2 pi r / (sigma dr dz).
Where each ring's L/R is short beside the magnet's passage it carries EMF/R (the resistive
limit), and the heat it makes is the drag's work:

    F = v sigma sum over rings of (dPhi/dz)^2 dr dz / (2 pi r)
      -> (45 mu0^2 p^2 sigma v / 1024) (1/3)(a1^-3 - a2^-3)       (the whole wall)
      -> 45 mu0^2 p^2 sigma w v / (1024 a^4)                       (a thin wall w at a)

Derivation: docs/notes/tier_notes/tier11b.md, "Brakes made of copper".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, Quantity, require
from mathematics.special.angles import PI
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.special.elementary import exp
from physics.electromagnetism.charge.units import AMPERE_METRE_SQUARED, MU0, OHM
from physics.electromagnetism.induction.flux import dipole_flux_on_axis, slope

SIEMENS_PER_METRE = DIMENSIONLESS / (OHM * METRE)
REACH = 30.0  # the stack runs this many outer radii either side of the magnet
TAIL = 1e-10  # (128/(35 pi)) REACH^-7 = 5.3e-11: the share of the drag beyond the reach


def drag_coefficient_of_wall(moment, inner, outer, conductivity):
    """F / v for the whole wall in the resistive limit, in closed form (A11.29).

    k = (45 mu0^2 p^2 sigma / 1024) (1/3)(a1^-3 - a2^-3)"""
    require(moment, AMPERE_METRE_SQUARED, "a magnetic moment")
    require(conductivity, SIEMENS_PER_METRE, "a conductivity")
    if inner.lower <= 0.0 or (outer - inner).lower <= 0.0:  # A11.29: a wall has a thickness
        raise ValueError(f"a tube's wall runs from 0 < a1 < a2, not {inner!r} to {outer!r}")
    spread = 1.0 / (inner * inner * inner) - 1.0 / (outer * outer * outer)
    return 45.0 / 1024.0 * MU0 * MU0 * moment * moment * conductivity * spread / 3.0


def thin_tube_drag_coefficient(moment, radius, wall, conductivity):
    """F / v of a thin tube, 45 mu0^2 p^2 sigma w / (1024 a^4): the wall's limit as w/a -> 0."""
    require(wall, METRE, "a wall's thickness")
    a4 = radius * radius * radius * radius
    return 45.0 / 1024.0 * MU0 * MU0 * moment * moment * conductivity * wall / a4


def magnetic_reynolds_number(conductivity, wall, speed):
    """mu0 sigma w v / 2: the tube's own time constant, mu0 sigma w a / 2, over the magnet's
    passage, a / v. Far below 1, each ring carries EMF/R; the drag's share left out by that
    limit is of this size (A11.29)."""
    require(speed, METRE_PER_SECOND, "a speed")
    return 0.5 * MU0 * conductivity * wall * abs(speed)


class TubeOfRings:
    """A tube's wall as layers x slices of coaxial rings round a magnet on its axis (A11.29).

    The magnet must sit on the axis: a conductor without the axial symmetry has eddy currents
    off circles, and is refused. Refining doubles both counts."""

    def __init__(self, inner, outer, conductivity, layers=4, slices=600):
        require(inner, METRE, "a tube's inner radius")
        require(outer, METRE, "a tube's outer radius")
        require(conductivity, SIEMENS_PER_METRE, "a conductivity")
        if (outer - inner).lower <= 0.0:  # A11.29: a wall has a thickness
            raise ValueError(f"the outer radius {outer!r} exceeds the inner {inner!r}")
        self.inner, self.outer, self.conductivity = inner, outer, conductivity
        self.layers, self.slices = layers, slices

    def _sum(self, moment, layers, slices):
        thickness = (self.outer - self.inner) / layers
        height = 2.0 * REACH * self.outer / slices
        total = None
        for j in range(layers):
            r = self.inner + (j + 0.5) * thickness

            def flux(z, r=r):
                return dipole_flux_on_axis(moment, r, z)

            for k in range(slices):
                z = -REACH * self.outer + (k + 0.5) * height
                s = slope(flux, z)
                term = s * s * thickness * height / (2.0 * PI * r)
                total = term if total is None else total + term
        return self.conductivity * total

    def drag_coefficient(self, moment, offset=None):
        """F / v by the ring stack, its range widened by the gap to a stack of half the rings
        in each direction: an estimate, the refinement's (A11.29).

        offset: the magnet's distance from the axis; any value but zero is refused."""
        require(moment, AMPERE_METRE_SQUARED, "a magnetic moment")
        if offset is not None and (offset.value != 0.0 or offset.radius != 0.0):  # A11.29
            raise ValueError("a magnet off the tube's axis breaks the symmetry the rings need")
        fine = self._sum(moment, self.layers, self.slices)
        coarse = self._sum(moment, max(1, self.layers // 2), self.slices // 2)
        gap = fine - coarse
        tail = TAIL * abs(fine)  # A11.29: the rings beyond the reach, proven below this share
        return fine.widened_by(Quantity(abs(gap.value) + gap.radius, gap.dimension) + tail)


def terminal_speed(weight, drag_coefficient):
    """v_t = W / k: the speed at which the brake's push matches the weight."""
    require(weight, NEWTON, "a weight")
    return weight / drag_coefficient


def falling_speed(weight, mass, drag_coefficient, t):
    """v(t) = v_t (1 - e^(-t k / m)) of a magnet released from rest in the tube."""
    require(mass, KILOGRAM, "a mass")
    vt = terminal_speed(weight, drag_coefficient)
    return vt * (1.0 - exp(-(t * drag_coefficient / mass)))
