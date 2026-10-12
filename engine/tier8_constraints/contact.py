"""Tier 7's contact as a constraint: a normal row, a friction row, and a memory.

Each point of a manifold gives a normal row, which only pushes, and, where the pair's
surfaces have friction, a friction row along the tangent, clamped by Coulomb's law. A
point that persists, matched by its features to a point of the step before, starts from
that point's impulses and declares no lag. Derivation: docs/tier_notes/tier8.md,
"The contact as a constraint" and "A memory".
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from engine.tier6_rotation.body import perpendicular
from engine.tier6_rotation.shapes import Disc
from engine.tier7_collision.impulse import OURS, checked_restitution
from engine.tier7_collision.impulse import inverse_effective_mass as point_inverse_mass
from engine.tier7_collision.impulse import lever_arm
from engine.tier7_collision.rounding import nominal
from engine.tier8_constraints.constraint import Constraint
from engine.tier8_constraints.friction import STICKS, sliding_state
from engine.tier8_constraints.rows import FRICTION, NORMAL, Row, arm, rate
from engine.tier8_constraints.rows import inverse_effective_mass


class ContactConstraint(Constraint):
    """One manifold between bodies a and b as a constraint (A8.1, A8.6).

    manifold: Tier 7's, its normal from a toward b; e: the pair's restitution;
    friction: the pair's Friction, or None for a frictionless pair; keys: one per point,
    what matches it to the same point a step later; carried: key -> (normal, friction)
    impulses of the step before, for the warm start; began: whether the pair touched at
    the step before, so that its contact began before this step; within: (lowest, highest),
    the range e may take in the scene's universe, our 0 to 1 unless a bend of A7.6 widens it;
    bent: the words naming that bend, for a refusal.
    """

    def __init__(
        self, a, b, manifold, e, friction=None, keys=None, began=False, fresh=False,
        within=OURS, bent="", rest=0.0,
    ):  # fmt: skip
        super().__init__()
        self.a, self.b, self.manifold = a, b, manifold
        self.within = within  # A7.6: the universe's range for e, ours unless a bend widens it
        self.e = checked_restitution(e, self.within, bent)  # A7.6
        self.friction = friction
        self.rest = rest  # A8.24: the seconds the pair's relative sliding has stayed at zero
        self.keys = list(keys) if keys is not None else [None] * len(manifold.points)
        self.began, self.fresh = began, fresh

    def joins(self):
        return (self.a, self.b)

    def prepare(self, bodies, state, start, settings, dt):
        """The rows of every point, each normal row before its friction row (A8.1):
        box2d-lite's order within a point."""
        units = []
        n = self.manifold.normal.nominal()
        tangent = -perpendicular(n)  # (n_y, -n_x), box2d-lite's Cross(normal, 1)
        for index, point in enumerate(self.manifold.points):
            normal = self._normal_row(bodies, state, n, index, point, settings, dt)
            units.append(normal)
            if self.friction is not None and self.friction.static.upper > 0.0:
                units.append(self._friction_row(bodies, normal, tangent, start))
        self.units = units
        return units

    def _normal_row(self, bodies, state, n, index, point, settings, dt):
        """A normal row in Tier 7's order of operations, so that with no memory it is Tier 7's
        point to the last bit (A7.5, A7.6, A8.6)."""
        i, j = self.a, self.b
        row = Row(NORMAL, i, j)
        row.manifold, row.index, row.e, row.key = self.manifold, index, self.e, self.keys[index]
        row.within = self.within  # A7.6: the range the estimate's impulse holds e to
        p = point.position.nominal()
        row.normal = n
        row.r_a, row.r_b = offset(bodies[i], p, n, 1.0), offset(bodies[j], p, n, -1.0)  # A8.23
        row.rn_a = lever_arm(bodies[i], row.r_a, n)
        row.rn_b = lever_arm(bodies[j], row.r_b, n)
        row.k = point_inverse_mass(bodies[i], bodies[j], row.rn_a, row.rn_b)
        row.u0 = rate(state, row)
        row.spread = spread(bodies[i], row.rn_a, n) + spread(bodies[j], row.rn_b, n)  # A8.6
        row.persistent = settings.memory and self.began  # A8.6: no impact, no lag
        approaching = row.u0.value < 0.0
        if row.persistent:  # A8.6: no impact; a gap within the margin is held as it is
            row.target = 0.0 * row.u0.dimension
        else:  # A7.6: a fresh contact's closing speed turns into -e u
            row.target = -nominal(self.e) * row.u0 if approaching else 0.0 * row.u0.dimension
        if settings.correction == "baumgarte":  # A8.7: the depth beyond the slop, as a speed
            beyond = point.depth.value - settings.slop.value
            if beyond > 0.0:
                row.bias = settings.fraction * (beyond * settings.slop.dimension) / dt
                row.target = row.target + row.bias
        return row

    def _friction_row(self, bodies, normal, tangent, start):
        """The friction row at the normal row's point, clamped by mu_s while the point sticks
        and mu_k while it slides, decided at the start of the step (A8.1, A8.2)."""
        row = Row(FRICTION, self.a, self.b)
        row.manifold, row.index, row.key = normal.manifold, normal.index, normal.key
        row.normal, row.partner = tangent, normal
        row.r_a, row.r_b = normal.r_a, normal.r_b
        row.rn_a, row.rn_b = arm(row.r_a, tangent), arm(row.r_b, tangent)
        row.k = inverse_effective_mass(bodies, row)
        row.persistent = normal.persistent
        row.start = rate(start, row)  # the point's sliding speed when the step began
        row.state = sliding_state(row.start)  # A8.2
        row.friction = self.friction
        row.mu = self.friction.coefficient(row.state, self.rest)  # A8.24: mu_s at the rest time
        row.target = 0.0 * row.start.dimension  # friction stops the sliding if it can
        row.u0 = None
        return row

    def impulses(self):
        """key -> (normal impulse, friction impulse) after the solve, for the next step: a point
        whose contact persisted alone. A point whose contact began within the step took an
        impact, its restitution part included, which the next step does not need (A8.6)."""
        found = {}
        for unit in self.units:
            if not unit.persistent:  # A8.6: an impact's impulse is never carried
                continue
            if unit.kind == NORMAL:
                found[unit.key] = [unit.impulse, None]
            else:
                found[unit.key][1] = unit.impulse
        return {key: tuple(value) for key, value in found.items() if key is not None}

    def warm(self):
        """The rows with an impulse carried from the step before, and that impulse (A8.6): a
        point whose contact persists and does not separate. A fresh point's impact is no
        carried impulse. A point separating, u0 above the range its bodies' velocities declare
        along the row once the last step's force is taken out, needs no push, and a warm start
        would give it one the passes must take back; a resting point's u0 lies within that
        range, its sign set by rounding, and keeps its impulse."""
        found = []
        for unit in self.units:
            normal = unit if unit.kind == NORMAL else unit.partner
            separating = normal.u0.value > normal.spread  # A8.6: beyond the declared range
            if not unit.persistent or separating:  # A8.6: fresh or separating
                continue
            carried = self.carried.get(unit.key)
            if carried is None:
                continue
            impulse = carried[0] if unit.kind == NORMAL else carried[1]
            if impulse is not None:
                found.append((unit, impulse))
        return found


def offset(body, p, n, side):
    """The arm from a body's centre to where a row acts: for a round body its rim on the
    normal, side R n, +R n from body a and -R n from body b, whatever the overlap (A8.23);
    for any other shape the point p less the centre.

    A disc that overlaps its partner by a depth d has the manifold's point, the overlap's
    midpoint, at R - d/2 from its centre. A friction row with that arm reads the rolling
    point's speed as v + omega (R - d/2), and a ball rolling at v = omega R as sliding at
    omega d/2: 0.316 m/s for a 1 cm ball landing at 3.7 m/s, 3.4 mm deep after the step."""
    if isinstance(getattr(body, "shape", None), Disc):  # A8.23: the rim, side R n
        return (side * nominal(body.shape.radius)) * n
    return p - body.x.nominal()


def spread(body, rn, n):
    """The range a body's declared velocity and spin give a row's rate along n at the point,
    |n_x| r(v_x) + |n_y| r(v_y) + |r x n| r(omega), in m/s; a fixed body's is zero (A8.6)."""
    total = sum(abs(c.value) * q.radius for c, q in zip(n.components, body.v.components))
    return total + abs(rn.value) * body.omega.radius


def sticking(units):
    """Whether every friction row among the units sticks (A8.2)."""
    return all(u.state == STICKS for u in units if getattr(u, "kind", None) == FRICTION)


__all__ = ["ContactConstraint", "DIMENSIONLESS", "sticking"]
