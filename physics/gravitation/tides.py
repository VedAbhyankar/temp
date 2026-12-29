"""The tides: the difference between a body's pull at a point of a planet and at its centre,
its leading term, and Newton's equilibrium tide (A5.41, A5.42).

Every pull is gravity.acceleration's, scaled for a universe that bends the power of distance
(A5.3). Derivation: docs/notes/tier_notes/tier5.md, "The tides".
"""

TIER = (5, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, require
from mathematics.special import angles
from physics.dynamics.closed_form import checked_vector
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation import gravity, potential
from physics.gravitation.fields import INVERSE_SQUARE, REACH, checked_power
from physics.gravitation.units import GM

ONE_KILOGRAM = Quantity(1.0, KILOGRAM)


def _strength(gm, power):
    """k in a pull k / r^n: G M (1 m)^(n - 2), G M itself for the inverse square (A5.3)."""
    require(gm, GM, "a G M")
    k = gm
    for _ in range(checked_power(power) - INVERSE_SQUARE):
        k = k * REACH
    return k


def pull(gm, source, at, power=INVERSE_SQUARE):
    """The acceleration at `at` toward a body of `gm` at `source`, in m/s^2 (A5.3).

        a = -k d / |d|^(n + 1),   k = G M (1 m)^(n - 2),   d = at - source
    """
    a = gravity.acceleration(ONE_KILOGRAM, source, at, constant=gm / ONE_KILOGRAM)
    d = at - source
    distance = potential.sqrt(d.dot(d))
    for _ in range(checked_power(power) - INVERSE_SQUARE):  # A5.3, as the universe bends it
        a = (REACH / distance) * a
    return a


def _inside(centre, point, source):
    """The offset r = point - centre and the line d = centre - source, with |r| < |d| (A5.41)."""
    checked_vector(point, METRE, "a point of the planet")
    r, d = point - centre, centre - source
    if r.dot(r).upper >= d.dot(d).lower:  # A5.41: the series in r / d holds for r < d
        raise ValueError("the tide is read at a point nearer the planet's centre than the source")
    return r, d


def tidal_acceleration(gm, source, centre, point, power=INVERSE_SQUARE):
    """The source's pull at `point` less its pull at the planet's `centre`, in m/s^2 (A5.41).

        a_tide = a(point) - a(centre)
    """
    _inside(centre, point, source)
    return pull(gm, source, point, power) - pull(gm, source, centre, power)


def leading_term(gm, source, centre, point, power=INVERSE_SQUARE):
    """The tidal acceleration's first term in r / d, in m/s^2 (A5.41).

        a_1 = (k / d^(n + 1)) ((n + 1)(u . r) u - r),   u = d / |d|

    Along the line, n k r / d^(n + 1) outward (2 G M r / d^3); across it, -k r / d^(n + 1).
    """
    r, d = _inside(centre, point, source)
    distance = potential.sqrt(d.dot(d))
    u = (1.0 / distance) * d
    scale = _strength(gm, power) / _power_of(distance, power + 1)
    return scale * ((power + 1) * u.dot(r) * u - r)


def _power_of(value, n):
    result = value
    for _ in range(n - 1):
        result = result * value
    return result


def remainder_bound(gm, distance, offset, power=INVERSE_SQUARE):
    """At most what the leading term leaves out of the tidal acceleration, in m/s^2 (A5.41).

        |a_tide - a_1| <= n (n + 1) k r^2 / (2 (d - r)^(n + 2))

    Taylor's remainder, with |D^2 a[u, u]| <= n (n + 1) k / rho^(n + 2) on the segment.
    """
    require(distance, METRE, "a distance")
    require(offset, METRE, "an offset")
    if offset.upper >= distance.lower:  # A5.41: the segment stays clear of the source
        raise ValueError(f"the offset {offset} reaches the source at {distance}")
    nearest = distance - offset
    k = _strength(gm, power)
    return power * (power + 1) * k * offset * offset / (2.0 * _power_of(nearest, power + 2))


def surface_pull(planet_gm, radius, power=INVERSE_SQUARE):
    """The planet's own pull at its surface, k_E / R^n, in m/s^2 (A5.3, A5.42)."""
    require(radius, METRE, "a radius")
    return _strength(planet_gm, power) / _power_of(radius, power)


def equilibrium_range(gm, distance, planet_gm, radius, power=INVERSE_SQUARE):
    """Newton's equilibrium tide: high water under the source less low water across, in m (A5.42).

        H = (n + 1) k R^2 / (2 g d^(n + 1)),   g = k_E / R^n

    For the inverse square, 3 G M R^2 / (2 g d^3) = (3/2) (M / M_E) R^4 / d^3.
    """
    require(distance, METRE, "a distance")
    require(radius, METRE, "a radius")
    if radius.upper >= distance.lower:  # A5.42: the source stands outside the planet
        raise ValueError(f"the source at {distance} stands inside the planet's radius {radius}")
    k = _strength(gm, power)
    g = surface_pull(planet_gm, radius, power)
    return (power + 1) * k * radius * radius / (2.0 * g * _power_of(distance, power + 1))


def newtons_force(gm, distance, planet_gm, radius, power=INVERSE_SQUARE):
    """Newton's "force to move the sea" over the planet's gravity (Principia III, Prop. 36).

        F / g = (n + 1) k R / (d^(n + 1) g)

    The raising force n k R / d^(n + 1) under the source and the depressing k R / d^(n + 1)
    across it, summed (A5.41).
    """
    require(distance, METRE, "a distance")
    k = _strength(gm, power)
    g = surface_pull(planet_gm, radius, power)
    return (power + 1) * k * radius / (_power_of(distance, power + 1) * g)


def combined_range(first, second, cosine):
    """The range of two semidiurnal tides whose sources stand at an angle psi, in m (A5.42).

        H = sqrt(H1^2 + H2^2 + 2 H1 H2 cos 2 psi),   cos 2 psi = 2 cos^2 psi - 1

    Aligned (spring) H1 + H2; at right angles (neap) |H1 - H2|.
    """
    double = 2.0 * cosine * cosine - 1.0
    square = first * first + second * second + 2.0 * first * second * double
    if square.lower < 0.0:  # a sum of a square and a nonnegative term: cut at zero
        square = Quantity(0.5 * square.upper, square.dimension, 0.5 * square.upper)
    return potential.sqrt(square)


def local_range(height, latitude):
    """The equilibrium range at `latitude` (radians) for sources in the equatorial plane, in m.

        H_phi = H cos^2 phi

    The height goes as 3 cos^2 phi cos^2 lambda - 1 over the day's longitudes lambda (A5.42).
    """
    require(latitude, DIMENSIONLESS, "a latitude in radians")
    if abs(latitude).upper > angles.PI.lower / 2.0:  # A5.42: a latitude lies within 90 degrees
        raise ValueError(f"a latitude lies from -pi/2 to pi/2 rad, not {latitude}")
    c = angles.cos(latitude)
    return height * c * c


def orbital_speed(total_gm, distance):
    """The speed of a circular orbit of two bodies at `distance`, in m/s (A5.3).

        v = sqrt(G (M + m) / d)
    """
    require(distance, METRE, "a distance")
    return potential.sqrt(total_gm / distance)


def cosine_between(first, second):
    """cos psi of the angle between two vectors (A1.3)."""
    return first.dot(second) / (first.magnitude() * second.magnitude())


def main_line(eccentricity, inclination=None):
    """A source's semidiurnal main line, M2 for the Moon and S2 for the Sun, over the tide it
    would raise at its mean distance a on the equator, less the obliquity's factor (A5.42).

        f = X(e) cos^4(i / 2),   X(e) = 1 - 5 e^2 / 2 + 13 e^4 / 16 (+/- e^6)

    The semidiurnal part of the tide goes as (a / d)^3 cos^2(delta) cos 2H. On an orbit tilted
    I to the equator, (cos delta e^(-i alpha))^2 holds e^(-2 i lambda) with the weight
    cos^4(I / 2); with the orbit tilted i to the ecliptic and the ecliptic eps to the equator,
    the part that stays as the node turns is cos^4(eps / 2) cos^4(i / 2) (Darwin, 1883), and
    eps is the same for the Sun and the Moon. X(e) is Hansen's coefficient of
    (a / d)^3 e^(2 i f) at twice the mean anomaly; its e^6 term, 35 e^6 / 288, lies inside
    the e^6 taken as its radius. inclination: i in radians, None for the Sun's ecliptic.
    """
    require(eccentricity, DIMENSIONLESS, "an eccentricity")
    if eccentricity.lower < 0.0 or eccentricity.upper >= 0.1:  # A5.42: the series in e
        raise ValueError(f"the main line's series is taken for e in [0, 0.1), not {eccentricity}")
    e2 = eccentricity * eccentricity
    series = 1.0 - 2.5 * e2 + (13.0 / 16.0) * e2 * e2
    tail = e2 * e2 * e2
    factor = Quantity(series.value, DIMENSIONLESS, series.radius + tail.upper)
    if inclination is None:
        return factor
    require(inclination, DIMENSIONLESS, "an inclination in radians")
    c = angles.cos(0.5 * inclination)
    return factor * c * c * c * c
