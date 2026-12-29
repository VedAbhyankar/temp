"""Tier 14b.5's readings for the sandbox: the probability density of an orbital at a point, in plain floats.

A reading is a function of the point (x, y, z) in bohr radii, the level (n, l, m) of the complex state or the name of a
real orbital, and it returns |psi|^2 in bohr^-3 as a float. It computes nothing the engine does not hold: the radial
function and the harmonics are the engine's (physics/quantum/atom/orbital.py, angular.py), and this module only maps
Cartesian coordinates to (r, theta, phi) in plain arithmetic. The radial functions are cached per level.
"""

import math
from functools import lru_cache

from physics.quantum.atom import angular, orbital


@lru_cache(maxsize=None)
def _orbital(n, l):
    """The normalised radial function of level (n, l), built once (physics/quantum/atom/orbital.py)."""
    return orbital.eigenfunction(n, l)


def _spherical(x, y, z):
    """(r, theta, phi) of a Cartesian point in bohr radii; the origin takes theta = phi = 0 (plain floats)."""
    r = math.sqrt(x * x + y * y + z * z)
    if r == 0.0:
        return 0.0, 0.0, 0.0
    theta = math.acos(min(1.0, max(-1.0, z / r)))
    phi = math.atan2(y, x)
    return r, theta, phi


def probability_density(n, l, m, x, y, z):
    """|psi_nlm|^2 at the point (x, y, z), bohr^-3: the density of the complex state with m (A14b.5, A14b.8)."""
    r, theta, phi = _spherical(x, y, z)
    psi = orbital.wave_function(_orbital(n, l), m, r, theta, phi)
    return abs(psi) ** 2


PLANES = {"xz": (1, 0, 2), "yz": (0, 1, 2)}  # the plane's two axes as (first, second, fixed index), y = 0 for xz (A14b.5)


def plane_density(n, l, name, plane, half_extent, count):
    """|psi|^2 of the real orbital name of level (n, l) on a square of the plane ('xz' or 'yz') through the nucleus, the
    square of side 2 half_extent bohr sampled count by count (plain floats, bohr^-3). Returns rows of densities, row
    index the second axis from -half_extent up, column index the first axis from -half_extent up (A14b.5)."""
    if plane not in PLANES:
        raise ValueError(f"the plane is 'xz' or 'yz', not {plane!r} (A14b.5)")
    if count < 2:
        raise ValueError(f"a plane is sampled at two points or more, not {count} (A14b.5)")
    rows = []
    for j in range(count):
        second = -half_extent + 2.0 * half_extent * j / (count - 1)
        row = []
        for i in range(count):
            first = -half_extent + 2.0 * half_extent * i / (count - 1)
            if plane == "xz":
                point = (first, 0.0, second)
            else:
                point = (0.0, first, second)
            row.append(real_probability_density(n, l, name, *point))
        rows.append(row)
    return rows


def circle_sign_changes(name, radius, samples=720):
    """The sign changes of the real orbital name around the circle of the given radius in the xz-plane, counted over the
    samples (plain floats). Each change is a crossing of an angular nodal surface by the circle (A14b.8); the circle is
    taken in the plane of the picture, so the count is the nodal surfaces the picture shows."""
    values = []
    for k in range(samples):
        theta = 2.0 * math.pi * k / samples
        x, z = radius * math.sin(theta), radius * math.cos(theta)
        values.append(angular.real_orbital(name, math.acos(min(1.0, max(-1.0, z / radius))),
                                           0.0 if x >= 0.0 else math.pi).re)
    signs = [v for v in values if v != 0.0]  # exact zeros at the nodes take the sign before them
    changes = sum(1 for a, b in zip(signs, signs[1:] + signs[:1]) if (a > 0.0) != (b > 0.0))
    return changes


def real_probability_density(n, l, name, x, y, z):
    """|psi|^2 of the real orbital called name ('p_x', 'd_xy', ...) of level (n, l) at (x, y, z), bohr^-3."""
    r, theta, phi = _spherical(x, y, z)
    harmonic = angular.real_orbital(name, theta, phi).re
    return _orbital(n, l).radial(r) ** 2 * harmonic * harmonic
