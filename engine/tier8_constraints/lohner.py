"""Lohner's QR method: a joint island's error carried as a box in a turned frame (A8.21).

The K bodies of an island held at their centres by distance joints, to fixed points or to one
another, have the state z = (x_1, y_1, ..., x_K, y_K, vx_1, vy_1, ..., vx_K, vy_K). Their error,
the true state less the nominal one, is carried as the set {Q u : |u_j| <= r_j}, Q orthogonal.
One step maps the error, to first order, by the step's Jacobian D and adds the step's own error,
a box l:

    e' = D e + l,   D = [[Pi, dt Pi], [G, (I - P) + dt G]]

P = M^-1 J^T A^-1 J is the velocity solve's projection at the drifted places, G the solve's
derivative in those places, and Pi = I - M^-1 J''^T A''^-1 J'' the projection of the places'
error onto the joints at the step's end, where the true bodies and the nominal ones both lie.
With B = D Q and B's columns ordered by their reach, a Householder factorisation B = Q' R turns
the frame, and r' = |Q'^T B| r + |Q'^T| l. A box per axis around a set that turns grows with
each turn, the wrapping effect (R. E. Moore, Interval Analysis, 1966); the frame Q' turns with
the set, and a box in it does not (R. J. Lohner, Einschliessung der Loesung gewoehnlicher Anfangs-
und Randwertaufgaben, Karlsruhe, 1988). Derivation: docs/tier_notes/tier8.md, "Why the joints'
ranges grew".
"""

import math

from engine.tier7_collision.rounding import up

GAMMA = 2.0**-30  # the floats' share of each sum of products, far above n (2^-53) for n <= 64
CONDITION = 1e6  # A's condition number above which the frame is not carried (A8.21)


class LohnerError(ValueError):
    """The step cannot carry the frame: a singular or ill-conditioned A, a joint whose ends may
    meet, or a frame that has lost its right angles (A8.21)."""


class Frame:
    """The error set {Q u : |u_j| <= r_j}: q, the frame, a list of n rows; r, the box's radii."""

    __slots__ = ("q", "r")

    def __init__(self, q, r):
        self.q, self.r = q, r

    @classmethod
    def axes(cls, radii):
        """The box per axis, the frame I: where a run begins, or its ranges were set by hand."""
        n = len(radii)
        return cls([[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)], list(radii))

    def hull(self):
        """|Q| r: each axis's radius of the set, rounded up."""
        return [up(sum(abs(a) * b for a, b in zip(row, self.r)) * (1.0 + GAMMA)) for row in self.q]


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
    """The frame and radii after the step, and each axis's radius: (Frame, hull, parts).

    parts: the step's own error by its sources, each over the 2K coordinates: the widening and
    the projection's on the places, the impulse's turn on the velocities (A8.21).
    """
    k2 = len(step.w_start)
    dt = step.dt
    im = [step.inverse_masses[i // 2] for i in range(k2)]
    jp = _rows(step.joints, k2, "d_plus")
    ja = _rows(step.joints, k2, "d_after")
    kick_p = _kick(jp, im)  # M^-1 J^T A^-1 at the drifted places
    kick_a = _kick(ja, im)  # the same at the step's end
    p = _mul(kick_p, jp)
    free = [[(1.0 if i == j else 0.0) - p[i][j] for j in range(k2)] for i in range(k2)]  # I - P
    g = _solve_derivative(step, im, free, kick_p)
    pa = _mul(kick_a, ja)
    pi = [[(1.0 if i == j else 0.0) - pa[i][j] for j in range(k2)] for i in range(k2)]
    d = [pi[i] + [dt * x for x in pi[i]] for i in range(k2)]
    d += [g[i] + [free[i][j] + dt * g[i][j] for j in range(k2)] for i in range(k2)]
    b = _mul(d, frame.q)
    rounding = _scaled(_absmul(d, _absmul(frame.q, frame.r)), GAMMA)
    # the change of velocity's spread over the set: D's velocity rows less the selector
    change = [d[k2 + i][:k2] + [d[k2 + i][k2 + j] - (1.0 if i == j else 0.0) for j in range(k2)]
              for i in range(k2)]  # fmt: skip
    spread = _absmul(_mul(change, frame.q), frame.r)
    carried_v = _absmul(free, step.v_local)
    start_v = frame.hull()[k2:]
    turning = _turning(step, im, free, kick_p, spread, carried_v, start_v)
    v_part = [up(a + c + t) for a, c, t in zip(carried_v, step.residual, turning)]
    widening = []
    for i in range(k2):  # A8.8: half the step's change of velocity times dt, beyond Euler's
        needed = up(0.5 * (abs(step.w_after[i] - step.w_start[i]) + spread[i] + v_part[i]) * dt)
        stated = 0.5 * step.a_bound[i] * step.dt_lower * step.dt_lower * (1.0 - 2.0**-50)
        widening.append(up(needed - stated) if needed > stated else 0.0)
    before = [up(a + w) for a, w in zip(step.x_local, widening)]
    x_known = [
        up(a + m) for a, m in zip(_absmul(pi, before), [abs(v) for v in _matvec(pi, step.moved)])
    ]
    reach = _absmul(b, frame.r)
    estimate = [up(reach[i] + x_known[i] + rounding[i]) for i in range(k2)]
    for _ in range(8):  # the curvature's part needs the places' reach, which it widens
        bend = _bend(step.joints, estimate)
        x_part = [up(a + c) for a, c in zip(x_known, _absmul(kick_a, bend))]
        found = [up(reach[i] + x_part[i] + rounding[i]) for i in range(k2)]
        if all(f <= e for f, e in zip(found, estimate)):
            break
        estimate = [2.0 * f for f in found]
    else:
        raise LohnerError("the joints' curvature term did not settle (A8.21)")
    local = [up(x + r) for x, r in zip(x_part + v_part, rounding)]
    q = _householder(b, frame.r)
    qt = [list(col) for col in zip(*q)]
    radii = [up(x + y) for x, y in zip(_absmul(_mul(qt, b), frame.r), _absmul(qt, local))]
    radii = _scaled(radii, 1.0 + GAMMA)
    skew = _skew(q)
    if skew >= 0.5:
        raise LohnerError("the turned frame has lost its right angles (A8.21)")
    extra = up(skew / (1.0 - skew) * max(radii, default=0.0) * (1.0 + GAMMA))
    radii = [up(r + extra) for r in radii]
    turned = Frame(q, radii)
    box = [up(a + c) for a, c in zip(_absmul(b, frame.r), local)]
    hull = [min(a, c) for a, c in zip(turned.hull(), box)]
    parts = {"widening": widening, "projection": x_part, "turning": turning}
    return turned, hull, parts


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
    a = [[sum(p * m * q for p, m, q in zip(j[r], im, j[s])) for s in range(size)]
         for r in range(size)]  # fmt: skip
    inverse = _inverse(a)
    norm = max(sum(abs(x) for x in row) for row in a)
    norm_inverse = max(sum(abs(x) for x in row) for row in inverse)
    if norm * norm_inverse > CONDITION:
        raise LohnerError("the joints' matrix A is too near singular for the frame (A8.21)")
    jt = [[j[r][i] * im[i] for r in range(size)] for i in range(len(im))]
    return _mul(jt, inverse)


def _solve_derivative(step, im, free, kick):
    """G: each velocity's change after the solve for a unit change of each place, from
    dw' = (I - P) M^-1 dJ^T z - M^-1 J^T A^-1 dJ w' (A8.8), d's change (I - d d^T) dg / |g|."""
    k2 = len(im)
    columns = []
    for j in range(k2):
        body, axis = divmod(j, 2)
        pushed = [0.0] * k2
        rates = []
        for joint in step.joints:
            sign = 1.0 if joint.b == body else (-1.0 if joint.a == body else 0.0)
            rate = 0.0
            if sign != 0.0:
                d, span = joint.d_plus, joint.span_plus
                turn = [
                    sign * ((1.0 if i == axis else 0.0) - d[i] * d[axis]) / span for i in (0, 1)
                ]
                for end, s in ((joint.b, 1.0), (joint.a, -1.0)):
                    if end is None:
                        continue
                    for i in (0, 1):
                        pushed[2 * end + i] += joint.impulse * s * turn[i] * im[2 * end + i]
                        rate += s * turn[i] * step.w_after[2 * end + i]
            rates.append(rate)
        first = _matvec(free, pushed)
        second = _matvec(kick, rates)
        columns.append([f - s for f, s in zip(first, second)])
    return [[columns[j][i] for j in range(k2)] for i in range(k2)]


def _turning(step, im, free, kick, spread, carried_v, start_v):
    """The impulse step's own error in the velocities (A8.21): the true pull acts along the
    joint's line as it turns through the step, the solve's along the line at the drifted places.

    With x(s) - x+ = int (v - v(t)) - v(t) (t + dt - s) for each body, |g(s) - g+| <= delta,
    and Dunkl and Williams' |g/|g| - h/|h|| <= 2 |g - h| / (|g| + |h|), the pull's part across
    the line is |E| <= (|z| / dt) int |d(s) - d+| ds <= |z| sum (|v| + |dv|) dt / (2 L+ - delta),
    carried by I - P; and the line at the true end differs from d+ by 2 delta* / (2 L+ - delta*),
    delta* = sum |dv| dt, against the relative velocity, carried by M^-1 J^T A^-1.
    """
    k2 = len(im)
    dt = step.dt
    pull = [0.0] * k2  # the impulse's part across the line, on each velocity
    whole = [0.0] * k2  # |z| im on each velocity: the error is at most the whole impulse
    for joint in step.joints:
        for end in (joint.a, joint.b):
            if end is not None:
                for i in (0, 1):
                    whole[2 * end + i] += abs(joint.impulse) * im[2 * end + i]
    change = [abs(step.w_after[i] - step.w_start[i]) + spread[i] + carried_v[i]
              + step.residual[i] + whole[i] for i in range(k2)]  # fmt: skip
    across = []
    for joint in step.joints:
        ends = [e for e in (joint.a, joint.b) if e is not None]
        speed = sum(math.hypot(step.w_start[2 * e], step.w_start[2 * e + 1])
                    + math.hypot(start_v[2 * e], start_v[2 * e + 1]) for e in ends)  # fmt: skip
        dv = sum(math.hypot(change[2 * e], change[2 * e + 1]) for e in ends)
        delta = up(max(speed, dv) * dt * (1.0 + GAMMA))
        room = 2.0 * joint.span_plus - delta
        if room <= 0.0:  # A0.11: the joint's ends may meet within the step
            raise LohnerError("a joint's ends may meet within the step (A8.21)")
        part = up(abs(joint.impulse) * (speed + dv) * dt / room * (1.0 + GAMMA))
        for e in ends:
            for i in (0, 1):
                pull[2 * e + i] += part * im[2 * e + i]
        relative = math.hypot(
            *[
                sum(
                    s * step.w_after[2 * e + i]
                    for e, s in ((joint.b, 1.0), (joint.a, -1.0))
                    if e is not None
                )
                for i in (0, 1)
            ]
        )
        relative += sum(math.hypot(start_v[2 * e], start_v[2 * e + 1]) for e in ends) + dv
        late = up(dv * dt * (1.0 + GAMMA))
        if 2.0 * joint.span_plus - late <= 0.0:
            raise LohnerError("a joint's ends may meet within the step (A8.21)")
        across.append(up(2.0 * late / (2.0 * joint.span_plus - late) * relative * (1.0 + GAMMA)))
    return [up(a + c) for a, c in zip(_absmul(free, pull), _absmul(kick, across))]


def _bend(joints, reach):
    """Each joint's |C| beyond first order over the places' reach, plus its own gap: a gap
    g + D has |g + D| - |g| - d . D between 0 and |D|^2 / (2 (|g| - |D|)) (A8.21)."""
    found = []
    for joint in joints:
        delta = sum(math.hypot(reach[2 * e], reach[2 * e + 1]) for e in (joint.a, joint.b)
                    if e is not None)  # fmt: skip
        room = joint.span_after - delta
        if room <= 0.0:
            raise LohnerError("a joint's ends may meet within the places' ranges (A8.21)")
        found.append(up(joint.gap + delta * delta / (2.0 * room) * (1.0 + GAMMA)))
    return found


def _householder(b, r):
    """An orthogonal Q whose first columns span B's longest columns (|B_j| r_j), by Householder
    reflections, as rows."""
    n = len(b)
    order = sorted(range(n), key=lambda j: -math.sqrt(sum(b[i][j] ** 2 for i in range(n))) * r[j])
    a = [[b[i][j] for j in order] for i in range(n)]
    q = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n - 1):
        x = [a[i][col] for i in range(col, n)]
        norm = math.sqrt(sum(v * v for v in x))
        if norm == 0.0:
            continue
        alpha = -norm if x[0] >= 0.0 else norm
        v = list(x)
        v[0] -= alpha
        vv = sum(t * t for t in v)
        if vv == 0.0:
            continue
        for j in range(n):  # A <- H A
            dot = sum(v[i - col] * a[i][j] for i in range(col, n))
            f = 2.0 * dot / vv
            for i in range(col, n):
                a[i][j] -= f * v[i - col]
        for i in range(n):  # Q <- Q H, H = I - 2 v v^T / v^T v on rows col..n
            dot = sum(q[i][k] * v[k - col] for k in range(col, n))
            f = 2.0 * dot / vv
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
            dot = sum(q[k][i] * q[k][j] for k in range(n))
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
    return [[sum(x * y for x, y in zip(row, col)) for col in columns] for row in a]


def _matvec(a, x):
    return [sum(p * q for p, q in zip(row, x)) for row in a]


def _absmul(a, x):
    """|A| x for x >= 0, rounded up (A8.21)."""
    return [up(sum(abs(p) * q for p, q in zip(row, x)) * (1.0 + GAMMA)) for row in a]


def _scaled(values, factor):
    return [up(v * factor) for v in values]


__all__ = ["CONDITION", "Frame", "GAMMA", "Joint", "LohnerError", "Step", "advance"]
