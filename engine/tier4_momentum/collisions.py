"""Two point masses colliding, in closed form: the textbook algebra, worked in closed form without
a numerical method (spec, Tier 4).

A body is a point with a mass; for collisions it is given a radius, a
placeholder for a size, used only to say whether two bodies touch: their
centres no farther apart than the sum of their radii (T4.4). Bodies that touch while
closing collide in an instant, along the line through their centres, which is
the only direction two points have (T4.5). Elastically, both momentum and
kinetic energy are kept (T4.6); stuck together, momentum is kept and kinetic
energy lost (T4.7). Nothing spins: a point has no orientation, which is
Tier 6's.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, require
from engine.tier1_vectors.vector import AxisCountError
from engine.tier2_dynamics.closed_form import checked_mass, checked_vector


def touching(x1, r1, x2, r2):
    """Whether two bodies' centres are no farther apart than the sum of their
    radii, on the nominal values: a placeholder for a shape, decided as an
    event is noticed, on the values the steps reached (T4.4)."""
    _positions(x1, x2)
    reach = require(r1, METRE, "a radius") + require(r2, METRE, "a radius")
    gap = x1 - x2
    return gap.dot(gap).value <= (reach * reach).value


def closing(x1, v1, x2, v2):
    """Whether two bodies are drawing nearer: (v1 - v2) . (x1 - x2) < 0, on the
    nominal values. Touching bodies that are parting do not collide (T4.5)."""
    _positions(x1, x2)
    checked_vector(v1, METRE_PER_SECOND, "a velocity")
    checked_vector(v2, METRE_PER_SECOND, "a velocity")
    return (v1 - v2).dot(x1 - x2).value < 0.0


def elastic(m1, x1, v1, m2, x2, v2):
    """The velocities after an elastic collision of two point masses, along the
    line through their centres, d = x1 - x2 (T4.5, T4.6):

        v1' = v1 - 2 m2 / (m1 + m2) * ((v1 - v2) . d / d . d) d
        v2' = v2 + 2 m1 / (m1 + m2) * ((v1 - v2) . d / d . d) d

    Both momentum and kinetic energy are kept (T4.3); no unit vector is formed."""
    m1, m2 = checked_mass(m1), checked_mass(m2)
    _positions(x1, x2)
    d = x1 - x2
    along = (v1 - v2).dot(d) / d.dot(d)  # 1/s
    share = d * along  # m/s
    total = m1 + m2
    return v1 - share * (2.0 * m2 / total), v2 + share * (2.0 * m1 / total)


def stuck(m1, v1, m2, v2):
    """The one velocity two bodies share after sticking together: the total
    momentum over the total mass, (m1 v1 + m2 v2) / (m1 + m2), which keeps it
    (T4.3, T4.7)."""
    m1, m2 = checked_mass(m1), checked_mass(m2)
    checked_vector(v1, METRE_PER_SECOND, "a velocity")
    checked_vector(v2, METRE_PER_SECOND, "a velocity")
    return (v1 * m1 + v2 * m2) * (1 / (m1 + m2))


def _positions(x1, x2):
    checked_vector(x1, METRE, "a position")
    checked_vector(x2, METRE, "a position")
    if x1.axes != x2.axes:
        raise AxisCountError(f"bodies in {x1.axes} and {x2.axes} axes cannot meet")
