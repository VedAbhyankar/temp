"""Generalized coordinates: a name and a dimension for each, and the states they make.

A spring pendulum has a length and an angle, (r, theta): one Vector cannot hold both,
since Tier 1's components share one dimension (A1.4). Coordinates name each one and
its dimension; a State holds the places q, the velocities q_dot and the time t, in
Lagrange's form, and a PhaseState the places q and the momenta p, in Hamilton's.
Either holds floats (the run) or quantities (a reading).

Derivation: docs/notes/tier_notes/tier10.md, "Coordinates of your choosing".
"""

TIER = (10, "")  # the tier that introduced this module

from mathematics.core.quantity import SECOND, Dimension, Quantity, require
from mathematics.core.units_energy import JOULE


class Coordinates:
    """The coordinates of a system, each a name and a dimension: ("theta", 1), ("r", m)."""

    __slots__ = ("names", "dimensions")

    def __init__(self, *pairs):
        if not pairs:
            raise ValueError("a system has at least one coordinate")
        for name, dimension in pairs:
            if not isinstance(dimension, Dimension):
                raise TypeError(f"coordinate {name!r} needs a Dimension, not {dimension!r}")
        self.names = tuple(name for name, _ in pairs)
        self.dimensions = tuple(dimension for _, dimension in pairs)

    def __len__(self):
        return len(self.names)

    def velocity_dimensions(self):
        """Each coordinate's dimension per second."""
        return tuple(d / SECOND for d in self.dimensions)

    def momentum_dimensions(self):
        """Each momentum's dimension, dL/dq_dot: an energy over a velocity, J s / [q]."""
        return tuple(JOULE * SECOND / d for d in self.dimensions)

    def checked(self, values, role, per_second=0):
        """`values`, one quantity per coordinate of the right dimension; floats pass as they are.

        per_second: 1 for velocities; -1 for momenta, J s / [q]."""
        values = tuple(values)
        if len(values) != len(self):
            raise ValueError(f"{role} needs {len(self)} values, one per coordinate, not {values}")
        if not isinstance(values[0], Quantity):
            return tuple(float(v) for v in values)
        dimensions = {0: self.dimensions, 1: self.velocity_dimensions()}.get(
            per_second, self.momentum_dimensions()
        )
        for name, value, dimension in zip(self.names, values, dimensions):
            require(value, dimension, f"{role} {name}")
        return values

    def __repr__(self):
        return f"Coordinates{tuple(zip(self.names, map(str, self.dimensions)))}"


class State:
    """A system's state in Lagrange's form: places q, velocities q_dot, time t."""

    __slots__ = ("q", "q_dot", "t")

    def __init__(self, q, q_dot, t):
        self.q, self.q_dot, self.t = tuple(q), tuple(q_dot), t

    def __repr__(self):
        return f"State(q={self.q}, q_dot={self.q_dot}, t={self.t})"


class PhaseState:
    """A system's state in Hamilton's form: places q, momenta p, time t."""

    __slots__ = ("q", "p", "t")

    def __init__(self, q, p, t):
        self.q, self.p, self.t = tuple(q), tuple(p), t

    def flat(self):
        """(q_1, ..., q_n, p_1, ..., p_n): the point z of phase space."""
        return self.q + self.p

    def __repr__(self):
        return f"PhaseState(q={self.q}, p={self.p}, t={self.t})"
