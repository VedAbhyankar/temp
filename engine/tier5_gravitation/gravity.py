"""Newton's law of universal gravitation: the first force that depends on where
another body is (A5.3).

Two bodies attract each other along the line between them, each with a force
of size G m1 m2 / r^2, equal and opposite. A body's acceleration toward
another of mass M is -G M d / r^3, d its position less the other's. The
potential of a mass M is phi = -G M / r, in J/kg, a scalar field; its field is
g = -grad phi, G M / r^2 toward the mass; the potential energy of the pair is
U = m phi = -G m1 m2 / r, and the force is its negative gradient, F = -grad U
(A5.4).

Near a planet's surface the potential is a constant plus g h to first order in
h / R (A5.21): phi(R + h) = -G M / (R + h) = -G M / R + g h - g h^2 / R + ...,
with g = G M / R^2, 9.82 m/s^2 for the Earth. That first-order term is the
uniform acceleration field of Tiers 2 and 3, phi = -g . x; the rest of the
series is at most g h^2 / R. A circular orbit of radius r about a mass M moves at
sqrt(G M / r), and goes round in Kepler's period, 2 pi sqrt(r^3 / G M).
"""

from engine.tier0_kinematics_scalar.quantity import METRE, between, require
from engine.tier1_vectors.angles import PI
from engine.tier2_dynamics.closed_form import checked_mass, checked_vector
from engine.tier5_gravitation import potential
from engine.tier5_gravitation.units import G


def acceleration(mass, source, at, constant=G):
    """The acceleration a body at `at` gets from a mass at `source`:
    -G M (at - source) / |at - source|^3 (A5.3), from where the source is at
    that same moment, however far (A5.1). The same inverse square in two axes as
    in three: a flat scene is a plane through space (A5.20). `constant` is G,
    CODATA's unless a World hands in G seeded as a dual number, to carry the
    slope of the motion along G (A5.23)."""
    checked_mass(mass)
    checked_vector(source, METRE, "a source's position")
    d = at - source
    r2 = d.dot(d)
    r3 = r2 * potential.sqrt(r2)
    return d * (-(constant * mass) / r3)


def force(m1, x1, m2, x2):
    """The force on body 1 from body 2: G m1 m2 / r^2, toward body 2 (A5.3).

    Body 2 feels its reaction, toward body 1 (A2.18).
    """
    return acceleration(m2, x2, x1) * checked_mass(m1)


def potential_energy(m1, x1, m2, x2):
    """The pair's potential energy, -G m1 m2 / r, zero when they are infinitely
    far apart (A5.4)."""
    d = x1 - x2
    return -(G * checked_mass(m1) * checked_mass(m2)) / potential.sqrt(d.dot(d))


def circular_speed(mass, radius):
    """The speed of a circular orbit of `radius` about `mass`: sqrt(G M / r)."""
    require(radius, METRE, "a radius")
    return potential.sqrt(G * checked_mass(mass) / radius)


def period(mass, radius):
    """Kepler's third law for a circle of `radius`: T = 2 pi sqrt(r^3 / G M)."""
    require(radius, METRE, "a radius")
    return 2.0 * PI * potential.sqrt(radius * radius * radius / (G * checked_mass(mass)))


def potential_rise(mass, r1, r2):
    """phi(r2) - phi(r1) = G M / r1 - G M / r2 = G M (r2 - r1) / (r1 r2), in J/kg: the
    rise in the potential of a mass M from a distance r1 to r2 (A5.21). Written with G
    once, so that its range carries G's 22 parts per million of the rise itself; two
    potentials worked apart each carry it of their whole size, -6.3e7 J/kg at the
    Earth's surface, and their difference could not resolve a joule."""
    checked_mass(mass)
    require(r1, METRE, "a distance r1")
    require(r2, METRE, "a distance r2")
    return G * mass * (r2 - r1) / (r1 * r2)


def surface_gravity(mass, radius):
    """G M / R^2, the pull per kilogram at the surface of a sphere of `mass` and
    `radius` (A5.3, A5.21): 9.820 m/s^2 for the Earth's 5.972e24 kg and 6371 km."""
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
    """The size of the uniform acceleration field that stands in for a planet's pull
    from its surface up to `height` H (A5.21): G M / R^2 at the surface, its range
    widened down to G M / (R + H)^2, so that it holds G M / (R + h)^2 at every height h
    from 0 to H, the pull falling as h rises. A body that stays between the surface
    and H then has its Newtonian acceleration within this range all the way, and a
    closed form with this g holds its Newtonian motion: 9.819218 ± 0.000976 m/s^2
    for the Earth up to 490 m."""
    _surface_height(radius, height)
    top = surface_gravity(mass, radius)
    bottom = G * checked_mass(mass) / ((radius + height) * (radius + height))
    return between(bottom, top)


def surface_truncation(mass, radius, height):
    """At most what the uniform potential g h leaves out of Newton's rise in potential,
    per kilogram, a height h above the surface (A5.21). phi(R + h) - phi(R) =
    G M h / (R (R + h)) = g h - g h^2 / R + g h^3 / R^2 - ..., g = G M / R^2: for
    0 <= h < R the terms alternate in sign and shrink, so the remainder after g h lies
    between -g h^2 / R and 0, and its size is at most g h^2 / R. The remainder itself
    is -g h^2 / (R + h). For the Earth at 490 m: 0.370 J/kg."""
    _surface_height(radius, height)
    return surface_gravity(mass, radius) * height * height / radius
