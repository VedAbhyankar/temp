"""Readings of a wave function on a grid, each a proven range: the norm, its square, the mean place,
the spread and the overlap of two states (A14a.1, M3 sprint six; audit 14a D1, D19).

Each reading takes the stored amplitudes and the carried l2 radius r of evolve_bounded (the bound on
the distance of the stored state from the exact discrete evolution in the l2 norm, A14a.2). The
exact state lies in the set of states within r of the stored one, and each reading is the range of
its value over that set, computed by the disc arithmetic of complex_disc and complex_vector:

- norm_range: the dx-weighted norm sqrt(dx sum |psi_j|^2) of the stored state, widened by
  sqrt(dx) r (the presented reading; units below).
- norm_squared: the square of norm_range.
- mean_position, spread: over the box of discs of radius r around each stored amplitude (each
  component of the exact state lies within r of the stored one, since the l2 distance is at
  most r), so the sums are disc sums (complex_disc.squared_modulus, multiply, add).
- overlap: the dx-weighted inner product of two states, as a disc of the two boxes.

Derivation: docs/notes/tier_notes/tier14a.md, "Readings of a wave".
"""

TIER = (14, "a")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, sqrt
import math

from mathematics.geometry.complex_disc import (
    ComplexDisc,
    modulus,
    nonnegative_root,
    squared_modulus,
)
from mathematics.geometry.complex_vector import ComplexVector, inner
from mathematics.geometry.complex_vector import norm_range as disc_norm
from mathematics.analysis.grid_errors import norm_budget


def _discs(psi, radius):
    """The discs of the stored amplitudes, each with the radius r (the box around the state)."""
    if radius < 0.0:
        raise ValueError(f"a carried radius cannot be negative: {radius!r}")
    return [ComplexDisc(z.real, z.imag, radius) for z in psi]


def norm_range(grid, psi, radius=0.0):
    """The dx-weighted norm of psi as a range, widened by sqrt(dx) r (A14a.1, A14a.2).

    Units. The amplitudes are in m^(-1/2) (their squares integrate over a length to a
    probability). The carried radius r is the l2 distance sqrt(sum |delta psi_j|^2) of the
    component vector, so it is in m^(-1/2), and its size depends on the number of points. The dx-weighted norm sqrt(dx sum |psi_j|^2) is a dimensionless probability's root.

    Proof. Write N(u) = sqrt(dx sum |u_j|^2). Then N(u) = sqrt(dx) ||u||_2, so the reverse triangle
    inequality gives |N(exact) - N(stored)| = sqrt(dx) | ||exact||_2 - ||stored||_2 | <=
    sqrt(dx) ||exact - stored||_2 <= sqrt(dx) r. The stored amplitudes give N(stored) as a range by
    the disc arithmetic (the stored numbers are exact discs), and the range is widened by
    sqrt(dx) r, rounded outward (A0.8)."""
    stored = disc_norm(ComplexVector(_discs(psi, 0.0)), grid.dx)
    reach = sqrt(Quantity(grid.dx)) * Quantity(radius)
    return stored.widened_by(reach)


def _norm_l2_range(psi, radius=0.0):
    """The l2 norm ||psi||_2 = sqrt(sum |psi_j|^2) as a range, widened by r (A14a.2), internal.

    Units: m^(-1/2) times the square root of the number of points, the l2 norm of the component
    vector, which depends on the grid's size. It is not a physical reading and is not printed; the
    dx-weighted norm of norm_range is the reading shown.

    Proof: the stored state's l2 norm is a range by the disc arithmetic (complex_vector.norm_range
    with dx = 1), and the exact state lies within r of the stored one in l2, so by the reverse
    triangle inequality its l2 norm lies within r of the stored norm: the range is widened by r."""
    stored = disc_norm(ComplexVector(_discs(psi, 0.0)), 1.0)
    return stored.widened_by(Quantity(radius))


def norm_squared(grid, psi, radius=0.0):
    """The dx-weighted norm squared, sum dx |psi_j|^2, the probability of A14a.1, as a range: the square of norm_range.

    Proof: squaring is increasing on nonnegative numbers, and norm_range's ends are nonnegative, so
    its square holds the square of every value in the range (A0.8)."""
    band = norm_range(grid, psi, radius)
    return band * band


def require_unit_norm(grid, psi, radius=0.0):
    """psi, checked to hold norm one to the counted rounding budget (A14a.1).

    The range of the dx-weighted norm squared, widened by the budget, must contain 1; a wave function
    whose probability is outside the budget is refused with the range it holds."""
    band = norm_squared(grid, psi, radius)
    budget = norm_budget(grid.n)
    if not (band.lower - budget <= 1.0 <= band.upper + budget):  # A14a.1: a particle's norm is one
        raise ValueError(f"a particle's wave function has norm squared in {band!r}, not 1 (A14a.1)")
    return psi


def _positions(grid):
    """The places x_j = x0 + j dx as Quantity ranges (A0.8), one per point."""
    x0 = Quantity(grid.x0)
    dx = Quantity(grid.dx)
    return [x0 + Quantity(float(j)) * dx for j in range(grid.n)]


def mean_position(grid, psi, radius=0.0):
    """<x> = sum x_j |psi_j|^2 dx over the norm squared, m, as a range over the box of radius r.

    Proof: each |psi_j|^2 holds the squared modulus of every amplitude in its disc (squared_modulus),
    each x_j holds the place (Quantity), and the sum of products holds the exact sum; the quotient
    by the norm squared holds the exact quotient, since the norm squared's range is positive."""
    discs = _discs(psi, radius)
    places = _positions(grid)
    numerator = None
    for x, z in zip(places, discs):
        term = x * squared_modulus(z)
        numerator = term if numerator is None else numerator + term
    numerator = numerator * Quantity(grid.dx)
    return numerator / norm_squared(grid, psi, radius)


def spread(grid, psi, radius=0.0):
    """sigma_x, the standard deviation of place under |psi|^2, m, as a range over the box of radius r.

    variance = sum (x_j - <x>)^2 |psi_j|^2 dx / norm squared, with <x> the range of mean_position;
    the root holds the root of every value of the variance's range (sqrt, A0.8)."""
    mean = mean_position(grid, psi, radius)
    discs = _discs(psi, radius)
    total = None
    for x, z in zip(_positions(grid), discs):
        deviation = x - mean
        term = deviation * deviation * squared_modulus(z)
        total = term if total is None else total + term
    variance = total * Quantity(grid.dx) / norm_squared(grid, psi, radius)
    return nonnegative_root(variance)  # a sum of squares: a rounding dip below zero is raised to zero


def overlap(grid, first, second, first_radius=0.0, second_radius=0.0):
    """<first | second> = dx sum conj(first_j) second_j, as a complex disc over the two boxes.

    Proof: the disc inner product of complex_vector.inner holds conj(x_j) y_j for every x in the
    first box and y in the second, and its sum holds the exact dx-weighted sum (its proof)."""
    return inner(
        ComplexVector(_discs(first, first_radius)),
        ComplexVector(_discs(second, second_radius)),
        grid.dx,
    )


def weight_over(grid, psi, radius, points):
    """The probability sum dx |psi_j|^2 over the points j in points, as a range over the box of
    radius r (the probability of finding the particle among those points, A14a.1).

    Proof: as mean_position, each term is squared_modulus of the point's disc, and the sum over the
    listed points holds the exact sum over them (add's proof)."""
    discs = _discs(psi, radius)
    total = Quantity(0.0)
    for j in points:
        total = total + squared_modulus(discs[j])
    return total * Quantity(grid.dx)


def phase_range(z):
    """A range holding the argument of every number in the disc z, for a disc that excludes 0.

    Proof. Let c be the centre, |c| its modulus and r the radius, with r < |c| (the disc excludes 0,
    checked by the range of |c| - r). The points of the disc subtend at 0 the angle arcsin(r / |c|)
    on each side of arg c (the tangents from the origin touch the circle at that angle). With
    x = r / |c| < 1, arcsin x <= x / sqrt(1 - x^2), so the half-width of the range is at most
    x / sqrt(1 - x^2), evaluated with Quantity's outward rounding (A0.8). The centre's argument is
    math.atan2(im, re), a labelled estimate of its rounding: two units in the last place of the value
    (no proven bound from the math module is claimed). The range is of angles modulo 2 pi: for a disc
    across the negative real axis its ends pass beyond pi or below -pi, and an argument read in
    (-pi, pi] lies in it after adding or subtracting 2 pi."""
    band = modulus(z)
    if not band.lower > 0.0:
        raise ValueError("a phase is read from a disc that excludes 0 (A14a.1)")
    theta = math.atan2(z.im, z.re)
    ratio = Quantity(z.radius) / Quantity(band.lower)
    half = ratio / sqrt(Quantity(1.0) - ratio * ratio)
    labelled = Quantity(theta, radius=2.0 * 2.0**-52 * max(1.0, abs(theta)))
    return labelled + Quantity(0.0, radius=half.upper)

