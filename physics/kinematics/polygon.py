"""Newton's polygon: a body kicked toward the centre at n equal intervals (Principia, Book I, Prop. 1; Pass 1, P7).

A body moves uniformly along a side, and at each vertex a kick toward the centre turns its velocity by the angle
ωΔt = 2π/n. The vertices lie on the circle, vertex k at the angle 2πk/n about the centre, reached at t_k = kΔt with
Δt = T/n. Between kicks the acceleration is zero; at the vertices the velocity turns (the kicks, which are impulses in the
limit of the polygon). The criterion of the passage (A1.32) is the angle turned between
kicks, ωΔt = 2π/n: the polygon stands for the circle to the model error of its gap, R(ωΔt)²/8 (the first-order
term; the exact gap is R(1 − cos(ωΔt/2)) ≤ R(ωΔt)²/8, from 1 − cos x ≤ x²/2).

Derivation: docs/notes/tier_notes/tier1.md, re-opening 30; the passage's statement in A1.32.
"""

TIER = (1, "")  # the tier that introduced this module

from mathematics.quantity import METRE_PER_SECOND_SQUARED, decimal
from mathematics.angles import PI, cos, polar
from physics.kinematics.curvilinear import Path
from mathematics.vector import Vector2

_ZERO_ACCELERATION = decimal("0", METRE_PER_SECOND_SQUARED)


def polygon_vertices(centre, radius, n):
    """The n vertices of the polygon, vertex k at the angle 2πk/n about `centre`, on the circle of `radius`.

        P_k = c + R (cos(2πk/n), sin(2πk/n))
    """
    return [centre + polar(radius, (2.0 * k / n) * PI) for k in range(n)]


def polygon_gap(radius, n):
    """The greatest distance of a side from the circle, at the side's middle: R(1 − cos(π/n)) (A1.32).

    The side's middle lies at the distance R cos(π/n) from the centre, so the gap is R - R cos(π/n)."""
    return radius * (1.0 - cos(PI / n))


def polygon_model_error(radius, n):
    """The first-order bound on the gap, R(ωΔt)²/8 = R(2π/n)²/8 = R(π/n)²/2 (A1.32).

    From 1 − cos x ≤ x²/2 with x = π/n: the gap is at most this, so it is the polygon's model error."""
    return radius * (PI / n) * (PI / n) * 0.5


def polygon_path(centre, radius, period, n):
    """The body's path: the polygon of n kicks round a circle of `radius`, one turn in `period` (A1.20, A1.32).

    On the side from vertex k to vertex k+1, reached in the interval [kΔt, (k+1)Δt), the place is linear in time and
    the velocity constant; the acceleration is zero, and the kicks are the turns of the velocity at the vertices.
    Its finite differences of order three and four do not hold across a kink, so no truncation is declared for it.
    """
    dt = period / n
    vertices = polygon_vertices(centre, radius, n)

    def side(t):
        k = min(max(int(t.value // dt.value), 0), n - 1)
        return k, vertices[k], vertices[(k + 1) % n]

    def place(t):
        k, start, end = side(t)
        return start + ((t - k * dt) / dt) * (end - start)

    def velocity(t):
        _, start, end = side(t)
        return (1.0 / dt) * (end - start)

    def acceleration(t):
        return Vector2(_ZERO_ACCELERATION, _ZERO_ACCELERATION)

    def bound(order, t0, t1):  # the kinks: no derivative bound of order 3 or 4 holds across a vertex
        raise ValueError("a polygon's sides are not smooth at a kick: no derivative bound (A1.32)")

    return Path("polygon", {"centre": centre, "radius": radius, "kicks": n, "period": period},
                place, velocity, acceleration, bound)
