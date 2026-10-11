"""Lohner's QR method: a joint island's error carried as a box in a turned frame (A8.21).

The K bodies of an island held at their centres by distance joints, to fixed points or to one
another, have the state z = (x_1, y_1, ..., x_K, y_K, vx_1, vy_1, ..., vx_K, vy_K). Their error,
the true state less the nominal one, is carried as the set {Q u : |u_j| <= r_j}, Q orthogonal.

One step drifts the places, q+ = q + dt w, and solves the velocities at q+, w' = (I - P) w + ...,
P = M^-1 J^T A^-1 J, A = J M^-1 J^T; to first order the solve moves with the places by G (A8.8).
At the step's end the true bodies lie on their joints and move along them, J(q*) = 0 and
J(q*) w* = 0, so the error's part along the rows is known: with Pi = I - M^-1 J^T A^-1 J at the
end's places and H the rows' rate's change with the places, H dq = (dJ dq) w,

    dq'' = Pi dq+ + M^-1 J^T A^-1 (J dq''),       J dq'' = -C - (|D|^2 beyond first order)
    dw'' = Pi dw' + M^-1 J^T A^-1 (J dw''),       J dw'' = -J w'' - H dq'' - (second order)

The error after the step is e' = D e + the step's own error, each part of which is a direction
times one number in [-1, 1], a generator. With B = [D Q, the generators], its columns ordered
by their reach, a Householder factorisation B = Q' R turns the frame, and r' = |Q'^T B| r. A box
per axis around a set that turns grows with each turn, the wrapping effect (R. E. Moore,
Interval Analysis, 1966); the frame Q' turns with the set, and a box in it does not (R. J.
Lohner, Einschliessung der Loesung gewoehnlicher Anfangs- und Randwertaufgaben, Karlsruhe,
1988). The ranges are first-order estimates: D is taken at the nominal state, where an
enclosure takes it over the set, and the pull's turn takes the pull at its mean over the step (A8.21).
Derivation: docs/tier_notes/tier8.md, "Why the joints' ranges grew".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier7_collision.rounding import up

GAMMA = 2.0**-30  # the floats' share of each sum of products, far above n 2^-53 for n <= 64
CONDITION = 1e6  # A's condition number above which the frame is not carried (A8.21)


class LohnerError(ValueError):
    """The step cannot carry the frame: a singular or ill-conditioned A, a joint whose ends may
    meet, or a frame that has lost its right angles (A8.21)."""


class Frame:
    """The error set {L Q u + sum_k s_k n_k : |u_j| <= r_j, |s_k| <= c_k} (A8.21).

    q, r: the frame, n rows, and its box's radii, holding the error's part along the joints
    (the tangent part); kh: the rows of -L's lower block, M^-1 J^T A^-1 H, through which the
    velocities' part across the joints follows the places' error, L = [[I, 0], [-kh, I]];
    rest: the part across the joints that follows no error, [(n_k, c_k)]; tau: the time that
    scales the velocities, so that Q is orthogonal in (places, tau velocities), where a swing
    turns its error at the rate 1 / tau without stretching it (None: unscaled, tau = 1).
    """

    __slots__ = ("q", "r", "kh", "rest", "tau")

    def __init__(self, q, r, kh=None, rest=(), tau=None):
        self.q, self.r, self.kh, self.rest, self.tau = q, r, kh, list(rest), tau

    @classmethod
    def axes(cls, radii):
        """The box per axis, the frame I: where a run begins, or its ranges were set by hand."""
        n = len(radii)
        return cls([[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)], list(radii))

    def columns(self):
        """Q in the scene's units: its velocity rows divided by tau."""
        half = len(self.q) // 2
        tau = self.tau or 1.0
        return [list(row) if i < half else [x / tau for x in row] for i, row in enumerate(self.q)]

    def lifted(self):
        """L Q: the frame's columns as whole errors, in the scene's units."""
        return _lift(self.kh, self.columns())

    def hull(self):
        """|L Q| r + sum |n_k| c_k: each axis's radius of the set, rounded up."""
        found = _absmul(self.lifted(), self.r)
        return [up(f + compensated_sum(abs(v[i]) * c for v, c in self.rest)) for i, f in enumerate(found)]


def _lift(kh, columns_rows):
    """L A for A given as rows over the 4K axes: the velocity rows less kh times the places'."""
    if kh is None:
        return [list(row) for row in columns_rows]
    k2 = len(kh)
    places = columns_rows[:k2]
    shift = _mul(kh, places)
    return places + [[a - c for a, c in zip(row, s)] for row, s in zip(columns_rows[k2:], shift)]


def _lift_vector(kh, v):
    if kh is None:
        return list(v)
    k2 = len(kh)
    return v[:k2] + [a - c for a, c in zip(v[k2:], _matvec(kh, v[:k2]))]


class Joint:
    """One distance joint's row, plain floats: a, b, the island's body indices it joins (None
    for a fixed point; its line runs from a's anchor to b's); d_plus, span_plus, its direction
    and length at the drifted places; impulse, the solve's; d_after, span_after at the step's
    end; gap, |C| there plus the length's own range."""

    __slots__ = ("a", "b", "d_plus", "span_plus", "impulse", "d_after", "span_after", "gap")

    def __init__(self, a, b, d_plus, span_plus, impulse, d_after, span_after, gap):
        self.a, self.b, self.d_plus, self.span_plus = a, b, d_plus, span_plus
        self.impulse, self.d_after, self.span_after, self.gap = impulse, d_after, span_after, gap


class Step:
    """One step of an island, plain floats in SI units, each list over the 2K coordinates.

    dt, dt_lower: the step and its lower end; inverse_masses: 1/m of each body; w_start,
    w_after: the nominal velocities at the step's start and after the solve; x_local,
    v_local: what the integrator added to the ranges beyond carrying them (Euler's error, the
    pull's range and variation); residual: what the passes left undone; moved: the
    projection's nominal move; a_bound: |a| at the upper end of its range, what Euler declared
    on the place; joints: the island's Joint rows.
    """

    __slots__ = ("dt", "dt_lower", "inverse_masses", "w_start", "w_after", "x_local", "v_local",
                 "residual", "moved", "a_bound", "joints")  # fmt: skip

    def __init__(self, **values):
        for name in self.__slots__:
            setattr(self, name, values[name])


def advance(frame, step):
    """The frame after the step, and each axis's radius: (Frame, hull, parts).

    parts: the step's own error by its sources, each over the 2K coordinates: the widening on
    the places, and the impulse's turn within the step on the velocities (A8.21).
    """
    k2 = len(step.w_start)
    n = 2 * k2
    dt = step.dt
    if frame.tau is None:  # the first step: the velocities' scale, and the box in it
        frame = _scaled_frame(frame, step, k2)
    tau = frame.tau
    eye = [[1.0 if i == j else 0.0 for j in range(k2)] for i in range(k2)]
    im = [step.inverse_masses[i // 2] for i in range(k2)]
    jp = _rows(step.joints, k2, "d_plus")
    ja = _rows(step.joints, k2, "d_after")
    kick_p = _kick(jp, im)  # M^-1 J^T A^-1 at the drifted places
    kick_a = _kick(ja, im)  # the same at the step's end
    free = _less(eye, _mul(kick_p, jp))  # I - P
    pi = _less(eye, _mul(kick_a, ja))  # the projection onto the joints at the end
    g = _mul(free, _pushes(step.joints, "plus", im, k2))  # G = (I - P) M^-1 dJ^T z ...
    g = _less(g, _mul(kick_p, _rates(step.joints, "plus", step.w_after, k2)))  # ... - kick dJ w'
    kh = _mul(kick_a, _rates(step.joints, "after", step.w_after, k2))  # M^-1 J^T A^-1 H, the end's
    raw = [eye[i] + [dt * x for x in eye[i]] for i in range(k2)]  # q+ = q + dt w
    raw += [g[i] + [free[i][j] + dt * g[i][j] for j in range(k2)] for i in range(k2)]
    big_pi = [pi[i] + [0.0] * k2 for i in range(k2)] + [[0.0] * k2 + pi[i] for i in range(k2)]
    tangent_map = _mul(big_pi, raw)  # the tangent part after the step, of the whole error before
    b = _mul(tangent_map, frame.lifted())
    carried = [(_matvec(tangent_map, v), c) for v, c in frame.rest]  # the last step's across part
    rounding = _scaled(_absmul(tangent_map, frame.hull()), GAMMA)
    start_v = frame.hull()[k2:]
    # the change of velocity over the step, on the frame and on the carried across part
    whole_after = _lift(kh, b)
    before = frame.lifted()
    change = [[whole_after[k2 + i][j] - before[k2 + i][j] for j in range(n)] for i in range(k2)]
    spread = _absmul(change, frame.r)
    for v, c in carried:
        lifted = _lift_vector(kh, v)
        spread = [up(s + abs(lifted[k2 + i]) * c) for i, s in enumerate(spread)]
    for v, c in frame.rest:
        spread = [up(s + abs(v[k2 + i]) * c) for i, s in enumerate(spread)]
    pull = _turning(step, im, spread, start_v, free)
    zeros = [0.0] * k2
    gens = list(carried)  # the step's own error, tangent part: (direction, radius)
    for j in range(k2):
        column = _matvec(pi, [r[j] for r in free])
        gens.append((zeros + column, step.v_local[j]))
        gens.append((zeros + column, pull[j]))
        gens.append((zeros + [r[j] for r in pi], step.residual[j]))
    gens.append(([-v for v in _matvec(pi, step.moved)] + zeros, 1.0))  # the projection's move
    tangent = _matvec(ja, step.w_after)  # J'' w'': the nominal velocity's rate along each row
    known = [(zeros + [-v for v in _matvec(kick_a, tangent)], 1.0)]
    reach = _absmul(_lift(kh, b), frame.r)
    estimate = None
    rows = range(len(step.joints))
    for _ in range(8):  # the parts across the joints need the reach, which they widen
        if estimate is None:
            bend, second = [0.0 for _ in rows], [0.0 for _ in rows]
        else:
            bend, second = _beyond_first(step.joints, step.w_after, estimate, k2)
        rest = [
            (_lift_vector(kh, [kick_a[i][r] for i in range(k2)] + zeros), bend[r]) for r in rows
        ]
        rest += [(zeros + [kick_a[i][r] for i in range(k2)], second[r]) for r in rows]
        rest = known + [(v, c) for v, c in rest if c > 0.0]
        lifted_gens = [(_lift_vector(kh, v), c) for v, c in gens]
        v_reach = [compensated_sum(abs(v[k2 + i]) * c for v, c in lifted_gens + rest) for i in range(k2)]
        widening = []
        for i in range(k2):  # A8.8: half the step's change of velocity times dt, beyond Euler's
            needed = up(0.5 * (abs(step.w_after[i] - step.w_start[i]) + spread[i] + v_reach[i])
                        * dt)  # fmt: skip
            stated = 0.5 * step.a_bound[i] * step.dt_lower * step.dt_lower * (1.0 - 2.0**-50)
            widening.append(up(needed - stated) if needed > stated else 0.0)
        places = [([r[j] for r in pi] + zeros, up(step.x_local[j] + widening[j]))
                  for j in range(k2)]  # fmt: skip
        everything = lifted_gens + [(_lift_vector(kh, v), c) for v, c in places] + rest
        found = [up(reach[i] + rounding[i] + compensated_sum(abs(v[i]) * c for v, c in everything))
                 for i in range(n)]  # fmt: skip
        if estimate is not None and all(f <= e for f, e in zip(found, estimate)):
            break
        estimate = [2.0 * f for f in found]
    else:
        raise LohnerError("the joints' parts across did not settle (A8.21)")
    gens = [(v, c) for v, c in gens + places if c > 0.0 and any(v)]
    wide = [list(row) + [v[i] for v, _ in gens] for i, row in enumerate(b)]
    wide = [row if i < k2 else [tau * x for x in row] for i, row in enumerate(wide)]  # scaled
    rounding = [r if i < k2 else up(tau * r) for i, r in enumerate(rounding)]
    radii_in = list(frame.r) + [c for _, c in gens]
    q = _householder(wide, radii_in)
    qt = [list(col) for col in zip(*q)]
    box = [up(x + y) for x, y in zip(_absmul(qt, rounding), _absmul(_mul(qt, wide), radii_in))]
    skew = _skew(q)
    if skew >= 0.5:
        raise LohnerError("the turned frame has lost its right angles (A8.21)")
    extra_r = up(skew / (1.0 - skew) * max(box, default=0.0) * (1.0 + GAMMA))
    turned = Frame(q, [up(r + extra_r) for r in _scaled(box, 1.0 + GAMMA)], kh, rest, tau)
    hull = [min(a, c) for a, c in zip(turned.hull(), found)]
    parts = {"widening": widening, "turning": _absmul(free, pull)}
    return turned, hull, parts


def _scaled_frame(frame, step, k2):
    """The frame in (places, tau velocities): tau = sqrt(L / a), L the shortest joint and a the
    largest pull per mass the step shows, Euler's |a| or a joint's |z| / (m dt); a pendulum's
    1 / omega. Any tau carries the same set; this one keeps the frame's turn a rotation."""
    pull = max(
        [max(step.a_bound, default=0.0)]
        + [abs(j.impulse) * m / step.dt for j in step.joints for m in step.inverse_masses]
    )
    span = min(j.span_plus for j in step.joints)
    tau = math.sqrt(span / pull) if pull > 0.0 else 1.0
    q = [list(row) if i < k2 else [tau * x for x in row] for i, row in enumerate(frame.columns())]
    return Frame(q, list(frame.r), frame.kh, frame.rest, tau)


def _rows(joints, k2, which):
    """J as rows over the 2K velocity coordinates: -d on a, +d on b."""
    found = []
    for joint in joints:
        d = getattr(joint, which)
        row = [0.0] * k2
        for body, sign in ((joint.b, 1.0), (joint.a, -1.0)):
            if body is not None:
                row[2 * body] += sign * d[0]
                row[2 * body + 1] += sign * d[1]
        found.append(row)
    return found


def _kick(j, im):
    """M^-1 J^T A^-1, A = J M^-1 J^T, its condition checked (A8.21)."""
    size = len(j)
    a = [[compensated_sum(p * m * q for p, m, q in zip(j[r], im, j[s])) for s in range(size)]
         for r in range(size)]  # fmt: skip
    inverse = _inverse(a)
    norm = max(compensated_sum(abs(x) for x in row) for row in a)
    norm_inverse = max(compensated_sum(abs(x) for x in row) for row in inverse)
    if norm * norm_inverse > CONDITION:
        raise LohnerError("the joints' matrix A is too near singular for the frame (A8.21)")
    jt = [[j[r][i] * im[i] for r in range(size)] for i in range(len(im))]
    return _mul(jt, inverse)


def _turns(joint, which, body, axis):
    """d's change for a unit change of one place, (I - d d^T) e / |g|, signed for the joint's
    end that body is: [] where the joint does not hold it."""
    sign = 1.0 if joint.b == body else (-1.0 if joint.a == body else 0.0)
    if sign == 0.0:
        return []
    d, span = (
        (joint.d_plus, joint.span_plus) if which == "plus" else (joint.d_after, joint.span_after)
    )
    return [sign * ((1.0 if i == axis else 0.0) - d[i] * d[axis]) / span for i in (0, 1)]


def _pushes(joints, which, im, k2):
    """M^-1 dJ^T z, a column for each place: each joint's impulse along its turned line."""
    found = [[0.0] * k2 for _ in range(k2)]
    for j in range(k2):
        for joint in joints:
            turn = _turns(joint, which, *divmod(j, 2))
            for end, s in ((joint.b, 1.0), (joint.a, -1.0)):
                if turn and end is not None:
                    for i in (0, 1):
                        found[2 * end + i][j] += joint.impulse * s * turn[i] * im[2 * end + i]
    return found


def _rates(joints, which, w, k2):
    """H: each row's rate's change, (dJ dq) w, for a unit change of each place."""
    found = []
    for joint in joints:
        row = []
        for j in range(k2):
            turn = _turns(joint, which, *divmod(j, 2))
            rate = 0.0
            for end, s in ((joint.b, 1.0), (joint.a, -1.0)):
                if turn and end is not None:
                    rate += s * (turn[0] * w[2 * end] + turn[1] * w[2 * end + 1])
            row.append(rate)
        found.append(row)
    return found


def _turning(step, im, spread, start_v, free):
    """The impulse step's own error in the velocities, across each joint's line (A8.21).

    The true pull acts along the line as it turns through the step, the solve's along the line
    at the drifted places. For each body x(s) - x+ = int (v - v(t)) - v(t) (t + dt - s), so
    int |g(s) - g+| ds <= sum (|v| + |dv|) dt^2 / 2 and |g(s) - g+| <= delta = sum max(|v|, |dv|)
    dt. Dunkl and Williams' |g/|g| - h/|h|| <= 2 |g - h| / (|g| + |h|) then gives the pull's part
    across the line, |E| <= (|z| / dt) int |d(s) - d+| ds <= |z| sum (|v| + |dv|) dt /
    (2 L+ - delta), |z| / dt the pull at its mean over the step (A8.8). The change dv holds
    the pull's own part, (I - P) M^-1 |E|, found as a fixed point. Returns M^-1 |E| on each
    velocity's axis, before I - P carries it.
    """
    k2 = len(im)
    base = [abs(step.w_after[i] - step.w_start[i]) + spread[i] + step.v_local[i]
            + step.residual[i] for i in range(k2)]  # fmt: skip
    own = [0.0] * k2  # the pull's own part of the change, which the change must hold
    for _ in range(8):
        pull = _pull(step, im, [b + o for b, o in zip(base, own)], start_v)
        carried = _absmul(free, pull)
        if all(c <= o for c, o in zip(carried, own)):
            return pull
        own = [2.0 * c for c in carried]
    raise LohnerError("the pull's turn within the step did not settle (A8.21)")


def _pull(step, im, change, start_v):
    """|E| on each velocity, the change of velocity within the step bounded by `change`."""
    k2 = len(im)
    dt = step.dt
    pull = [0.0] * k2
    for joint in step.joints:
        ends = [e for e in (joint.a, joint.b) if e is not None]
        speed = compensated_sum(math.hypot(step.w_start[2 * e], step.w_start[2 * e + 1])
                    + math.hypot(start_v[2 * e], start_v[2 * e + 1]) for e in ends)  # fmt: skip
        dv = compensated_sum(math.hypot(change[2 * e], change[2 * e + 1]) for e in ends)
        delta = up(max(speed, dv) * dt * (1.0 + GAMMA))
        room = 2.0 * joint.span_plus - delta
        if room <= 0.0:  # A0.11: the joint's ends may meet within the step
            raise LohnerError("a joint's ends may meet within the step (A8.21)")
        part = up(abs(joint.impulse) * (speed + dv) * dt / room * (1.0 + GAMMA))
        for e in ends:
            for i in (0, 1):
                pull[2 * e + i] += up(part * im[2 * e + i])
    return pull


def _beyond_first(joints, w, reach, k2):
    """Each joint's parts beyond first order over the reach of the places and velocities.

    On the places: a gap g + D has |g + D| - |g| - d . D between 0 and |D|^2 / (2 (|g| - |D|)),
    plus |C| and the length's own range (joint.gap). On the rate: d = g / |g| has second
    derivatives below 3 / |g|^2, so d(g + D) - d(g) - d'(g) D reaches (3/2) |D|^2 / (|g| -
    |D|)^2 against the relative velocity, and d's whole change, 2 |D| / (2 |g| - |D|) by Dunkl
    and Williams, against the velocity's own reach (A8.21).
    """
    bend, second = [], []
    for joint in joints:
        ends = [(e, 1.0 if e == joint.b else -1.0) for e in (joint.a, joint.b) if e is not None]
        delta = compensated_sum(math.hypot(reach[2 * e], reach[2 * e + 1]) for e, _ in ends)
        moving = compensated_sum(math.hypot(reach[k2 + 2 * e], reach[k2 + 2 * e + 1]) for e, _ in ends)
        room = joint.span_after - delta
        if room <= 0.0:
            raise LohnerError("a joint's ends may meet within the places' ranges (A8.21)")
        bend.append(up((joint.gap + delta * delta / (2.0 * room)) * (1.0 + GAMMA)))
        relative = math.hypot(*[compensated_sum(s * w[2 * e + i] for e, s in ends) for i in (0, 1)])
        curve = 1.5 * delta * delta / (room * room) * relative
        turn = 2.0 * delta / (2.0 * joint.span_after - delta) * moving
        second.append(up((curve + turn) * (1.0 + GAMMA)))
    return bend, second


def _householder(b, r):
    """An orthogonal Q whose first columns span B's longest columns (|B_j| r_j), by Householder
    reflections, as rows; B has n rows and at least n columns."""
    n, m = len(b), len(b[0])
    order = sorted(range(m), key=lambda j: -math.sqrt(compensated_sum(b[i][j] ** 2 for i in range(n))) * r[j])
    a = [[b[i][j] for j in order] for i in range(n)]
    q = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n - 1):
        x = [a[i][col] for i in range(col, n)]
        norm = math.sqrt(compensated_sum(v * v for v in x))
        if norm == 0.0:
            continue
        alpha = -norm if x[0] >= 0.0 else norm
        v = list(x)
        v[0] -= alpha
        vv = compensated_sum(t * t for t in v)
        if vv == 0.0:
            continue
        for j in range(m):  # A <- H A
            f = 2.0 * compensated_sum(v[i - col] * a[i][j] for i in range(col, n)) / vv
            for i in range(col, n):
                a[i][j] -= f * v[i - col]
        for i in range(n):  # Q <- Q H, H = I - 2 v v^T / v^T v on rows col..n
            f = 2.0 * compensated_sum(q[i][k] * v[k - col] for k in range(col, n)) / vv
            for k in range(col, n):
                q[i][k] -= f * v[k - col]
    return q


def _skew(q):
    """||Q^T Q - I|| in the infinity norm, rounded up: how far the frame is from orthogonal."""
    n = len(q)
    worst = 0.0
    for i in range(n):
        total = 0.0
        for j in range(n):
            dot = compensated_sum(q[k][i] * q[k][j] for k in range(n))
            total += abs(dot - (1.0 if i == j else 0.0))
        worst = max(worst, total)
    return up(worst * (1.0 + GAMMA) + n * n * 2.0**-52)


def _inverse(a):
    """A^-1 by Gauss-Jordan elimination with partial pivoting."""
    n = len(a)
    m = [list(row) + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(a)]
    largest = max((abs(x) for row in a for x in row), default=1.0) or 1.0
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[pivot][col]) < 1e-12 * largest:
            raise LohnerError("the joints' matrix A is singular (A8.21)")
        m[col], m[pivot] = m[pivot], m[col]
        p = m[col][col]
        m[col] = [x / p for x in m[col]]
        for r in range(n):
            if r != col and m[r][col] != 0.0:
                f = m[r][col]
                m[r] = [x - f * y for x, y in zip(m[r], m[col])]
    return [row[n:] for row in m]


def _mul(a, b):
    columns = list(zip(*b))
    return [[compensated_sum(x * y for x, y in zip(row, col)) for col in columns] for row in a]


def _matvec(a, x):
    return [compensated_sum(p * q for p, q in zip(row, x)) for row in a]


def _less(a, b):
    return [[x - y for x, y in zip(p, q)] for p, q in zip(a, b)]


def _absmul(a, x):
    """|A| x for x >= 0, rounded up (A8.21)."""
    return [up(compensated_sum(abs(p) * q for p, q in zip(row, x)) * (1.0 + GAMMA)) for row in a]


def _scaled(values, factor):
    return [up(v * factor) for v in values]


__all__ = ["CONDITION", "Frame", "GAMMA", "Joint", "LohnerError", "Step", "advance"]
