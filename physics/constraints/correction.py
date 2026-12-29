"""Position correction: bodies moved back onto their constraints, the distance declared.

Projection, nonlinear Gauss-Seidel on places (box2d v2's position solver, SHAKE): each
constraint still violated by C moves its bodies along M^-1 J^T by dP = -C / K, a few
passes, and velocities are left alone. Baumgarte's alternative, a target of -beta C / dt
added to the velocity solve, is set in each constraint's rows. Every correction moves bodies
by no law of motion, so the distance moved is declared (A8.7). Derivation:
docs/notes/tier_notes/tier8.md, "Position correction".
"""

TIER = (8, "")  # the tier that introduced this module

from mathematics.core.quantity import METRE, Quantity
from mathematics.geometry.vector import Vector
from physics.collision.impulse import inverse_inertia, inverse_mass
from mathematics.core.rounding import nominal
from physics.constraints.constraint import static
from physics.constraints.contact import ContactConstraint
from physics.constraints.joints import ALONG_X, ALONG_Y, DistanceJoint, RevoluteJoint
from physics.constraints.joints import PulleyJoint, RopeJoint, block_inverse
from physics.constraints.rows import JOINT, NORMAL, Row, along, arm
from physics.constraints.rows import inverse_effective_mass

PASSES = 4  # projection's passes over the constraints a step


def project(bodies, constraints, slop, passes=PASSES):
    """Move each body so its constraints hold, returning body index -> (dx, dtheta), each
    the nominal move: the distance moved, declared (A8.7).

    slop: the depth a contact keeps, so that it persists from step to step.
    """
    moved = {}
    depths = {}
    for _ in range(passes):
        for constraint in constraints:
            if isinstance(constraint, ContactConstraint):
                _contact(bodies, constraint, slop, moved, depths)
            elif isinstance(constraint, RevoluteJoint):
                _revolute(bodies, constraint, moved)
            elif isinstance(constraint, PulleyJoint):
                _pulley(bodies, constraint, moved)
            elif isinstance(constraint, RopeJoint):
                if constraint.violation(bodies, moved).value > 0.0:
                    _distance(bodies, constraint, moved)
            elif isinstance(constraint, DistanceJoint):
                _distance(bodies, constraint, moved)
    return moved


def _contact(bodies, constraint, slop, moved, depths):
    """Each normal row's depth beyond the slop, removed along the row: the depth's change from
    the moves made so far is taken to first order, J dq (A8.7)."""
    for row in constraint.units:
        if row.kind != NORMAL:
            continue
        depth = depths.setdefault(id(row), row.manifold.points[row.index].depth.value)
        lifted = _along(row, moved)
        beyond = depth - lifted - slop.value
        if beyond > 0.0:
            _move(bodies, row, Quantity(beyond, METRE) / row.k, moved)


def _along(row, moved):
    """J dq: how far the moves so far have opened the row, in metres."""
    total = 0.0
    for k, sign, rn, side in ((row.b, 1.0, row.rn_b, "b"), (row.a, -1.0, row.rn_a, "a")):
        if k in moved:
            dx, dtheta = moved[k]
            total += sign * (along(row, side).dot(dx).value + rn.value * dtheta.value)
    return total


def _distance(bodies, joint, moved):
    """A distance joint's C = |p_b - p_a| - L, removed along the line between the anchors."""
    gap = joint.second.point(bodies, moved=moved) - joint.first.point(bodies, moved=moved)
    distance = gap.magnitude()
    error = nominal(distance - joint.length)
    if error.value == 0.0:
        return
    row = Row(JOINT, joint.first.body, joint.second.body)
    row.normal = ((1.0 / distance) * gap).nominal()
    row.rn_a = _arm(bodies, joint.first, row.normal, moved)
    row.rn_b = _arm(bodies, joint.second, row.normal, moved)
    _move(bodies, row, -error / inverse_effective_mass(bodies, row), moved)


def _pulley(bodies, joint, moved):
    """A pulley's C = |p_1 - axle| + |p_2 - axle| - L, removed along both legs' directions,
    each body's own, by the row's K (A8.7)."""
    error = nominal(joint.violation(bodies, moved))  # A8.26: the string's length, removed
    if error.value == 0.0:
        return
    leg_1, leg_2 = joint._legs(bodies, moved=moved)
    row = Row(JOINT, joint.first.body, joint.second.body)
    row.dir_a = (-1.0) * ((1.0 / leg_1.magnitude()) * leg_1).nominal()
    row.dir_b = ((1.0 / leg_2.magnitude()) * leg_2).nominal()
    row.normal = row.dir_b
    row.rn_a = _arm(bodies, joint.first, row.dir_a, moved)
    row.rn_b = _arm(bodies, joint.second, row.dir_b, moved)
    row.k = inverse_effective_mass(bodies, row)
    _move(bodies, row, -error / row.k, moved)


def _revolute(bodies, joint, moved):
    """A revolute joint's C = p_b - p_a, removed by the block: dP = -K^-1 C."""
    gap = joint.violation(bodies, moved)
    rows = []
    for along in (ALONG_X, ALONG_Y):
        row = Row(JOINT, joint.first.body, joint.second.body)
        row.normal = along
        row.rn_a = _arm(bodies, joint.first, along, moved)
        row.rn_b = _arm(bodies, joint.second, along, moved)
        row.k = inverse_effective_mass(bodies, row)
        rows.append(row)
    (k11, k12), (k21, k22) = block_inverse(bodies, rows)
    changes = (-(k11 * gap[0] + k12 * gap[1]), -(k21 * gap[0] + k22 * gap[1]))
    for row, change in zip(rows, changes):
        _move(bodies, row, nominal(change), moved)


def _arm(bodies, anchor, direction, moved):
    """The anchor's lever arm about its moved body's centre; None for a fixed point."""
    if anchor.body is None:
        return None
    offset = anchor.point(bodies, moved=moved) - _centre(bodies, anchor.body, moved)
    return nominal(arm(offset, direction))


def _centre(bodies, k, moved):
    x = bodies[k].x.nominal()
    return x + moved[k][0] if k in moved else x


def _move(bodies, row, impulse, moved):
    """Move the row's bodies by M^-1 J^T `impulse`, a length times a mass (A8.7)."""
    for k, sign, rn, side in ((row.b, 1.0, row.rn_b, "b"), (row.a, -1.0, row.rn_a, "a")):
        if k is None or static(bodies[k]):
            continue
        body = bodies[k]
        dx = nominal(sign * impulse * inverse_mass(body)) * along(row, side)
        dtheta = nominal(sign * rn * impulse * inverse_inertia(body))
        if k in moved:
            old_x, old_theta = moved[k]
            dx, dtheta = old_x + dx, old_theta + dtheta
        moved[k] = (dx.nominal(), nominal(dtheta))


def bias(violation, fraction, dt):
    """Baumgarte's target, -beta C / dt: the speed that would close the violation in 1/beta
    steps, added to the velocity solve; the energy it adds stays (A8.7)."""
    return -fraction * violation / dt


__all__ = ["PASSES", "Vector", "bias", "project"]
