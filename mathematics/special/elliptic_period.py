"""The arithmetic-geometric mean, and the exact periods it gives (A9.23).

Gauss's mean M(a, b): a_(n+1) = (a_n + b_n) / 2, b_(n+1) = sqrt(a_n b_n). Every b_n <= M <= a_n,
and the gap squares each step, so the bracket [b_n, a_n], worked with ranges, holds M. The
complete elliptic integral of the first kind is K(k) = pi / (2 M(1, sqrt(1 - k^2))), and a
pendulum swinging to theta_0 has the period T_0 2 K(sin(theta_0 / 2)) / pi = T_0 / M(1,
cos(theta_0 / 2)), T_0 its small-swing period.

Derivation: docs/notes/tier_notes/tier9.md, "Why the period does not care, and when it does".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, require, sqrt
from mathematics.special.angles import PI

STEPS = 12  # the bracket is below rounding within six steps for k up to sin 89.9 degrees


def arithmetic_geometric_mean(a, b):
    """M(a, b) of two surely positive quantities of one dimension, its range the bracket
    [b_n, a_n] at the last step (A9.23)."""
    if a.lower <= 0.0 or b.lower <= 0.0:  # A9.23: the mean of two positive numbers
        raise ValueError(f"the arithmetic-geometric mean takes two positive numbers: {a}, {b}")
    high, low = (a, b) if a.value >= b.value else (b, a)
    for _ in range(STEPS):
        top, bottom = max(high.upper, low.upper), min(high.lower, low.lower)
        if top - bottom <= 4e-16 * top:
            break
        high, low = (high + low) * 0.5, sqrt(high * low)
    top, bottom = max(high.upper, low.upper), min(high.lower, low.lower)
    middle = 0.5 * top + 0.5 * bottom
    return Quantity(middle, a.dimension, max(top - middle, middle - bottom) * (1.0 + 2.0**-50))


def complete_elliptic_k(k):
    """K(k) = pi / (2 M(1, sqrt(1 - k^2))), for a modulus 0 <= k < 1 (A9.23)."""
    require(k, DIMENSIONLESS, "an elliptic modulus")
    return PI / (2.0 * arithmetic_geometric_mean(Quantity(1.0), sqrt(1.0 - k * k)))


def period_ratio(cosine):
    """T / T_0 for a swing whose potential is a pendulum's, given cos(theta_0 / 2), where
    theta_0 is the amplitude in the pendulum's own angle (A9.23).

        T / T_0 = 2 K(sin(theta_0 / 2)) / pi = 1 / M(1, cos(theta_0 / 2))"""
    require(cosine, DIMENSIONLESS, "a cosine")
    return 1.0 / arithmetic_geometric_mean(Quantity(1.0), cosine)
