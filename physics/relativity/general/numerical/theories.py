"""Lagrangians of classical fields, each a function of a Context (action.py), each with its source in the literature.

- scalar_field(potential): the real Klein-Gordon field, L = -(1/2) g^mu_nu d_mu phi d_nu phi - V(phi) (V = m^2 phi^2
  / 2 for a free field of mass m in units of inverse length; V = 0 massless).
- scalar_fields(n, potential): n real scalars with a potential of all of them (a complex field is two).
"""

TIER = (15, "d")  # the tier that introduced this module

from mathematics import symbolic as S
from physics.relativity.general.numerical.action import FieldTheory


def scalar_field(potential=None, name="phi"):
    """The real scalar. potential(phi_expr) -> expression; None for the massless field."""
    def L(c):
        kinetic = S.multiply(S.number(S.rational(-1, 2)), c.contract(name, name))
        if potential is None:
            return kinetic
        return S.subtract(kinetic, potential(c.field(name)))
    return FieldTheory("scalar " + name, [name], L)


def massive(mass):
    """V = m^2 phi^2 / 2."""
    return lambda phi: S.multiply(S.number(S.rational(1, 2)), S.number(float(mass) ** 2), phi, phi)


def scalar_fields(names, potential=None):
    """Several real scalars; potential(dict name -> expr) -> expr."""
    def L(c):
        kinetic = S.add(*[S.multiply(S.number(S.rational(-1, 2)), c.contract(n, n)) for n in names])
        if potential is None:
            return kinetic
        return S.subtract(kinetic, potential({n: c.field(n) for n in names}))
    return FieldTheory("scalars " + ",".join(names), names, L)
