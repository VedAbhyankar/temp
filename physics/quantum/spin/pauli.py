"""The Pauli matrices as named operators, and the spin operator along a unit direction (A14c.1).

sigma_x, sigma_y and sigma_z are the 2 x 2 complex matrices of spin one half, with the spin
S = (hbar / 2) sigma. For a unit direction n, sigma . n = n_x sigma_x + n_y sigma_y + n_z sigma_z
has eigenvalues +1 and -1: the two outcomes of a measurement along n, in units of hbar / 2.
"""

TIER = (14, "c")  # the tier that introduced this module

import math

from mathematics.core.quantity import Quantity
from mathematics.geometry.vector import Vector3

UNIT_TOLERANCE = 1e-12

IDENTITY = ((1 + 0j, 0j), (0j, 1 + 0j))
SIGMA_X = ((0j, 1 + 0j), (1 + 0j, 0j))
SIGMA_Y = ((0j, -1j), (1j, 0j))
SIGMA_Z = ((1 + 0j, 0j), (0j, -1 + 0j))

AXIS_X = Vector3(Quantity(1.0), Quantity(0.0), Quantity(0.0))
AXIS_Y = Vector3(Quantity(0.0), Quantity(1.0), Quantity(0.0))
AXIS_Z = Vector3(Quantity(0.0), Quantity(0.0), Quantity(1.0))


def in_plane(angle):
    """A unit direction in the x-y plane, at angle (radians) from the x axis."""
    return Vector3(Quantity(math.cos(angle)), Quantity(math.sin(angle)), Quantity(0.0))


def on_sphere(u, v):
    """A unit direction uniform on the sphere, from two draws u and v in [0, 1).

    Archimedes: z = 2u - 1 is uniform on [-1, 1], and phi = 2 pi v is uniform on the circle;
    the direction is (sqrt(1 - z^2) cos phi, sqrt(1 - z^2) sin phi, z).
    """
    if not (0.0 <= u < 1.0 and 0.0 <= v < 1.0):  # A14c.1
        raise ValueError(f"the draws lie in [0, 1), not {u!r} and {v!r} (A14c.1)")
    z = 2.0 * u - 1.0
    ring = math.sqrt(1.0 - z * z)
    phi = 2.0 * math.pi * v
    return Vector3(Quantity(ring * math.cos(phi)), Quantity(ring * math.sin(phi)), Quantity(z))


def along(direction):
    """sigma . n for a unit direction n, a Vector3 of dimensionless components (A14c.1)."""
    if len(direction) != 3:  # A14c.1
        raise ValueError(f"spin one half lives in three axes, not {len(direction)} (A14c.1)")
    if abs(direction.magnitude().value - 1.0) > UNIT_TOLERANCE:  # A14c.1
        raise ValueError(f"a measurement direction is a unit vector, not {direction!r} (A14c.1)")
    n_x, n_y, n_z = (axis.value for axis in direction)
    return tuple(
        tuple(
            n_x * SIGMA_X[i][j] + n_y * SIGMA_Y[i][j] + n_z * SIGMA_Z[i][j]
            for j in range(2)
        )
        for i in range(2)
    )
