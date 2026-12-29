"""Surfaces and their friction: each body's surface, and each pair's two coefficients.

A body has a surface, named ("mild steel", "ice"); a pair of surfaces has a static and a
kinetic coefficient, each measured (a dataset's figure, with its source) or chosen. A pair
with no row in the table is frictionless (A8.16). Derivation:
docs/notes/tier_notes/tier8.md, "Friction in the scene".
"""

from mathematics.core.quantity import DIMENSIONLESS, Quantity, quoted, require
from physics.constraints.friction import OURS, Friction
from simulation.epistemic.data import Measurement

CHOSEN, MEASURED = "chosen", "measured"


class Coefficient:
    """One coefficient as the scene holds it: its value, a range, and where it came from.

    origin: CHOSEN, or MEASURED with `measurement` the dataset's figure; a figure with a
    stated sigma enters with its 3 sigma range (A0.40), one printed without enters with its
    precision as printed, half a unit of its last digit.
    """

    __slots__ = ("value", "origin", "measurement", "note")

    def __init__(self, given):
        if isinstance(given, Measurement):
            self.origin, self.measurement = MEASURED, given
            if given.sigma is not None:
                self.value, self.note = given.range, "its 3 sigma range"
            else:
                self.value, self.note = as_printed(given), "precision as printed"
        else:
            require(given, DIMENSIONLESS, "a coefficient of friction")
            self.value, self.origin, self.measurement, self.note = given, CHOSEN, None, ""

    def __repr__(self):
        return f"Coefficient({self.value}, {self.origin})"


def as_printed(measurement):
    """A figure printed without an uncertainty, as an input: its value with half a unit of its
    last printed digit, flagged "precision as printed" (docs/project/plans/decisions.md, 2). The
    printed digits are the shortest decimal that gives the figure's value."""
    return quoted(repr(measurement.value.value), DIMENSIONLESS)


class Pair:
    """A pair of surfaces' row of the table: its two Coefficients and its engine Friction."""

    __slots__ = ("static", "kinetic", "friction")

    def __init__(self, static, kinetic, rule=OURS, repose=None):
        self.static, self.kinetic = Coefficient(static), Coefficient(kinetic)
        self.friction = Friction(self.static.value, self.kinetic.value, rule, repose)  # A8.3, A8.24

    def __repr__(self):
        return f"Pair({self.static}, {self.kinetic})"


class Surfaces:
    """The scene's surfaces: each body's, and the table of pairs (A8.16)."""

    def __init__(self):
        self.of = {}  # object id -> surface name
        self.table = {}  # frozenset of one or two surface names -> Pair

    def set_surface(self, object_id, surface):
        """The body's surface, a name; None takes it away."""
        if surface is None:
            self.of.pop(object_id, None)
        else:
            if not isinstance(surface, str) or not surface:
                raise ValueError(f"a surface is named by a word, not {surface!r}")
            self.of[object_id] = surface

    def set_friction(self, first, second, static, kinetic, rule=OURS, repose=None):
        """The pair's two coefficients, each a quantity (chosen) or a Measurement (measured);
        None for both takes the row away (A8.3, A8.16); rule, the scene's A8.3; repose, a
        ReposeLaw for the static coefficient at rest, or None for a constant one (A8.24)."""
        key = frozenset((first, second))
        if static is None and kinetic is None:
            self.table.pop(key, None)
            return
        self.table[key] = Pair(static, kinetic, rule, repose)

    def pair(self, first_id, second_id):
        """The Pair two bodies meet with, or None: frictionless, a body with no surface or a
        pair with no row (A8.16)."""
        a, b = self.of.get(first_id), self.of.get(second_id)
        if a is None or b is None:
            return None
        return self.table.get(frozenset((a, b)))  # A8.16: no row, frictionless

    def removed(self, object_id):
        self.of.pop(object_id, None)


__all__ = ["CHOSEN", "MEASURED", "Coefficient", "Pair", "Quantity", "Surfaces", "as_printed"]
