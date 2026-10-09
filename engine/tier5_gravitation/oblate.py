"""An orbit about an oblate planet: the turn of its node, from the degree-2 field (A5.46).

The plane of an orbit about a sphere stays fixed: the pull is central, so the angular
momentum h = x x v keeps its direction. The J2 term pulls toward the equator's bulge, a
torque about the line of nodes, and h precesses about the pole. Averaged over one orbit
(Lagrange's planetary equations with the orbit-averaged J2 potential; Kozai, Astron. J. 64,
367, 1959, eq. 8), the node turns at

    dOmega/dt = -(3/2) n J2 (a_E / p)^2 cos i,     n = sqrt(G M / a^3),  p = a (1 - e^2)

Derivation, every step: docs/tier_notes/tier5.md, "The oblate Earth: J2", with the passage
from the step map to this averaged flow justified there. The formula is first order in J2.
What it leaves out, relative to its own value, is bounded by TRUNCATION J2 (a_E/p)^2:

- the second-order secular term, (3/2) J2 (a_E/p)^2 (-1/2 + (4/3) sin^2 i) for a circular
  orbit (Brouwer, Astron. J. 64, 378, 1959; Merson, RAE TR 61-12), at most 1.25;
- the mean motion's own first-order change, (3/2) J2 (a_E/p)^2 (1 - (3/2) sin^2 i), at most
  1.5;
- a run starts from an osculating a, not the mean a the formula wants: they differ by at
  most (3/2) J2 (a_E/a)^2 sin^2 i of a (Kozai 1959, eq. 11, at the node), and the rate goes as
  a^(-7/2), so at most 3.5 x 1.5 = 5.25.

The sum is 8.0. A run's reading of the node carries its own short-period swing, bounded where
it is read (read_turn).
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, require
from engine.tier1_vectors import angles
from engine.tier5_gravitation import potential
from engine.tier5_gravitation.planet_frame import POLE
from engine.tier5_gravitation.units import GM

TRUNCATION = 8.0  # the first-order formula's range, in units of J2 (a_E / p)^2 of itself
ASIN_REACH = 0.5  # the series for asin is summed for |s| up to this


def nodal_rate(gm, a, inclination, j2, reference, eccentricity=None):
    """dOmega/dt = -(3/2) n J2 (a_E/p)^2 cos i, in rad/s, its range widened by the first-order
    formula's truncation, TRUNCATION J2 (a_E/p)^2 of itself (A5.46)."""
    require(gm, GM, "a planet's G M")
    e = Quantity(0.0, DIMENSIONLESS) if eccentricity is None else eccentricity
    n = potential.sqrt(gm / (a * a * a))
    p = a * (1.0 - e * e)
    ratio = reference / p
    share = j2 * ratio * ratio
    rate = -1.5 * n * share * angles.cos(inclination)
    left_out = abs(rate) * (TRUNCATION * share.upper)  # A5.46: the first order's range
    return rate.widened_by(Quantity(left_out.upper, rate.dimension))


def inclination_for(rate, gm, a, j2, reference):
    """The inclination of a circular orbit of semi-major axis a whose node turns at `rate`:
    cos i = -rate / ((3/2) n J2 (a_E/a)^2), i = pi/2 - asin(cos i) (A5.46)."""
    n = potential.sqrt(gm / (a * a * a))
    ratio = reference / a
    cos_i = -rate / (1.5 * n * j2 * ratio * ratio)
    return angles.PI / 2.0 - asin(cos_i)


def node_line(x, v):
    """The ascending node's direction: k x h, h = x x v, for an orbit in three axes (A5.46)."""
    return POLE.cross(x.cross(v))


def node_turn(before, after):
    """The angle from the node line `before` to `after`, counterclockwise about the pole:
    asin of ((before x after) . k) / (|before| |after|), the turn below pi/6 (A5.46)."""
    s = POLE.dot(before.cross(after)) / (before.magnitude() * after.magnitude())
    return asin(s)


def asin(s):
    """asin s by its series, s (1 + s^2/6 + 3 s^4/40 + ...), for |s| <= 1/2, its range holding
    the exact value: the terms fall by at least s^2 each, so all those left out sum to at most
    the first left out over (1 - s^2)."""
    require(s, DIMENSIONLESS, "a sine")
    reach = abs(s).upper
    if reach > ASIN_REACH:  # the series's reach, chosen
        raise ValueError(f"asin is summed here for |s| <= {ASIN_REACH}, not {s!r}")
    total, term, k = s, s, 0
    while True:  # term_(k+1) = term_k s^2 (2k+1)^2 / ((2k+2)(2k+3))
        term = term * s * s * ((2 * k + 1) ** 2 / ((2 * k + 2) * (2 * k + 3)))
        k += 1
        if abs(term).upper < 1e-18:
            break
        total = total + term
    bound = abs(term).upper / (1.0 - reach * reach)  # every term left out, summed
    return total.widened_by(Quantity(bound + math.ulp(abs(total.value)), DIMENSIONLESS))


def read_turn(start, end, gm, j2, reference, inclination):
    """The node's turn between two states (x, v) of a run, the first at the ascending node,
    the second near a node, widened by the node's short-period swing (A5.46).

    To first order in J2 and in e, the osculating node departs from its mean by
    -(3/2) J2 (a_E/p)^2 cos i (f - M - (1/2) sin 2u) (Kozai 1959, eq. 11): f - M is at most 2e,
    and (1/2) sin 2u changes by at most |u| from the node, so the two readings differ from the
    mean turn by at most (3/2) J2 (a_E/r)^2 |cos i| (4 e + |u|), e the larger of the two
    osculating eccentricities, u the end's angle from its node, asin(|z| / (r |sin i|)).
    """
    turn = node_turn(node_line(*start), node_line(*end))
    x, _ = end
    r = x.magnitude()
    e = max((_eccentricity(gm, *state) for state in (start, end)), key=lambda q: q.upper)
    u = asin(abs(POLE.dot(x)) / (r * abs(angles.sin(inclination))))
    ratio = reference / r
    swing = 1.5 * j2 * ratio * ratio * abs(angles.cos(inclination)) * (4.0 * e + u)
    return turn.widened_by(Quantity(swing.upper, DIMENSIONLESS))


def _eccentricity(gm, x, v):
    """|e|, e = ((v^2 - G M / r) x - (x . v) v) / G M, the osculating orbit's eccentricity."""
    r = x.magnitude()
    vector = ((v.dot(v) - gm / r) * x - x.dot(v) * v) * (1.0 / gm)
    return vector.magnitude()
