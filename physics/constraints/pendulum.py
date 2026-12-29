"""A pendulum's period, exact for any amplitude, and the small-angle formula as its limit.

Energy gives the swing, theta'^2 = (2 g / L)(cos theta - cos theta_0), and the period
T = 4 sqrt(L / g) K(k), k = sin(theta_0 / 2), K by the arithmetic-geometric mean (A8.11).
Its small-angle limit T_0 = 2 pi sqrt(L / g) is short by a fraction between k^2 / 4 and
k^2 / (4 (1 - k^2)), proven. Derivation: docs/notes/tier_notes/tier8.md, "The pendulum's period".
"""

TIER = (8, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND_SQUARED
from mathematics.core.quantity import Quantity, require, sqrt
from mathematics.special import angles
from mathematics.special.elliptic import arithmetic_geometric_mean


def simple_period(length, g, amplitude):
    """T = 2 pi sqrt(L / g) / M(1, cos(theta_0 / 2)), a point on a light rod (A8.11)."""
    require(length, METRE, "a pendulum's length")
    require(g, METRE_PER_SECOND_SQUARED, "the pull per kilogram")
    return small_angle_period(length, g) / _mean(amplitude)


def physical_period(inertia_about_pin, mass, arm, g, amplitude):
    """T = 2 pi sqrt(I / (m g d)) / M(1, cos(theta_0 / 2)), a body swinging about a pin at
    the distance d from its centre of mass, I its moment of inertia about the pin (A8.11)."""
    return 2.0 * angles.PI * sqrt(inertia_about_pin / (mass * g * arm)) / _mean(amplitude)


def small_angle_period(length, g):
    """T_0 = 2 pi sqrt(L / g), the limit of small swings."""
    return 2.0 * angles.PI * sqrt(length / g)


def small_angle_error(amplitude):
    """(lower, upper): T / T_0 - 1 lies between k^2 / 4 and k^2 / (4 (1 - k^2)), k = sin(theta_0 / 2)
    (A8.11).

    T / T_0 = sum c_n^2 k^(2n), c_n = binom(2n, n) / 4^n: c_1^2 = 1/4 and every c_n^2 <= 1/4.
    """
    k = angles.sin(_half(amplitude))
    k2 = k * k
    if k2.upper >= 1.0:  # A8.11: a swing to the top has no period
        raise ValueError("a pendulum swung to the top, 180 degrees, does not come back")
    return k2 * 0.25, k2 / (4.0 * (1.0 - k2))


def _half(amplitude):
    require(amplitude, DIMENSIONLESS, "an amplitude, in radians")
    if amplitude.lower <= 0.0 or amplitude.upper >= angles.PI.lower:  # A8.11
        raise ValueError(f"a pendulum's amplitude lies between 0 and pi, not {amplitude!r}")
    return amplitude * 0.5


def _mean(amplitude):
    """M(1, cos(theta_0 / 2)), the factor by which a swing to theta_0 is slower."""
    return arithmetic_geometric_mean(Quantity(1.0, DIMENSIONLESS), angles.cos(_half(amplitude)))
