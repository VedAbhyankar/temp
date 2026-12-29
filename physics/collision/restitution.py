"""A coefficient of restitution that falls with the normal impact speed (A7.23).

A law of the form

    e(v) = min(1, C (v / u)^(-p)),    v the impact's normal speed, C, p and u constants,

falls as the speed rises and is 1 at and below v_c = u C^(1/p). The contact solver reads e at
each impact, from the impact's own normal speed v = -u0 (the closing speed before the solve),
through `restitution_at`, as a range: e is monotone in v, so the end points of v's range give
e's range (the least e at the greatest speed, the greatest e at the least speed).

Outside the speeds a law is stated for, [lowest, highest], only the monotony of e bounds it: below
the lowest, e lies between the law at the lowest speed and 1; above the highest, e lies between 0
and the law at the highest speed. The range returned carries these bounds.

The constants C and p are Quantities: their radii are the uncertainty each carries, and the law's
range is taken over every corner of their box (e is monotone in each of them at each speed).
Derivation: docs/notes/tier_notes/tier7.md, "A restitution that depends on the speed".
"""

TIER = (7, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE_PER_SECOND, Quantity, between, require

REL = 2.0**-40  # the relative widening of each float bound: a power is rounded in binary64 (A7.23)


def _law(c, p, u, v):
    """min(1, c (v/u)^(-p)) at one float speed v, 1 at or below zero speed (A7.23)."""
    if v <= 0.0:
        return 1.0
    return min(1.0, c * (v / u) ** (-p))


class SpeedLaw:
    """A coefficient of restitution as a function of the normal impact speed (A7.23).

    coefficient: C, dimensionless, positive. exponent: p, dimensionless, positive.
    unit: u, a speed, positive: the scale the law's C is read against.
    lowest, highest: the speeds the law is stated for, metres a second, 0 < lowest <= highest.
    """

    __slots__ = ("coefficient", "exponent", "unit", "lowest", "highest")

    def __init__(self, coefficient, exponent, unit, lowest, highest):
        """Check the constants and the speeds the law is stated for (A7.23)."""
        require(coefficient, DIMENSIONLESS, "C in e = C (v/u)^(-p)")
        require(exponent, DIMENSIONLESS, "the exponent p in e = C (v/u)^(-p)")
        require(unit, METRE_PER_SECOND, "the speed u in e = C (v/u)^(-p)")
        require(lowest, METRE_PER_SECOND, "the lowest speed the law holds for")
        require(highest, METRE_PER_SECOND, "the highest speed the law holds for")
        if coefficient.lower <= 0.0 or exponent.lower <= 0.0 or unit.lower <= 0.0:
            raise ValueError("a restitution law's C, p and u are positive (A7.23)")
        if not 0.0 < lowest.value <= highest.value:
            raise ValueError("a restitution law holds between a lowest and a highest speed (A7.23)")
        self.coefficient, self.exponent, self.unit = coefficient, exponent, unit
        self.lowest, self.highest = lowest, highest

    @property
    def critical_speed(self):
        """v_c = u C^(1/p), the speed at which the law reaches 1, at the nominal constants."""
        return self.unit.value * self.coefficient.value ** (1.0 / self.exponent.value)

    def __repr__(self):
        """The law's constants and its range of speeds."""
        return (
            f"SpeedLaw(C = {self.coefficient}, p = {self.exponent}, u = {self.unit}, "
            f"{self.lowest} to {self.highest})"
        )

    def value(self, speed):
        """e at one float speed, at the nominal constants (A7.23)."""
        return _law(self.coefficient.value, self.exponent.value, self.unit.value, speed)

    def least(self):
        """The least e the law states, at its highest speed, at the nominal constants (A7.23)."""
        return self.value(self.highest.value)

    def describe(self):
        """The law in words, with its nominal critical speed and the speeds it holds between."""
        return (
            f"C (v/u)^(-p), 1 at and below v_c = {self.critical_speed / 0.01:.4g} cm/s, "
            f"{self.least():.3g} at {self.highest.value / 0.01:g} cm/s, between "
            f"{self.lowest.value / 0.01:g} and {self.highest.value / 0.01:g} cm/s stated"
        )

    def restitution(self, speed):
        """e's range for an impact whose normal speed lies in the range `speed` (A7.23).

        speed: a velocity quantity, its radius the uncertainty of the impact's speed. Returns
        a dimensionless Quantity holding e at every speed the range allows, and the monotone
        bounds of e where the range leaves the speeds the law is stated for.
        """
        require(speed, METRE_PER_SECOND, "an impact's normal speed")
        least, most = max(0.0, speed.lower), max(0.0, speed.upper)
        low_bound = self._least(most)
        high_bound = self._greatest(least)
        return _range(low_bound, high_bound)

    def _least(self, most):
        """The least e over speeds up to `most` (A7.23, the monotony bounds).

        Above the highest speed the law is not stated: e is at least 0. Below the lowest, e is
        at least its value at the lowest, since it does not fall as the speed falls.
        """
        if most > self.highest.value:
            return 0.0
        return self._corners(max(most, self.lowest.value), min)

    def _greatest(self, least):
        """The greatest e over speeds from `least` (A7.23, the monotony bounds).

        Below the lowest speed e may be as great as 1. Above the highest, e does not exceed its
        value at the highest.
        """
        if least < self.lowest.value:
            return 1.0
        return self._corners(min(least, self.highest.value), max)

    def _corners(self, speed, pick):
        """The law at `speed` over every corner of the constants' box, the `pick` of them (A7.23).

        e is monotone in C and in p, and in u, at each speed, so the extreme over the box is
        at a corner: the least takes the corners' least, the greatest their greatest.
        """
        found = None
        for c in (self.coefficient.lower, self.coefficient.upper):
            for p in (self.exponent.lower, self.exponent.upper):
                for u in (self.unit.lower, self.unit.upper):
                    e = _law(c, p, u, speed)
                    found = e if found is None else pick(found, e)
        return found


def _range(low, high):
    """The range from `low` to `high`, both in [0, 1], widened by REL in binary64 (A7.23).

    Its ends are kept within [0, 1] by shrinking the radius a unit in the last place where a
    rounding would take an end past 0 or 1: a restitution above 1 or below 0 is refused (A7.6).
    """
    low = max(0.0, low * (1.0 - REL))
    high = min(1.0, high * (1.0 + REL))
    middle = 0.5 * (low + high)
    radius = math.nextafter(max(high - middle, middle - low), math.inf)
    found = Quantity(middle, DIMENSIONLESS, radius)
    while radius > 0.0 and (found.upper > 1.0 or found.lower < 0.0):
        radius = math.nextafter(radius, 0.0)
        found = Quantity(middle, DIMENSIONLESS, radius)
    return found


def restitution_at(e, closing):
    """The restitution of a point whose closing speed before the solve is `closing` (A7.23).

    e: a Quantity (the same at every impact, A7.6) or a SpeedLaw read at the impact's normal
    speed v_n = -closing alone: not at a temperature, a size or the pair's history.
    """
    if isinstance(e, SpeedLaw):  # A7.23: e depends on the normal impact speed alone
        return e.restitution(-closing)
    return e


def envelope(values):
    """The range holding every e in `values`, the least lower end and the greatest upper end."""
    low = min(e.lower for e in values)
    high = max(e.upper for e in values)
    return between(Quantity(low, DIMENSIONLESS), Quantity(high, DIMENSIONLESS))


__all__ = ["SpeedLaw", "restitution_at", "envelope"]
