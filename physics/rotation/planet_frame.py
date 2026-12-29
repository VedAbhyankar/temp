"""A centred planet that turns, and the frame that turns with it (A5.45).

The scene's frame is inertial, its origin the planet's centre, x toward the planet's first
meridian at t = 0, z toward its north pole. The planet turns about z at its sidereal rate
Omega, its rotation angle theta = Omega t. A vector u of the scene read along the planet's
own axes is turned back by theta about the pole k, by Rodrigues's formula:

    R(a) u = cos a u + sin a (k x u) + (1 - cos a)(k . u) k,     u' = R(-theta) u

A place x the planet carries moves at Omega k x x. A body's place x and velocity v read in the
turning frame are

    x' = R(-theta) x,     v' = R(-theta) (v - Omega k x x)

and the second law there gains the centrifugal and Coriolis accelerations

    -Omega k x (Omega k x x'),     -2 Omega k x v'

(the frame turns steadily, so no Euler term). Every step is a Vector operation: a scalar
times a vector, a cross or a dot product. Derivation: docs/notes/tier_notes/tier5.md, "The turning
Earth: a frame centred on the planet".
"""

TIER = (6, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from mathematics.special import angles
from mathematics.geometry.vector import Vector3

_ONE, _ZERO = Quantity(1.0, DIMENSIONLESS), Quantity(0.0, DIMENSIONLESS)
POLE = Vector3(_ZERO, _ZERO, _ONE)  # k, the planet's axis, the scene's last (A5.45)
FIRST_MERIDIAN = Vector3(_ONE, _ZERO, _ZERO)  # the equator's point at longitude 0, t = 0


def turned(u, angle):
    """The vector u turned by `angle` about the pole, counterclockwise seen from the north
    (A5.45): cos a u + sin a (k x u) + (1 - cos a)(k . u) k."""
    reduced = angles.reduced(angle)  # A1.9: whole turns first
    c, s = angles.cos(reduced), angles.sin(reduced)
    return c * u + s * POLE.cross(u) + ((1.0 - c) * POLE.dot(u)) * POLE


def carried(x, rate):
    """The velocity of the place x the planet carries round: Omega k x x (A5.45)."""
    return rate * POLE.cross(x)


def ground_place(reach, latitude, longitude, angle, rate):
    """A place at distance `reach` from the centre, at geocentric `latitude` and at
    `longitude` east of the first meridian, the planet turned by `angle`, and its velocity
    (A5.45): x = reach R(longitude + angle)(cos lat i + sin lat k), v = Omega k x x."""
    meridian = angles.cos(latitude) * FIRST_MERIDIAN + angles.sin(latitude) * POLE
    x = reach * turned(meridian, longitude + angle)
    return x, carried(x, rate)


def seen(x, v, angle, rate):
    """A body at x moving at v, read in the frame turning with the planet (A5.45).

    Returns {"x": x', "v": v', "centrifugal": -Omega k x (Omega k x x'),
    "Coriolis": -2 Omega k x v'}, the last two accelerations.
    """
    place = turned(x, -angle)
    velocity = turned(v - carried(x, rate), -angle)
    spin_place = carried(place, rate)
    return {
        "x": place,
        "v": velocity,
        "centrifugal": -carried(spin_place, rate),
        "Coriolis": -2.0 * carried(velocity, rate),
    }
