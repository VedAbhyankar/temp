"""The Lorentz force from a Lagrangian: Tier 10's Euler-Lagrange equations, given a potential
that depends on the velocity.

    L = 1/2 m v . v - q phi(x) + q v . A(x)

Tier 10 holds U(q, t) of the places alone (A10.15), and its trigger was a force no such U
gives. The velocity's part, q v . A, joins the kinetic function written by hand; q phi is U.
The Euler-Lagrange equations, every derivative by nested dual numbers, then return
m a = q (E + v x B), with E = -grad phi and B = curl A for static fields (A11.6, A11.9). The
momentum conjugate to x is p = m v + q A.

Derivation: docs/notes/tier_notes/tier11a.md, "The force from a Lagrangian".
"""

TIER = (11, "a")  # the tier that introduced this module

from mathematics.core.quantity import METRE
from physics.analytical.coordinates import Coordinates
from physics.analytical.lagrangian import LagrangianSystem

NAMES = ("x", "y", "z")


def charged_lagrangian(mass, charge, potential, vector_potential, axes=2):
    """A LagrangianSystem for one charge in static fields, its coordinates the place (A11.6).

    potential(x, p): phi at the place x, a list of coordinates; vector_potential(x, p): A
    there, a list of components. p carries "mass", "charge" and whatever the fields name.
    """

    def kinetic(q, q_dot, t, p):
        """1/2 m v . v + q v . A: the kinetic energy and the velocity's part of -U."""
        field = vector_potential(q, p)
        total = None
        for v, a in zip(q_dot, field):
            term = 0.5 * p.mass * v * v + p.charge * v * a
            total = term if total is None else total + term
        return total

    def potential_energy(q, t, p):
        """q phi, the part of U of the place alone (A10.15)."""
        return p.charge * potential(q, p)

    return LagrangianSystem(
        Coordinates(*((name, METRE) for name in NAMES[:axes])),
        {"mass": mass, "charge": charge},
        potential_energy,
        kinetic=kinetic,
        name="a charge in static fields",
    )


def canonical_momentum(system, q, q_dot, t=0.0):
    """p = dL/dq_dot = m v + q A, by Tier 10's dual numbers (A10.2)."""
    return system.momenta(q, q_dot, t)
