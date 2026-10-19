"""Tier 14b.5's readings for the sandbox: the probability density of an orbital at a point, in plain floats.

A reading is a function of the point (x, y, z) in bohr radii, the level (n, l, m) of the complex state or the name of a
real orbital, and it returns |psi|^2 in bohr^-3 as a float. It computes nothing the engine does not hold: the radial
function and the harmonics are the engine's (engine/tier14b_atom/orbital.py, angular.py), and this module only maps
Cartesian coordinates to (r, theta, phi) in plain arithmetic. The radial functions are cached per level.
"""

import math
from functools import lru_cache

from engine.tier14b_atom import angular, orbital


@lru_cache(maxsize=None)
def _orbital(n, l):
    """The normalised radial function of level (n, l), built once (engine/tier14b_atom/orbital.py)."""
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


def real_probability_density(n, l, name, x, y, z):
    """|psi|^2 of the real orbital called name ('p_x', 'd_xy', ...) of level (n, l) at (x, y, z), bohr^-3."""
    r, theta, phi = _spherical(x, y, z)
    harmonic = angular.real_orbital(name, theta, phi).re
    return _orbital(n, l).radial(r) ** 2 * harmonic * harmonic
