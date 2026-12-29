"""Rays in a medium whose index changes smoothly: the mirage, the bending of starlight in air.

A ray bends toward the higher index, d/ds (n dr/ds) = grad n. With tau the parameter along
the ray where ds = n dtau, the equation is d^2 r / dtau^2 = grad(n^2) / 2, the motion of a
body in a force field: where n^2 is linear in height the ray is a parabola, exactly (A11.61).
Air in horizontal layers, each with n^2 linear in height, is traced exactly piece by piece; any
other profile is stepped by Stormer-Verlet in tau, its error estimated from a run at half the
step.

Derivation: docs/notes/tier_notes/tier11d.md, "A road that looks wet".
"""

TIER = (11, "d")  # the tier that introduced this module

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    IndeterminateError,
    Quantity,
    require,
    sqrt,
)
from mathematics.geometry.vector import Vector2
from mathematics.special import trigonometric as functions

PER_METRE = DIMENSIONLESS / METRE


class Stratum:
    """A horizontal layer from `bottom` to `top` in which n^2 = square + slope (y - bottom)."""

    __slots__ = ("bottom", "top", "square", "slope")

    def __init__(self, bottom, top, square, slope):
        self.bottom, self.top = require(bottom, METRE, "a bottom"), require(top, METRE, "a top")
        self.square = require(square, DIMENSIONLESS, "n^2 at the bottom")
        self.slope = require(slope, PER_METRE, "the rise of n^2 per metre")

    def square_at(self, y):
        return self.square + self.slope * (y - self.bottom)


def layered_air(heights, indices):
    """Strata between successive `heights`, n^2 linear between the `indices` given at them."""
    found = []
    for (y0, n0), (y1, n1) in zip(zip(heights, indices), zip(heights[1:], indices[1:])):
        found.append(Stratum(y0, y1, n0 * n0, (n1 * n1 - n0 * n0) / (y1 - y0)))
    return found


def parabola(height, slope, square_slope, invariant):
    """The ray's height after a horizontal run x where n^2 rises at `square_slope` (A11.61):

        y(x) = y0 + tan(theta0) x + alpha x^2 / (4 beta^2),  beta = n cos(theta)

    beta, the invariant, is kept along the ray by the symmetry along x. Returns a function of x."""

    def at(x):
        return height + slope * x + square_slope * x * x / (invariant * invariant * 4.0)

    return at


def trace_strata(strata, start_height, angle, reach):
    """A ray from height y0 at `angle` above the horizontal, traced exactly through the strata
    for a horizontal run `reach` (A11.61). Returns ([(x, y, angle)] at the start, at each
    boundary crossed and at the end, and how it ended: "run", "ground" where it meets the lowest
    stratum's floor, or "top" where it leaves the highest)."""
    y = require(start_height, METRE, "a height")
    stratum = _holding(strata, y)
    n = sqrt(stratum.square_at(y))
    beta = n * functions.cos(angle)  # A11.61: n cos(theta) is kept along the ray
    x, tan_theta = Quantity(0.0, METRE), functions.tan(angle)
    found = [(x, y, angle)]
    while (reach - x).lower > 0.0:
        stratum = _holding(strata, y, tan_theta.value)
        alpha = stratum.slope
        run = _exit(stratum, y, tan_theta, alpha, beta, reach - x)
        y = parabola(y, tan_theta, alpha, beta)(run)
        tan_theta = tan_theta + alpha * run / (beta * beta * 2.0)
        x = x + run
        found.append((x, y, functions.atan(tan_theta)))
        if _at(y, strata[0].bottom) and tan_theta.value < 0.0:
            return found, "ground"
        if _at(y, strata[-1].top) and tan_theta.value > 0.0:
            return found, "top"
    return found, "run"


def _at(y, wall):
    return abs(y.value - wall.value) <= 1e-12 * (1.0 + abs(wall.value))


def _holding(strata, y, heading=0.0):
    for stratum in strata:
        at_bottom, at_top = _at(y, stratum.bottom), _at(y, stratum.top)
        inside = stratum.bottom.value < y.value < stratum.top.value and not (at_bottom or at_top)
        if inside or (at_bottom and heading >= 0.0) or (at_top and heading < 0.0):
            return stratum
    raise ValueError(f"the height {y} lies outside the strata (A11.61)")  # A11.61


def _exit(stratum, y, tan_theta, alpha, beta, left):
    """The horizontal run to where the ray leaves the stratum, or `left` if it stays in."""
    a = alpha / (beta * beta * 4.0)  # y(x) - y0 = tan x + a x^2
    best = left
    for wall in (stratum.bottom, stratum.top):
        for run in _roots(a, tan_theta, y - wall):
            if run.lower > 0.0 and run.upper < best.lower:
                best = run
            elif run.lower > 0.0 and not run.lower > best.upper:  # A11.61
                raise IndeterminateError("a ray leaves a stratum where it turns, within ranges")
    return best


def _roots(a, b, c):
    """The real roots x of a x^2 + b x + c = 0, a in 1/m, b pure, c in metres; the root that
    starts at the ray's own place (c = 0) is dropped."""
    if a.lower <= 0.0 <= a.upper:  # a uniform stratum, its curvature zero within its range
        if b.lower <= 0.0 <= b.upper:
            return []
        first = -c / b  # x = -c/b - a x^2 / b, the curvature's share bounded by |a| (2x)^2 / |b|
        return [first.widened_by(abs(a) * first * first * 4.0 / abs(b))]
    disc = b * b - a * c * 4.0
    if disc.upper < 0.0:
        return []
    if disc.lower <= 0.0:  # A11.61: a ray that touches a boundary at its turning point
        raise IndeterminateError("a ray turns exactly at a stratum's boundary within ranges")
    root = sqrt(disc)
    return [(-b - root) / (a * 2.0), (-b + root) / (a * 2.0)]


def lowest_point(height, angle, square_slope, square):
    """The lowest height a downward ray reaches where n^2 = square at its start and rises at
    `square_slope` upward: y0 - n0^2 sin^2(theta0) / alpha (A11.61)."""
    s = functions.sin(angle)
    return height - square * s * s / require(square_slope, PER_METRE, "alpha")


def verlet_ray(gradient, start, heading, index, step, count):
    """The ray stepped by Stormer-Verlet in tau, ds = n dtau (A11.61):

        p = dr/dtau = n t,  dp/dtau = grad(n^2) / 2

    gradient(place): grad(n^2)/2 at a place, a vector per metre; heading: a unit vector;
    index: n at the start; step: dtau in metres. Returns the places, the start included."""
    place, momentum = start, index * heading
    half = step * 0.5
    found = [place]
    for _ in range(count):
        momentum = momentum + half * gradient(place)
        place = place + step * momentum
        momentum = momentum + half * gradient(place)
        found.append(place)
    return found


def flat_gradient(square_slope):
    """grad(n^2)/2 for n^2 linear in height: (0, alpha/2), the same everywhere."""
    half = require(square_slope, PER_METRE, "alpha") * 0.5

    def gradient(place):
        return Vector2(Quantity(0.0, PER_METRE), half)

    return gradient
