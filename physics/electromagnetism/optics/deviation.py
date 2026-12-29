"""How far a drop or a prism turns a ray, and the least turning where rays bunch.

A ray entering a sphere of index n at incidence i refracts to r, reflects k times inside and
leaves, turned through D(i) = 2(i - r) + k(pi - 2r). D is least where many neighbouring rays
leave together, at cos^2 i = (n^2 - 1)/(k(k + 2)): the rainbow's radius |D_min - pi| from the
point opposite the Sun (A11.73). A prism of apex A turns a ray least when it crosses
symmetrically, D_min = 2 asin(n sin(A/2)) - A; Fraunhofer measured indices by inverting it.

Derivation: docs/notes/tier_notes/tier11d.md, "The bow in the drop" and "Newton's prism".
"""

TIER = (11, "d")  # the tier that introduced this module

from mathematics.core.quantity import (
    DIMENSIONLESS,
    IndeterminateError,
    Quantity,
    between,
    require,
    sqrt,
)
from mathematics.special import trigonometric as functions

PI = functions.PI


def _n(n):
    return require(n if isinstance(n, Quantity) else Quantity(float(n)), DIMENSIONLESS, "n")


def deviation(incidence, n, reflections=1):
    """D(i) = 2(i - r) + k(pi - 2r), sin r = sin i / n, in radians (A11.73)."""
    r = functions.asin(functions.sin(incidence) / _n(n))
    return (incidence - r) * 2.0 + (PI - r * 2.0) * float(reflections)


def least_incidence(n, reflections=1):
    """The incidence of least deviation: cos^2 i = (n^2 - 1)/(k(k + 2)) (A11.73).

    Refused unless 1 < n < sqrt(1 + k(k + 2)), where the least lies inside the drop's face."""
    n, k = _n(n), reflections
    square = (n * n - 1.0) / float(k * (k + 2))
    if square.lower <= 0.0 or square.upper >= 1.0:  # A11.73: no stationary ray in the drop
        raise ValueError(f"n = {n.value:g}: no least deviation with {k} reflections")
    return functions.acos(sqrt(square))


def least_deviation(n, reflections=1):
    """D_min, the deviation at the least incidence (A11.73)."""
    return deviation(least_incidence(n, reflections), n, reflections)


def bow_radius(n, reflections=1):
    """The bow's angular radius about the antisolar point, |D_min - pi| (A11.73): 42.08° for the
    primary, 50.89° for the secondary in water of n = 1.3330."""
    found = least_deviation(n, reflections) - PI
    return found if found.lower > 0.0 else -found


def deviation_slope(incidence, n, reflections=1):
    """dD/di = 2 - 2(k + 1) cos i / (n cos r): zero at the least deviation (A11.73)."""
    n = _n(n)
    r = functions.asin(functions.sin(incidence) / n)
    return 2.0 - 2.0 * float(reflections + 1) * functions.cos(incidence) / (n * functions.cos(r))


def least_incidence_by_bisection(n, reflections=1):
    """The least deviation's incidence found again where dD/di changes sign, its range proven by
    the signs at its two ends (A11.73): the closed form checked by another road."""
    a, b = 1e-6, float(functions.HALF_PI.lower) - 1e-6
    if not (_slope(a, n, reflections) < 0.0 < _slope(b, n, reflections)):  # A11.73
        raise IndeterminateError("dD/di has no decided change of sign in (0, pi/2)")
    while b - a > 1e-15:
        middle = 0.5 * (a + b)
        found = deviation_slope(Quantity(middle), n, reflections)
        if found.upper < 0.0:
            a = middle
        elif found.lower > 0.0:
            b = middle
        else:
            break
    return between(Quantity(a), Quantity(b))


def _slope(i, n, reflections):
    found = deviation_slope(Quantity(i), n, reflections)
    return found.upper if found.upper < 0.0 else found.lower if found.lower > 0.0 else 0.0


def prism_deviation(incidence, n, apex):
    """A prism's deviation of a ray in its principal section (A11.73):

        D = i + asin(n sin(A - asin(sin i / n))) - A

    Refused where the ray reflects wholly at the second face."""
    n = _n(n)
    inside = apex - functions.asin(functions.sin(incidence) / n)
    leaving = n * functions.sin(inside)
    if abs(leaving).upper >= 1.0:  # A11.73: total reflection at the prism's second face
        raise ValueError("the ray reflects wholly at the prism's second face")
    return incidence + functions.asin(leaving) - apex


def prism_least_deviation(n, apex):
    """D_min = 2 asin(n sin(A/2)) - A, the ray crossing symmetrically (A11.73)."""
    return functions.asin(_n(n) * functions.sin(apex * 0.5)) * 2.0 - apex


def index_from_prism(apex, least):
    """Fraunhofer's index from a prism's least deviation: n = sin((A + D)/2) / sin(A/2)."""
    return functions.sin((apex + least) * 0.5) / functions.sin(apex * 0.5)
