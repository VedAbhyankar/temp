"""How far a World's run can be from the run its true inputs make (A5.23 to A5.25).

Each seeded input is its middle plus e_i times its radius, |e_i| <= 1. The distance
from the nominal run to the true inputs' run is held in four parts:

- the first order, a column u_i for each input (A5.23);
- the second order, a column w_ij for each pair, by nested dual numbers (A5.24);
- the third-order remainder, bounded over every place the true run can be in (A5.24);
- the rounding, carried with the remainder in a box that turns with the motion (A5.25).

Every integrator is written as a program of two shears (PROGRAMS): a kick, v += c h a(x),
and a drift, x += c h v. A shear moves each column of the bound exactly, so the bound is
carried through a step by the same steps the run takes. The kick needs the slopes and
curvatures of the pull at the step's places (_Pull). The sums that bound each part are
floats made safe by a margin (UP, gamma).

Derivation: docs/notes/tier_notes/tier5.md, "The World's error, derived".
"""

TIER = (5, "")  # the tier that introduced this module

from mathematics.core.quantity import Quantity
from mathematics.core.enclosure import UP, Enclosure, gamma, scales_for, sizes
from mathematics.analysis.slopes import curvature, hessian, slopes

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
    """Whether a number's range is wide enough to seed: wider than 2^-40 of its size (A5.23).

    A measurement's is (G's is 2.2e-5 of it). A decimal's gap rides in the rounding (A5.25).
    """
    return number.radius > 0.0 and number.radius > SEED_SHARE * abs(number.value)


# Lists of floats: the World's state is m numbers of mixed dimensions (A1.4), bounded by A5.25.
def _dot(a, b):
    """The dot product of two lists of floats."""
    return sum(x * y for x, y in zip(a, b))


def _mv(matrix, vector):
    """The matrix (a list of rows) times the vector."""
    return [_dot(row, vector) for row in matrix]


def _add(*vectors):
    """The sum of lists of floats, entry by entry."""
    return [sum(parts) for parts in zip(*vectors)]


def _flat(vectors):
    """(values, radii) of the components of a list of vectors, in order."""
    parts = [c for vector in vectors for c in vector]
    return [c.value for c in parts], [c.radius for c in parts]


def _weight(i, j):
    """A pair's share of Q = 1/2 sum_ij w_ij e_i e_j, each pair stored once (i <= j)."""
    return 0.5 if i == j else 1.0


class Input:
    """A seeded input: the number, and its kind.

    kind: "start" (one of the start's m numbers), "parameter" (the law's, or a mass) or
    "step" (dt).
    """

    __slots__ = ("number", "kind", "radius")

    def __init__(self, number, kind):
        """The input `number` of the given kind, with the radius its range had at the start."""
        self.number, self.kind, self.radius = number, kind, number.radius


class Nominal:
    """What the World's nominal step did, as the sensitivity needs it.

    h, dt: the step as a float, and the quantity it came from.
    places: the places at the step's start and end.
    accelerations: {0: at the start, 1: at the end}, each range holding the exact one.
    drift: the velocity the drift used.
    rounding: each of the m numbers' radius after the step.
    """

    __slots__ = ("h", "dt", "places", "accelerations", "drift", "rounding")

    def __init__(self, h, dt, places, accelerations, drift, rounding):
        """The step's facts, held as the attributes the class names."""
        self.h, self.dt, self.places = h, dt, places
        self.accelerations, self.drift, self.rounding = accelerations, drift, rounding


class Sensitivity:
    """How far a World's run can be from the run of its true inputs (A5.23 to A5.25).

    The state is the World's m numbers: places, axis by axis and body by body, then
    velocities. A column is the run's change, in SI units, for an input at its range's edge.
    """

    def __init__(self, starts, seed=True):
        """starts: the start's m numbers; each wide enough is seeded, the rest begin the
        enclosure (A5.23, A5.25). seed=False: none is seeded, every range begins the enclosure,
        which the shears carry with the slopes over its whole box (A5.24): proven as the seeded
        columns are, its second order not split from the remainder, and each kick's curvatures
        one per pair of the law's own inputs alone (contact_in_step.md, item 7)."""
        m = len(starts)
        self.m, self.nd = m, m // 2
        self.inputs, self.first, self.second = [], {}, {}
        seeded = [bool(seed) and significant(number) for number in starts]  # A5.23
        for i, number in enumerate(starts):
            if seeded[i]:
                self._open(("start", i), Input(number, "start"))
                self.first[("start", i)][i] = number.radius
        self.rest = Enclosure([0.0 if s else n.radius for n, s in zip(starts, seeded)])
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
        """How far the true inputs' run can be from the nominal run, on each number.

        F + Q + |C| w   (A5.23 to A5.25)
        """
        parts = zip(self.first_order(), self.second_order(), self.rest.hull())
        return [(f + q + r) * UP for f, q, r in parts]

    def step(self, method, law, masses, nominal, seeded):
        """Carry the bound through one step of `method` (A5.23 to A5.25).

        seeded: the inputs seeded this step: the law's parameters, the masses and dt.
        nominal: what the nominal step did, a Nominal.
        """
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
    """One step's working state, each column a list of m floats (A5.23 to A5.25).

    It holds the columns as the shears move them, the enclosure's image, the remainder q
    so far, and the sizes s of which the arithmetic's rounding is a share.
    """

    def __init__(self, carried, law, masses, nominal):
        """Copy the columns of `carried`, a Sensitivity, to work on during one step.

        `law` and `masses` are the World's, and `nominal` is what its nominal step did.
        """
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
        self.used = []  # the pulls this step's kicks took
        self.axes = nominal.places[0][0].axes

    def _places(self):
        """The place parts of every column: first order, second order, image."""
        nd = self.carried.nd
        return [[u[:nd] for u in group] for group in (self.first, self.second, self.image)]

    def _reach(self):
        """(F, Q, R): the reach of the first order, the second order and the rest, now."""
        weights = [_weight(i, j) for i, j in self.pairs]
        m = self.carried.m
        first = sizes(self.first, [1.0] * len(self.first)) or [0.0] * m
        second = sizes(self.second, weights) or [0.0] * m
        hull = sizes(self.image, self.image_widths)
        rest = [(r + q + self.gamma * s) * UP for r, q, s in zip(hull, self.q, self.size)]
        return first, second, rest

    # --- the pull's derivatives at a kick --------------------------------------------------

    def _pull(self, where, directions, box, rho):
        """The _Pull at the kick's places, the last step's end reused where it holds (A5.24).

        rho: how far the exact nominal places can be from the stored ones.
        """
        places = self.nominal.places[where]
        key = (self.law, _flat(places)[0], [k for k, _ in self.carried.inputs],
               [id(p) for p in (*self.law.parameters(), *self.masses)])  # fmt: skip
        kept = self.carried.kept
        if kept is not None and kept[0][0] is key[0] and kept[0][1:] == key[1:]:
            if all(b <= k for b, k in zip(box, kept[1])):
                return kept[2]
        wide = [END_BOX * b for b in box] if where == 1 else box
        found = _Pull(self, places, directions, wide, rho)
        if where == 1:
            self.carried.kept = (key, wide, found)
        return found

    # --- the shears --------------------------------------------------------------------

    def kick(self, c, where):
        """The shear v += c h a(x), on every column, size and remainder (A5.23 to A5.25).

        where: x the places at the step's start (0) or as they are now (1).
        """
        nd, ch = self.carried.nd, c * self.nominal.h
        if where == 0:  # the stored places at the step's start are the nominal run's own
            xs, (F, Q, R) = self.start, self.start_reach
            rho = [0.0] * nd
        else:
            xs = self._places() + [self.size[:nd], self.q[:nd]]
            F, Q, R = (part[:nd] for part in self._reach())
            rho = self.nominal.rounding[:nd]  # A5.25: the exact nominal places, within rho
        reach = [(f + q + r) * UP for f, q, r in zip(F, Q, R)]
        box = [(d + e) * UP for d, e in zip(reach, rho)]  # A5.24: every place the true run takes
        pull = self._pull(where, xs[0], box, rho)
        self.used.append(pull)
        a, a_radius = _flat(self.nominal.accelerations[where])
        hA = [[ch * x for x in row] for row in pull.A]
        pushes = self._kick_pushes(pull, c, ch, a)
        for group, places, moved in zip((self.first, self.second, self.image), xs, pushes):
            for u, x, push in zip(group, places, moved):
                u[nd:] = [w + _dot(row, x) + p for w, row, p in zip(u[nd:], hA, push)]
        QR = [(q + r) * UP for q, r in zip(Q, R)]
        new = self._kick_remainder(pull, F, QR, c, ch, a_radius, reach)
        sized = self._pushed_size(pull, c, ch, a, xs[0])
        self._carry_velocities(pull, ch, xs, sized, new)

    def _carry_velocities(self, pull, ch, xs, sized, new):
        """The velocities' sizes and remainder after a kick, carried by |c h A| (A5.25)."""
        nd = self.carried.nd
        moved = _mv(pull.absA, xs[3])
        self.size[nd:] = [
            (s + abs(ch) * x + p) * UP for s, x, p in zip(self.size[nd:], moved, sized)
        ]
        moved = _mv(pull.absA, xs[4])
        self.q[nd:] = [(q + abs(ch) * x + n) * UP for q, x, n in zip(self.q[nd:], moved, new)]

    def _kick_pushes(self, pull, c, ch, a):
        """(first, second, image): a kick's push on each column besides c h A x (A5.23, A5.24).

        - a parameter's first order: c h B r; the step's: c a r_h;
        - a pair: c h times its curvature, and c r_h Da for a pair with the step;
        - the image: nothing.
        """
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

    def _kick_remainder(self, pull, F, QR, c, ch, a_radius, reach):
        """What the kick's columns leave out, on each velocity (A5.24).

            |c h| (E + X + P) + |c| r_h (|A| QR + Qa + E + X + P + own)

        E, Qa: the curvatures' spread over the box, and their size.
        X: the slopes' spread over `reach` times QR. P: the point slopes' range times F.
        own: a's range where the step is seeded, else sum |Da|.
        """
        weights = [_weight(i, j) for i, j in self.pairs]
        E = _add([0.0] * len(F), *([w * r for r in k[1]] for w, k in zip(weights, pull.curved)))
        P = _add(_mv(pull.dA, F), *([b * made.radius for b in db]
                                    for made, db in zip(self.inputs, pull.dB)))  # fmt: skip
        X = _mv(pull.spread(reach), QR)
        others = [e + p + self.gamma * s for e, p, s in zip(E, P, self.size[len(F) :])]
        if any(x > o for x, o in zip(X, others)):  # A5.24: X leads, so take it by the Hessian too
            X = [min(a, b) for a, b in zip(X, _mv(pull.spread(reach, tight=True), QR))]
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
        """The shear x += c h v, exact on every column (A5.23 to A5.25).

        A seeded step's column gains c v r_h, each pair with it c r_h u_v, and the rest of
        c r_h |dv| joins the remainder.
        """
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
        """Hand the columns back, and advance the enclosure (A5.24, A5.25).

        The fresh deviations: the remainder, the nominal step's rounding, and gamma s.
        """
        carried = self.carried
        carried.estimated += any(pull.estimated for pull in self.used)  # A5.24: an estimate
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
    """The pull's derivatives at a kick's places (A5.23, A5.24).

    A, dA: the slopes at the exact nominal places, within dA.
    B, dB: each input's parameter slope, zeros for an input that is no parameter.
    loose: how far a slope anywhere in the box can be from A.
    curved: each pair's curvature (middles, radii) over the box.
    Da: each input's first-order change of the pull.
    """

    def __init__(self, stepping, places, directions, box, rho):
        """The derivatives at `places` for the step `stepping`, over `box` and within `rho`.

        directions: each input's first-order column, its change of the places.
        """
        law, masses, nd = stepping.law, stepping.masses, stepping.carried.nd
        point = slopes(law, masses, places, rho, stepping.parameters, stepping.middles)
        wide = slopes(law, masses, places, box)
        self.A, self.dA, self.absA = point.A, point.dA, point.absA
        self.loose = [
            [(abs(w - a) + r) * UP for w, a, r in zip(*rows)]
            for rows in zip(wide.A, point.A, wide.dA)
        ]
        self.tight = None  # (H, offset), worked out when a kick asks for it
        self.where = (law, masses, places, box, rho)  # for the Hessian, if it is asked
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

    def spread(self, reach, tight=False):
        """How far the slopes can be from A within `reach` of the nominal places (A5.24).

        Loose: the slopes worked over the whole box. Tight: by the mean value theorem,

            |A(xi) - A|[r][c] <= sum_k H[k][c][r] reach_k + offset[r][c]
        """
        if not tight:
            return self.loose
        H, offset = self._tight()
        n = len(reach)
        return [
            [(_dot([H[k][c][r] for k in range(n)], reach) + offset[r][c]) * UP for c in range(n)]
            for r in range(n)
        ]

    def _tight(self):
        """(H, offset), worked out once (A5.24)."""
        if self.tight is None:
            law, masses, places, box, rho = self.where
            full = slopes(law, masses, places, rho)
            H, guess = hessian(law, masses, places, box)
            offset = [
                [abs(f - a) + r for f, a, r in zip(*rows)] for rows in zip(full.A, self.A, full.dA)
            ]
            self.tight = (H, offset)
            self.estimated = self.estimated or guess or full.estimated
        return self.tight


def _by_body(reach, axes):
    """Each number's reach replaced by the largest of its body's places, or velocities.

    One weight per body keeps a turn in a body's plane a turn in the enclosure's basis.
    """
    grouped = []
    for start in range(0, len(reach), axes):
        group = reach[start : start + axes]
        grouped += [max(group)] * len(group)
    return grouped


def _direction(made, shift):
    """(shift, parameter): an input's direction for a curvature, or None where it moves neither."""
    parameter = made.number if made.kind == "parameter" else None
    if parameter is None and not any(shift):
        return None
    return shift, parameter
