"""Lagrangians of classical fields, each a function of a Context (action.py), each with its source in the literature.

- scalar_field(potential): the real Klein-Gordon field, L = -(1/2) g^mu_nu d_mu phi d_nu phi - V(phi) (V = m^2 phi^2
  / 2 for a free field of mass m in units of inverse length; V = 0 massless).
- scalar_fields(n, potential): n real scalars with a potential of all of them (a complex field is two).
- electromagnetism(): Maxwell's field, L = -(1/4) F_mu_nu F^mu_nu with F = dA, in the temporal gauge A_t = 0; Gauss's
  law is its constraint (the Euler-Lagrange equation of A_t), kept by the evolution.
- scalar_electrodynamics(q, m): a charged scalar phi = phi1 + i phi2 with the covariant derivative D = d - i q A and
  Maxwell's field: L = -g^mu_nu (D_mu phi)* (D_nu phi) - m^2 |phi|^2 - (1/4) F^2. The charge density and current are
  the field's own (J^mu = dL/dA_mu); the field pushes the charge through D, and the charge sources the field: both
  directions from the one action, Heaviside-Lorentz units with c = 1.
"""

TIER = (15, "d")  # the tier that introduced this module

from mathematics.analysis import symbolic as S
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


AX4 = ["t", "x", "y", "z"]


def _maxwell_L(c, A="A"):
    F = {}
    for m in range(4):
        for n in range(4):
            F[(m, n)] = S.subtract(c.d(f"{A}_{AX4[n]}", m), c.d(f"{A}_{AX4[m]}", n))
    terms = []
    for m in range(4):
        for n in range(4):
            if m == n:
                continue
            for a in range(4):
                for b in range(4):
                    if a == b:
                        continue
                    terms.append(S.multiply(c.ginv4(m, a), c.ginv4(n, b), F[(m, n)], F[(a, b)]))
    return S.multiply(S.number(S.rational(-1, 4)), S.add(*terms))


def _vector_parity(comp, axis):
    return -1 if comp == "A_" + "xyz"[axis] else 1


VECTOR_KINDS = {"A_x": 1, "A_y": 2, "A_z": 3}
TEMPORAL = {"A_t": S.number(0)}


def _external(c):
    """A_mu J^mu with J^mu the current of the point bodies on the grid (symbols J_t, J_x, J_y, J_z): the coupling
    term of the bodies' action q int A_mu dx^mu written as a density."""
    return S.add(*[S.multiply(c.field("A_" + AX4[mu]), S.variable("J_" + AX4[mu])) for mu in range(4)])


def _lorenz_fixing(c):
    """-(1/2) (g^mu_nu d_mu A_nu)^2: the Feynman-gauge term. It makes A_t dynamical, and Maxwell's equations become
    wave equations for the four components; their solutions are Maxwell's wherever the Lorenz condition
    g^mu_nu d_mu A_nu = 0 holds, and it holds for all time if it holds with its time derivative at the start and the
    current is conserved (the condition then obeys a source-free wave equation). In flat space this is the Lorenz
    gauge exactly; on a curved, moving slice the condition written with partial derivatives is a non-covariant gauge,
    whose own propagation picks up the metric's derivatives (use the temporal gauge there)."""
    G = S.add(*[S.multiply(c.ginv4(m, n), c.d("A_" + AX4[n], m)) for m in range(4) for n in range(4)])
    return S.multiply(S.number(S.rational(-1, 2)), G, G)


def electromagnetism(external=False, gauge="temporal"):
    """Maxwell's field; external=True couples it to the point bodies' current. gauge="temporal" (A_t = 0, Gauss's law
    a constraint kept by the evolution) or "lorenz" (the Feynman-gauge term added, all four components evolved: a
    static charge then has a static potential, where in the temporal gauge A grows as -E t)."""
    def L(c):
        parts = [_maxwell_L(c)]
        if external:
            parts.append(_external(c))
        if gauge == "lorenz":
            parts.append(_lorenz_fixing(c))
        return S.add(*parts)
    return FieldTheory(f"electromagnetism ({gauge})", ["A_t", "A_x", "A_y", "A_z"], L, parity=_vector_parity,
                       gauge=TEMPORAL if gauge == "temporal" else {}, kinds=VECTOR_KINDS)


def scalar_electrodynamics(q, m=0.0):
    """A charged scalar (charge q, mass m) and Maxwell's field, minimally coupled."""
    qn = S.number(float(q))

    def L(c):
        D1 = [S.add(c.d("phi1", mu), S.multiply(qn, c.field("A_" + AX4[mu]), c.field("phi2"))) for mu in range(4)]
        D2 = [S.subtract(c.d("phi2", mu), S.multiply(qn, c.field("A_" + AX4[mu]), c.field("phi1"))) for mu in range(4)]
        kin = S.add(*[S.multiply(c.ginv4(a, b), S.add(S.multiply(D1[a], D1[b]), S.multiply(D2[a], D2[b])))
                      for a in range(4) for b in range(4)])
        mass = S.multiply(S.number(float(m) ** 2), S.add(S.multiply(c.field("phi1"), c.field("phi1")),
                                                         S.multiply(c.field("phi2"), c.field("phi2"))))
        return S.subtract(S.negate(S.add(kin, mass)), S.negate(_maxwell_L(c)))
    return FieldTheory(f"scalar electrodynamics q={q} m={m}", ["A_t", "A_x", "A_y", "A_z", "phi1", "phi2"], L,
                       parity=_vector_parity, gauge=TEMPORAL, kinds=VECTOR_KINDS)
