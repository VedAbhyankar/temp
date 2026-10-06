"""The calculators of Tier 11a's scenes, each a closed form or a proven bracket.

- pith_ball_angle: two charged balls on threads, by bisection with ranges.

Derivation: docs/tier_notes/tier11a.md, "Two pith balls" and "Four motions in fields".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    Quantity,
    between,
    require,
)
from engine.tier1_vectors import angles
from engine.tier11a_charge.coulomb import OURS
from engine.tier11a_charge.units import COULOMB


def _tan_sin_squared(theta):
    """tan theta sin^2 theta = sin^3 theta / cos theta, rising strictly on (0, pi/2)."""
    s, c = angles.sin(theta), angles.cos(theta)
    return s * s * s / c


def pith_ball_angle(charge, length, mass, gravity, law=OURS):
    """The angle each thread makes with the vertical, two equal balls of equal charge.

        tan theta sin^2 theta = k q^2 / (4 L^2 m g)

    The left side rises strictly on (0, pi/2), so the root is one; each halving keeps it in
    its bracket, and the bracket is the proven range (A11.3).
    """
    require(charge, COULOMB, "a charge")
    require(length, METRE, "a thread's length")
    target = law.sign * law.k * charge * charge / (4.0 * length * length * mass * gravity)
    require(target, DIMENSIONLESS, "the pith balls' ratio")
    if target.lower <= 0.0:  # A11.18: like charges that attract hang together
        raise ValueError("the balls hang apart only where like charges push")
    low, high = 0.0, 1.57  # just short of pi/2, where tan theta sin^2 theta = 1255.8
    if _tan_sin_squared(Quantity(high)).lower <= target.upper:
        raise ValueError(f"the balls' ratio {target!r} puts the threads beyond 1.57 rad")
    for _ in range(200):
        middle = 0.5 * (low + high)
        if middle in (low, high):
            break
        found = _tan_sin_squared(Quantity(middle))
        if found.upper < target.lower:
            low = middle
        elif found.lower > target.upper:
            high = middle
        else:
            break  # the ranges overlap: the bracket is as narrow as they allow
    return _narrowed(low, high, target)


def _narrowed(low, high, target):
    """The bracket [low, high] tightened from each end while its ends stay proven."""
    for _ in range(80):
        step = 0.5 * (high - low)
        if step <= 0.0:
            break
        moved = False
        if _tan_sin_squared(Quantity(low + 0.5 * step)).upper < target.lower:
            low, moved = low + 0.5 * step, True
        if _tan_sin_squared(Quantity(high - 0.5 * step)).lower > target.upper:
            high, moved = high - 0.5 * step, True
        if not moved:
            break
    return between(Quantity(low), Quantity(high))
