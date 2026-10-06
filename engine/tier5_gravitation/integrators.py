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
the forces, and a box around an orbit grows by e^(2 pi) a turn. Energy is read
after the steps, and no step uses it.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, require
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.closed_form import checked_vector
from engine.tier3_energy import energy
from engine.tier5_gravitation import gravity

METHODS = {"explicit euler": 1, "symplectic euler": 1, "velocity verlet": 2}  # name: order


class Law:
    """What pulls the bodies: their accelerations from all their positions, the
    potential energy of those positions, and whether the accelerations depend
    on the positions at all."""

    def __init__(self, accelerations, potential_energy, uniform):
        self.accelerations, self.potential_energy, self.uniform = (
            accelerations,
            potential_energy,
            uniform,
        )


def uniform_field(field):
    """A uniform field g: every body's acceleration g, wherever it is; its
    potential energy -m g . x, zero at the origin."""

    def accelerations(masses, positions):
        return [field for _ in positions]

    def potential_energy(masses, positions):
        origin = Vector(*(0.0 * METRE for _ in range(field.axes)))
        return _sum(energy.potential(m, field, x, origin) for m, x in zip(masses, positions))

    return Law(accelerations, potential_energy, uniform=True)


def fixed_masses(sources):
    """Masses that pull and stay fixed: [(mass, position)]."""

    def accelerations(masses, positions):
        return [_sum(gravity.acceleration(m, at, x) for m, at in sources) for x in positions]

    def potential_energy(masses, positions):
        return _sum(
            gravity.potential_energy(m, x, big, at)
            for m, x in zip(masses, positions)
            for big, at in sources
        )

    return Law(accelerations, potential_energy, uniform=False)


def mutual_gravitation():
    """The bodies pull one another, each pair equal and opposite (A5.3), each from
    where the others are at that moment (A5.1)."""

    def accelerations(masses, positions):
        return [
            _sum(
                gravity.acceleration(masses[j], positions[j], x)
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

    return Law(accelerations, potential_energy, uniform=False)


class World:
    """Bodies stepped together under one law by one integrator (A5.5)."""

    def __init__(self, bodies, law, method):
        if method not in METHODS:
            raise ValueError(f"an integrator is one of {sorted(METHODS)}, not {method!r}")
        self.bodies, self.law, self.method = list(bodies), law, method
        self.restart()

    def restart(self):
        """Begin the error estimate again from the bodies as they are now: the
        nominal run and its half-step shadow start together, each body's range
        then carried as its starting range (A5.6)."""
        self._main = [(_nominal(b.x), _nominal(b.v)) for b in self.bodies]
        self._shadow = list(self._main)
        self._start_radii = [(_radii(b.x), _radii(b.v)) for b in self.bodies]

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
        return self.law.accelerations(self.masses(), [_nominal(b.x) for b in self.bodies])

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
        xs, vs = [_nominal(b.x) for b in self.bodies], [_nominal(b.v) for b in self.bodies]
        kinetic = _sum(energy.kinetic(m, v) for m, v in zip(masses, vs))
        return kinetic + self.law.potential_energy(masses, xs)

    def step(self, dt):
        """One step of the integrator, then its truncation in the ranges (A5.6)."""
        require(dt, SECOND, "a time step dt")
        if dt.lower <= 0.0:
            raise ValueError(f"time only steps forward: dt must be surely positive, not {dt!r}")
        x0, v0 = [b.x for b in self.bodies], [b.v for b in self.bodies]
        if self.law.uniform:  # the forces are the same wherever the bodies are
            x1, v1 = self._advance(x0, v0, dt)
            x_error, v_error = self._proven_truncation(x0, dt)
        else:
            x1, v1, x_error, v_error = self._estimated_step(dt)
        for body, x, v, ex, ev in zip(self.bodies, x1, v1, x_error, v_error):
            body.x = x.widened_by(ex)
            body.v = v.widened_by(ev)

    def _estimated_step(self, dt):
        """Position-dependent forces: the nominal run takes one step, its shadow
        two half steps; the gap between them, times 2^p / (2^p - 1), is the
        full-step run's estimated global error, added to each body's starting
        range. An estimate (A5.6)."""
        x, v = [state[0] for state in self._main], [state[1] for state in self._main]
        x1, v1 = self._advance(x, v, dt)
        xs, vs = [state[0] for state in self._shadow], [state[1] for state in self._shadow]
        half = dt * 0.5
        xs, vs = self._advance(xs, vs, half)
        xs, vs = self._advance(xs, vs, half)
        self._main = [(_nominal(a), _nominal(b)) for a, b in zip(x1, v1)]
        self._shadow = [(_nominal(a), _nominal(b)) for a, b in zip(xs, vs)]
        factor = 2 ** METHODS[self.method] / (2 ** METHODS[self.method] - 1.0)
        x_error = [
            _gap(full, halves, factor) + start[0]
            for full, halves, start in zip(x1, xs, self._start_radii)
        ]
        v_error = [
            _gap(full, halves, factor) + start[1]
            for full, halves, start in zip(v1, vs, self._start_radii)
        ]
        return x1, v1, x_error, v_error

    def _advance(self, x, v, dt):
        """One step of the integrator chosen (A5.5)."""
        masses, law = self.masses(), self.law
        a = law.accelerations(masses, x)
        if self.method == "explicit euler":
            return [p + w * dt for p, w in zip(x, v)], [w + c * dt for w, c in zip(v, a)]
        if self.method == "symplectic euler":
            v1 = [w + c * dt for w, c in zip(v, a)]
            return [p + w * dt for p, w in zip(x, v1)], v1
        x1 = [p + w * dt + c * (0.5 * dt * dt) for p, w, c in zip(x, v, a)]
        a1 = law.accelerations(masses, x1)
        return x1, [w + (c + c1) * (0.5 * dt) for w, c, c1 in zip(v, a, a1)]

    def _proven_truncation(self, x, dt):
        """A uniform field: the acceleration is constant through the step, and
        what each integrator leaves out is known exactly (A5.6)."""
        a = self.law.accelerations(self.masses(), x)
        if self.method == "velocity verlet":  # exact under a constant acceleration
            x_error = [_zeros(c.axes, METRE) for c in a]
        else:  # either Euler misses (or adds) 1/2 a dt^2 on the position
            x_error = [Vector(*(0.5 * abs(part) * dt * dt for part in c)) for c in a]
        return x_error, [_zeros(c.axes, METRE_PER_SECOND) for c in a]


def _gap(full, halves, factor):
    return Vector(*(abs(f - h).upper * factor * f.dimension for f, h in zip(full, halves)))


def _nominal(vector):
    """A vector's nominal values, without their ranges."""
    return Vector(*(part.value * part.dimension for part in vector))


def _radii(vector):
    """A vector's ranges, as a vector of its radii."""
    return Vector(*(part.radius * part.dimension for part in vector))


def _zeros(axes, dimension):
    return Vector(*(0.0 * dimension for _ in range(axes)))


def _sum(terms):
    total = None
    for term in terms:
        total = term if total is None else total + term
    return total


__all__ = ["World", "Law", "METHODS", "checked_vector"]
