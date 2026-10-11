"""Angles, and the directions they give vectors.

A launch is given as a speed and an angle. Angles are plain numbers, in
radians; degrees() converts by π/180 (A1.9). π itself is held as math.pi, the
binary64 number nearest it, with half an ulp of range, which holds π.

Sine and cosine are summed from their series in Quantity arithmetic, every
rounding counted, until the next term is below 1e-20; the next term bounds the
rest (Lagrange's remainder, since every derivative of sin and cos is at most 1
in size), and an uncertain angle widens the result by its own range, since sin
and cos change no faster than their argument (A1.8). Angles beyond ±8 rad are
refused: reduce them first.

polar() and spherical() build velocity vectors from a speed and its angles,
with y up (A1.10).
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, require
from engine.tier1_vectors.vector import Vector2, Vector3

PI = Quantity(math.pi, DIMENSIONLESS, 0.5 * math.ulp(math.pi))
LARGEST_ANGLE = 8.0  # rad
NEGLIGIBLE_TERM = 1e-20


def degrees(angle):
    """An angle given in degrees, as radians (A1.9)."""
    require(angle, DIMENSIONLESS, "an angle in degrees")
    return angle * PI / 180.0


def sin(angle):
    """The sine of an angle in radians, its range holding the exact value (A1.8)."""
    return _series(angle, first_power=1)


def cos(angle):
    """The cosine of an angle in radians, its range holding the exact value (A1.8)."""
    return _series(angle, first_power=0)


def _series(angle, first_power):
    """sin (first power 1) or cos (first power 0) by its Taylor series about 0,
    at the angle's nominal value, widened by the remainder and by the angle's
    own range."""
    require(angle, DIMENSIONLESS, "an angle")
    if abs(angle.value) + angle.radius > LARGEST_ANGLE:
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
    """A two-axis vector of `length` at `angle` above the x axis (y up): the
    length times the unit vector (cos angle, sin angle)."""
    return length * Vector2(cos(angle), sin(angle))


def spherical(length, elevation, azimuth):
    """A three-axis vector of `length`, `elevation` above the level (y up), and
    `azimuth` turned from the x axis toward the z axis (A1.10): the length times
    the unit vector (cos e cos az, sin e, cos e sin az)."""
    level = cos(elevation)  # the unit direction's reach along the level ground
    return length * Vector3(level * cos(azimuth), sin(elevation), level * sin(azimuth))
