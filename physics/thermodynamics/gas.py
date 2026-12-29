"""A gas of hard discs, stepped from collision to collision at the exact moments.

Between events every disc flies in a straight line, x + (t - t0) v, exactly. The events
are meetings of two discs, a disc reaching a wall, and a disc crossing a cell's edge; each
waits in the heap, and each disc keeps only its earliest one (Alder and Wainwright's
bookkeeping). Two discs that meet leave by Tier 4's elastic formula, the very function
(A12.3). While its place is proven a disc carries Tier 0's ranges, and every decision is
taken only where they decide it; at its first undecided event, or when its range outgrows
the cells' margin, it is lost, and runs on in binary64 (A12.4, A12.5, A12.27).

Derivation: docs/notes/tier_notes/tier12.md, "A gas stepped from collision to collision".
"""

TIER = (12, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import (
    METRE,
    IndeterminateError,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    require,
)
from mathematics.geometry.vector import Vector
from physics.dynamics.closed_form import POSITIVE, checked_mass, checked_vector
from physics.momentum import collisions
from mathematics.core.units_momentum import NEWTON_SECOND
from physics.thermodynamics import diagnostics, walls
from mathematics.core.arithmetic import BINARY64, RANGES, Floats
from physics.thermodynamics.cells import CellGrid
from mathematics.linalg.heap import EventHeap
from physics.thermodynamics.meeting import (
    MEETS,
    MISSES,
    discs_meet,
    edge_time,
    plane_time,
    surely_missing,
)
from physics.thermodynamics.units import BOLTZMANN

PAIR, PLANE, CELL, BODY = 0, 1, 2, 3
CANDIDATES = 4  # the earliest few events a proven disc remembers, for the order check
LOST_REASONS = ("an undecided meeting", "an undecided order", "a range past the margin",
                "a lost partner", "binary64 chosen")  # fmt: skip


NO_GAS = (  # A2.2 bent: a negative mass has no thermal state
    "a gas's temperature is its molecules' mean kinetic energy, and the Maxwell-Boltzmann "
    "spread exp(-m v² / 2 k T) has no finite total for m < 0"
)


class Disc:
    """One disc of a gas: its mass and radius, its place and velocity at its own time.

    x, v, t: Tier 1 Vectors and a Quantity while its place is proven (A12.5); Floats and a
    plain number of seconds once lost. count: its changes of course so far, its loss of proof
    among them (every event chosen before either is stale); collisions: those with other
    discs; species: a label shared by discs alike.
    """

    __slots__ = ("index", "mass", "radius", "m", "r", "x", "v", "t", "count", "collisions",
                 "proven", "lost_at", "lost_by", "lost_after", "cell", "species", "candidates", "sides",
                 "choices", "escaped")  # fmt: skip

    def __init__(self, mass, radius, x, v, species="", signs=POSITIVE):
        self.mass = checked_mass(mass, signs, NO_GAS)  # A2.2, as the universe has it
        self.radius = require(radius, METRE, "a disc's radius")
        if self.radius.lower <= 0.0:  # A12.3: a hard disc takes room
            raise ValueError(f"a disc's radius is surely above zero, not {radius!r} (A12.3)")
        self.x = checked_vector(x, METRE, "a disc's place")
        self.v = checked_vector(v, METRE_PER_SECOND, "a disc's velocity")
        self.m, self.r = self.mass.value, self.radius.value
        self.t = Quantity(0.0, SECOND)
        self.index, self.species = None, species
        self.count = self.collisions = 0
        self.proven, self.lost_at, self.lost_by = True, None, None
        self.lost_after = None  # its meetings with other discs when its proof ended (A12.5)
        self.cell, self.candidates, self.sides, self.choices = None, [], [], []
        self.escaped = False  # through a hole in the box's wall, out of the gas (A12.34)

    def place_at(self, t):
        """Where the disc is at moment t (seconds, a plain number), in its own arithmetic."""
        if self.proven:
            return self.x + self.v * (Quantity(t, SECOND) - self.t)
        return self.x + self.v * (t - self.t)

    def nominal_floats(self, t):
        """`nominal_place(t)` as a list of floats, by the same binary64 operations (x_i + v_i (t - t0)),
        without building the intermediate Floats."""
        x = [c.value for c in self.x.components] if isinstance(self.x, Vector) else self.x
        v = [c.value for c in self.v.components] if isinstance(self.v, Vector) else self.v
        dt = t - BINARY64.number(self.t)
        return [a + b * dt for a, b in zip(x, v)]

    def nominal_place(self, t):
        """Its nominal place at moment t, as Floats."""
        x, v = BINARY64.vector(self.x), BINARY64.vector(self.v)
        return x + v * (t - BINARY64.number(self.t))

    def __repr__(self):
        return f"Disc({self.index}, {'proven' if self.proven else 'lost'})"


def mirror(v, axis):
    """The vector reflected in a plane across `axis`: that component reversed, exactly."""
    parts = [-c if k == axis else c for k, c in enumerate(v)]
    return Vector(*parts) if isinstance(v, Vector) else Floats(parts)


class HardDiscGas:
    """Hard discs in a box, stepped event by event.

    low, high: the box's corners, Vectors of lengths; planes: its walls, from walls.box()
    by default; arithmetic: "ranges" (proven) or "binary64"; cell_width: at least the
    widest pair's sum of radii, twice it by default; uniform: the simulation's stream of
    numbers in [0, 1), for thermal walls (A12.18); restitution: None for Tier 4's elastic
    collision, a plain number e for a bent universe (A12.32); meet: False for a universe
    whose discs pass through one another (A12.3 bent).
    """

    def __init__(self, discs, low, high, arithmetic="ranges", planes=None, cell_width=None,
                 uniform=None, restitution=None, meet=True):  # fmt: skip
        checked_vector(low, METRE, "a box's corner")
        checked_vector(high, METRE, "a box's corner")
        self.axes = low.axes
        self.low, self.high = [c.value for c in low], [c.value for c in high]
        self.discs = list(discs)
        if not self.discs:
            raise ValueError("a gas holds at least one disc")
        self.planes = walls.box(list(low), list(high)) if planes is None else list(planes)
        self.uniform, self.restitution, self.meet = uniform, restitution, meet
        self.arithmetic = arithmetic
        if arithmetic not in ("ranges", "binary64"):  # A12.27
            raise ValueError(f"a gas runs in ranges or binary64, not {arithmetic!r} (A12.27)")
        widest = 2.0 * max(d.r for d in self.discs)
        room = 1.0
        for lo, hi in zip(self.low, self.high):
            room *= hi - lo
        self.cell_width = cell_width or max(
            2.0 * widest, (room / len(self.discs)) ** (1 / self.axes)
        )
        if self.cell_width < widest:  # A12.14
            raise ValueError("a cell is at least as wide as the widest pair's reach (A12.14)")
        self.grid = CellGrid(self.low, self.high, self.cell_width)
        self.margin = 0.5 * (min(self.grid.widths) - widest)
        self.heap, self.seq, self.now = EventHeap(), 0, 0.0
        self.events = self.pair_events = 0
        self.virial = 0.0  # Σ σ |J| over the meetings: the discs' own push (A12.2)
        self.heat = 0.0  # energy given to the gas by thermal walls, J
        self.pushed = 0.0  # work done on the gas by pushes, J, nominal (A12.101)
        self.wall_heat = {plane.name: 0.0 for plane in self.planes}  # J given by each wall
        self.hits = {plane.name: ([], [], []) for plane in self.planes}  # times, J, places
        self.bodies = []  # obstacles that move on a path, each with time() and hit()
        self.lost = {reason: 0 for reason in LOST_REASONS}
        self.recorder = None  # a function(kind, record) given each event, for tests
        for index, disc in enumerate(self.discs):
            disc.index = index
            self._check_inside(disc)
        self._check_apart()
        self.start_energy = self.energy()
        for disc in self.discs:
            self._place_in_cell(disc)
            disc.sides = [-1 if disc.x[p.axis].value < p.at else 1 for p in self.planes]
        if arithmetic == "binary64":
            for disc in self.discs:
                self._lose(disc, "binary64 chosen")
        for disc in self.discs:
            self._predict(disc)

    # --- checks at the start -------------------------------------------------------------

    def _check_inside(self, disc):
        """A12.3: every disc starts wholly inside the box, clear of each wall."""
        if disc.x.axes != self.axes:
            raise ValueError(f"a disc in {disc.x.axes} axes cannot join a gas in {self.axes}")
        for k, (lo, hi) in enumerate(zip(self.low, self.high)):
            c = disc.x[k].value
            if not (lo + disc.r <= c <= hi - disc.r):  # A12.3: a disc takes room
                raise ValueError(f"disc {disc.index} reaches past the box's wall (A12.3)")

    def _check_apart(self):
        """A12.3: no two discs overlap at the start."""
        grid = CellGrid(self.low, self.high, self.cell_width)
        for disc in self.discs:
            cell = grid.index(grid.coordinates(BINARY64.vector(disc.x)))
            for other in (j for c in grid.block(cell) for j in grid.members[c]):
                o = self.discs[other]
                gap = BINARY64.vector(disc.x) - BINARY64.vector(o.x)
                if gap.dot(gap) < (disc.r + o.r) ** 2:  # A12.3: hard discs never overlap
                    raise ValueError(f"discs {other} and {disc.index} overlap (A12.3)")
            grid.members[cell].add(disc.index)

    # --- the clock ---------------------------------------------------------------------

    @property
    def time(self):
        """The gas's clock, a quantity in seconds."""
        return Quantity(self.now, SECOND)

    def advance_to(self, t_end):
        """Take every event up to the moment t_end (seconds, a number or a quantity)."""
        end = t_end.value if isinstance(t_end, Quantity) else float(t_end)
        while True:
            entry = self.heap.peek()
            if entry is None or entry[0] > end:
                break
            self._take(self.heap.pop())
        self.now = max(self.now, end)

    def step_event(self):
        """Take the next event, whatever it is; the moment reached."""
        before = self.events
        while self.events == before and len(self.heap):
            self._take(self.heap.pop())
        return self.now

    # --- predictions ---------------------------------------------------------------------

    def _push(self, value, kind, owner, other, other_count, exact, decided):
        self.seq += 1
        entry = (
            value,
            self.seq,
            kind,
            owner.index,
            other,
            owner.count,
            other_count,
            exact,
            decided,
        )
        self.heap.push(entry)

    def _predict(self, disc, cells=None):
        """Push the disc's earliest event: a meeting, a wall, a body, or a cell's edge.

        cells: after a crossing, the cells newly around the disc; its other choices, made
        when it last changed course, still stand, and only these cells' discs are new."""
        if disc.escaped:  # A12.34: a disc out of the box has no events
            return
        if cells is None:
            found = self._planes_and_bodies(disc)
            cells = self.grid.block(disc.cell)
        else:
            found = [f for f in disc.choices if f[1] != PAIR or self.discs[f[2]].count == f[3]]
        for j in self._neighbours(disc, cells) if self.meet else ():  # A12.3: discs meet
            other = self.discs[j]
            met = self._pair_time(disc, other)
            if met is not None:
                found.append((met[0], PAIR, j, other.count, met[1], met[2]) + met[3:])
        disc.choices = found
        edge = self._edge_time(disc)
        if disc.proven:
            ranked = sorted(found, key=lambda f: f[6])[:CANDIDATES]
            disc.candidates = [(f[6], f[7], f[1], f[2], f[3]) for f in ranked]
        if found:
            best = min(found, key=lambda f: f[0])
            if disc.proven and self._outgrows(disc, min(best[0], edge[0])):
                self._lose(disc, "a range past the margin")  # A12.14: neighbours unproven
                self._predict(disc)
                return
            if best[0] <= edge[0]:
                self._push(best[0], best[1], disc, best[2], best[3], best[4], best[5])
                return
        if edge[0] < float("inf"):
            self._push(edge[0], CELL, disc, edge[1], 0, edge[0], True)

    def _planes_and_bodies(self, disc):
        """The disc's meetings with the walls and the moving bodies, each a choice."""
        found = []
        for p, plane in enumerate(self.planes):
            if plane.lifted:
                continue
            met = self._plane_time(disc, p, plane)
            if met is not None:
                found.append((met[0], PLANE, p, 0, met[1], met[2]) + met[3:])
        for b, body in enumerate(self.bodies):
            met = body.time(self, disc)
            if met is not None:
                found.append((met[0], BODY, b, 0, met[1], met[2], met[0], met[0]))
        return found

    def _outgrows(self, disc, moment):
        """Whether the disc's range at `moment` passes the cells' margin (A12.14)."""
        return RANGES.radius(disc.place_at(max(moment, disc.t.upper))) > self.margin

    def _neighbours(self, disc, cells):
        sides = disc.sides
        for c in cells:
            for j in self.grid.members[c]:
                if j != disc.index and self._same_room(sides, self.discs[j].sides):
                    yield j

    def _same_room(self, first, second):
        """Whether no unlifted inner wall without holes stands between two discs."""
        for p, plane in enumerate(self.planes):
            if plane.inner and not plane.lifted and not plane.holes and first[p] != second[p]:
                return False
        return True

    def _pair_time(self, a, b):
        """(moment, exact moment, decided, lower, upper) when a and b meet, or None."""
        if a.proven and b.proven:
            start = max(a.t.upper, b.t.upper)  # past both last events, whatever their order
            if surely_missing(a, b, start, self.axes):  # fast path: the same MISSES, on plain floats
                return None  # (identity proven in meeting.surely_missing)
            t = Quantity(start, SECOND)
            xa, xb = a.x + a.v * (t - a.t), b.x + b.v * (t - b.t)
            outcome, dt = discs_meet(xb - xa, b.v - a.v, a.radius + b.radius, RANGES)
            if outcome == MISSES:
                return None
            if outcome == MEETS:
                moment = t + dt
                return max(moment.value, self.now), moment, True, moment.lower, moment.upper
            return max(start + dt, self.now), None, False, start + dt, start + dt
        if a.proven or b.proven:
            t = max(BINARY64.number(a.t), BINARY64.number(b.t))
            dx = b.nominal_place(t) - a.nominal_place(t)
            dv = BINARY64.vector(b.v) - BINARY64.vector(a.v)
        elif self._parting_or_passing(a, b):  # fast path: the same MISSES, on plain floats
            return None
        elif a.t >= b.t:
            t = a.t
            dx, dv = (b.x + b.v * (t - b.t)) - a.x, b.v - a.v
        else:
            t = b.t
            dx, dv = b.x - (a.x + a.v * (t - a.t)), b.v - a.v
        outcome, dt = discs_meet(dx, dv, a.r + b.r, BINARY64)
        if outcome == MISSES:
            return None
        moment = max(t + dt, self.now)
        return moment, moment, True, moment, moment

    def _parting_or_passing(self, a, b):
        """Whether `discs_meet` of two binary64 discs answers MISSES, by the same float steps.

        Proof of identity: Floats' `-`, `+`, `*` and `dot` are, term by term and in the same
        order, the binary64 operations written out here (dot starts from 0.0 and adds a*b in axis
        order; the difference of places is formed as `_pair_time` forms it); `discs_meet` under
        BINARY64 decides closing as b < 0.0 and real as d > 0.0 and answers MISSES when either is
        False. The same operations on the same operands give the same bits, so the same b and d
        and the same answer; a pair that does not miss goes on to the unchanged code."""
        ax, av, bx, bv = a.x, a.v, b.x, b.v
        first = a.t >= b.t
        t = a.t if first else b.t
        gap = t - b.t if first else t - a.t
        dx, dv = [], []
        for k in range(self.axes):
            if first:
                dx.append((bx[k] + bv[k] * gap) - ax[k])
            else:
                dx.append(bx[k] - (ax[k] + av[k] * gap))
            dv.append(bv[k] - av[k])
        closing = 0.0
        speed2 = 0.0
        near = 0.0
        for k in range(self.axes):
            closing += dx[k] * dv[k]
            speed2 += dv[k] * dv[k]
            near += dx[k] * dx[k]
        if not closing < 0.0:
            return True
        sigma = a.r + b.r
        c = near - sigma * sigma
        return not closing * closing - speed2 * c > 0.0

    def _plane_time(self, disc, p, plane):
        """(moment, exact moment, decided, lower, upper) when the disc reaches a plane, or None."""
        k, side = plane.axis, disc.sides[p]
        if disc.proven:
            start = disc.t.upper
            t = Quantity(start, SECOND)
            x = disc.x[k] + disc.v[k] * (t - disc.t)
            outcome, dt = plane_time(x, disc.v[k], disc.radius, plane.position, side, RANGES)
            if outcome == MISSES:
                return None
            if outcome == MEETS:
                moment = t + dt
                return max(moment.value, self.now), moment, True, moment.lower, moment.upper
            return max(start + dt, self.now), None, False, start + dt, start + dt
        outcome, dt = plane_time(disc.x[k], disc.v[k], disc.r, plane.at, side, BINARY64)
        if outcome == MISSES:
            return None
        moment = max(disc.t + dt, self.now)
        return moment, moment, True, moment, moment

    def _edge_time(self, disc):
        """(moment, axis and direction) when the disc's centre leaves its cell; inf if it stays."""
        t = max(self.now, BINARY64.number(disc.t))
        x = disc.nominal_place(t)
        v = BINARY64.vector(disc.v)
        coordinates = self._coordinates(disc)
        soonest, how = float("inf"), 0
        for k in range(self.axes):
            low, high = self.grid.bounds(coordinates, k)
            dt, step = edge_time(x[k], v[k], low, high)
            if step and t + dt < soonest:
                soonest, how = t + dt, 2 * k + (1 if step > 0 else 0)
        return soonest, how

    def _coordinates(self, disc):
        rest, found = disc.cell, []
        for n in self.grid.counts:
            found.append(rest % n)
            rest //= n
        return found

    def _place_in_cell(self, disc):
        disc.cell = self.grid.index(self.grid.coordinates(disc.nominal_place(self.now)))
        self.grid.members[disc.cell].add(disc.index)

    # --- taking an event -------------------------------------------------------------------

    def _take(self, entry):
        value, _, kind, owner, other, owner_count, other_count, exact, decided = entry
        disc = self.discs[owner]
        if owner_count != disc.count:
            return  # stale: the disc changed course and chose again
        if kind == PAIR and other_count != self.discs[other].count:
            self._predict_at(disc, value)  # the partner changed course: choose again
            return
        if kind == CELL:
            self._cross(disc, other, value)
            return
        self.now = max(self.now, value)
        self.events += 1
        if kind == PAIR:
            self._meet(disc, self.discs[other], value, exact, decided)
        elif kind == PLANE:
            self._at_plane(disc, other, value, exact, decided)
        else:
            self.bodies[other].hit(self, disc, value)
            disc.count += 1
            self._predict(disc)

    def _predict_at(self, disc, value):
        self.now = max(self.now, value)
        self._predict(disc)

    def _cross(self, disc, how, value):
        """The disc's centre leaves its cell (A12.14): it joins the next, and chooses again."""
        self.now = max(self.now, value)
        axis, step = how // 2, 1 if how % 2 else -1
        self.grid.members[disc.cell].discard(disc.index)
        before = set(self.grid.block(disc.cell))
        coordinates = self._coordinates(disc)
        coordinates[axis] = min(max(coordinates[axis] + step, 0), self.grid.counts[axis] - 1)
        disc.cell = self.grid.index(coordinates)
        self.grid.members[disc.cell].add(disc.index)
        self._predict(disc, [c for c in self.grid.block(disc.cell) if c not in before])

    def _order_undecided(self, disc, kind, other, upper):
        """A12.4: another of the disc's events may come before this one."""
        for lower, _, c_kind, c_other, c_count in disc.candidates:
            if (c_kind, c_other) == (kind, other):
                continue
            if c_kind == PAIR and self.discs[c_other].count != c_count:
                continue  # that partner has changed course: no such meeting now
            if lower <= upper:
                return True
        return False

    def _lose(self, disc, reason):
        """The disc's place is no longer proven: it runs on in binary64 (A12.5).

        Every event chosen while the place was proven goes stale with it, its own and its
        partners' with it: the count moves on, so each is chosen again in binary64 before it is
        taken, and none is taken on a range it no longer has. The caller chooses the disc's
        next event."""
        if not disc.proven:
            return
        disc.x, disc.v = BINARY64.vector(disc.x), BINARY64.vector(disc.v)
        disc.t = disc.t.value
        disc.proven, disc.lost_at, disc.lost_by = False, self.now, reason
        disc.lost_after = disc.collisions
        disc.count += 1  # A12.5: the proven choices are stale, the partners' too
        self.lost[reason] += 1

    def _meet(self, a, b, value, exact, decided):
        """Two discs meet: Tier 4's elastic collision, proven while both places are (A12.3)."""
        if a.proven and b.proven:
            if not decided:  # A12.4: the ranges leave the meeting undecided
                self._lose(a, "an undecided meeting")
                self._lose(b, "an undecided meeting")
                self._predict(a), self._predict(b)
                return
            upper = exact.upper
            if self._order_undecided(a, PAIR, b.index, upper) or self._order_undecided(
                b, PAIR, a.index, upper
            ):  # A12.4: which comes first is undecided
                self._lose(a, "an undecided order")
                self._lose(b, "an undecided order")
        if a.proven != b.proven:
            self._lose(a, "a lost partner")
            self._lose(b, "a lost partner")
        before = (a.v, b.v)
        if a.proven:
            try:
                self._proven_meeting(a, b, exact)
            except IndeterminateError:  # A12.4: the line of centres is lost in the ranges
                self._lose(a, "an undecided meeting")
                self._lose(b, "an undecided meeting")
        if not a.proven:
            self._nominal_meeting(a, b, value)
        a.count += 1
        b.count += 1
        a.collisions += 1
        b.collisions += 1
        self.pair_events += 1
        change = BINARY64.vector(a.v) - BINARY64.vector(before[0])
        self.virial += (a.r + b.r) * a.m * change.dot(change) ** 0.5  # A12.2: σ |J|
        if self.recorder is not None:
            self.recorder("meeting", (a.index, b.index, value, before, (a.v, b.v)))
        self._predict(a)
        self._predict(b)

    def _proven_meeting(self, a, b, moment):
        xa, xb = a.x + a.v * (moment - a.t), b.x + b.v * (moment - b.t)
        if self.restitution is None:
            va, vb = collisions.elastic(a.mass, xa, a.v, b.mass, xb, b.v)  # A12.3
        else:
            va, vb = _bent_outcome(a.mass, xa, a.v, b.mass, xb, b.v, self.restitution)
        a.x, a.v, a.t = xa, va, moment
        b.x, b.v, b.t = xb, vb, moment

    def _nominal_meeting(self, a, b, moment):
        xa = a.x + a.v * (moment - a.t)
        xb = b.x + b.v * (moment - b.t)
        e = 1.0 if self.restitution is None else self.restitution
        va, vb = _bent_outcome(a.m, xa, a.v, b.m, xb, b.v, e)
        a.x, a.v, a.t = xa, va, moment
        b.x, b.v, b.t = xb, vb, moment

    def _at_plane(self, disc, p, value, exact, decided):
        """A disc reaches a plane: it passes through a hole, or is turned back (A12.17)."""
        plane = self.planes[p]
        if plane.lifted:
            self._predict(disc)
            return
        if disc.proven and (
            not decided or self._order_undecided(disc, PLANE, p, exact.upper)
        ):  # A12.4
            self._lose(disc, "an undecided meeting" if not decided else "an undecided order")
        moment = exact if disc.proven else value
        x = disc.x + disc.v * (moment - disc.t)
        across = [BINARY64.number(c) for k, c in enumerate(x) if k != plane.axis]
        side = disc.sides[p]
        if plane.holes and plane.open_at(across) and self._door_opens(plane, disc, side):
            disc.sides[p] = -side
            speed = BINARY64.vector(disc.v)
            plane.passes.append((value, disc.index, side, speed.dot(speed) ** 0.5))
            if not plane.inner:  # A12.34: out through the box's wall, out of the gas
                self._escape(disc)
                return
            self._predict(disc)
            return
        before = BINARY64.vector(disc.v)
        disc.x, disc.t = x, moment
        disc.v = self._turned(disc, plane, side)
        after = BINARY64.vector(disc.v)
        kick = disc.m * abs(after[plane.axis] - before[plane.axis])  # A12.2: |J| on the wall
        times, impulses, places = self.hits[plane.name]
        times.append(value)
        impulses.append(kick)
        places.append(across[0] if len(across) == 1 else tuple(across))
        given = 0.5 * disc.m * (after.dot(after) - before.dot(before))
        self.heat += given
        self.wall_heat[plane.name] += given  # A12.92: the heat each wall gives, apart
        disc.count += 1
        if self.recorder is not None:
            self.recorder("wall", (disc.index, plane.name, value, kick))
        self._predict(disc)

    def _door_opens(self, plane, disc, side):
        if plane.door is None:
            return True
        v = BINARY64.vector(disc.v)
        return plane.door(disc.m, v, side)

    def _turned(self, disc, plane, side):
        """The velocity the plane sends the disc away with (A12.17)."""
        if plane.kind == "specular":
            return mirror(disc.v, plane.axis)  # A12.3: exact
        inward = side  # back toward the side the disc came from: -1 below the plane, +1 above
        if self.uniform is None:  # A12.18: draws come from the simulation's stream
            raise ValueError("a thermal wall needs the simulation's stream of uniform numbers")
        if plane.kind == "thermal":
            parts = walls.thermal_velocity(
                disc.m, plane.temperature, plane.axis, inward, self.axes, self.uniform,
                BOLTZMANN.value,
            )  # fmt: skip
        else:
            speed = BINARY64.vector(disc.v)
            parts = walls.speed_kept_velocity(
                speed.dot(speed) ** 0.5, plane.axis, inward, self.axes, self.uniform
            )
        if disc.proven:
            return Vector(*(Quantity(c, METRE_PER_SECOND) for c in parts))
        return Floats(parts)

    # --- reading the gas ---------------------------------------------------------------------

    def _escape(self, disc):
        """The disc leaves the gas through a hole in the box's wall (A12.34): out of its cell,
        its pending events stale, and none predicted again."""
        disc.escaped = True
        disc.count += 1
        self.grid.members[disc.cell].discard(disc.index)

    def inside(self):
        """The discs still in the box: every disc that has passed out through a hole in the
        box's wall is left out (A12.34)."""
        return [d for d in self.discs if not d.escaped]

    def places(self, t=None):
        """Every disc's nominal place at moment t (now by default), as lists of numbers."""
        t = self.now if t is None else t
        return [list(d.nominal_place(t)) for d in self.discs]

    def velocities(self):
        """Every disc's nominal velocity, as lists of numbers."""
        return [list(BINARY64.vector(d.v)) for d in self.discs]

    def velocities_inside(self):
        """The nominal velocities of the discs still in the box (A12.34)."""
        return [list(BINARY64.vector(d.v)) for d in self.inside()]

    def energy(self):
        """The gas's kinetic energy, Σ ½ m v·v, a quantity with the rounding of its sum and
        the ranges of the proven velocities."""
        total = None
        for d in self.discs:
            v = d.v if d.proven else Vector(*(Quantity(c, METRE_PER_SECOND) for c in d.v))
            term = 0.5 * d.mass * v.dot(v)
            total = term if total is None else total + term
        return total

    def proven_fraction(self):
        """The share of discs whose place is still proven (A12.5)."""
        return sum(1 for d in self.discs if d.proven) / len(self.discs)

    def collisions_per_disc(self):
        """The mean number of meetings each disc has had."""
        return 2.0 * self.pair_events / len(self.discs)

    def reach(self):
        """The box the discs' centres reach, (low, high) as lists of metres: every wall moved
        in by the one radius the gas's discs share (A12.33)."""
        radii = {d.r for d in self.discs}
        if len(radii) != 1:  # A12.33: a reach is the box less one radius
            raise ValueError("a gas's reach is defined for discs of one radius (A12.33)")
        r = radii.pop()
        return [lo + r for lo in self.low], [hi - r for hi in self.high]

    def volume(self):
        """The measure of the centres' box, V = Π (L_k - 2r): an area in a plane, a volume in
        space (A12.33)."""
        low, high = self.reach()
        return math.prod(hi - lo for lo, hi in zip(low, high))

    def wall_size(self, name):
        """The measure of a wall the discs' centres reach, Π over the other axes of (L_k - 2r):
        a length in a plane, an area in space (A12.33)."""
        plane = self.plane(name)
        low, high = self.reach()
        return math.prod(h - lo for k, (lo, h) in enumerate(zip(low, high)) if k != plane.axis)

    def plane(self, name):
        """The wall of this name; KeyError if the gas has none."""
        for plane in self.planes:
            if plane.name == name:
                return plane
        raise KeyError(f"the gas has no wall named {name!r}")

    def pressure(self, name, start, end, windows=32):
        """The pressure on a wall from `start` to `end` (seconds): its impulses over the time and
        over the measure its discs' centres reach, with a block-averaged standard error
        (A12.2, A12.33)."""
        times, impulses, _ = self.hits[self.plane(name).name]
        size = self.wall_size(name)
        return diagnostics.pressure(times, impulses, start, end, size, self.axes, windows)

    def set_arithmetic(self, name):
        """Run on in binary64 from now: every place's proof given up (A12.27)."""
        if name not in ("ranges", "binary64"):  # A12.27
            raise ValueError(f"a gas runs in ranges or binary64, not {name!r} (A12.27)")
        if name == "binary64":
            for disc in self.discs:
                self._lose(disc, "binary64 chosen")
            self.heap.clear()
            for disc in self.discs:
                self._predict(disc)  # A12.5: every event chosen again, in binary64
        self.arithmetic = name

    def reverse(self):
        """Reverse every velocity now: each disc moved to the present and turned back."""
        for d in self.discs:
            t = Quantity(self.now, SECOND) if d.proven else self.now
            d.x = d.x + d.v * (t - d.t)
            d.v, d.t = -d.v, t
            d.count += 1
        self.heap.clear()
        for d in self.discs:
            self._predict(d)

    def add_moving_wall(self, wall):
        """A wall that moves on a path known in advance (moving_wall.MovingWall), from now:
        checked against the gas, then every disc chooses again (A12.94)."""
        wall.check_in(self)
        self.bodies.append(wall)
        for d in self.discs:
            d.count += 1
        self.heap.clear()
        for d in self.discs:
            self._predict(d)

    def lift(self, name):
        """Take a wall away now: discs fly through where it stood."""
        plane = self.plane(name)
        plane.lifted, plane.lifted_at = True, self.now
        for d in self.discs:
            d.count += 1
        self.heap.clear()
        for d in self.discs:
            self._predict(d)

    def push(self, disc, impulse):
        """Give one disc an impulse J now: its velocity changes by J / m at once, its place
        is kept, and it chooses its next event again. A train of such impulses, J = F Δ at
        the middle of each step Δ, is a steady force F on the disc (A12.101). The work each
        push does, ½ m (v'² − v²), is added to `pushed`, so the energy's books still close."""
        checked_vector(impulse, NEWTON_SECOND, "an impulse")
        if impulse.axes != self.axes:  # A12.101: an impulse on the gas's own axes
            raise ValueError(f"an impulse in {impulse.axes} axes on a gas in {self.axes}")
        if disc.escaped:  # A12.34, A12.101: a disc out of the box is pushed no more
            raise ValueError(f"disc {disc.index} has left the gas through a hole (A12.101)")
        if disc.proven:
            now = Quantity(self.now, SECOND)
            change = (1.0 / disc.mass) * impulse  # A12.101: Δv = J / m, with its ranges
        else:
            now = self.now
            change = (1.0 / disc.m) * BINARY64.vector(impulse)  # A12.101: Δv = J / m
        before = sum(c * c for c in BINARY64.vector(disc.v))
        disc.x = disc.x + disc.v * (now - disc.t)
        disc.v, disc.t = disc.v + change, now
        after = sum(c * c for c in BINARY64.vector(disc.v))
        self.pushed += 0.5 * disc.m * (after - before)  # A12.101: the push's work, counted
        disc.count += 1  # its pending events stale; its partners' choose again (A12.101)
        self._predict(disc)


def _bent_outcome(m1, x1, v1, m2, x2, v2, e):
    """Two discs' velocities after meeting with restitution e, along their line of centres.

        v1' = v1 - (1 + e) m2 / (m1 + m2) ((v1 - v2) · d / d · d) d,  d = x1 - x2

    e = 1 is Tier 4's elastic formula; e above 1 is a universe bent (A12.32).
    """
    d = x1 - x2
    along = (v1 - v2).dot(d) / d.dot(d)
    share = along * d
    total = m1 + m2
    return v1 - ((1.0 + e) * m2 / total) * share, v2 + ((1.0 + e) * m1 / total) * share
