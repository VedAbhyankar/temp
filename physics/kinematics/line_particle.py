"""Particle1D: a point on one straight line, described by kinematics alone.

Derivation: docs/notes/tier_notes/tier0.md, "Forward Euler and its declared error".
"""

TIER = (0, "")  # the tier that introduced this module

from mathematics.core.enforcement import INPUT, decide, enforce
from mathematics.linalg.lattice import cells_of, whole_cells
from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    require,
)


class Particle1D:
    """A point moving along one straight line (A0.13).

    Enforces A0.13, A0.14, A0.1. Proof: tier0.md, "Methods and proofs", `line_particle.py`, Particle1D."""

    __slots__ = ("_x", "_v", "_a")

    def __init__(self, x, v, a):
        self.x = x
        self.v = v
        self.a = a

    @property
    def x(self):
        return self._x

    @x.setter
    def x(self, value):
        self._x = require(value, METRE, "a position x")

    @property
    def v(self):
        return self._v

    @v.setter
    def v(self, value):
        self._v = require(value, METRE_PER_SECOND, "a velocity v")

    @property
    def a(self):
        return self._a

    @a.setter
    def a(self, value):
        self._a = require(value, METRE_PER_SECOND_SQUARED, "an acceleration a")

    def step(self, dt, backward=False, cell=None):
        """Advance by dt with forward Euler, declaring the error it leaves out (A0.16).

            x += v*dt, its range widened by 0.5*|a|*dt**2
            v += a*dt

        Enforces A0.16, A0.15, A0.3, A0.4, A0.17, A0.1. Proof: tier0.md, "Methods and proofs", `line_particle.py`, step."""
        require(dt, SECOND, "a time step dt")  # A0.2: the step is the one discreteness; its error is declared
        enforce("A0.17", decide(dt, "<" if backward else ">", Quantity(0.0, SECOND)),  # A0.17: dt surely of the universe's sign
                f"time only steps {'backward' if backward else 'forward'}: dt must be surely "
                f"{'negative' if backward else 'positive'}, not {dt!r}", ValueError, lift=INPUT)  # fmt: skip
        if cell is not None:  # A0.2 bent: space is a lattice, and a step is a whole number of cells
            moved, kicked = cells_of(self._v * dt, cell), cells_of(self._a * dt * dt, cell)
            enforce("A0.2", whole_cells(self._x, cell) and whole_cells(self._v * dt, cell)
                    and whole_cells(self._a * dt * dt, cell),  # A0.2: place, v dt and a dt^2 in whole cells
                    f"on a lattice of cells {cell!r} a place is whole cells, a velocity whole cells a tick: "
                    f"this step moves {moved!r} cells and changes the velocity by {kicked!r} cells a tick",
                    ValueError, lift=INPUT)  # fmt: skip
        truncation = 0.5 * abs(self._a) * dt * dt  # A0.16: Euler's error this step, a held (A0.15)
        self._x = (self._x + self._v * dt).widened_by(truncation)
        self._v = self._v + self._a * dt
