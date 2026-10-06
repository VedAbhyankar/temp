"""How far a World's run can stray from the run its inputs' true values would
make, carried step by step (A5.23, A5.24, A5.25).

Under forces that depend on position a World makes one run, the nominal run,
from the middle of every range: the bodies' starting places and velocities, G,
each mass, each field's parameters. Call its state after k steps z~_k, the m
numbers (x~, v~) of n bodies in d axes, m = 2 n d. The inputs' true values lie
somewhere in their ranges, and the same integrator stepping from them in exact
arithmetic makes another run, z*_k. Their difference d_k = z*_k - z~_k is what
the World adds to its ranges beside the truncation (A5.6). Step by step,

    d_{k+1} = J_k d_k + B_k dp + q_k + e_k,

J_k the step's Jacobian, d z_{k+1} / d z_k, built from the slopes A = d a / d x
of the accelerations; B_k = d z_{k+1} / d p, dp the parameters' deviation; q_k
what the linear terms leave out; e_k the rounding of the nominal step.

First order (A5.23). The sensitivities S_k = d z_k / d z_0 and P_k = d z_k / d p
follow the linear terms: S_{k+1} = J_k S_k, P_{k+1} = J_k P_k + B_k, from S_0 = I
and P_0 = 0, the variational equation of the integrator's own map (Hairer,
Norsett and Wanner, I.14). The slopes are dual numbers (A5.18; Griewank and
Walther, ch. 3), one seed for each coordinate and each parameter whose range is
wide enough to seed. The linear part of d_k is S_k d_0 + P_k dp, of size at most

    F_k = |S_k| r_0 + |P_k| r_p,

r_0 the start's radii and r_p the parameters'.

Second order (A5.24). The slopes are taken over a box: every place each body's
true run can be in, x~ widened by a bound on |d_x|. By the mean value theorem,
a(x~ + d_x; p) - a(x~; p~) is the slopes averaged along the segment, applied to
the deviation, and an average lies in the slopes' range over the box. Each dual
slope's range holds its value at every place of the box and every value of the
parameters (A0.8), so it is A +- dA, B +- dB, and the remainder is at most
dA |d_x| + dB r_p on each acceleration: the slope's change over the box times
the box's size, of the order of radius^2.

Rounding, and what is too small to seed (A5.25). The nominal step is worked in
interval arithmetic from the point state; its result's radius rho_k holds the
step's rounding and the effect of every range left unseeded, a decimal's gap. q_k
and rho_k, with the rounding of the sensitivity's own arithmetic, phi_k, enter
as fresh deviations at each step. Their sum is carried forward by the same
sensitivity, pulled back to the start through its inverse T = S^-1:

    eta_N = sum_k S_N T_{k+1} (q_k + e_k),  |eta_N| <= |S_N| W_N,
    W_N = sum_k |T_{k+1}| Q_k,  Q_k >= |q_k| + rho_k + phi_k,

a bound that grows with the sensitivity itself. Carried by |J_k| alone it would
grow by e^(2 pi) a turn of an orbit, as a box does; the World takes the smaller
of the two bounds, both sound.

Each integrator is a sequence of shears: a kick v += c h a(x), a drift
x += c h v. Velocity Verlet is kick 1/2, drift 1, kick 1/2; symplectic Euler is
kick 1, drift 1. Each shear's inverse is the same shear backward, so T follows S
exactly. Forward Euler kicks with the place the step began at; its inverse
needs (I - h^2 A)^-1.
"""

import operator

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    UNIT_ROUNDOFF,
    IndeterminateError,
    Quantity,
)
from engine.tier1_vectors.vector import Vector
from engine.tier5_gravitation import calculus
from engine.tier5_gravitation.calculus import Dual

SEED_SHARE = 2.0**-40  # A5.23: a range wider than this share of its value is seeded
SUM_MARGIN = 1.0 + 2.0**-30  # A5.23: the rounding of the final sums over m terms
PULLBACK_MARGIN = 1.0 + 2.0**-20  # A5.25: T is S's inverse to 2^-24, checked
PULLBACK_CHECK = 2.0**-24  # A5.25: how far S T may stray from I before T is dropped
CHECK_EVERY = 16  # steps between checks of S T against I
_ONE, _ZERO = Quantity(1.0, DIMENSIONLESS), Quantity(0.0, DIMENSIONLESS)
_mul = operator.mul


def significant(number):
    """Whether a number's range is wide enough to seed: wider than 2^-40 of its size,
    a measurement's range (G's is 2.2e-5 of it, the Earth's G M's 2e-9), or any range
    of a number that is zero. A decimal's gap is at most 2^-53 of it; such a range
    goes into each step's interval radius, which the World carries forward (A5.23,
    A5.25)."""
    return number.radius > 0.0 and number.radius > SEED_SHARE * abs(number.value)


class Slopes:
    """The accelerations' slopes at a place, over a box (A5.23, A5.24): rows of A,
    A[r][c] = d a_r / d x_c, and dA, how far each can differ anywhere in the box
    and the parameters' ranges; for each seeded parameter s, B[s][r] = d a_r / d p_s
    and dB[s][r]. All in SI units, as plain floats. `unbounded`: the law had no
    slope somewhere in the box, and dA was estimated (A5.24)."""

    __slots__ = ("A", "dA", "absA", "B", "dB", "unbounded")

    def __init__(self, A, dA, B, dB, unbounded):
        self.A, self.dA, self.B, self.dB, self.unbounded = A, dA, B, dB, unbounded
        self.absA = [[abs(a) for a in row] for row in A]


def _parts(value, tag):
    """A component's slope along the seed `tag`: (its value, its radius)."""
    if isinstance(value, Dual) and value.tag == tag:
        return value.slope.value, value.slope.radius
    return 0.0, 0.0


def _boxed(positions, box):
    """Each body's place widened to the box: component k of body i by box[i d + k]."""
    d = positions[0].axes
    return [
        Vector(*(Quantity(c.value, c.dimension, box[i * d + k]) for k, c in enumerate(x)))
        for i, x in enumerate(positions)
    ]


def slopes(law, masses, positions, box, seeded):
    """The slopes of every body's acceleration at the nominal places `positions`,
    over the box of places `box` (one radius per coordinate) and every parameter's
    range (A5.23, A5.24): one dual seed for each coordinate, and one for each
    number in `seeded`, the law's parameters and masses wide enough to seed. A
    seed whose evaluation over the box is undefined (a place in the box where the
    law has no slope, A5.17, or a range that reaches another body) is taken at the
    nominal places alone, its spread estimated as the slope's own size, and the
    result marked unbounded (A5.24)."""
    n, d = len(positions), positions[0].axes
    nd = n * d
    A = [[0.0] * nd for _ in range(nd)]
    dA = [[0.0] * nd for _ in range(nd)]
    boxed = _boxed(positions, box)
    unbounded = False

    def seeded_at(places, i, k, tag):
        moved = list(places)
        moved[i] = Vector(
            *(Dual.of(c, _ONE, tag) if j == k else c for j, c in enumerate(places[i]))
        )
        return moved

    for i in range(n):
        for k in range(d):
            column, tag = i * d + k, calculus._new_tag()
            estimated = False
            try:
                found = law.accelerations(masses, seeded_at(boxed, i, k, tag))
            except (IndeterminateError, ZeroDivisionError):  # A5.24: no slope over the box
                found = law.accelerations(masses, seeded_at(positions, i, k, tag))
                estimated = unbounded = True
            for r, a in enumerate(found):
                for l in range(d):
                    value, radius = _parts(a[l], tag)
                    A[r * d + l][column] = value
                    dA[r * d + l][column] = abs(value) + radius if estimated else radius
    B, dB = [], []
    for number in seeded:
        tag = calculus._new_tag()
        dual = Dual.of(number, _ONE, tag)
        stand_in = {id(number): dual}
        weights = [dual if m is number else m for m in masses]
        estimated = False
        try:
            found = law.accelerations(weights, boxed, stand_in)
        except (IndeterminateError, ZeroDivisionError):  # A5.24
            found = law.accelerations(weights, positions, stand_in)
            estimated = unbounded = True
        b, db = [0.0] * nd, [0.0] * nd
        for r, a in enumerate(found):
            for l in range(d):
                value, radius = _parts(a[l], tag)
                b[r * d + l] = value
                db[r * d + l] = abs(value) + radius if estimated else radius
        B.append(b)
        dB.append(db)
    return Slopes(A, dA, B, dB, unbounded)


def _mv(matrix, vector):
    """matrix @ vector, rows of floats."""
    return [sum(map(_mul, row, vector)) for row in matrix]


def _inverse(matrix):
    """The inverse of a small square matrix of floats by Gauss-Jordan elimination with
    partial pivoting; None where a pivot vanishes."""
    size = len(matrix)
    work = [
        list(row) + [1.0 if i == j else 0.0 for j in range(size)] for i, row in enumerate(matrix)
    ]
    for col in range(size):
        pivot = max(range(col, size), key=lambda r: abs(work[r][col]))
        if work[pivot][col] == 0.0:
            return None
        work[col], work[pivot] = work[pivot], work[col]
        top = work[col]
        scale = 1.0 / top[col]
        top[:] = [t * scale for t in top]
        for r in range(size):
            if r != col and work[r][col] != 0.0:
                f = work[r][col]
                work[r] = [a - f * b for a, b in zip(work[r], top)]
    return [row[size:] for row in work]


class Sensitivity:
    """The first-order sensitivity of a World's run to its start and its seeded
    parameters, the inverse that pulls fresh deviations back to the start, and
    the bound on everything the first order leaves out (A5.23, A5.24, A5.25).

    The state is the World's m numbers: each body's place, axis by axis, body by
    body, then each body's velocity in the same order. `radii` are the start's."""

    def __init__(self, radii):
        m = len(radii)
        self.m, self.nd = m, m // 2
        self.radii = list(radii)
        self.S = [[1.0 if i == j else 0.0 for i in range(m)] for j in range(m)]  # columns
        self.T = [[1.0 if i == j else 0.0 for j in range(m)] for i in range(m)]  # rows
        self.P = {}  # id(parameter) -> [the parameter, its column]
        self.W = [0.0] * m  # A5.25: fresh deviations pulled back to the start
        self.E = [0.0] * m  # A5.25: bound on everything beside the first order
        self.box = None  # the box the cached slopes were taken over
        self.steps = 0
        self.unbounded = 0  # steps whose slopes had no range somewhere in the box (A5.24)
        self.gamma = (2 * self.nd + 8) * UNIT_ROUNDOFF * 1.001  # A5.25: a column's rounding

    # --- the first order --------------------------------------------------------------

    def first_order(self):
        """F = |S| r_0 + |P| r_p, the linear part's bound on each of the m numbers (A5.23)."""
        F = [0.0] * self.m
        for column, radius in zip(self.S, self.radii):
            if radius:
                F = [f + abs(c) * radius for f, c in zip(F, column)]
        for number, column in self.P.values():
            F = [f + abs(c) * number.radius for f, c in zip(F, column)]
        return F

    def place_box(self):
        """A bound on each place's deviation now, first order and the rest (A5.24)."""
        F = self.first_order()
        return [f * SUM_MARGIN + e for f, e in zip(F[: self.nd], self.E[: self.nd])]

    def declared(self):
        """What the World adds to each of the m numbers beside the truncation:
        the first order and the bound on the rest, each with its margin."""
        return [(f + e) * SUM_MARGIN for f, e in zip(self.first_order(), self.E)]

    def _columns(self, seeded):
        """The parameter columns, a new one for each newly seeded parameter, each
        with its slope's index among `seeded` (None where it is no longer seeded)."""
        index = {id(number): s for s, number in enumerate(seeded)}
        for number in seeded:
            self.P.setdefault(id(number), [number, [0.0] * self.m])
        return [(column, index.get(key)) for key, (_, column) in self.P.items()]

    def _spread(self, slopes, seeded):
        """sum_s dB_s r_s and sum_s |B_s| r_s: the parameters' share of the remainder
        and of the step's size."""
        nd = self.nd
        spread, size = [0.0] * nd, [0.0] * nd
        for number, b, db in zip(seeded, slopes.B, slopes.dB):
            r = number.radius
            spread = [s + x * r for s, x in zip(spread, db)]
            size = [s + abs(x) * r for s, x in zip(size, b)]
        return spread, size

    # --- the shears ---------------------------------------------------------------------

    def _kick(self, ch, slopes, columns):
        """v += c h a(x), linearized, on every column (A5.23)."""
        nd = self.nd
        cA = [[ch * a for a in row] for row in slopes.A]
        for u in self.S:
            ux = u[:nd]
            u[nd:] = [w + sum(map(_mul, row, ux)) for w, row in zip(u[nd:], cA)]
        for u, s in columns:
            ux = u[:nd]
            push = slopes.B[s] if s is not None else None
            if push is None:
                u[nd:] = [w + sum(map(_mul, row, ux)) for w, row in zip(u[nd:], cA)]
            else:
                u[nd:] = [
                    w + sum(map(_mul, row, ux)) + ch * b for w, row, b in zip(u[nd:], cA, push)
                ]

    def _drift(self, ch, columns):
        """x += c h v on every column (A5.23)."""
        nd = self.nd
        for u in self.S + [u for u, _ in columns]:
            u[:nd] = [x + ch * w for x, w in zip(u[:nd], u[nd:])]

    def _unkick(self, ch, slopes):
        """T <- T K^-1, K^-1 the kick backward: T_x -= c h T_v A (A5.25)."""
        if self.T is None:
            return
        nd = self.nd
        cAT = [[ch * a for a in col] for col in zip(*slopes.A)]  # columns of c h A
        for t in self.T:
            tv = t[nd:]
            t[:nd] = [x - sum(map(_mul, col, tv)) for x, col in zip(t[:nd], cAT)]

    def _undrift(self, ch):
        """T <- T D^-1, D^-1 the drift backward: T_v -= c h T_x (A5.25)."""
        if self.T is None:
            return
        nd = self.nd
        for t in self.T:
            t[nd:] = [w - ch * x for w, x in zip(t[nd:], t[:nd])]

    def _abs_kick(self, vector, ch, slopes, extra=None):
        """|K| vector: the bound a kick carries a bound to, |c h A| on the places
        added to the velocities, and c h `extra` beside it."""
        nd = self.nd
        pushed = _mv(slopes.absA, vector[:nd])
        if extra is None:
            v = [w + abs(ch) * p for w, p in zip(vector[nd:], pushed)]
        else:
            v = [w + abs(ch) * (p + e) for w, p, e in zip(vector[nd:], pushed, extra)]
        return vector[:nd] + v

    def _abs_drift(self, vector, ch):
        nd = self.nd
        return [x + abs(ch) * w for x, w in zip(vector[:nd], vector[nd:])] + vector[nd:]

    def _accumulate(self, Q, wrapped):
        """A5.25: the step's fresh deviations Q, pulled back to the start through T and
        carried forward by S; E the smaller of that and the one-step bound `wrapped`."""
        self.steps += 1
        if self.T is not None and self.steps % CHECK_EVERY == 0 and not self._inverse_holds():
            self.T = None  # A5.25: T has strayed from S's inverse; the one-step bound alone
        if self.T is None:
            self.E = wrapped
            return
        self.W = [w + sum(abs(t) * q for t, q in zip(row, Q)) for w, row in zip(self.W, self.T)]
        pulled = [sum(abs(s) * w for s, w in zip(row, self.W)) for row in zip(*self.S)]
        self.E = [min(p * PULLBACK_MARGIN, b) for p, b in zip(pulled, wrapped)]

    def _inverse_holds(self):
        """Whether S T is I within 2^-24 (A5.25), in the infinity norm of the state
        with each velocity measured by the distance it covers in one step, h v, so
        that every entry is a plain number."""
        m, nd = self.m, self.nd
        product = [[0.0] * m for _ in range(m)]
        for column, row in zip(self.S, self.T):  # S T = sum_k (column k of S)(row k of T)
            for i, s in enumerate(column):
                if s:
                    target = product[i]
                    product[i] = [p + s * t for p, t in zip(target, row)]
        h = self.h or 1.0
        worst = 0.0
        for i in range(m):
            total = 0.0
            for j in range(m):
                gap = product[i][j] - (1.0 if i == j else 0.0)
                if i < nd <= j:
                    gap /= h  # a place per velocity, in steps
                elif j < nd <= i:
                    gap *= h
                total += abs(gap)
            worst = max(worst, total)
        return worst <= PULLBACK_CHECK

    # --- one step of each integrator ------------------------------------------------------

    h = None

    def verlet(self, h, start, end, rho, seeded):
        """Velocity Verlet, kick 1/2, drift 1, kick 1/2 (A5.23 to A5.25). `start`: the
        slopes at the step's start, over self.box; `end(box)`: the slopes at its end
        over `box`; `rho`: the nominal step's radii (A5.25); `seeded`: the parameters
        seeded, in the order of the slopes' B."""
        self.h = h
        nd, c = self.nd, 0.5 * h
        columns = self._columns(seeded)
        spread0, size0 = self._spread(start, seeded)
        F0 = self.first_order()
        # the bound on the rest and the float bound, carried through kick 1 and the drift
        E1 = self._abs_drift(self._abs_kick(self.E, c, start), h)
        G1 = self._abs_drift(self._abs_kick(F0, c, start, size0), h)
        self._kick(c, start, columns)
        self._drift(h, columns)
        r1 = [c * (s + t) for s, t in zip(_mv(start.dA, self.box), spread0)]  # A5.24
        q_x = [h * r for r in r1]
        F1 = self.first_order()
        box = [
            f * SUM_MARGIN + e + q + rx + self.gamma * g
            for f, e, q, rx, g in zip(F1[:nd], E1[:nd], q_x, rho[:nd], G1[:nd])
        ]
        finish = end(box)
        spread1, size1 = self._spread(finish, seeded)
        self._kick(c, finish, columns)
        q_v = [
            r + c * (p + s + t)
            for r, p, s, t in zip(r1, _mv(finish.absA, q_x), _mv(finish.dA, box), spread1)
        ]
        E2 = self._abs_kick(E1, c, finish)
        G2 = self._abs_kick(G1, c, finish, size1)
        Q = [q + r + self.gamma * g for q, r, g in zip(q_x + q_v, rho, G2)]
        self._unkick(c, start)
        self._undrift(h)
        self._unkick(c, finish)
        self._accumulate(Q, [e + q for e, q in zip(E2, Q)])
        self.box = box
        self.unbounded += start.unbounded or finish.unbounded
        return finish

    def symplectic(self, h, start, rho, seeded):
        """Symplectic Euler, kick 1, drift 1, its slopes `start` taken over self.box at
        the step's start (A5.23 to A5.25)."""
        self.h = h
        columns = self._columns(seeded)
        spread, size = self._spread(start, seeded)
        F0 = self.first_order()
        E1 = self._abs_drift(self._abs_kick(self.E, h, start), h)
        G1 = self._abs_drift(self._abs_kick(F0, h, start, size), h)
        self._kick(h, start, columns)
        self._drift(h, columns)
        r1 = [h * (s + t) for s, t in zip(_mv(start.dA, self.box), spread)]  # A5.24
        q = [h * r for r in r1] + r1
        Q = [a + r + self.gamma * g for a, r, g in zip(q, rho, G1)]
        self._unkick(h, start)
        self._undrift(h)
        self._accumulate(Q, [e + a for e, a in zip(E1, Q)])
        self.unbounded += start.unbounded

    def euler(self, h, start, rho, seeded):
        """Forward Euler: x += h v and v += h a(x), both from the step's start, its
        slopes `start` over self.box (A5.23 to A5.25). Its Jacobian [[I, h I], [h A, I]]
        is the drift after [[I - h^2 A, 0], [h A, I]], whose inverse needs
        (I - h^2 A)^-1; where that has no inverse, T is dropped (A5.25)."""
        self.h = h
        nd = self.nd
        columns = self._columns(seeded)
        spread, size = self._spread(start, seeded)
        F0 = self.first_order()
        hA = [[h * a for a in row] for row in start.A]
        for u in self.S + [u for u, _ in columns]:
            ux = u[:nd]
            u[:nd] = [x + h * w for x, w in zip(ux, u[nd:])]
            u[nd:] = [w + sum(map(_mul, row, ux)) for w, row in zip(u[nd:], hA)]
        for u, s in columns:
            if s is not None:
                u[nd:] = [w + h * b for w, b in zip(u[nd:], start.B[s])]

        def carried(vector, extra=None):
            pushed = _mv(start.absA, vector[:nd])
            if extra is not None:
                pushed = [p + e for p, e in zip(pushed, extra)]
            places = [x + h * w for x, w in zip(vector[:nd], vector[nd:])]
            return places + [w + h * p for w, p in zip(vector[nd:], pushed)]

        E1, G1 = carried(self.E), carried(F0, size)
        q = [0.0] * nd + [h * (s + t) for s, t in zip(_mv(start.dA, self.box), spread)]
        Q = [a + r + self.gamma * g for a, r, g in zip(q, rho, G1)]
        if self.T is not None:
            shrink = _inverse([[(1.0 if i == j else 0.0) - h * a for j, a in enumerate(row)]
                               for i, row in enumerate(hA)])  # fmt: skip
            if shrink is None:
                self.T = None
            else:
                hAT = [list(col) for col in zip(*hA)]
                shrinkT = [list(col) for col in zip(*shrink)]
                for t in self.T:
                    tv = t[nd:]
                    y = [x - sum(map(_mul, col, tv)) for x, col in zip(t[:nd], hAT)]
                    t[:nd] = [sum(map(_mul, col, y)) for col in shrinkT]
                self._undrift(h)
        self._accumulate(Q, [e + a for e, a in zip(E1, Q)])
        self.unbounded += start.unbounded
