"""Shapes, which a body has from Tier 6 on (A6.2).

Each gives its moment of inertia about its centre of mass, the mass spread evenly:

- a Disc of radius r: I = ½ m r²
- a Ball of radius r, a solid sphere moving in a plane through its centre: I = 2/5 m r²
- a Ring of radius r, a thin hoop, all its mass at the rim: I = m r²
- a Box of width w and height h: I = m (w² + h²) / 12, a thin rod when h is zero
- a Dumbbell of length L, two equal lumps at the ends of a massless rod: I = m L² / 4

Each also gives its lumps, where its mass sits for a pull from far away (A6.6). Where two
shapes touch is Tier 7's.

Derivation: docs/notes/tier_notes/tier6.md, "The moment of inertia".
"""

TIER = (6, "")  # the tier that introduced this module

from mathematics.core.quantity import METRE, require
from mathematics.geometry.vector import Vector, Vector2
from physics.dynamics.closed_form import POSITIVE, checked_mass


def _length(value, role, zero_allowed=False):
    """`value`, checked to be a surely positive length, or nonnegative if `zero_allowed`."""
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

    def inertia(self, mass, signs=POSITIVE):
        """Its moment of inertia about its centre (A6.2).

        I = ½ m r²
        """
        return checked_mass(mass, signs) * self.radius * self.radius * 0.5  # A2.2, as the universe has it

    def lumps(self, mass, signs=POSITIVE):
        """Where its mass sits for a pull from far away: all at its centre (A6.6)."""
        return [(checked_mass(mass, signs), Vector.zero(2, METRE))]  # A2.2, as the universe has it

    def __repr__(self):
        return f"Disc(radius={self.radius})"


class Ball(Disc):
    """A solid ball of radius r moving in a plane through its centre, its mass spread evenly.

    Its outline in the plane is a disc of radius r, so it touches as a Disc does (Tier 6
    re-opened for the cue ball: docs/notes/tier_notes/tier6.md, "Re-openings").
    """

    __slots__ = ()

    def inertia(self, mass, signs=POSITIVE):
        """Its moment of inertia about a diameter at right angles to the plane (A6.2).

        I = 2/5 m r²
        """
        return checked_mass(mass, signs) * self.radius * self.radius * 2.0 / 5.0  # A2.2

    def __repr__(self):
        return f"Ball(radius={self.radius})"


class Ring(Disc):
    """A thin ring (a hoop) of radius r, all its mass at its rim.

    Its outline in the plane is a disc of radius r, so it touches as a Disc does (Tier 6
    re-opened for the race down a ramp: docs/notes/tier_notes/tier6.md, "Re-openings"). Its mass sits
    at its centre for a pull from far away, as a disc's does, by symmetry (A6.6).
    """

    __slots__ = ()

    def inertia(self, mass, signs=POSITIVE):
        """Its moment of inertia about its centre (A6.2): every element at r.

        I = m r²
        """
        return checked_mass(mass, signs) * self.radius * self.radius  # A2.2, as the universe has it

    def __repr__(self):
        return f"Ring(radius={self.radius})"


class Box:
    """A flat rectangle of width w (along the body's own x) and height h."""

    __slots__ = ("width", "height")

    def __init__(self, width, height):
        self.width = _length(width, "a box's width")
        self.height = _length(height, "a box's height", zero_allowed=True)

    def inertia(self, mass, signs=POSITIVE):
        """Its moment of inertia about its centre (A6.2).

        I = m (w² + h²) / 12
        """
        w, h = self.width, self.height
        return checked_mass(mass, signs) * (w * w + h * h) / 12.0  # A2.2, as the universe has it

    def lumps(self, mass, signs=POSITIVE):
        """Where its mass sits for a pull from far away: all at its centre (A6.6)."""
        return [(checked_mass(mass, signs), Vector.zero(2, METRE))]  # A2.2, as the universe has it

    def __repr__(self):
        return f"Box(width={self.width}, height={self.height})"


class Dumbbell:
    """Two equal lumps at the ends of a massless rod of length L, along the body's own x."""

    __slots__ = ("length",)

    def __init__(self, length):
        self.length = _length(length, "a dumbbell's length")

    def inertia(self, mass, signs=POSITIVE):
        """Its moment of inertia about its centre, two lumps of m/2 at L/2 (A6.2).

        I = m L² / 4
        """
        return checked_mass(mass, signs) * self.length * self.length * 0.25  # A2.2, as the universe has it

    def lumps(self, mass, signs=POSITIVE):
        """Half the mass at each end, (+L/2, 0) and (-L/2, 0) in the body's own frame (A6.6)."""
        half = checked_mass(mass, signs) * 0.5  # A2.2, as the universe has it
        end = Vector2(self.length * 0.5, 0.0 * METRE)
        return [(half, end), (half, -end)]

    def __repr__(self):
        return f"Dumbbell(length={self.length})"


class LumpedRod:
    """A thin rod of length L along the body's own x, built of N equal lumps at the midpoints
    of N equal cells (A6.22). The lumps are the rod's mass as a pull from far away sees it."""

    __slots__ = ("length", "count")

    def __init__(self, length, count):
        self.length = _length(length, "a lumped rod's length")
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise ValueError(
                f"a lumped rod has a whole number of lumps, at least one, not {count!r} (A6.22)"
            )
        self.count = count

    def lumps(self, mass, signs=POSITIVE):
        """N lumps of m/N, the j-th at x = L (2j + 1 - N) / (2N): the midpoint of cell j (A6.22)."""
        each = checked_mass(mass, signs) * (1.0 / self.count)  # A2.2, as the universe has it
        n = self.count
        return [
            (each, Vector2(self.length * ((2 * j + 1 - n) / (2.0 * n)), 0.0 * METRE))
            for j in range(n)
        ]

    def inertia(self, mass, signs=POSITIVE):
        """Its moment of inertia about its centre, the sum of m_i x_i^2 over its lumps (A6.22).

        With the midpoints it is (m L^2 / 12)(1 - 1/N^2), so it falls short of the thin rod's
        m L^2 / 12 by m L^2 / (12 N^2).
        """
        total = None
        for mass_i, place in self.lumps(mass, signs):
            term = mass_i * place[0] * place[0]
            total = term if total is None else total + term
        return total

    def model_error(self, mass, signs=POSITIVE):
        """A6.22: the thin rod's m L^2/12 less this moment, m L^2 / (12 N^2): the lumps' whole
        model error, the criterion being the lump spacing against the rod's length, 1/N."""
        n = self.count
        return checked_mass(mass, signs) * self.length * self.length * (1.0 / (12.0 * n * n))

    def __repr__(self):
        return f"LumpedRod(length={self.length}, count={self.count})"


SHAPES = (Disc, Box, Dumbbell, LumpedRod)
