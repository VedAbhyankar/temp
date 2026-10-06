"""How far a World's run can be from the run its true inputs make (A5.23, A5.24,
A5.25).

A World makes one run, the nominal run, from the middle of every range. The true
inputs (the start's places and velocities, the step, G, each mass, each field's
parameters) lie somewhere in their ranges, and the same integrator stepping from
them in exact arithmetic makes another run. Write each seeded input as its middle
plus e_i times its radius, |e_i| <= 1. The distance between the two runs is then
bounded step by step, in four parts:

- the first order (A5.23): a column u_i for each input, the run's change for e_i = 1;
- the second order (A5.24): a column w_ij for each pair, from the curvature of the
  pull along the two inputs' directions, by nested dual numbers;
- the remainder (A5.24): third order, bounded by the curvature's spread over every
  place the true run can be in;
- the rounding (A5.25): the nominal step's and this arithmetic's, carried with the
  remainder in a box that turns with the motion (enclosure.py).

Derivation: docs/tier_notes/tier5.md, "The World's error, derived".
"""

import math
import operator

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier5_gravitation.enclosure import UP, Enclosure, gamma, scales_for, sizes
from engine.tier5_gravitation.slopes import curvature, slopes

SEED_SHARE = 2.0**-40  # A5.23: a range wider than this share of its size is seeded
END_BOX = 1.0625  # the end's slopes hold over a box a sixteenth wider, for the next step's start

# Each integrator as shears: ("kick", c, where) is v += c h a(x), x the places at the
# step's start (0) or as they are now (1); ("drift", c) is x += c h v.
PROGRAMS = {
    "explicit euler": (("drift", 1.0), ("kick", 1.0, 0)),
    "symplectic euler": (("kick", 1.0, 0), ("drift", 1.0)),
    "velocity verlet": (("kick", 0.5, 0), ("drift", 1.0), ("kick", 0.5, 1)),
}


def significant(number):
    """Whether a number's range is wide enough to seed (A5.23): wider than 2^-40 of its
    size, as a measurement's is (G's is 2.2e-5 of it, the Earth's G M's 2e-9), or any
    range of a number that is zero. A decimal's gap, at most 2^-53 of it, is carried
    in each step's rounding (A5.25)."""
    return number.radius > 0.0 and number.radius > SEED_SHARE * abs(number.value)


def _dot(a, b):
    return sum(map(operator.mul, a, b))


def _mv(matrix, vector):
    return [_dot(row, vector) for row in matrix]


def _add(*vectors):
    return [sum(parts) for parts in zip(*vectors)]


def _flat(vectors):
    """(values, radii) of the components of a list of vectors, in order."""
    parts = [c for vector in vectors for c in vector]
    return [c.value for c in parts], [c.radius for c in parts]


def _weight(i, j):
    """A pair's share of Q = 1/2 sum_ij w_ij e_i e_j, each pair stored once (i <= j)."""
    return 0.5 if i == j else 1.0


class Input:
    """A seeded input: the number, and what it is to the step: "start" (one of the m
    numbers of the start), "parameter" (the law's, or a mass) or "step" (dt)."""

    __slots__ = ("number", "kind", "radius")

    def __init__(self, number, kind):
        self.number, self.kind, self.radius = number, kind, number.radius


class Nominal:
    """What the World's nominal step did, as the sensitivity needs it: the step `h`
    (float) and `dt`, the quantity it came from; the places at the step's start and
    end, `places`; the accelerations there, `accelerations`, {0: ..., 1: ...}, each a
    list of vectors whose range holds the exact one; the velocity the drift used,
    `drift`, likewise; and `rounding`, each of the m numbers' radius after the step."""

    __slots__ = ("h", "dt", "places", "accelerations", "drift", "rounding")

    def __init__(self, h, dt, places, accelerations, drift, rounding):
        self.h, self.dt, self.places = h, dt, places
        self.accelerations, self.drift, self.rounding = accelerations, drift, rounding


class Sensitivity:
    """How far a World's run can be from the run of its true inputs (A5.23 to A5.25).
    The state is the World's m numbers: places, axis by axis and body by body, then
    velocities. Each column holds the run's change, in SI units, for one input at the
    edge of its range."""

    def __init__(self, starts):
        """`starts`: the start's m numbers. Each one wide enough to seed is an input;
        the others' ranges begin the enclosure (A5.23, A5.25)."""
        m = len(starts)
        self.m, self.nd = m, m // 2
        self.inputs, self.first, self.second = [], {}, {}
        for i, number in enumerate(starts):
            if significant(number):  # A5.23
                self._open(("start", i), Input(number, "start"))
                self.first[("start", i)][i] = number.radius
        self.rest = Enclosure([0.0 if significant(n) else n.radius for n in starts])
        self.estimated = 0  # steps whose remainder was estimated (A5.24)
        self.kept = None  # the last end's slopes and curvatures, for the next start

    def _open(self, key, made):
        """A new input with columns of zeros: its first order and its pair with each."""
        self.inputs.append((key, made))
        self.first[key] = [0.0] * self.m
        for other, _ in self.inputs:
            self.second[(other, key)] = [0.0] * self.m

    def first_order(self):
        """F = sum_i |u_i|: the first order's reach on each of the m numbers (A5.23)."""
        return sizes(list(self.first.values()), [1.0] * len(self.first)) or [0.0] * self.m

    def second_order(self):
        """sum_(i <= j) |w_ij| times the pair's share: the second order's reach (A5.24)."""
        order = {key: n for n, (key, _) in enumerate(self.inputs)}
        weights = [_weight(order[i], order[j]) for i, j in self.second]
        return sizes(list(self.second.values()), weights) or [0.0] * self.m

    def declared(self):
        """F + Q + |C| w: how far the true inputs' run can be from the nominal run, on
        each of the m numbers (A5.23 to A5.25)."""
        parts = zip(self.first_order(), self.second_order(), self.rest.hull())
        return [(f + q + r) * UP for f, q, r in parts]

    def step(self, method, law, masses, nominal, seeded):
        """Carry the bound through one step of `method` (A5.23 to A5.25). `seeded`: the
        inputs seeded this step, each significant: the law's parameters, the masses and
        the step itself; `nominal`: what the nominal step did."""
        known = {key for key, _ in self.inputs}
        for number in seeded:
            if id(number) not in known:
                self._open(id(number), Input(number, "step" if number is nominal.dt else
                                             "parameter"))  # fmt: skip
        stepping = _Step(self, law, masses, nominal)
        for operation in PROGRAMS[method]:
            if operation[0] == "kick":
                stepping.kick(*operation[1:])
            else:
                stepping.drift(operation[1])
        stepping.finish()


class _Step:
    """One step's working state (A5.23 to A5.25): the columns as the shears move them,
    the enclosure's image, the remainder q gathered so far, and the sizes s of which
    the arithmetic's rounding is a share. Each column is a list of m floats."""

    def __init__(self, carried, law, masses, nominal):
        nd = carried.nd
        self.carried, self.law, self.masses, self.nominal = carried, law, masses, nominal
        self.inputs = [made for _, made in carried.inputs]
        self.index = {key: n for n, (key, _) in enumerate(carried.inputs)}
        self.first = [list(carried.first[key]) for key, _ in carried.inputs]
        self.pairs = [(self.index[i], self.index[j]) for i, j in carried.second]
        self.second = [list(column) for column in carried.second.values()]
        self.image = [list(column) for column in carried.rest.carried()]
        self.image_widths = carried.rest.widths + [1.0] * len(carried.rest.frozen)
        start = carried.declared()
        self.size = list(start)  # s (A5.25)
        self.q = [0.0] * carried.m  # the remainder (A5.24)
        self.start = self._places() + [start[:nd], [0.0] * nd]
        reach = (carried.first_order(), carried.second_order(), carried.rest.hull())
        self.start_reach = tuple(part[:nd] for part in reach)
        self.gamma = 3.01 * gamma(nd + 4)  # A5.25: three shears, each a sum of nd + 4 terms
        self.parameters = [made.number for made in self.inputs if made.kind == "parameter"]
        self.middles = {id(p): Quantity(p.value, p.dimension) for p in self.parameters}
        self.step_input = next((made for made in self.inputs if made.kind == "step"), None)
        self.r_h = nominal.dt.radius  # the step's range, seeded or not (A5.24)
        self.axes = nominal.places[0][0].axes

    def _places(self):
        """The place parts of every column: first order, second order, image."""
        nd = self.carried.nd
        return [[u[:nd] for u in group] for group in (self.first, self.second, self.image)]

    def _reach(self):
        """(F, Q, R): the reach of the first order, the second order and the rest at
        this point of the step, R holding the remainder so far and the rounding."""
        weights = [_weight(i, j) for i, j in self.pairs]
        m = self.carried.m
        first = sizes(self.first, [1.0] * len(self.first)) or [0.0] * m
        second = sizes(self.second, weights) or [0.0] * m
        hull = sizes(self.image, self.image_widths)
        rest = [(r + q + self.gamma * s) * UP for r, q, s in zip(hull, self.q, self.size)]
        return first, second, rest

    # --- the pull's derivatives at a kick --------------------------------------------------

    def _pull(self, where, directions, box):
        """The pull's derivatives at the kick's places (A5.23, A5.24), the last end's
        where they hold here: the same law, places and inputs, and a box inside theirs."""
        places = self.nominal.places[where]
        key = (self.law, _flat(places)[0], [k for k, _ in self.carried.inputs],
               [id(p) for p in (*self.law.parameters(), *self.masses)])  # fmt: skip
        kept = self.carried.kept
        if kept is not None and kept[0][0] is key[0] and kept[0][1:] == key[1:]:
            if all(b <= k for b, k in zip(box, kept[1])):
                return kept[2]
        wide = [END_BOX * b for b in box] if where == 1 else box
        found = _Pull(self, places, directions, wide)
        self.carried.estimated += found.estimated  # A5.24: counted as an estimate
        if where == 1:
            self.carried.kept = (key, wide, found)
        return found

    # --- the shears --------------------------------------------------------------------

    def kick(self, c, where):
        """v += c h a(x), x the places at the step's start (0) or as they are now (1)
        (A5.23 to A5.25): every column moved by c h A and its push, the sizes and the
        remainder carried by |c h A|, and the kick's own remainder added."""
        nd, ch = self.carried.nd, c * self.nominal.h
        if where == 0:
            xs, (F, Q, R) = self.start, self.start_reach
        else:
            xs = self._places() + [self.size[:nd], self.q[:nd]]
            F, Q, R = (part[:nd] for part in self._reach())
            # A5.25: the exact places are within the rounding of the stored ones, and the
            # slopes there differ from the slopes used: the rounding counts twice
            R = [(r + 2.0 * e) * UP for r, e in zip(R, self.nominal.rounding[:nd])]
        box = [(f + q + r) * UP for f, q, r in zip(F, Q, R)]
        pull = self._pull(where, xs[0], box)
        a, a_radius = _flat(self.nominal.accelerations[where])
        hA = [[ch * x for x in row] for row in pull.A]
        pushes = self._kick_pushes(pull, c, ch, a)
        for group, places, moved in zip((self.first, self.second, self.image), xs, pushes):
            for u, x, push in zip(group, places, moved):
                u[nd:] = [w + _dot(row, x) + p for w, row, p in zip(u[nd:], hA, push)]
        QR = [(q + r) * UP for q, r in zip(Q, R)]
        new = self._kick_remainder(pull, F, QR, c, ch, a_radius)
        sized = self._pushed_size(pull, c, ch, a, xs[0])
        moved = _mv(pull.absA, xs[3])
        self.size[nd:] = [
            (s + abs(ch) * x + p) * UP for s, x, p in zip(self.size[nd:], moved, sized)
        ]
        moved = _mv(pull.absA, xs[4])
        self.q[nd:] = [(q + abs(ch) * x + n) * UP for q, x, n in zip(self.q[nd:], moved, new)]

    def _kick_pushes(self, pull, c, ch, a):
        """What a kick adds to each column besides c h A x (A5.23, A5.24): to the first
        order, c h B r for a parameter and c a r_h for the step; to a pair, c h times
        its curvature, and c r_h Da for a pair with the step; nothing to the image."""
        nd, zero = self.carried.nd, [0.0] * self.carried.nd
        first = []
        for n, made in enumerate(self.inputs):
            if made.kind == "parameter":
                first.append([ch * b * made.radius for b in pull.B[n]])
            elif made.kind == "step":
                first.append([c * x * made.radius for x in a])
            else:
                first.append(zero)
        second = []
        for (i, j), k in zip(self.pairs, pull.curved):
            push = [ch * x for x in k[0]]
            for one, other in ((i, j), (j, i)):
                if self.inputs[one].kind == "step":
                    push = [p + c * self.r_h * d for p, d in zip(push, pull.Da[other])]
            second.append(push)
        return first, second, [zero] * len(self.image)

    def _kick_remainder(self, pull, F, QR, c, ch, a_radius):
        """What the kick's columns leave out, on each velocity (A5.24):
            |c h| (E + X + P) + |c| r_h (|A| QR + Qa + E + X + P + the step's own)
        E: the curvatures' spread; X: the slopes' spread over the box times QR, the
        second order and the rest; P: the point slopes' rounding times F; Qa: the
        curvatures' size. The step's own: a's range where it is seeded, else sum |Da|."""
        weights = [_weight(i, j) for i, j in self.pairs]
        E = _add([0.0] * len(F), *([w * r for r in k[1]] for w, k in zip(weights, pull.curved)))
        X = _mv(pull.spread, QR)
        P = _add(_mv(pull.dA, F), *([b * made.radius for b in db]
                                    for made, db in zip(self.inputs, pull.dB)))  # fmt: skip
        base = _add(E, X, P)
        new = [abs(ch) * x for x in base]
        if self.r_h:
            Qa = _add(
                [0.0] * len(F), *([w * abs(r) for r in k[0]] for w, k in zip(weights, pull.curved))
            )
            own = (
                a_radius
                if self.step_input
                else _add([0.0] * len(F), *([abs(d) for d in Da] for Da in pull.Da))
            )
            whole = _add(_mv(pull.absA, QR), Qa, base, own)
            new = [n + abs(c) * self.r_h * w for n, w in zip(new, whole)]
        return new

    def _pushed_size(self, pull, c, ch, a, directions):
        """The sizes the kick's pushes add, of which their rounding is a share (A5.25)."""
        nd, weights = self.carried.nd, [_weight(i, j) for i, j in self.pairs]
        total = [0.0] * nd
        for made, b in zip(self.inputs, pull.B):
            if made.kind == "parameter":
                total = [t + abs(ch * x) * made.radius for t, x in zip(total, b)]
        for w, k in zip(weights, pull.curved):
            total = [t + abs(ch) * w * abs(x) for t, x in zip(total, k[0])]
        if self.step_input is not None:
            total = [t + abs(c * x) * self.r_h for t, x in zip(total, a)]
            for made, u, b in zip(self.inputs, directions, pull.B):
                size = _mv(pull.absA, [abs(y) for y in u])
                total = [t + abs(c) * self.r_h * (s + abs(x) * made.radius)
                         for t, s, x in zip(total, size, b)]  # fmt: skip
        return total

    def drift(self, c):
        """x += c h v (A5.23 to A5.25): exact on every column. The step's range leaves out
        c r_h |dv|; where the step is seeded its column gains c v r_h and each pair with
        it c r_h u_v, and the rest of |dv| joins the remainder."""
        nd, ch, r_h = self.carried.nd, c * self.nominal.h, self.r_h
        F, Q, R = self._reach()
        v, v_radius = _flat(self.nominal.drift)
        new = [0.0] * nd
        if r_h:
            own = v_radius if self.step_input else F[nd:]
            new = [abs(c) * r_h * (q + r + o) for q, r, o in zip(Q[nd:], R[nd:], own)]
        speeds = [u[nd:] for u in self.first]
        for u, made in zip(self.first, self.inputs):
            push = [c * x * r_h for x in v] if made.kind == "step" else [0.0] * nd
            u[:nd] = [x + ch * w + p for x, w, p in zip(u[:nd], u[nd:], push)]
        for (i, j), u in zip(self.pairs, self.second):
            push = [0.0] * nd
            for one, other in ((i, j), (j, i)):
                if self.inputs[one].kind == "step":
                    push = [p + c * r_h * w for p, w in zip(push, speeds[other])]
            u[:nd] = [x + ch * w + p for x, w, p in zip(u[:nd], u[nd:], push)]
        for u in self.image:
            u[:nd] = [x + ch * w for x, w in zip(u[:nd], u[nd:])]
        sized = [0.0] * nd
        if self.step_input is not None:
            sized = [abs(c) * r_h * (abs(x) + f) for x, f in zip(v, F[nd:])]
        self.size[:nd] = [
            (x + abs(ch) * w + p) * UP for x, w, p in zip(self.size[:nd], self.size[nd:], sized)
        ]
        self.q[:nd] = [(x + abs(ch) * w + n) * UP for x, w, n in zip(self.q[:nd], self.q[nd:], new)]

    def finish(self):
        """Hand the columns back, and advance the enclosure by the image and the fresh
        deviations: the remainder, the nominal step's rounding, and the arithmetic's
        own, gamma s (A5.24, A5.25)."""
        carried = self.carried
        for (key, _), column in zip(carried.inputs, self.first):
            carried.first[key] = column
        for key, column in zip(list(carried.second), self.second):
            carried.second[key] = column
        fresh = [
            (q + r + self.gamma * s) * UP
            for q, r, s in zip(self.q, self.nominal.rounding, self.size)
        ]
        first, second, rest = self._reach()
        reach = [f + q + r + e for f, q, r, e in zip(first, second, rest, self.nominal.rounding)]
        carried.rest.advance(self.image, fresh, scales_for(_by_body(reach, self.axes)))


class _Pull:
    """The pull's derivatives at a kick's places (A5.23, A5.24). A, dA: its slopes at
    the nominal places, the parameters at their middles, the radii only rounding; B,
    dB: each input's parameter slope (zeros for an input that is no parameter);
    spread: how far a slope anywhere in the box can be from A; curved: for each
    pair, its curvature (middles, radii) over the box; Da: each input's first-order
    change of the pull."""

    def __init__(self, stepping, places, directions, box):
        law, masses, nd = stepping.law, stepping.masses, stepping.carried.nd
        point = slopes(law, masses, places, [0.0] * nd, stepping.parameters, stepping.middles)
        wide = slopes(law, masses, places, box)
        self.A, self.dA, self.absA = point.A, point.dA, point.absA
        self.spread = [
            [abs(w - a) + r + d for w, a, r, d in zip(*rows)]
            for rows in zip(wide.A, point.A, wide.dA, point.dA)
        ]
        found = iter(zip(point.B, point.dB))
        made = [next(found) if i.kind == "parameter" else ([0.0] * nd,) * 2
                for i in stepping.inputs]  # fmt: skip
        self.B, self.dB = [b for b, _ in made], [db for _, db in made]
        self.Da = [_add(_mv(self.A, u), [x * i.radius for x in b])
                   for u, i, b in zip(directions, stepping.inputs, self.B)]  # fmt: skip
        guesses = [point.estimated, wide.estimated]
        self.curved = []
        for i, j in stepping.pairs:
            first, second = _direction(stepping.inputs[i], directions[i]), _direction(
                stepping.inputs[j], directions[j]
            )
            if first is None or second is None:
                self.curved.append(([0.0] * nd, [0.0] * nd))
                continue
            middles, radii, guess = curvature(law, masses, places, box, first, second)
            self.curved.append((middles, radii))
            guesses.append(guess)
        self.estimated = any(guesses)


def _by_body(reach, axes):
    """Each number's reach replaced by the largest of its body's places, or of its
    body's velocities: one weight for each, so that a turn in a body's plane stays a
    turn in the enclosure's basis."""
    grouped = []
    for start in range(0, len(reach), axes):
        group = reach[start : start + axes]
        grouped += [max(group)] * len(group)
    return grouped


def _direction(made, shift):
    """An input's direction for a curvature: (how far it moves each place, the
    parameter it moves by its radius), or None where it moves neither."""
    parameter = made.number if made.kind == "parameter" else None
    if parameter is None and not any(shift):
        return None
    return shift, parameter
