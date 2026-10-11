"""Angles, and the directions they give vectors.

Angles are plain numbers, in radians (A1.9). sin() and cos() are summed from their
series with proven ranges (A1.8), for angles within 8 rad; reduced() brings any angle
there by whole turns first. polar() and spherical() build a velocity from a speed and
its angles, y up (A1.10).

Derivation: docs/tier_notes/tier1.md, "Angles, sines and cosines with proven ranges".
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, require
from engine.tier1_vectors.vector import Vector2, Vector3

PI = Quantity(math.pi, DIMENSIONLESS, 0.5 * math.ulp(math.pi))  # math.pi's range holds π
LARGEST_ANGLE = 8.0  # rad: the series is summed unreduced, its rounding growing as e^|x|
NEGLIGIBLE_TERM = 1e-20  # the series stops at the first term below this


def degrees(angle):
    """An angle given in degrees, as radians (A1.9)."""
    require(angle, DIMENSIONLESS, "an angle in degrees")
    return angle * PI / 180.0


def reduced(angle):
    """The angle brought into (-π, π] by whole turns, so that its sine and cosine can be summed.

        θ - 2π k, with k the nearest whole number of turns

    2π's own range is counted k times (A1.9).
    """
    require(angle, DIMENSIONLESS, "an angle")
    turns = round(angle.value / (2.0 * PI.value))  # A1.9: whole turns, 2π's range k times
    return angle - PI * (2.0 * turns) if turns else angle


def sin(angle):
    """The sine of an angle in radians, its range holding the exact value (A1.8)."""
    return _series(angle, first_power=1)


def cos(angle):
    """The cosine of an angle in radians, its range holding the exact value (A1.8)."""
    return _series(angle, first_power=0)


def _series(angle, first_power):
    """sin (first_power 1) or cos (first_power 0) by its Taylor series about 0 (A1.8).

    The range is widened by the first term left out and by the angle's own radius.
    """
    require(angle, DIMENSIONLESS, "an angle")
    if abs(angle.value) + angle.radius > LARGEST_ANGLE:  # A1.9
        raise ValueError(f"angle {angle} is beyond ±{LARGEST_ANGLE} rad: reduce it first")
    x = Quantity(angle.value)
    term = x if first_power == 1 else Quantity(1.0)
    total, power = term, first_power
    while True:
        term = -term * x * x / float((power + 1) * (power + 2))
        power += 2
        if abs(term).upper < NEGLIGIBLE_TERM:
            break
        total = total + term
    # term is now the first one left out: its size bounds everything left out.
    return total.widened_by(abs(term) + Quantity(angle.radius))


def polar(length, angle):
    """A two-axis vector of `length` at `angle` above the x axis, y up.

    length * (cos angle, sin angle)
    """
    return length * Vector2(cos(angle), sin(angle))


def spherical(length, elevation, azimuth):
    """A three-axis vector of `length`, `elevation` up from the level, `azimuth` from x to z.

        length * (cos e cos az, sin e, cos e sin az)

    y is up, and the azimuth turns from the x axis toward the z axis (A1.10).
    """
    level = cos(elevation)  # the unit direction's reach along the level ground
    return length * Vector3(level * cos(azimuth), sin(elevation), level * sin(azimuth))
