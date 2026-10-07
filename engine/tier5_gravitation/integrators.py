"""Bodies whose forces depend on where they all are, stepped together (A5.5, A5.6).

A World holds bodies and a Law that gives every acceleration from all their places at
once. It steps them by explicit Euler, symplectic Euler or velocity Verlet, and declares
each step's error in the ranges:

- the truncation, proven under a uniform field and estimated from a half-step run elsewhere;
- how far the true inputs' run can be from the nominal run (sensitivity.py, A5.23 to A5.25).

Energy is read after the steps, and no step uses it.

Derivation: docs/tier_notes/tier5.md, "Three integrators" and "The World's error,
derived".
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

# name: order p, the power of dt in which the error at a fixed time shrinks (halving dt cuts
# it 2^p times; one step's own error goes as dt^(p + 1))
METHODS = {"explicit euler": 1, "symplectic euler": 1, "velocity verlet": 2}


class Law:
    """What pulls the bodies: their accelerations and potential energy from their positions.

    uniform: the accelerations do not depend on the positions.
    accelerations(masses, positions, given): given, {id(number): stand-in}, replaces the
    parameters it names, such as a dual a World seeds (A5.23).
    parameters(): the measured numbers the accelerations are made of, each a candidate
    seed; a number left out is carried in each step's radius (A5.25).
    """

    def __init__(self, accelerations, potential_energy, uniform, parameters=None):
        """The functions and the flag the class describes, held as attributes."""
        self.accelerations, self.potential_energy, self.uniform = (
            accelerations,
            potential_energy,
            uniform,
        )
        self.parameters = parameters or list


def uniform_field(field):
    """The Law of a uniform acceleration field `field`: every body's acceleration g (A5.21).

    U = -m g . x,   zero at the origin
    """

    def accelerations(masses, positions, given=None):
        g = stand_in(field, given)
        return [g for _ in positions]

    def potential_energy(masses, positions):
        origin = Vector.zero(field.axes, METRE)
        return _sum(energy.potential(m, field, x, origin) for m, x in zip(masses, positions))

    return Law(accelerations, potential_energy, uniform=True,
               parameters=lambda: list(field.components))  # fmt: skip


def fixed_masses(sources):
    """The Law of fixed masses that pull the bodies and are pulled by none: [(mass, position)].

    a = sum over the sources of -G M d / |d|^3, d = x - the source's place (A5.3). The bodies
    pull no one, so the sources feel no reaction.
    """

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
    """The Law of bodies that pull one another, each pair equal and opposite (A5.3).

    The acceleration of body i is the sum over the others of -G m_j d / |d|^3, d = x_i - x_j,
    each taken from where the others are at that moment (A5.1). The potential energy sums -G m_i m_j / r over
    every pair once.
    """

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
    """`value`, a quantity or a vector, with each number `given` names replaced (A5.23).

    given: {id(number): stand-in}.
    """
    if not given:
        return value
    if isinstance(value, Vector):
        if not any(id(c) in given for c in value.components):
            return value
        return Vector(*(given.get(id(c), c) for c in value.components))
    return given.get(id(value), value)


class World:
    """Bodies stepped together under one law by one integrator (A5.5).

    bodies: each with a mass, a place x and a velocity v, all with ranges.
    law: a Law. method: a name in METHODS.
    """

    def __init__(self, bodies, law, method):
        """A World of `bodies` under `law`, begun at the bodies as they are."""
        if method not in METHODS:
            raise ValueError(f"an integrator is one of {sorted(METHODS)}, not {method!r}")
        self.bodies, self.law, self.method = list(bodies), law, method
        self.restart()

    def restart(self):
        """Begin the error again from the bodies as they are now (A5.6, A5.23).

        The nominal run and its half-step shadow start from the middles, and the ranges
        become the sensitivity's start.
        """
        self._main = ([b.x.nominal() for b in self.bodies], [b.v.nominal() for b in self.bodies])
        self._shadow = self._main
        starts = [c for b in self.bodies for c in b.x] + [c for b in self.bodies for c in b.v]
        self.sensitivity = sensitivity.Sensitivity(starts)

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
        kinetic = _sum(energy.kinetic(b.mass, b.v) for b in self.bodies)
        return kinetic + self.law.potential_energy(self.masses(), [b.x for b in self.bodies])

    def nominal_mechanical_energy(self):
        """The mechanical energy of the nominal run, without the ranges.

        It shows the integrator's drift where the declared error is too wide to decide it.
        """
        masses = self.masses()
        xs, vs = [b.x.nominal() for b in self.bodies], [b.v.nominal() for b in self.bodies]
        kinetic = _sum(energy.kinetic(m, v) for m, v in zip(masses, vs))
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
        else:
            x1, v1, x_error, v_error = self._estimated_step(dt)
        for body, x, v, ex, ev in zip(self.bodies, x1, v1, x_error, v_error):
            body.x = x.widened_by(ex)
            body.v = v.widened_by(ev)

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

        The nominal run takes one step and its shadow two half steps, seeded inputs at
        their middles.
        """
        seeded = self.seeded(dt)
        middles = {id(q): Quantity(q.value, q.dimension) for q in seeded}
        h = middles.get(id(dt), dt)
        nominal = self._nominal_step(h, dt, middles)
        self.sensitivity.step(self.method, self.law, self.masses(), nominal, seeded)
        xs, vs = self._shadow
        xs, vs, a = self._advance(xs, vs, h * 0.5, middles)
        xs, vs, _ = self._advance(xs, vs, h * 0.5, middles, a.get(1))
        self._shadow = ([p.nominal() for p in xs], [w.nominal() for w in vs])
        x1, v1 = self._main
        return x1, v1, *self._declared(x1, v1, xs, vs)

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

    def _declared(self, x1, v1, xs, vs):
        """Each body's declared error on its place and velocity (A5.6, A5.23 to A5.25).

            error = |run - shadow| 2^p / (2^p - 1) + the sensitivity's bound

        p: the integrator's order.
        """
        factor = 2 ** METHODS[self.method] / (2 ** METHODS[self.method] - 1.0)
        bound = self.sensitivity.declared()
        d, nd = x1[0].axes, len(x1) * x1[0].axes
        x_error, v_error = [], []
        for i, (x, v, x_half, v_half) in enumerate(zip(x1, v1, xs, vs)):
            beside_x = Vector(*(Quantity(bound[i * d + k], METRE) for k in range(d)))
            beside_v = Vector(
                *(Quantity(bound[nd + i * d + k], METRE_PER_SECOND) for k in range(d))
            )
            x_error.append((x - x_half).axis_sizes() * factor + beside_x)
            v_error.append((v - v_half).axis_sizes() * factor + beside_v)
        return x_error, v_error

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


def _sum(terms):
    """The sum of `terms`, begun from the first so that no bare zero joins a quantity."""
    total = None
    for term in terms:
        total = term if total is None else total + term
    return total


__all__ = ["World", "Law", "METHODS", "checked_vector"]
