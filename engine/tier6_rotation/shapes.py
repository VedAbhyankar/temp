"""Shapes, for the first time a property of a body (A6.2): each gives the moment
of inertia of a body of that shape about its centre of mass, the mass spread
evenly over it.

- A Disc of radius r: I = 1/2 m r^2.
- A Box of width w and height h: I = m (w^2 + h^2) / 12. A thin rod of length L
  is a box of no height: m L^2 / 12.
- A Dumbbell of length L: two equal lumps at the ends of a rod with no mass of
  its own, I = m L^2 / 4. It is the one shape whose mass sits at two points, and
  a pull from far away acts on each lump (A6.6).

A shape here gives only the inertia and where its mass sits: each lump is a mass
and its place in the body's own frame, a vector from the centre. Where two shapes
touch is Tier 7's.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, require
from engine.tier1_vectors.vector import Vector, Vector2
from engine.tier2_dynamics.closed_form import checked_mass


def _length(value, role, zero_allowed=False):
    require(value, METRE, role)
    if value.lower < 0.0 or (not zero_allowed and value.lower <= 0.0):
        raise ValueError(
            f"{role} is surely {'nonnegative' if zero_allowed else 'positive'}, not {value!r}"
        )
    return value


class Disc:
    """A flat disc of radius r, its mass spread evenly."""

    __slots__ = ("radius",)

    def __init__(self, radius):
        self.radius = _length(radius, "a disc's radius")

    def inertia(self, mass):
        """About its centre: 1/2 m r^2 (A6.2)."""
        return checked_mass(mass) * self.radius * self.radius * 0.5

    def lumps(self, mass):
        """Where its mass sits for a pull from far away: all at the centre, the
        origin of its own frame (A6.6)."""
        return [(checked_mass(mass), Vector.zero(2, METRE))]

    def __repr__(self):
        return f"Disc(radius={self.radius})"


class Box:
    """A flat rectangle of width w (along the body's own x) and height h."""

    __slots__ = ("width", "height")

    def __init__(self, width, height):
        self.width = _length(width, "a box's width")
        self.height = _length(height, "a box's height", zero_allowed=True)

    def inertia(self, mass):
        """About its centre: m (w^2 + h^2) / 12 (A6.2)."""
        w, h = self.width, self.height
        return checked_mass(mass) * (w * w + h * h) / 12.0

    def lumps(self, mass):
        """Where its mass sits for a pull from far away: all at the centre, the
        origin of its own frame (A6.6)."""
        return [(checked_mass(mass), Vector.zero(2, METRE))]

    def __repr__(self):
        return f"Box(width={self.width}, height={self.height})"


class Dumbbell:
    """Two equal lumps at the ends of a massless rod of length L, along the body's
    own x."""

    __slots__ = ("length",)

    def __init__(self, length):
        self.length = _length(length, "a dumbbell's length")

    def inertia(self, mass):
        """About its centre: two lumps of m/2 at L/2, so m L^2 / 4 (A6.2)."""
        return checked_mass(mass) * self.length * self.length * 0.25

    def lumps(self, mass):
        """Half the mass at each end, (+L/2, 0) and (-L/2, 0) in the body's own
        frame (A6.6)."""
        half = checked_mass(mass) * 0.5
        end = Vector2(self.length * 0.5, 0.0 * METRE)
        return [(half, end), (half, -end)]

    def __repr__(self):
        return f"Dumbbell(length={self.length})"


SHAPES = (Disc, Box, Dumbbell)
