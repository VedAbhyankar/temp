"""Newton's law of universal gravitation: the first force that depends on where
another body is (A5.3).

Two bodies attract each other along the line between them, each with a force
of size G m1 m2 / r^2, equal and opposite. A body's acceleration toward
another of mass M is -G M d / r^3, d its position less the other's. The
potential of a mass M is phi = -G M / r, in J/kg, a scalar field; its field is
g = -grad phi, G M / r^2 toward the mass; the potential energy of the pair is
U = m phi = -G m1 m2 / r, and the force is its negative gradient, F = -grad U
(A5.4). A circular orbit of radius r about a mass M moves at
sqrt(G M / r), and goes round in Kepler's period, 2 pi sqrt(r^3 / G M).
"""

from engine.tier0_kinematics_scalar.quantity import METRE, require
from engine.tier1_vectors.angles import PI
from engine.tier2_dynamics.closed_form import checked_mass, checked_vector
from engine.tier5_gravitation import potential
from engine.tier5_gravitation.units import G


def acceleration(mass, source, at):
    """The acceleration a body at `at` gets from a mass at `source`:
    -G M (at - source) / |at - source|^3 (A5.3), from where the source is at
    that same moment, however far (A5.1). The same inverse square in two axes as
    in three: a flat scene is a plane through space (A5.20)."""
    checked_mass(mass)
    checked_vector(source, METRE, "a source's position")
    d = at - source
    r2 = d.dot(d)
    r3 = r2 * potential.sqrt(r2)
    return d * (-(G * mass) / r3)


def force(m1, x1, m2, x2):
    """The force on body 1 from body 2: G m1 m2 / r^2, toward body 2 (A5.3)."""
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
