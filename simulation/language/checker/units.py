"""The units of the scene language, version 1: the rows of the unit table (L12) read as dimensions, angle
exponents and scales (L13), and the walk of a written unit (G16) over its parts.

A written unit is a syntax.Unit (section 2.6). unit_parts gives its (row, power) pairs: the numerator's powers
with sign +1, the denominator's with -1, and the ONE of a reciprocal (`1/s`) contributes no part. A row's scale is
an exact Fraction, or, for an enclosure or a measured unit (`deg`, `Da`), a named factor: the rational part is
multiplied exactly, and each named factor stays a name with its power, to be multiplied once by the literal's
arithmetic (B15a). Nothing here is a float.

The unit's dimension is the engine's mathematics.quantity.Dimension, and its angle exponent is the integer of
rule S11 (D6): the angle is a kind of its own, so rad, deg and 1 are three different types.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from mathematics.core.quantity import Dimension
from simulation.language.frontend import syntax
from simulation.language.frontend.tables import Unit as UnitRow


@dataclass(frozen=True)
class Scale:
    """The scale of a written unit to SI: an exact rational part, and the named factors (the enclosure and measured
    units) as pairs (name, power), sorted by name, with no power of zero."""

    exact: Fraction = Fraction(1)
    named: tuple = ()

    def __mul__(self, other: "Scale") -> "Scale":
        powers = dict(self.named)
        for name, power in other.named:
            powers[name] = powers.get(name, 0) + power
        return Scale(self.exact * other.exact, _sorted_nonzero(powers.items()))

    def __pow__(self, exponent: int) -> "Scale":
        if isinstance(exponent, bool) or not isinstance(exponent, int):
            raise TypeError(f"a scale is raised to a whole number, not {exponent!r}")
        return Scale(
            self.exact**exponent,
            _sorted_nonzero((name, power * exponent) for name, power in self.named),
        )


def _sorted_nonzero(pairs) -> tuple:
    return tuple(sorted((name, power) for name, power in pairs if power != 0))


def scale_of(row: UnitRow) -> Scale:
    """The scale of one unit row: its exact Fraction, or its name as the named factor of an enclosure or measured unit."""
    if row.scale is not None:
        return Scale(exact=Fraction(row.scale))
    return Scale(named=((row.name, 1),))


def dimension_of(row: UnitRow) -> Dimension:
    """The row's dimension: its exponents are in the order mass, length, time, current, temperature (L12)."""
    mass, length, time, current, temperature = row.exponents
    return Dimension(length=length, time=time, mass=mass, temperature=temperature, current=current)


def _power_value(exponent) -> int:
    if exponent is None:
        return 1
    value = int(exponent.value.text)
    return -value if exponent.minus is not None else value


def _unit_power(node: syntax.UnitPower, table: dict, sign: int) -> tuple:
    name = node.symbol.text
    if name not in table:
        raise KeyError(f"{name!r} is not a unit of this version's table")
    return table[name], sign * _power_value(node.exponent)


def unit_parts(unit: syntax.Unit, table: dict) -> tuple:
    """The (row, power) pairs of a written unit: the product above the slash with sign +1, the part below with -1.

    `table` maps a unit's name to its row (tables.load().units). A reciprocal's ONE is the identity and gives
    no part of its own."""
    parts = []
    if unit.product is not None:
        parts.extend(_unit_power(node, table, 1) for node in unit.product.powers)
    if unit.below is not None:
        below = unit.below
        group = (below.power,) if below.power is not None else below.group
        parts.extend(_unit_power(node, table, -1) for node in group)
    if unit.product is None and unit.below is None:
        raise ValueError("a unit has a product or a slash below it")
    return tuple(parts)
