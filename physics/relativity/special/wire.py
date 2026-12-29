"""A wire seen from two frames: the magnetic force on a moving charge is the electric force of its own frame.

A straight wire along x holds positive ions at rest and electrons drifting along it at V, at equal line densities λ:
in the lab it is neutral. A test charge q moving beside it at V feels no electric force from it and a magnetic one,

    F = q V × B,  F_r = 2 k q λ V^2 / (c^2 r)  (outward positive),  |B| = μ0 λ V / (2 π r) = 2 k λ V / (c^2 r).

In the frame moving at V, where the test charge starts at rest, the ions move at -V and their spacing contracts to
a/γ, while the electrons stand still and their spacing is γ a, longer than in the lab: the wire holds

    λ' = λ γ - λ / γ = λ (γ^2 - 1) / γ = λ γ β^2

per metre, and the same pull is electric, F'_r = 2 k q λ' / r = γ F_r. A transverse force on a body at rest in S' is
γ times the force on it in S, where it moves (Purcell, Electricity and Magnetism, Berkeley Physics Course 2,
1965, chapter 5; Feynman, Lectures II, section 13-6). The density's change is computed from the proper speed w = γ V, with no subtraction of
nearly equal numbers: γ - 1/γ = (w/c)^2 / γ, so a contraction of 10^-24 is a proven range.

The sum over charges: each charge in uniform motion has Heaviside's field from its present place, which is exactly
Lienard and Wiechert's from its retarded place (A11.48), and B = u × E / c^2. A charge's worldline seen from the frame
moving at V along x keeps its transverse place; along x, a charge at x0 at t = 0 moving at u is at

    x' = x0 / (γ (1 - u V / c^2))  at t' = 0,  moving at u' = (u - V) / (1 - u V / c^2),

the Lorentz transformation (A13.4) applied to its worldline x = x0 + u t at the time t = V x / c^2 that maps to t' = 0.
An event (t, x) is at t' = γ (t - V x / c^2), x' = γ (x - V t).

Coulomb's constant k is ours in every universe here: a slower light (A13.25) leaves electrostatics as it is and makes
μ0 = 4 π k / c^2 larger, so magnetism is stronger. Every number is a plain SI quantity with its proven range, as
retarded.py has them; the caller names the unit. Derivation: docs/notes/tier_notes/tier13b.md, "A wire seen from two
frames".
"""

TIER = (13, "b")  # the tier that introduced this module

from mathematics.core.quantity import Quantity
from mathematics.core import numbers
from physics.electromagnetism.fields_that_move import retarded
from physics.relativity.special.lorentz import FasterThanLightError

K = Quantity(retarded.K_RANGE[0], radius=retarded.K_RANGE[1])  # Coulomb's constant, N m^2 / C^2, with its range (A11.2)


def _q(x):
    return x if isinstance(x, Quantity) else Quantity(float(x))


def gamma(V, c):
    """γ = 1 / √((1 - β)(1 + β)) of a speed V along the wire, β = V / c; refused where β's range reaches 1 (A13.4)."""
    b = _q(V) / _q(c)
    short = 1.0 - abs(b)
    if short.lower <= 0.0:  # A13.4: no frame reaches c
        raise FasterThanLightError(f"a frame at {V} m/s reaches the limiting speed {c} m/s (A13.4)")
    return 1.0 / numbers.sqrt(short * (1.0 + abs(b)))


def contraction(V, c):
    """1 - 1/γ, the share by which a spacing moving at V is shorter than at rest, from w = γ V with no cancellation:
    1 - 1/γ = (γ - 1)/γ, γ - 1 = (w/c)^2 / (γ + 1)."""
    g = gamma(V, c)
    share = (g * _q(V) / _q(c)) ** 2
    return share / (g + 1.0) / g


def net_line_density(lam, V, c):
    """λ' = λ γ - λ / γ = λ (w/c)^2 / γ: the charge per metre of a neutral wire (ions at rest, electrons at V, each
    λ in size) seen from the frame moving at V, computed with no cancellation."""
    g = gamma(V, c)
    return _q(lam) * (g * _q(V) / _q(c)) ** 2 / g


def line_force_lab(q, lam, V, r, c, k=K):
    """The radial force (N, outward positive) on a charge q moving at V beside the neutral wire, in the wire's frame:
    q V B, B = 2 k λ V / (c^2 r) from the electrons' current λ V (each line's electric field cancels)."""
    return 2.0 * k * _q(q) * _q(lam) * _q(V) * _q(V) / (_q(c) * _q(c) * _q(r))


def line_force_rest(q, lam, V, r, c, k=K):
    """The radial force (N, outward positive) on the charge q at rest in the frame moving at V: electric, 2 k q λ' / r
    with λ' the net line density there (net_line_density)."""
    return 2.0 * k * _q(q) * net_line_density(lam, V, c) / _q(r)


def worldline_seen(place, u, V, c):
    """A charge at `place` (x, y, z) at t = 0 moving at u along x, seen from the frame moving at V along x: its place at
    t' = 0 and its velocity there, (place', u'). Transverse places are kept (A13.4)."""
    x, y, z = (_q(p) for p in place)
    c2 = _q(c) * _q(c)
    lean = 1.0 - _q(u) * _q(V) / c2
    return (x / (gamma(V, c) * lean), y, z), (_q(u) - _q(V)) / lean


def event_seen(t, place, V, c):
    """The event (t, place) seen from the frame moving at V along x: (t', place')."""
    g = gamma(V, c)
    x, y, z = (_q(p) for p in place)
    return g * (_q(t) - _q(V) * x / (_q(c) * _q(c))), (g * (x - _q(V) * _q(t)), y, z)


def uniform_field(q, place, u, at, c, k=None):
    """(E, B) at `at` (V/m and T, as plain quantities) of a charge q at `place` now, moving at u along x: Heaviside's
    field from the present place, equal to Lienard and Wiechert's for a uniform motion (A11.48), and B = u × E / c^2."""
    c_value = _q(c).value
    E = retarded.heaviside_field(_q(q).value, tuple(_q(p).value for p in place), (_q(u).value, 0.0, 0.0),
                                 tuple(_q(p).value for p in at), c=c_value, k=k)  # fmt: skip
    s = _q(u) / (_q(c) * _q(c))  # B = (u x̂) × E / c^2 = (0, -u E_z, u E_y) / c^2
    return E, (0.0 * E[0], -1.0 * s * E[2], s * E[1])


def force_from(charges, q, at, velocity, c, k=None):
    """The Lorentz force q (E + v × B) on a test charge q at `at` moving at `velocity` (x, y, z) from `charges`, each
    (charge, place now, speed along x): the sum of each charge's own field (A11.43, A11.48), a 3-tuple in N."""
    E = [Quantity(0.0)] * 3
    B = [Quantity(0.0)] * 3
    for charge, place, u in charges:
        e, b = uniform_field(charge, place, u, at, c, k)
        E = [a + d for a, d in zip(E, e)]
        B = [a + d for a, d in zip(B, b)]
    return retarded.force(_q(q).value, tuple(E), tuple(B), tuple(_q(v).value for v in velocity))


def charges_seen(charges, t, V, c):
    """The charges (charge, place at t = 0, u) of the lab, seen from the frame moving at V, at its time t': each
    (charge, place at t', u')."""
    found = []
    for charge, place, u in charges:
        (x, y, z), w = worldline_seen(place, u, V, c)
        found.append((charge, (x + w * _q(t), y, z), w))
    return found
