"""Floats rounded upward, for the declared error's bounds.

A bound worked in plain floats must stay at or above the exact value it stands for.
Each helper rounds up after every operation. Derivation: docs/notes/tier_notes/tier7.md,
"The ranges a contact carries".
"""

TIER = (7, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import Quantity


def nominal(q):
    """The quantity's value alone, its range dropped."""
    return Quantity(q.value, q.dimension)


def bound(q):
    """|q| at the far end of its range, as a float."""
    return max(abs(q.lower), abs(q.upper))


def up(value):
    """A float at or above the exact value a float result of one rounding stands for."""
    return math.nextafter(value, math.inf) if value else 0.0


def mul_up(*factors):
    """The product of nonnegative floats, rounded up at each multiplication."""
    product = 1.0
    for factor in factors:
        raw = product * factor
        if product > 0.0 and factor > 0.0 and raw == 0.0:
            product = math.nextafter(0.0, math.inf)
        else:
            product = up(raw)
    return product


def sum_up(values):
    """The sum of nonnegative floats, correctly rounded, then raised one step."""
    return up(math.fsum(values))


def spread(q, centre):
    """How far q's range reaches from the nominal value of `centre`, rounded up."""
    c = centre.value
    return up(max(q.upper - c, c - q.lower, 0.0))
