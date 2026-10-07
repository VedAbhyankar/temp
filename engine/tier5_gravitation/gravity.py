"""Newton's law of universal gravitation, the first force that depends on where another
body is (A5.3), and its potential near a planet's surface (A5.21).

Derivation: docs/tier_notes/tier5.md, "The force law", "The potential, the field and the
force" and "Where the uniform field comes from".
"""

from engine.tier0_kinematics_scalar.quantity import METRE, between, require
from engine.tier1_vectors.angles import PI
from engine.tier2_dynamics.closed_form import checked_mass, checked_vector
from engine.tier5_gravitation import potential
from engine.tier5_gravitation.units import G


def acceleration(mass, source, at, constant=G):
    """The acceleration a body at `at` gets from a mass at `source`, at the same moment.

        a = -G M d / |d|^3,   d = at - source

    constant: G, or G seeded as a dual number to carry the motion's slope along G (A5.23).
    (A5.1, A5.3; a flat scene is a plane through space, A5.20)
    """
    checked_mass(mass)
    checked_vector(source, METRE, "a source's position")
    d = at - source
    r2 = d.dot(d)
    r3 = r2 * potential.sqrt(r2)
    return d * (-(constant * mass) / r3)


def force(m1, x1, m2, x2):
    """The force on body 1 from body 2, in N, toward body 2 (A5.3).

        F = m1 a,   |F| = G m1 m2 / r^2

    Body 2 feels the reaction, equal and opposite, toward body 1 (A2.18).
    """
    return acceleration(m2, x2, x1) * checked_mass(m1)


def potential_energy(m1, x1, m2, x2):
    """The pair's potential energy, zero when they are infinitely far apart (A5.4).

    U = -G m1 m2 / r
    """
    d = x1 - x2
    return -(G * checked_mass(m1) * checked_mass(m2)) / potential.sqrt(d.dot(d))


def circular_speed(mass, radius):
    """The speed of a circular orbit of `radius` about `mass`, in m/s.

        v = sqrt(G M / r)

    Gravity's pull G M / r^2 is the centripetal acceleration v^2 / r that keeps a circle.
    """
    require(radius, METRE, "a radius")
    return potential.sqrt(G * checked_mass(mass) / radius)


def period(mass, radius):
    """The time of one turn of a circular orbit of `radius` about `mass`, in s.

        T = 2 pi r / v = 2 pi sqrt(r^3 / (G M))

    Kepler's third law for a circle: T^2 grows as r^3.
    """
    require(radius, METRE, "a radius")
    return 2.0 * PI * potential.sqrt(radius * radius * radius / (G * checked_mass(mass)))


def potential_rise(mass, r1, r2):
    """The rise in a mass's potential from a distance r1 to r2, in J/kg (A5.21).

        phi(r2) - phi(r1) = G M (r2 - r1) / (r1 r2)

    G appears once, so its range is a range of the rise alone.
    """
    checked_mass(mass)
    require(r1, METRE, "a distance r1")
    require(r2, METRE, "a distance r2")
    return G * mass * (r2 - r1) / (r1 * r2)


def surface_gravity(mass, radius):
    """The pull per kilogram at the surface of a sphere: G M / R^2 (A5.3, A5.21).

    9.820 m/s^2 for the Earth's 5.972e24 kg and 6371 km.
    """
    require(radius, METRE, "a radius")
    return G * checked_mass(mass) / (radius * radius)


def _surface_height(radius, height):
    """A height h above the surface for which the series in h / R holds: 0 <= h < R."""
    require(radius, METRE, "a radius")
    require(height, METRE, "a height")
    if height.lower < 0.0 or height.upper >= radius.lower:
        raise ValueError(
            f"a height above the surface lies from 0 up to the radius {radius}, not {height}"
        )
    return height


def surface_field(mass, radius, height):
    """The uniform field that holds a planet's pull at every height from 0 to `height` H.

        g in [G M / (R + H)^2, G M / R^2]

    A closed form with this g holds the Newtonian motion below H. (A5.21)
    """
    _surface_height(radius, height)
    top = surface_gravity(mass, radius)
    bottom = G * checked_mass(mass) / ((radius + height) * (radius + height))
    return between(bottom, top)


def surface_truncation(mass, radius, height):
    """At most what the uniform potential g h leaves out of Newton's, per kilogram (A5.21).

        |remainder| <= g h^2 / R,   g = G M / R^2

    For the Earth at 490 m: 0.370 J/kg.
    """
    _surface_height(radius, height)
    return surface_gravity(mass, radius) * height * height / radius
