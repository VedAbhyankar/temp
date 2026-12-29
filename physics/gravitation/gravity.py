"""Newton's law of universal gravitation, the first force that depends on where another
body is (A5.3), and its potential near a planet's surface (A5.21).

Derivation: docs/notes/tier_notes/tier5.md, "The force law", "The potential, the field and the
force" and "Where the uniform field comes from".
"""

TIER = (5, "")  # the tier that introduced this module

from mathematics.core.quantity import METRE, between, require
from mathematics.special.angles import PI
from physics.dynamics.closed_form import POSITIVE, checked_mass, checked_vector
from physics.gravitation import potential
from physics.gravitation.units import G

NO_ORBIT = "a circular orbit needs a pull toward the mass, and a negative mass pushes away"


def acceleration(mass, source, at, constant=G, signs=POSITIVE):
    """The acceleration a body at `at` gets from a mass at `source`, at the same moment.

        a = -G M d / |d|^3,   d = at - source

    constant: G, or G seeded as a dual number to carry the motion's slope along G (A5.23).
    signs: the signs a mass may take, as the universe has A2.2: a negative mass pushes away.
    (A5.1, A5.3; a flat scene is a plane through space, A5.20)
    """
    checked_mass(mass, signs)  # A2.2, as the universe has it
    checked_vector(source, METRE, "a source's position")
    d = at - source
    r2 = d.dot(d)
    r3 = r2 * potential.sqrt(r2)
    return d * (-(constant * mass) / r3)


def force(m1, x1, m2, x2, signs=POSITIVE):
    """The force on body 1 from body 2, in N, toward body 2 (A5.3).

        F = m1 a,   |F| = G m1 m2 / r^2

    Body 2 feels the reaction, equal and opposite, toward body 1 (A2.18).
    """
    return acceleration(m2, x2, x1, signs=signs) * checked_mass(m1, signs)  # A2.2


def potential_energy(m1, x1, m2, x2, signs=POSITIVE):
    """The pair's potential energy, zero when they are infinitely far apart (A5.4).

    U = -G m1 m2 / r
    """
    d = x1 - x2
    m1, m2 = checked_mass(m1, signs), checked_mass(m2, signs)  # A2.2, as the universe has it
    return -(G * m1 * m2) / potential.sqrt(d.dot(d))


def circular_speed(mass, radius, signs=POSITIVE):
    """The speed of a circular orbit of `radius` about `mass`, in m/s.

        v = sqrt(G M / r)

    Gravity's pull G M / r^2 is the centripetal acceleration v^2 / r that keeps a circle.
    A negative mass pushes every body away, so no circle is kept about one (A2.2 bent).
    """
    require(radius, METRE, "a radius")
    mass = checked_mass(mass, signs, NO_ORBIT)  # A2.2: G M / r < 0 has no square root
    return potential.sqrt(G * mass / radius)


def period(mass, radius, signs=POSITIVE):
    """The time of one turn of a circular orbit of `radius` about `mass`, in s.

        T = 2 pi r / v = 2 pi sqrt(r^3 / (G M))

    Kepler's third law for a circle: T^2 grows as r^3.
    """
    require(radius, METRE, "a radius")
    mass = checked_mass(mass, signs, NO_ORBIT)  # A2.2: r^3 / (G M) < 0 has no square root
    return 2.0 * PI * potential.sqrt(radius * radius * radius / (G * mass))


def potential_rise(mass, r1, r2, signs=POSITIVE):
    """The rise in a mass's potential from a distance r1 to r2, in J/kg (A5.21).

        phi(r2) - phi(r1) = G M (r2 - r1) / (r1 r2)

    G appears once, so its range is a range of the rise alone.
    """
    checked_mass(mass, signs)  # A2.2, as the universe has it
    require(r1, METRE, "a distance r1")
    require(r2, METRE, "a distance r2")
    return G * mass * (r2 - r1) / (r1 * r2)


def surface_gravity(mass, radius, signs=POSITIVE):
    """The pull per kilogram at the surface of a sphere: G M / R^2 (A5.3, A5.21).

    9.820 m/s^2 for the Earth's 5.972e24 kg and 6371 km.
    """
    require(radius, METRE, "a radius")
    return G * checked_mass(mass, signs) / (radius * radius)  # A2.2, as the universe has it


def _surface_height(radius, height):
    """A height h above the surface for which the series in h / R holds: 0 <= h < R."""
    require(radius, METRE, "a radius")
    require(height, METRE, "a height")
    if height.lower < 0.0 or height.upper >= radius.lower:
        raise ValueError(
            f"a height above the surface lies from 0 up to the radius {radius}, not {height}"
        )
    return height


def surface_field(mass, radius, height, signs=POSITIVE):
    """The uniform field that holds a planet's pull at every height from 0 to `height` H.

        g in [G M / (R + H)^2, G M / R^2]

    A closed form with this g holds the Newtonian motion below H. (A5.21)
    """
    _surface_height(radius, height)
    top = surface_gravity(mass, radius, signs)
    far = (radius + height) * (radius + height)
    bottom = G * checked_mass(mass, signs) / far  # A2.2, as the universe has it
    return between(bottom, top)


def surface_truncation(mass, radius, height):
    """At most what the uniform potential g h leaves out of Newton's, per kilogram (A5.21).

        |remainder| <= g h^2 / R,   g = G M / R^2

    For the Earth at 490 m: 0.370 J/kg.
    """
    _surface_height(radius, height)
    return surface_gravity(mass, radius) * height * height / radius
