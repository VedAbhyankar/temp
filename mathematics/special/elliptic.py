"""Gauss's arithmetic-geometric mean, and the complete elliptic integral of the first kind.

From a and b, a' = (a + b) / 2 and b' = sqrt(a b) close on one number, M(a, b), with every
b_n <= M <= a_n, and the gap squares each step. Gauss showed K(k) = pi / (2 M(1, sqrt(1 - k^2))).
Worked with ranges, [b_n.lower, a_n.upper] holds M: a range proven by the bracket itself
(A8.11). Derivation: docs/notes/tier_notes/tier8.md, "The pendulum's period".
"""

TIER = (8, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, between, require, sqrt
from mathematics.special import angles

STEPS = 40  # more than enough: from b/a = 1e-6 the gap is below rounding in eight steps


def arithmetic_geometric_mean(a, b):
    """M(a, b) for two positive numbers, its range the last bracket [b_n, a_n] (A8.11).

    a' = (a + b) / 2,  b' = sqrt(a b),  b_n <= M <= a_n
    """
    require(a, b.dimension, "an arithmetic-geometric mean's first number")
    if a.lower <= 0.0 or b.lower <= 0.0:  # A8.11: the means of two positive numbers
        raise ValueError(f"the arithmetic-geometric mean takes two positive numbers, not {a}, {b}")
    if a.value < b.value:
        a, b = b, a
    width = a.upper - b.lower
    for _ in range(STEPS):
        a, b = (a + b) * 0.5, sqrt(a * b)
        narrower = max(a.upper, b.upper) - min(a.lower, b.lower)
        if narrower >= width:
            break
        width = narrower
    low = min(a.lower, b.lower)
    high = max(a.upper, b.upper)
    return between(Quantity(low, a.dimension), Quantity(high, a.dimension))


def complete_elliptic_k(modulus_complement):
    """K(k) = pi / (2 M(1, k')), from the complementary modulus k' = sqrt(1 - k^2) (A8.11).

    For a pendulum swinging to theta_0, k = sin(theta_0 / 2) and k' = cos(theta_0 / 2).
    """
    require(modulus_complement, DIMENSIONLESS, "a complementary modulus")
    one = Quantity(1.0, DIMENSIONLESS)
    return angles.PI / (2.0 * arithmetic_geometric_mean(one, modulus_complement))
