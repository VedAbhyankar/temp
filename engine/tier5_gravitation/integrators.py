"""Bodies whose forces depend on where they all are, stepped by a real
integrator (A5.5, A5.6).

A World holds bodies (Tier 2's particles, for their position, velocity and
mass) and a law that gives every body's acceleration from all their positions
at once: a uniform field, fixed masses pulling, or the bodies' own mutual
gravitation. It steps them all together by one of three integrators:

- "explicit euler", Tier 0's: x += v dt, then v += a dt. Kept as the known-bad
  baseline: in an orbit its energy climbs every turn.
- "symplectic euler": v += a dt, then x += v dt, the new velocity. Its energy
  in an orbit oscillates and does not drift.
- "velocity verlet": x += v dt + a dt^2 / 2, then a' from the new positions,
  v += (a + a') dt / 2. Second order, and exact under a constant acceleration.

Each step is worked out in the engine's interval arithmetic, so every range
holds every value its inputs allow, rounding counted. The truncation, what the
integrator leaves out of the true motion, is then added to the ranges (A5.6):
proven where the acceleration is constant through the step (a uniform field:
1/2 |a| dt^2 on the position for either Euler, nothing for Verlet); estimated
from a shadow run where it depends on position. There the World carries a shadow of
the same bodies, stepped from the same start at half the step, and declares
the gap between the two runs, scaled by Richardson's 2^p / (2^p - 1) for an
integrator of order p: the global error of the full-step run, its compounding
through the forces included. A proven bound would need boxes carried through
the forces, and a box around an orbit grows by e^(2 pi) a turn.

Where the forces depend on position the World steps one run, from the nominal
values, and adds beside the truncation how far the run the inputs' true values
make can be from it (sensitivity.py): the start's ranges and the ranges of G,
of each mass and of each field's parameters, carried by their first-order
sensitivities (A5.23); the second-order terms, bounded by the slopes' spread
over every place the true run can be in (A5.24); and the run's own rounding,
carried forward through the same sensitivity (A5.25). Energy is read after the
steps, and no step uses it.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    require,
)
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.closed_form import checked_vector
from engine.tier3_energy import energy
from engine.tier5_gravitation import gravity, sensitivity
from engine.tier5_gravitation.units import G

METHODS = {"explicit euler": 1, "symplectic euler": 1, "velocity verlet": 2}  # name: order


class Law:
    """What pulls the bodies: their accelerations from all their positions, the
    potential energy of those positions, and whether the accelerations depend
    on the positions at all.

    accelerations(masses, positions, given=None): `given`, {id(number): stand-in},
    replaces each of the law's parameters it names, a dual number a World seeds to
    carry the motion's slope along it (A5.23). parameters(): the measured numbers
    the accelerations are made of now (G, a planet's G M, a field's g, a named
    force), each a candidate for a seed; a number left out is carried in each
    step's interval radius (A5.25)."""

    def __init__(self, accelerations, potential_energy, uniform, parameters=None):
        self.accelerations, self.potential_energy, self.uniform = (
            accelerations,
            potential_energy,
            uniform,
        )
        self.parameters = parameters or list


def uniform_field(field):
    """A uniform acceleration field g: every body's acceleration g, wherever it
    is; its potential energy -m g . x, zero at the origin, which is +m g h at a
    height h when g points down (A5.21 derives it from Newton's law)."""

    def accelerations(masses, positions, given=None):
        g = stand_in(field, given)
        return [g for _ in positions]

    def potential_energy(masses, positions):
        origin = Vector.zero(field.axes, METRE)
        return _sum(energy.potential(m, field, x, origin) for m, x in zip(masses, positions))

    return Law(accelerations, potential_energy, uniform=True,
               parameters=lambda: list(field.components))  # fmt: skip


def fixed_masses(sources):
    """Masses that pull and stay fixed: [(mass, position)]."""

    def accelerations(masses, positions, given=None):
        constant = stand_in(G, given)
        pulling = [(stand_in(m, given), stand_in(at, given)) for m, at in sources]
        return [
            _sum(gravity.acceleration(m, at, x, constant) for m, at in pulling) for x in positions
        ]

    def potential_energy(masses, positions):
        return _sum(
            gravity.potential_energy(m, x, big, at)
            for m, x in zip(masses, positions)
            for big, at in sources
        )

    def parameters():
        return [G] + [m for m, _ in sources] + [c for _, at in sources for c in at]

    return Law(accelerations, potential_energy, uniform=False, parameters=parameters)


def mutual_gravitation():
    """The bodies pull one another, each pair equal and opposite (A5.3), each from
    where the others are at that moment (A5.1)."""

    def accelerations(masses, positions, given=None):
        constant = stand_in(G, given)
        return [
            _sum(
                gravity.acceleration(masses[j], positions[j], x, constant)
                for j in range(len(positions))
                if j != i
            )
            for i, x in enumerate(positions)
        ]

    def potential_energy(masses, positions):
        n = len(positions)
        return _sum(
            gravity.potential_energy(masses[i], positions[i], masses[j], positions[j])
            for i in range(n)
            for j in range(i + 1, n)
        )

    return Law(accelerations, potential_energy, uniform=False, parameters=lambda: [G])


def stand_in(value, given):
    """`value`, a quantity or a vector, with each number `given` names, {id(number):
    stand-in}, replaced by its stand-in (A5.23); `value` itself where none is named."""
    if not given:
        return value
    if isinstance(value, Vector):
        if not any(id(c) in given for c in value.components):
            return value
        return Vector(*(given.get(id(c), c) for c in value.components))
    return given.get(id(value), value)


class World:
    """Bodies stepped together under one law by one integrator (A5.5)."""

    def __init__(self, bodies, law, method):
        if method not in METHODS:
            raise ValueError(f"an integrator is one of {sorted(METHODS)}, not {method!r}")
        self.bodies, self.law, self.method = list(bodies), law, method
        self.restart()

    def restart(self):
        """Begin the error again from the bodies as they are now: the nominal run and
        its half-step shadow start together from their nominal values, and each body's
        range becomes the start's range, carried forward by the sensitivity (A5.6,
        A5.23)."""
        self._main = [(b.x.nominal(), b.v.nominal()) for b in self.bodies]
        self._shadow = list(self._main)
        radii = [c.radius for b in self.bodies for c in b.x] + [
            c.radius for b in self.bodies for c in b.v
        ]
        self.sensitivity = sensitivity.Sensitivity(radii)
        self._slopes = None  # (the places, the law, the seeds' ids, the slopes there)

    def masses(self):
        return [b.mass for b in self.bodies]

    def accelerations(self):
        return self.law.accelerations(self.masses(), [b.x for b in self.bodies])

    def applied_accelerations(self):
        """The accelerations the next step applies. Where they depend on position,
        the integrator takes them at the bodies' nominal places, the run it makes
        (A5.6): their ranges are rounding alone, and a body near another is
        still pulled by a decided amount."""
        if self.law.uniform:
            return self.accelerations()
        return self.law.accelerations(self.masses(), [b.x.nominal() for b in self.bodies])

    def mechanical_energy(self):
        """Kinetic plus potential, read after a step, and nothing uses it (A3.5)."""
        kinetic = _sum(energy.kinetic(b.mass, b.v) for b in self.bodies)
        return kinetic + self.law.potential_energy(self.masses(), [b.x for b in self.bodies])

    def nominal_mechanical_energy(self):
        """The mechanical energy of the bodies' nominal values, without their
        ranges: the energy of the run the integrator itself makes, which shows
        its drift even where the declared error has grown too wide to decide
        the energy within its range."""
        masses = self.masses()
        xs, vs = [b.x.nominal() for b in self.bodies], [b.v.nominal() for b in self.bodies]
        kinetic = _sum(energy.kinetic(m, v) for m, v in zip(masses, vs))
        return kinetic + self.law.potential_energy(masses, xs)

    def step(self, dt):
        """One step of the integrator, then its truncation in the ranges (A5.6) and,
        where the forces depend on position, its inputs' ranges and its own rounding
        (A5.23 to A5.25)."""
        require(dt, SECOND, "a time step dt")
        if dt.lower <= 0.0:
            raise ValueError(f"time only steps forward: dt must be surely positive, not {dt!r}")
        x0, v0 = [b.x for b in self.bodies], [b.v for b in self.bodies]
        if self.law.uniform:  # the forces are the same wherever the bodies are
            x1, v1, _ = self._advance(x0, v0, dt)
            x_error, v_error = self._proven_truncation(x0, dt)
        else:
            x1, v1, x_error, v_error = self._estimated_step(dt)
        for body, x, v, ex, ev in zip(self.bodies, x1, v1, x_error, v_error):
            body.x = x.widened_by(ex)
            body.v = v.widened_by(ev)

    def seeded(self):
        """The numbers this World seeds (A5.23): the law's parameters and the masses
        whose range is wide enough to seed (sensitivity.significant), each once, in
        the order found. Every other range is carried in each step's interval radius
        (A5.25)."""
        found = {}
        for number in list(self.law.parameters()) + self.masses():
            if sensitivity.significant(number):
                found.setdefault(id(number), number)
        return list(found.values())

    def _estimated_step(self, dt):
        """Position-dependent forces. The nominal run takes one step from its point
        state, in interval arithmetic, each seeded parameter at its nominal value:
        the result's radius is the step's rounding and every range too small to seed
        (A5.25). Its shadow takes two half steps; the gap between them, times
        2^p / (2^p - 1), is the full-step run's estimated global error, its truncation
        (A5.6). The sensitivity then carries the start's ranges and the seeded
        parameters' to first order (A5.23), the second-order terms (A5.24) and the
        rounding (A5.25). Each body's range is the nominal run's place, widened axis by
        axis by the truncation, the first order and the bound on the rest."""
        seeded = self.seeded()
        nominal = {id(q): Quantity(q.value, q.dimension) for q in seeded}
        x, v = [state[0] for state in self._main], [state[1] for state in self._main]
        x1, v1, _ = self._advance(x, v, dt, nominal)
        xs, vs = [state[0] for state in self._shadow], [state[1] for state in self._shadow]
        half = dt * 0.5
        xs, vs, a_mid = self._advance(xs, vs, half, nominal)
        xs, vs, _ = self._advance(xs, vs, half, nominal, a_mid)
        rho = [c.radius for p in x1 for c in p] + [c.radius for w in v1 for c in w]
        self._main = [(p.nominal(), w.nominal()) for p, w in zip(x1, v1)]
        self._sensitivity_step(dt.value, x, [p for p, _ in self._main], rho, seeded)
        self._shadow = [(p.nominal(), w.nominal()) for p, w in zip(xs, vs)]
        factor = 2 ** METHODS[self.method] / (2 ** METHODS[self.method] - 1.0)
        carried = self.sensitivity.declared()
        d = x[0].axes
        nd = len(x) * d
        x_error, v_error = [], []
        for i, ((full_x, full_v), halves_x, halves_v) in enumerate(zip(self._main, xs, vs)):
            beside_x = Vector(*(Quantity(carried[i * d + k], METRE) for k in range(d)))
            beside_v = Vector(
                *(Quantity(carried[nd + i * d + k], METRE_PER_SECOND) for k in range(d))
            )
            x_error.append((full_x - halves_x.nominal()).axis_sizes() * factor + beside_x)
            v_error.append((full_v - halves_v.nominal()).axis_sizes() * factor + beside_v)
        return [p for p, _ in self._main], [w for _, w in self._main], x_error, v_error

    def _sensitivity_step(self, h, x, x1, rho, seeded):
        """The sensitivity's step for the integrator chosen (A5.23 to A5.25), its slopes
        taken by dual numbers over the box of places the true run can be in. Velocity
        Verlet needs them at the step's two ends; those at its end are kept for the
        next step's start, while the law, the places and the seeds stay the same."""
        carried, masses = self.sensitivity, self.masses()
        keys = [id(q) for q in seeded]
        cached = self._slopes
        if (
            cached
            and cached[1] is self.law
            and cached[2] == keys
            and all(p is q for p, q in zip(cached[0], x))
        ):
            start = cached[3]
        else:
            carried.box = carried.place_box()
            start = sensitivity.slopes(self.law, masses, x, carried.box, seeded)
        if self.method == "velocity verlet":

            def end(box):
                return sensitivity.slopes(self.law, masses, x1, box, seeded)

            finish = carried.verlet(h, start, end, rho, seeded)
            self._slopes = (x1, self.law, keys, finish)
        elif self.method == "symplectic euler":
            carried.symplectic(h, start, rho, seeded)
        else:
            carried.euler(h, start, rho, seeded)

    def _advance(self, x, v, dt, given=None, a=None):
        """One step of the integrator chosen (A5.5), each number `given` names replaced
        by its stand-in (A5.23); `a`, the accelerations at x where they are known.
        Returns the new places, the new velocities, and the accelerations at the new
        places where the step found them (velocity Verlet), else None."""
        law = self.law
        masses = [stand_in(m, given) for m in self.masses()]
        a = law.accelerations(masses, x, given) if a is None else a
        if self.method == "explicit euler":
            return [p + w * dt for p, w in zip(x, v)], [w + c * dt for w, c in zip(v, a)], None
        if self.method == "symplectic euler":
            v1 = [w + c * dt for w, c in zip(v, a)]
            return [p + w * dt for p, w in zip(x, v1)], v1, None
        x1 = [p + w * dt + c * (0.5 * dt * dt) for p, w, c in zip(x, v, a)]
        a1 = law.accelerations(masses, x1, given)
        return x1, [w + (c + c1) * (0.5 * dt) for w, c, c1 in zip(v, a, a1)], a1

    def _proven_truncation(self, x, dt):
        """A uniform field: the acceleration is constant through the step, and
        what each integrator leaves out is known exactly (A5.6)."""
        a = self.law.accelerations(self.masses(), x)
        if self.method == "velocity verlet":  # exact under a constant acceleration
            x_error = [Vector.zero(c.axes, METRE) for c in a]
        else:  # either Euler misses (or adds) 1/2 |a_i| dt^2 on each axis of the position
            x_error = [0.5 * c.axis_sizes() * dt * dt for c in a]
        return x_error, [Vector.zero(c.axes, METRE_PER_SECOND) for c in a]


def _sum(terms):
    total = None
    for term in terms:
        total = term if total is None else total + term
    return total


__all__ = ["World", "Law", "METHODS", "checked_vector"]
