"""Newton's polygon: a body kicked toward the centre at n equal intervals (Principia, Book I, Prop. 1; Pass 1, P7).

Derivation: docs/notes/tier_notes/tier1.md, re-opening 30; the passage's statement in A1.32.
Proof: tier1.md, "Methods and proofs", `polygon.py`, the module."""

TIER = (1, "")  # the tier that introduced this module

from mathematics.core.quantity import METRE_PER_SECOND_SQUARED, decimal
from mathematics.special.angles import PI, cos, polar
from physics.kinematics.curvilinear import Path
from mathematics.geometry.vector import Vector2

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
    The polygon closes at the period: past it, the turn repeats (t is read modulo the period).
    Its finite differences of order three and four do not hold across a kink, so no truncation is declared for it.
    """
    dt = period / n
    vertices = polygon_vertices(centre, radius, n)

    def within_turn(t):
        # the moment within the turn: the polygon closes at the period, so its turn repeats (A1.32)
        turns = t.value // period.value
        return t - turns * period

    def side(t):
        k = min(max(int(within_turn(t).value // dt.value), 0), n - 1)
        return k, vertices[k], vertices[(k + 1) % n]

    def place(t):
        k, start, end = side(t)
        return start + ((within_turn(t) - k * dt) / dt) * (end - start)

    def velocity(t):
        _, start, end = side(t)
        return (1.0 / dt) * (end - start)

    def acceleration(t):
        return Vector2(_ZERO_ACCELERATION, _ZERO_ACCELERATION)

    def bound(order, t0, t1):  # the kinks: no derivative bound of order 3 or 4 holds across a vertex
        raise ValueError("a polygon's sides are not smooth at a kick: no derivative bound (A1.32)")

    return Path("polygon", {"centre": centre, "radius": radius, "kicks": n, "period": period},
                place, velocity, acceleration, bound)
