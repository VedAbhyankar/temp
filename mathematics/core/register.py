"""A fixed-point register: a number cut after a set count of binary places.

The Patriot's computer held 1/10 s in 24 bits, 23 of them after the binary point, and
dropped the rest. The cut is exact arithmetic: floor(x 2^k) / 2^k.

Derivation: docs/notes/tier_notes/tier0.md, "A clock that chops".
"""

TIER = (0, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import IndeterminateError, Quantity


def chopped(quantity, fraction_bits):
    """The quantity cut after `fraction_bits` binary places, toward zero, exactly:

        chop(x) = trunc(x 2^k) / 2^k

    Refused when the quantity's range spans a tick of the register, so that two
    cuts are possible (A0.44).
    """
    if not isinstance(fraction_bits, int) or not 0 <= fraction_bits <= 60:
        raise ValueError(f"a register keeps 0 to 60 binary places, not {fraction_bits!r}")
    scale = 2.0**fraction_bits  # a power of two: x * scale is exact
    low = math.trunc(quantity.lower * scale)
    high = math.trunc(quantity.upper * scale)
    if low != high:  # A0.44: the range holds two cuts, and the register keeps one
        raise IndeterminateError(
            f"{quantity!r} spans a tick of a {fraction_bits}-place register: its cut is "
            "undetermined (A0.44)"
        )
    return Quantity(low / scale, quantity.dimension)


def rounded_to_nearest(quantity, fraction_bits):
    """The quantity rounded to the nearest of the register's places, a half going away from zero:

        round(x) = sign(x) floor(|x| 2^k + 1/2) / 2^k

    Refused when the quantity's range spans a half-tick, so that two roundings are possible (A0.44 bent)."""
    if not isinstance(fraction_bits, int) or not 0 <= fraction_bits <= 60:
        raise ValueError(f"a register keeps 0 to 60 binary places, not {fraction_bits!r}")
    scale = 2.0**fraction_bits
    low = math.copysign(math.floor(abs(quantity.lower * scale) + 0.5), quantity.lower)
    high = math.copysign(math.floor(abs(quantity.upper * scale) + 0.5), quantity.upper)
    if low != high:  # A0.44 bent: the range holds two roundings, and the register keeps one
        raise IndeterminateError(
            f"{quantity!r} spans a half-tick of a {fraction_bits}-place register: its rounding is "
            "undetermined (A0.44)"
        )
    return Quantity(low / scale, quantity.dimension)


def held(quantity, fraction_bits, rule="chop"):
    """The quantity as a register holds it under the universe's rule for A0.44: cut toward zero (ours,
    "chop"), rounded to the nearest place ("nearest"), or kept as the real number it is ("exact")."""
    if rule == "chop":  # A0.44: ours, the register cuts
        return chopped(quantity, fraction_bits)
    if rule == "nearest":  # A0.44 bent
        return rounded_to_nearest(quantity, fraction_bits)
    if rule == "exact":  # A0.44 bent: no places are lost
        return quantity
    raise ValueError(f"a register cuts, rounds or keeps exactly, not {rule!r}")
