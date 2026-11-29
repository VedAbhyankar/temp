"""A SpringSystem's bodies stepped together by one of Tier 5's three integrators.

The forces depend on where the bodies are, how fast they move (dashpots, drag, air drag) and when
(drives). The run keeps its own nominal state, as Tier 5's World does, and declares its
error from a shadow run at half the step: the gap between the two, times 2^p / (2^p - 1)
for an integrator of order p and one gap more, and each step's rounding added (A9.6,
estimated). An estimate misses where the error's leading term vanishes, as forward Euler's
does in the first step from rest; a linear oscillator's run carries the proven bound of
linear.py in its place. Velocity
Verlet takes a force that depends on velocity at the end of the step from a predicted
velocity, corrected once. Masses that meet are joined there and then (A9.13).

Derivation: docs/notes/tier_notes/tier9.md, "What the integrator leaves out".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.quantity import SECOND, Quantity, require
from physics.energy import energy
from physics.oscillation import system as systems

METHODS = {"explicit euler": 1, "symplectic euler": 1, "velocity verlet": 2}  # name: order


def richardson(method):
    """The factor that turns the gap between a run and its half-step shadow into the run's
    estimated error: 2^p / (2^p - 1) for an integrator of order p, the leading term alone,
    plus one gap more, a margin for the terms after it (A9.6). Measured on a spring and mass
    under symplectic Euler, the leading term alone falls short of the true error by 0.5 %
    at the turning points, where the margin adds 50 %."""
    order = METHODS[method]
    return 2**order / (2**order - 1.0) + 1.0


class Meeting:
    """Bodies that met in a step and now move as one (A9.13): the spring whose ends met, the
    lump's members, the kinetic energy the meeting turned to heat, and the lag declared."""

    __slots__ = ("spring", "members", "heat", "lag")

    def __init__(self, spring, members, heat, lag):
        self.spring, self.members, self.heat, self.lag = spring, members, heat, lag

    def __repr__(self):
        return f"Meeting({self.spring!r}, {self.members})"


class SpringWorld:
    """The bodies of a SpringSystem, stepped by one integrator (A9.6, A9.13).

    outside(positions, velocities, time): every other force on each body, in newtons, at
    the places given: its weight, a planet's pull, its named forces."""

    def __init__(self, system, method, outside):
        if method not in METHODS:
            raise ValueError(f"an integrator is one of {sorted(METHODS)}, not {method!r}")
        self.system, self.method, self.outside = system, method, outside
        self.main = self.shadow = None
        self.carried = None  # each body's rounding and lag so far: (x, v), vectors
        self.rounding = None  # the last step's own rounding: (x, v), vectors

    def restart(self, positions, velocities):
        """Begin the estimate again from the bodies as they are now."""
        self.main = ([x.nominal() for x in positions], [v.nominal() for v in velocities])
        self.shadow = self.main
        self.carried = (
            [x.radii() for x in positions],
            [v.radii() for v in velocities],
        )

    def accelerations(self, positions, velocities, time):
        """Each body's acceleration: the springs', dashpots', drag's and drives' forces and the
        outside forces, over its mass, a lump's shared (A9.13)."""
        springs = self.system.forces(positions, velocities, time)
        outside = self.outside(positions, velocities, time)
        return self.system.accelerations([s + o for s, o in zip(springs, outside)])

    def advance(self, positions, velocities, time, h):
        """One step of the integrator from a state, at time `time`, of length h."""
        a = self.accelerations(positions, velocities, time)
        if self.method == "explicit euler":
            x1 = [x + v * h for x, v in zip(positions, velocities)]
            return x1, [v + c * h for v, c in zip(velocities, a)]
        if self.method == "symplectic euler":
            v1 = [v + c * h for v, c in zip(velocities, a)]
            return [x + v * h for x, v in zip(positions, v1)], v1
        half = h * 0.5
        middle = [v + c * half for v, c in zip(velocities, a)]
        x1 = [x + v * h for x, v in zip(positions, middle)]
        later = time + h
        a1 = self.accelerations(x1, middle, later)
        if self._drags():  # the end's velocity, predicted, then the force on it, once more
            guess = [v + c * half for v, c in zip(middle, a1)]
            a1 = self.accelerations(x1, guess, later)
        return x1, [v + c * half for v, c in zip(middle, a1)]

    def step(self, time, dt):
        """Advance the run and its shadow by dt from `time`. Returns each body's new place and
        velocity, each widened by its declared error, and the meetings in the step (A9.6,
        A9.13)."""
        require(dt, SECOND, "a time step dt")
        h, t = Quantity(dt.value, SECOND), Quantity(time.value, SECOND)
        x1, v1 = self.advance(*self.main, t, h)
        xs, vs = self.advance(*self.shadow, t, h * 0.5)
        xs, vs = self.advance(xs, vs, t + h * 0.5, h * 0.5)
        meetings = self._meet(x1, v1, xs, vs, h, t + h)
        self.rounding = ([x.radii() for x in x1], [v.radii() for v in v1])
        carried_x, carried_v = self.carried
        carried_x = [c + x.radii() + v.axis_sizes() * Quantity(dt.radius, SECOND)
                     for c, x, v in zip(carried_x, x1, v1)]  # fmt: skip
        carried_v = [c + v.radii() for c, v in zip(carried_v, v1)]
        self.carried = (carried_x, carried_v)
        self.main = ([x.nominal() for x in x1], [v.nominal() for v in v1])
        self.shadow = ([x.nominal() for x in xs], [v.nominal() for v in vs])
        factor = richardson(self.method)
        places, speeds = [], []
        for x, v, x_half, v_half, cx, cv in zip(*self.main, *self.shadow, carried_x, carried_v):
            places.append(x.widened_by((x - x_half).axis_sizes() * factor + cx))  # A9.6
            speeds.append(v.widened_by((v - v_half).axis_sizes() * factor + cv))
        return places, speeds, meetings

    def _drags(self):
        return bool(self.system.dashpots or self.system.drags or self.system.airs)

    def _meet(self, x1, v1, xs, vs, h, later):
        """Bodies whose spring closed past its start's direction meet and stick (A9.13): each
        lump at its centre of mass with its momentum, in the run and its shadow alike. The
        lag declared: how far the outside links' forces moved while the ends were apart."""
        found = []
        for name, link in self.system.meetings([x.nominal() for x in x1]):
            before = self.accelerations(x1, v1, later)
            kinetic = _kinetic(self.system.masses, v1, link.first, link.second, self.system)
            members = self.system.merge(link.first, link.second)
            for places, speeds in ((x1, v1), (xs, vs)):
                place, speed = systems.stuck(self.system.masses, places, speeds, members)
                for i in members:
                    places[i], speeds[i] = place, speed
            after = self.accelerations(x1, v1, later)
            heat = kinetic - _sum(
                energy.kinetic(self.system.masses[i], v1[i], self.system.signs) for i in members
            )  # A2.2, as the universe has it
            lag = []
            cx, cv = self.carried
            for i in members:  # A9.13: the step's overshoot, declared as a lag
                change = (before[i] - after[i]).axis_sizes()
                cv[i] = cv[i] + change * h
                cx[i] = cx[i] + change * (h * h)
                lag.append(change * h)
            found.append(Meeting(name, members, heat, lag))
        return found


def _kinetic(masses, velocities, first, second, system):
    """The kinetic energy of the two lumps about to meet."""
    members = [i for i, root in enumerate(system.lump)
               if root in (system.lump[first], system.lump[second])]  # fmt: skip
    return _sum(
        energy.kinetic(masses[i], velocities[i], system.signs) for i in members
    )  # A2.2, as the universe has it


def _sum(terms):
    total = None
    for term in terms:
        total = term if total is None else total + term
    return total
