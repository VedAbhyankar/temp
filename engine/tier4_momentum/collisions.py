"""Two point masses colliding, worked in closed form with no numerical method (spec, Tier 4).

A body is a point with a mass, and a radius that says only whether two bodies touch
(A4.4). Bodies that touch while closing collide in an instant, along the line through
their centres (A4.5). An elastic collision keeps momentum and kinetic energy (A4.6).
Bodies that stick keep momentum and lose kinetic energy (A4.7).

Derivation: docs/tier_notes/tier4.md, "When two bodies collide" and the two sections after.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, require
from engine.tier1_vectors.vector import AxisCountError
from engine.tier2_dynamics.closed_form import checked_mass, checked_vector


def touching(x1, r1, x2, r2):
    """Whether two bodies' centres are no farther apart than the sum of their radii (A4.4).

        |x1 - x2|² <= (r1 + r2)²

    It is decided on the nominal values the steps reached, as an event is noticed.
    """
    _positions(x1, x2)
    reach = require(r1, METRE, "a radius") + require(r2, METRE, "a radius")
    gap = x1 - x2
    return gap.dot(gap).value <= (reach * reach).value


def closing(x1, v1, x2, v2):
    """Whether two bodies are drawing nearer, on the nominal values (A4.5).

        (v1 - v2) · (x1 - x2) < 0

    Touching bodies that are parting do not collide.
    """
    _positions(x1, x2)
    checked_vector(v1, METRE_PER_SECOND, "a velocity")
    checked_vector(v2, METRE_PER_SECOND, "a velocity")
    return (v1 - v2).dot(x1 - x2).value < 0.0


def elastic(m1, x1, v1, m2, x2, v2):
    """The two velocities after an elastic collision of two point masses (A4.5, A4.6).

        v1' = v1 - 2 m2 / (m1 + m2) * ((v1 - v2) · d / d · d) d
        v2' = v2 + 2 m1 / (m1 + m2) * ((v1 - v2) · d / d · d) d

    d = x1 - x2 is the line through the centres, and no unit vector is formed.
    Momentum and kinetic energy are both kept (A4.3): the two impulses are a pair (A2.18).
    """
    m1, m2 = checked_mass(m1), checked_mass(m2)
    _positions(x1, x2)
    d = x1 - x2
    along = (v1 - v2).dot(d) / d.dot(d)  # 1/s
    share = d * along  # m/s
    total = m1 + m2
    # A2.18: m1 (v1' - v1) = -2 m1 m2 / (m1 + m2) share = -m2 (v2' - v2), a pair of impulses
    return v1 - share * (2.0 * m2 / total), v2 + share * (2.0 * m1 / total)


def stuck(m1, v1, m2, v2):
    """The one velocity two bodies share after sticking together (A4.7).

        v' = (m1 v1 + m2 v2) / (m1 + m2)

    It is the total momentum over the total mass, so the momentum is kept (A4.3).
    """
    # A2.18: m1 (v' - v1) = -m2 (v' - v2), each body's impulse the other's reaction
    m1, m2 = checked_mass(m1), checked_mass(m2)
    checked_vector(v1, METRE_PER_SECOND, "a velocity")
    checked_vector(v2, METRE_PER_SECOND, "a velocity")
    return (v1 * m1 + v2 * m2) * (1 / (m1 + m2))


def _positions(x1, x2):
    """Refuse two positions that are not vectors of lengths on one number of axes."""
    checked_vector(x1, METRE, "a position")
    checked_vector(x2, METRE, "a position")
    if x1.axes != x2.axes:
        raise AxisCountError(f"bodies in {x1.axes} and {x2.axes} axes cannot meet")
