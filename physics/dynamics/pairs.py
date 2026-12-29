"""Newton's third law: what two bodies do to each other comes as a pair (A2.18).

The push the first body gives the second and the push the second gives the first are
equal and opposite at one instant, F_12 = -F_21, so a pair adds nothing to the two
bodies' total. The same holds for a pair's time integral, a push over an instant.

Derivation: docs/notes/tier_notes/tier2.md, "The third law, registered".
"""

TIER = (2, "")  # the tier that introduced this module

from mathematics.core.enforcement import enforce
from mathematics.geometry.vector import Vector


def reaction(action):
    """The push a body returns for `action`, at the same instant (A2.18).

    F_21 = -F_12
    """
    return -_checked(action, "a push")


def imbalance(on_first, on_second):
    """What a pair leaves over, F_12 + F_21: zero by the third law (A2.18)."""
    return _checked(on_first, "a pair's first push") + _checked(on_second, "its second push")


def balanced(on_first, on_second):
    """Whether a pair's sum holds zero within its ranges, on every axis (A2.18).

    on_first, on_second: a pair of forces, or of their integrals over an instant
    """
    return all(part.lower <= 0.0 <= part.upper for part in imbalance(on_first, on_second))


def _checked(value, role):
    enforce("A1.1", isinstance(value, Vector),  # a type
            f"{role} is a vector, not {value!r}", TypeError)  # fmt: skip
    return value
