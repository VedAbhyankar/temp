"""Readings of a wave function on a grid: its norm, its mean place, its spread, and the overlap
of two states. Each sum is a Riemann sum with the spacing dx.

The probability density is |psi|^2 (A14a.1), so the norm is the integral of |psi|^2 over the
grid, and the mean place is <x> = integral of x |psi|^2 divided by the norm.

Derivation: docs/tier_notes/tier14a.md, "Readings of a wave".
"""

import math

from engine.tier14a_waves_of_matter.errors import norm_budget


def norm_squared(grid, psi):
    """The integral of |psi|^2 over the grid, the Riemann sum with spacing dx (A14a.1)."""
    return sum(abs(p) ** 2 for p in psi) * grid.dx


def require_normalized(grid, psi):
    """psi, checked to hold norm one to the counted rounding budget (A14a.1).

    A wave function that holds a probability in its norm is refused with the norm it holds."""
    norm = norm_squared(grid, psi)
    if abs(norm - 1.0) > norm_budget(grid.n):  # A14a.1: a particle's norm is one
        raise ValueError(f"a particle's wave function has norm {norm!r}, not 1 (A14a.1)")
    return psi


def mean_position(grid, psi):
    """<x> = integral of x |psi|^2 over the norm, m."""
    weight = sum(grid.position(j) * abs(p) ** 2 for j, p in enumerate(psi)) * grid.dx
    return weight / norm_squared(grid, psi)


def spread(grid, psi):
    """sigma_x, the standard deviation of place under |psi|^2, m, summed about <x> in two passes."""
    mean = mean_position(grid, psi)
    variance = sum((grid.position(j) - mean) ** 2 * abs(p) ** 2 for j, p in enumerate(psi))
    return math.sqrt(variance * grid.dx / norm_squared(grid, psi))


def overlap(grid, first, second):
    """<first | second>, the integral of conj(first) second over the grid, dimensionless for
    normalized states."""
    return sum(a.conjugate() * b for a, b in zip(first, second)) * grid.dx
