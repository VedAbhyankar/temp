"""The line of nodes of an orbit, read from its angular momentum h = x x v (A5.46).

The node lies where the orbit crosses the equator, along k x h. Its turn under the Earth's
J2 is Tier 5's field at work (physics.gravitation.oblate.nodal_rate); reading it from a
run needs the cross product and the angular momentum, which are Tier 6's.
"""

TIER = (6, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from mathematics.special import angles
from physics.gravitation.oblate import asin
from physics.rotation.planet_frame import POLE

SHORT_PERIOD_E = 22.0 / 3.0  # Kozai's e terms at two readings: 2 (2 + 1 + 1/2 + 1/6)


def node_line(x, v):
    """The ascending node's direction: k x h, h = x x v, for an orbit in three axes (A5.46)."""
    return POLE.cross(x.cross(v))


def node_turn(before, after):
    """The angle from the node line `before` to `after`, counterclockwise about the pole:
    asin of ((before x after) . k) / (|before| |after|), the turn below pi/6 (A5.46)."""
    s = POLE.dot(before.cross(after)) / (before.magnitude() * after.magnitude())
    return asin(s)


def read_turn(start, end, gm, j2, reference, inclination):
    """The node's turn between two states (x, v) of a run, the first at the ascending node,
    the second near a node, widened by the node's short-period swing (A5.46).

    To first order in J2 and in e, the osculating node departs from its mean by
    -(3/2) J2 (a_E/p)^2 cos i (f - M + e sin f - (1/2) sin 2u - (e/2) sin(2w + f)
    - (e/6) sin(2w + 3f)) (Kozai 1959, eq. 11). Its e terms are at most (2 + 1 + 1/2 + 1/6) e
    at each reading, and (1/2) sin 2u changes by at most |u| from the node, so the two readings
    differ from the mean turn by at most (3/2) J2 (a_E/r)^2 |cos i| ((22/3) e + |u|), e the
    larger osculating eccentricity, u the end's angle from its node, asin(|z| / (r |sin i|)).
    """
    turn = node_turn(node_line(*start), node_line(*end))
    x, _ = end
    r = x.magnitude()
    e = max((_eccentricity(gm, *state) for state in (start, end)), key=lambda q: q.upper)
    u = asin(abs(POLE.dot(x)) / (r * abs(angles.sin(inclination))))
    ratio = reference / r
    swing = 1.5 * j2 * ratio * ratio * abs(angles.cos(inclination)) * (SHORT_PERIOD_E * e + u)
    return turn.widened_by(Quantity(swing.upper, DIMENSIONLESS))


def _eccentricity(gm, x, v):
    """|e|, e = ((v^2 - G M / r) x - (x . v) v) / G M, the osculating orbit's eccentricity."""
    r = x.magnitude()
    vector = ((v.dot(v) - gm / r) * x - x.dot(v) * v) * (1.0 / gm)
    return vector.magnitude()
