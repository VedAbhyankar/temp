"""A constraint's row: one direction along which an impulse keeps two bodies' velocities.

Tier 7's contact point was the first row. A constraint C on the bodies' places has the
rate C' = J w over the island's velocities w; an impulse P along J^T changes w by
M^-1 J^T P, and the rate by K P, with K = J M^-1 J^T. A row is one line of J: a direction
d at a point, with each body's lever arm r x d. Derivation: docs/notes/tier_notes/tier8.md,
"A constraint and its row".
"""

TIER = (8, "")  # the tier that introduced this module

from mathematics.core.units_momentum import NEWTON_SECOND
from physics.collision.impulse import ONE_LINE, OURS, inverse_inertia, inverse_mass, square
from physics.collision.solver import Point

NORMAL, FRICTION, JOINT, ROPE = "normal", "friction", "joint", "rope"


class Row(Point):
    """One row, Tier 7's contact point named for what it is (A8.4).

    normal: the row's direction d, a unit vector: a contact's normal, its tangent, or a
    joint's line; kind: NORMAL, FRICTION, JOINT or ROPE; key: what matches it to the same
    row a step later (A8.6); partner: a friction row's normal row; mu: the coefficient
    clamping a friction row now, and state, "sticks" or "slides" (A8.1, A8.2); persistent:
    whether it began before the step (A8.6, A8.8); bias: a correction's part of the target
    (A8.7); place: where a joint's row acts; friction: a friction row's coefficients;
    wide: a joint row's direction, lever arms and K over its bodies' ranges; span: a
    distance joint's or a rope's length between its anchors, None for a pin's rows (A8.8).
    spread: a contact normal row's rate's range from its bodies' declared velocities (A8.6).
    """

    __slots__ = (
        "kind", "key", "partner", "mu", "state", "persistent", "bias", "place", "start",
        "friction", "wide", "span", "spread", "dir_a", "dir_b",
    )  # fmt: skip

    def __init__(self, kind, a, b):
        self.kind, self.a, self.b = kind, a, b
        self.manifold = self.index = self.partner = self.mu = self.state = self.place = None
        self.friction = self.wide = self.span = None
        # A8.4 as bent: each body's own direction, a Vector, or None for the shared d (the
        # sign of each body, -1 for a and +1 for b, stays in the formulas). A row whose
        # bodies press along different lines, a pulley's, sets both.
        self.dir_a = self.dir_b = None
        self.spread = 0.0  # m/s: a normal row's rate's declared range (A8.6)
        self.key, self.persistent, self.bias, self.start = None, False, None, None
        self.e = None
        self.within = OURS  # A7.6: our universe's range for e, unless a contact sets it
        self.line = ONE_LINE  # A7.5: Tier 8's rows keep one line for both pushes
        self.reaction = 1.0  # A4.3: a row keeps the pair; the scene refuses Tier 8 where it is bent
        self.impulse = 0.0 * NEWTON_SECOND

    @property
    def position(self):
        """Where the row acts: a contact's point, or a joint's anchor."""
        return self.place if self.manifold is None else self.manifold.points[self.index].position

    @property
    def direction(self):
        return self.normal


def along(row, side):
    """The direction along which the body on `side` ("a" or "b") is pushed: its own, if the row
    sets one, else the shared d (A8.4 as bent)."""
    own = row.dir_b if side == "b" else row.dir_a
    return row.normal if own is None else own


def rate(state, row):
    """The row's rate, the speed along d at the point (A8.4).

        u = d . v_b + (r_b x d) omega_b - d . v_a - (r_a x d) omega_a

    Tier 7's closing speed, in its order of operations; a body outside the state adds nothing.
    With each body's own direction, d is that body's.
    """
    total = None
    for k, sign, rn, side in ((row.b, 1.0, row.rn_b, "b"), (row.a, -1.0, row.rn_a, "a")):
        if k not in state:
            continue
        v, omega = state[k][0], state[k][1]
        part = sign * (along(row, side).dot(v) + rn * omega)
        total = part if total is None else total + part
    return total


def apply(state, row, change):
    """An impulse `change` along d at the point, + on b and - on a (A8.4).

    Tier 7's apply_impulse, in its order of operations.
    """
    for k, sign, rn, side in ((row.b, 1.0, row.rn_b, "b"), (row.a, -1.0, row.rn_a, "a")):
        if k in state:
            v, omega, im, ii = state[k]
            state[k][0] = v + (sign * change * im) * along(row, side)
            state[k][1] = omega + sign * rn * change * ii


def arm(offset, direction):
    """r x d, the turning effect of a push along d at the offset r: a friction row's or a
    joint's, which a disc's own centre need not lie on (A8.1)."""
    return offset.cross(direction)


def inverse_effective_mass(bodies, row):
    """K = 1/m_a + 1/m_b + (r_a x d)^2 / I_a + (r_b x d)^2 / I_b, a fixed point adding
    nothing (A8.4)."""
    total = None
    for k, rn in ((row.a, row.rn_a), (row.b, row.rn_b)):
        if k is None:
            continue
        body = bodies[k]
        part = inverse_mass(body) + inverse_inertia(body) * square(rn)
        total = part if total is None else total + part
    return total


def coupling(bodies, first, second):
    """K's entry for two rows: how much the second's impulse changes the first's rate.

    sum over shared bodies of s_1 s_2 (d_1 . d_2 / m + (r x d_1)(r x d_2) / I)

    """
    total = None
    for k1, sign1, rn1, s1 in ((first.b, 1.0, first.rn_b, "b"), (first.a, -1.0, first.rn_a, "a")):
        for k2, sign2, rn2, s2 in ((second.b, 1.0, second.rn_b, "b"),
                                   (second.a, -1.0, second.rn_a, "a")):
            if k1 is None or k1 != k2:
                continue
            body = bodies[k1]
            part = (sign1 * sign2) * (
                along(first, s1).dot(along(second, s2)) * inverse_mass(body)
                + rn1 * rn2 * inverse_inertia(body)
            )
            total = part if total is None else total + part
    return total


def kicks(row, entries):
    """M^-1 c^T as floats over the island's velocities: each velocity's change for a unit
    impulse along the row (A8.4)."""
    found = []
    for k, axis, im, _ in entries:
        value = 0.0
        for body, sign, rn, side in ((row.b, 1.0, row.rn_b, "b"), (row.a, -1.0, row.rn_a, "a")):
            if body == k:
                d = along(row, side)
                value = sign * (rn.value if axis == 2 else d[axis].value) * im.value
        found.append(value)
    return found


def coefficients(row, entries):
    """c as floats, with the row's rate u = c . w over the island's velocities w."""
    found = []
    for k, axis, _, _ in entries:
        value = 0.0
        for body, sign, rn, side in ((row.b, 1.0, row.rn_b, "b"), (row.a, -1.0, row.rn_a, "a")):
            if body == k:
                d = along(row, side)
                value = sign * (rn.value if axis == 2 else d[axis].value)
        found.append(value)
    return found
