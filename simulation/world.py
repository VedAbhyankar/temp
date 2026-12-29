"""The World: bodies whose forces depend on where they all are, stepped together (A5.5, A5.6).

Moved from the Tier 5 integrators module by Phase R stage 1 (docs/project/plans/architecture.md,
decision 7); the law it steps under, Law and its makers, stay in physics/gravitation/laws.py.
Derivation: docs/notes/tier_notes/tier5.md, "Three integrators" and "The World's error, derived".
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    require,
)
from mathematics.geometry.vector import Vector
from physics.energy import energy
from mathematics.analysis import sensitivity
from physics.gravitation.laws import (
    _signs,
    _slopes_and_pulls,
    _sum,
    pull_rate,
    stand_in,
    unproven_orbit,
)
from physics.gravitation import laws as laws_module


class World:
    """Bodies stepped together under one law by one integrator (A5.5).

    bodies: each with a mass, a place x and a velocity v, all with ranges.
    law: a Law. method: a name in METHODS.
    """

    def __init__(self, bodies, law, method, seed=True):
        """A World of `bodies` under `law`, begun at the bodies as they are.

        seed: whether the start's ranges are seeded as inputs of the sensitivity (A5.23), or
        held in its enclosure (sensitivity.Sensitivity, seed=False), at every restart.
        """
        if method not in laws_module.METHODS:
            raise ValueError(f"an integrator is one of {sorted(laws_module.METHODS)}, not {method!r}")
        self.bodies, self.law, self.method, self.seed = list(bodies), law, method, seed
        self.restart()

    def restart(self):
        """Begin the error again from the bodies as they are now (A5.6, A5.23, A5.32).

        The nominal run and its shadows at half, a quarter and an eighth of the step start
        from the middles, and the ranges become the sensitivity's start. The estimate is
        trusted again: steps counts from here; remainder_share and turn are the latest step's
        readings, worst_remainder_share and worst_turn the largest since (None under a uniform
        field, where the truncation is proven); turn_passed is the latest step's own flag, its
        turn at or past TURN_LIMIT or its orbit outside the proof (unproven, the reason), and
        steps_past_turn counts the steps so flagged; estimate_left is the first step whose turn
        reached TURN_LIMIT, or whose orbit left the proof's, or whose share passed
        REMAINDER_SHARE, or None, and left_by names
        which ("turn" or "remainder").
        """
        self._main = ([b.x.nominal() for b in self.bodies], [b.v.nominal() for b in self.bodies])
        self._shadow = self._quarter = self._eighth = self._main
        self.steps, self.remainder_share, self.worst_remainder_share = 0, None, None
        self.turn = self.worst_turn = self.turn_passed = self.unproven = None
        self.steps_past_turn = 0
        self.estimate_left = self.left_by = None
        starts = [c for b in self.bodies for c in b.x] + [c for b in self.bodies for c in b.v]
        self.sensitivity = sensitivity.Sensitivity(starts, self.seed)

    estimates = True  # False: the nominal run alone, no declared error (a figure, A5.6 not stated)

    def masses(self):
        """The bodies' masses, in their order."""
        return [b.mass for b in self.bodies]

    def accelerations(self):
        """The accelerations at the bodies' places, ranges included."""
        return self.law.accelerations(self.masses(), [b.x for b in self.bodies])

    def applied_accelerations(self):
        """The accelerations the next step applies (A5.6).

        Where they depend on position, they are taken at the nominal places, so their
        ranges are their inputs' alone.
        """
        if self.law.uniform:
            return self.accelerations()
        return self.law.accelerations(self.masses(), [b.x.nominal() for b in self.bodies])

    def mechanical_energy(self):
        """Kinetic plus potential, read after a step, and nothing uses it (A3.5)."""
        kinetic = _sum(energy.kinetic(b.mass, b.v, _signs(b)) for b in self.bodies)  # A2.2
        return kinetic + self.law.potential_energy(self.masses(), [b.x for b in self.bodies])

    def nominal_mechanical_energy(self):
        """The mechanical energy of the nominal run, without the ranges.

        It shows the integrator's drift where the declared error is too wide to decide it.
        """
        masses = self.masses()
        xs, vs = [b.x.nominal() for b in self.bodies], [b.v.nominal() for b in self.bodies]
        kinetic = _sum(
            energy.kinetic(m, v, _signs(b)) for m, v, b in zip(masses, vs, self.bodies)
        )  # A2.2, as each body's universe has it
        return kinetic + self.law.potential_energy(masses, xs)

    def step(self, dt):
        """Take one step, then widen the ranges by its declared error (A5.6, A5.23 to A5.25)."""
        require(dt, SECOND, "a time step dt")
        if dt.lower <= 0.0:
            raise ValueError(f"time only steps forward: dt must be surely positive, not {dt!r}")
        x0, v0 = [b.x for b in self.bodies], [b.v for b in self.bodies]
        if self.law.uniform:  # the forces are the same wherever the bodies are
            x1, v1, _ = self._advance(x0, v0, dt)
            x_error, v_error = self._proven_truncation(x0, dt)
        elif self.estimates:
            x1, v1, x_error, v_error = self._estimated_step(dt)
        else:
            self._nominal_values_step(dt)
            return
        self.steps += 1
        if self.turn is not None:
            # A5.32: allowed only strictly under the limit, on an orbit the bound is proven on
            self.turn_passed = self.turn >= laws_module.TURN_LIMIT or self.unproven is not None
            self.steps_past_turn += self.turn_passed
        if self.estimate_left is None and self.remainder_share is not None:
            if self.turn_passed:  # A5.32: the step reaches past the expansion's radius
                self.estimate_left, self.left_by = self.steps, "turn"
            elif self.remainder_share > laws_module.REMAINDER_SHARE:  # A5.6: the terms stopped shrinking
                self.estimate_left, self.left_by = self.steps, "remainder"
        for body, x, v, ex, ev in zip(self.bodies, x1, v1, x_error, v_error):
            body.x = x.widened_by(ex)
            body.v = v.widened_by(ev)

    def _nominal_values_step(self, dt):
        """One step of the nominal run alone: the bodies take its values, with no error declared. For a figure drawn
        from nominal values (the phase diagram), which states no range; the values are the estimated step's own."""
        middles = {id(q): Quantity(q.value, q.dimension) for q in self.seeded(dt)}
        x1, v1, _ = self._advance(*self._main, middles.get(id(dt), dt), middles)
        self._main = ([p.nominal() for p in x1], [w.nominal() for w in v1])
        self.steps += 1
        for body, x, v in zip(self.bodies, *self._main):
            body.x, body.v = x, v

    def seeded(self, dt=None):
        """The inputs this World seeds, each once (A5.23, A5.25).

        The law's parameters, the masses and dt, where the range is wide enough
        (sensitivity.significant). Every other range rides in each step's rounding.
        """
        found = {}
        for number in [*self.law.parameters(), *self.masses(), *([] if dt is None else [dt])]:
            if sensitivity.significant(number):  # A5.23
                found.setdefault(id(number), number)
        return list(found.values())

    def _estimated_step(self, dt):
        """(places, velocities, place errors, velocity errors) after a step whose forces
        depend on position (A5.6, A5.23 to A5.25).

        The nominal run takes one step, its shadows two half steps, four quarter steps
        and eight eighth steps, seeded inputs at their middles. The eighth's run is read by
        the trust check alone (_remainder_share, A5.6), and the step's turn is read at the
        nominal run's start (pull_rate, A5.32).
        """
        seeded = self.seeded(dt)
        middles = {id(q): Quantity(q.value, q.dimension) for q in seeded}
        h = middles.get(id(dt), dt)
        # the slopes and pulls at the start are read once, for both readings of the turn (A5.32)
        known = _slopes_and_pulls(self.law, self.masses(), self._main[0], middles)
        self.turn = h.value * pull_rate(self.law, self.masses(), *self._main, middles, known=known)
        self.unproven = unproven_orbit(
            self.law, self.masses(), *self._main, middles, known=known
        )  # A5.32
        self.worst_turn = max(self.worst_turn or 0.0, self.turn)
        nominal = self._nominal_step(h, dt, middles)
        self.sensitivity.step(self.method, self.law, self.masses(), nominal, seeded)
        self._shadow = self._substeps(self._shadow, h, 2, middles)
        self._quarter = self._substeps(self._quarter, h, 4, middles)
        self._eighth = self._substeps(self._eighth, h, 8, middles)
        self.remainder_share = self._remainder_share()
        self.worst_remainder_share = max(self.worst_remainder_share or 0.0, self.remainder_share)
        x1, v1 = self._main
        return x1, v1, *self._declared(self._main, self._shadow, self._quarter)

    def _substeps(self, state, h, n, middles):
        """A shadow's (places, velocities) after n steps of h / n, stored at their middles."""
        xs, vs = state
        a = None
        for _ in range(n):
            xs, vs, made = self._advance(xs, vs, h * (1.0 / n), middles, a)
            a = made.get(1)  # Verlet's pull at the new places begins its next step
        return [p.nominal() for p in xs], [w.nominal() for w in vs]

    def _nominal_step(self, h, dt, middles):
        """Step the nominal run, in interval arithmetic, and return its sensitivity.Nominal.

        The result's ranges hold the step's rounding and every range too small to seed
        (A5.25). Its middles are the new state.
        """
        x, v = self._main
        x1, v1, a = self._advance(x, v, h, middles)
        self._main = ([p.nominal() for p in x1], [w.nominal() for w in v1])
        rounding = [c.radius for p in x1 for c in p] + [c.radius for w in v1 for c in w]
        if self.method == "velocity verlet":  # the drift moves by the half step's velocity
            drift = [w + c * (0.5 * h) for w, c in zip(v, a[0])]
        else:
            drift = v if self.method == "explicit euler" else v1
        return sensitivity.Nominal(h.value, dt, (x, self._main[0]), a, drift, rounding)

    def _declared(self, run, half, quarter):
        """Each body's declared error on its place and velocity (A5.6, A5.23 to A5.25).

        run, half, quarter: (places, velocities) stepped at h, h/2 and h/4; a, b and c a
        body's place, or velocity, in each. With (p, q) the integrator's EXPANSION,
        Richardson's table gives

            T1(h)   = b + (b - a) / (2^p - 1)                    C h^p taken out
            T1(h/2) = c + (c - b) / (2^p - 1)
            T2      = T1(h/2) + (T1(h/2) - T1(h)) / (2^q - 1)    D h^q taken out

            error = |a - T2| on each axis + |T1(h) - T2| on every axis + the sensitivity's

        a - T2 is the run's error to the next power of h; T1(h) - T2 is the D h^q term,
        and its length, on every axis, is the margin for what the table leaves out, whose
        direction is unknown. Derivation: docs/notes/tier_notes/tier5.md, "What each step
        leaves out".
        """
        p, q = laws_module.EXPANSION[self.method]
        low, high = 1.0 / (2**p - 1), 1.0 / (2**q - 1)
        bound = self.sensitivity.declared()
        d, nd = run[0][0].axes, len(run[0]) * run[0][0].axes
        every_axis = Vector(*(Quantity(1.0, DIMENSIONLESS) for _ in range(d)))
        x_error, v_error = [], []
        for i in range(len(run[0])):
            beside_x = Vector(*(Quantity(bound[i * d + k], METRE) for k in range(d)))
            beside_v = Vector(
                *(Quantity(bound[nd + i * d + k], METRE_PER_SECOND) for k in range(d))
            )
            for j, (errors, beside) in enumerate(((x_error, beside_x), (v_error, beside_v))):
                a, b, c = run[j][i], half[j][i], quarter[j][i]
                first, first_half = b + (b - a) * low, c + (c - b) * low
                second = first_half + (first_half - first) * high
                margin = (first - second).magnitude()  # A5.6: the rest, its direction unknown
                errors.append((a - second).axis_sizes() + every_axis * margin + beside)
        return x_error, v_error

    def _remainder_share(self):
        """The largest share, over the bodies' places and velocities, of the margin that the
        remainder the table's third column estimates takes up (A5.6).

        With a, b, c and d a body's place, or velocity, stepped at h, h/2, h/4 and h/8, and p, q and r its
        EXPANSION and THIRD: T1 on each pair and T2 on each pair of T1s, as _declared takes
        them, and

            T3 = T2(h/2) + (T2(h/2) - T2(h)) / (2^r - 1)      E h^r taken out
            share = |T2(h) - T3| / |T1(h) - T2(h)|

        T2(h) - T3 estimates T2(h) - x, the remainder the declared margin |T1(h) - T2(h)| is to
        cover. A share above REMAINDER_SHARE says the expansion in powers of h has stopped
        shrinking term by term, and the range may miss. Velocities are read by the same rule:
        their ranges escape first on the ellipses. A third column within ROUNDING_SHARE of
        the vector's length is rounding and is not read.
        """
        p, q = laws_module.EXPANSION[self.method]
        low, mid, high = 1.0 / (2**p - 1), 1.0 / (2**q - 1), 1.0 / (2 ** laws_module.THIRD[self.method] - 1)
        worst = 0.0
        runs = [(self._main[j], self._shadow[j], self._quarter[j], self._eighth[j]) for j in (0, 1)]
        for a, b, c, d in [body for run in runs for body in zip(*run)]:
            first = [b + (b - a) * low, c + (c - b) * low, d + (d - c) * low]
            second = [first[k + 1] + (first[k + 1] - first[k]) * mid for k in (0, 1)]
            third = second[1] + (second[1] - second[0]) * high
            remainder = (second[0] - third).magnitude().value
            if remainder <= laws_module.ROUNDING_SHARE * a.magnitude().value:  # A5.6: the runs' rounding alone
                continue
            margin = (first[0] - second[0]).magnitude().value
            worst = max(worst, remainder / margin if margin > 0.0 else float("inf"))
        return worst

    def _advance(self, x, v, dt, given=None, a=None):
        """(places, velocities, accelerations) after one step of the integrator (A5.5).

            explicit Euler:    x' = x + v dt,                  v' = v + a dt
            symplectic Euler:  v' = v + a dt,                  x' = x + v' dt
            velocity Verlet:   x' = x + v dt + a dt^2 / 2,     v' = v + (a + a') dt / 2

        a' is the acceleration at the new places.
        given: stand-ins for numbers (A5.23).
        a: the accelerations at x, where they are known.
        accelerations: {0: at x} and, for velocity Verlet, {1: at the new places}.
        """
        law = self.law
        masses = [stand_in(m, given) for m in self.masses()]
        a = law.accelerations(masses, x, given) if a is None else a
        if self.method == "explicit euler":
            return [p + w * dt for p, w in zip(x, v)], [w + c * dt for w, c in zip(v, a)], {0: a}
        if self.method == "symplectic euler":
            v1 = [w + c * dt for w, c in zip(v, a)]
            return [p + w * dt for p, w in zip(x, v1)], v1, {0: a}
        x1 = [p + w * dt + c * (0.5 * dt * dt) for p, w, c in zip(x, v, a)]
        a1 = law.accelerations(masses, x1, given)
        return x1, [w + (c + c1) * (0.5 * dt) for w, c, c1 in zip(v, a, a1)], {0: a, 1: a1}

    def _proven_truncation(self, x, dt):
        """What the step leaves out under a uniform field, known exactly (A5.6)."""
        a = self.law.accelerations(self.masses(), x)
        if self.method == "velocity verlet":  # exact under a constant acceleration
            x_error = [Vector.zero(c.axes, METRE) for c in a]
        else:  # either Euler misses (or adds) 1/2 |a_i| dt^2 on each axis of the position
            x_error = [0.5 * c.axis_sizes() * dt * dt for c in a]
        return x_error, [Vector.zero(c.axes, METRE_PER_SECOND) for c in a]


__all__ = ["World"]
