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

Stormer-Verlet split (A9.34): the forces of places alone (springs, contacts' pushes, drives, the outside forces)
kick and drift by Stormer-Verlet; the dissipative forces (dashpots, the contacts' friction, drag) act in half steps
before and after, each pair's or body's as the exact flow of its own law with the places held, in one order and
then the reverse (Strang's symmetric splitting, second order). By construction each such flow lowers the kinetic
energy, the motion it resists keeps its direction, and the energy it takes is booked as heat exactly. In a bent metric
with kinks (A1.3: |dx| + |dy| is not differentiable where a component is zero) the step is cut at each kink its
drift crosses, and each piece moves under one smooth branch of the force.

Derivation: docs/notes/tier_notes/tier9.md, "What the integrator leaves out".
"""

TIER = (9, "")  # the tier that introduced this module

import math

from mathematics.special.functions import exp
from mathematics.core.quantity import SECOND, Quantity, require, sqrt
from mathematics.geometry.vector import Vector
from physics.energy import energy
from physics.oscillation import spring as elements
from physics.oscillation import system as systems

SPLIT = "stormer verlet"  # A9.34: Stormer-Verlet on the forces of places, the dissipative ones as exact flows
METHODS = {"explicit euler": 1, "symplectic euler": 1, "velocity verlet": 2, SPLIT: 2}  # name: order
KINK_PIECES = 32  # A9.34: a step is cut at most this many times at kinks; the rest of it is taken whole, and counted
KINK_FLOOR = 1e-9  # A9.34: a kink closer than this share of the step to its start is the one just crossed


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
        self.heat = None  # A9.34: the heat the split's dissipative flows booked in the last step, in J
        self.crossed = 0  # A9.34: kinks the run's steps were cut at
        self.uncut = 0  # A9.34: steps whose kinks were more than KINK_PIECES, the rest taken whole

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

    def advance(self, positions, velocities, time, h, book=None):
        """One step of the integrator from a state, at time `time`, of length h. book: a list the split's heat of the
        step is added to (A9.34), or None."""
        if self.method == SPLIT:
            return self._split(positions, velocities, time, h, book)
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
        book = []
        x1, v1 = self.advance(*self.main, t, h, book)
        self.heat = _sum(book) if book else None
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

    # --- the Stormer-Verlet split (A9.34) -------------------------------------------------------------------------

    def _split(self, positions, velocities, time, h, book):
        """D(h/2) K(h) D(h/2): the dissipative flows for half the step, Stormer-Verlet's kicks and drifts for the
        whole step cut at kinks, the dissipative flows for the other half in the reverse order (A9.34)."""
        if any(link.reference is not None for link in self.system.springs.values()):  # A9.34: no meetings here
            raise ValueError("the Stormer-Verlet split steps no masses that meet and stick (A9.13, A9.34)")
        half = h * 0.5
        velocities = self.dissipate(positions, velocities, half, book, reverse=False)
        positions, velocities = self._kicks(positions, velocities, time, h)
        return positions, self.dissipate(positions, velocities, half, book, reverse=True)

    def _pushed(self, positions, velocities, time, sides):
        """Each body's acceleration from the forces of places alone and the outside forces (A9.34)."""
        pushes = self.system.pushes(positions, time, sides)
        outside = self.outside(positions, velocities, time)
        return self.system.accelerations([p + o for p, o in zip(pushes, outside)])

    def _kicks(self, x, v, time, h):
        """Stormer-Verlet over h: kick by half, drift, kick by half, with the forces of places alone. In a metric with
        kinks, the step is cut where its drift x + (v + a t/2) t first crosses a kink, and each piece takes the
        branch its drift's middle lies on (A9.34, A1.3)."""
        kinks = self.system.kinks(x, _MARGIN * h.value * max(_speed(v), 1.0))
        left, now, pieces = h, time, 0
        while True:
            sides = None
            if kinks:  # the branch of the start's side: the places a hair ahead along the motion
                sides = [p.nominal() + w.nominal() * (left * 1e-6) for p, w in zip(x, v)]
            a = self._pushed(x, v, now, sides)
            cut = None
            if kinks and pieces < KINK_PIECES:
                cut = _first_kink(kinks, x, v, a, left.value)
            elif kinks:
                self.uncut += 1  # A9.34: the rest of the step is taken whole across its kinks, and counted
            piece = left if cut is None else Quantity(cut, SECOND)
            if kinks:  # A9.34: the branch of the piece's middle, one smooth law for the whole piece
                sides = [p.nominal() + (w.nominal() + c.nominal() * (piece * 0.25)) * (piece * 0.5)
                         for p, w, c in zip(x, v, a)]  # fmt: skip
                a = self._pushed(x, v, now, sides)
            middle = [w + c * (piece * 0.5) for w, c in zip(v, a)]
            x = [p + w * piece for p, w in zip(x, middle)]
            now = now + piece
            a1 = self._pushed(x, middle, now, sides)
            v = [w + c * (piece * 0.5) for w, c in zip(middle, a1)]
            pieces += 1
            if cut is None:
                return x, v
            self.crossed += 1
            left = left - piece

    def dissipate(self, x, v, tau, book, reverse):
        """The dissipative forces for a time tau with the places x held (A9.34, A9.3, A9.33, A9.27): each dashpot,
        each touching contact's friction and each body's drag as the exact flow of its own law, one after another
        (in the reverse order when `reverse`). A dashpot's rate along its line, r, decays as e^(-b g.g kappa tau),
        kappa = 1/m_1 + 1/m_2; a contact's sliding w as e^(-kappa c tau), c = mu N / sqrt(|w|^2 + v_c^2) taken at
        the sliding half the time on; a body's velocity under drag as e^(-b tau / m). Each factor lies in (0, 1]: the
        flow lowers the kinetic energy, and the motion it resists keeps its direction. Each pair's lost kinetic energy is
        added to `book` as heat: (r^2 - r'^2) / (2 g.g kappa), |w|^2 (1 - f^2) / (2 kappa), m |v|^2 (1 - f^2) / 2."""
        v = list(v)
        system, masses = self.system, self.system.masses
        flows = [("dashpot", link) for link in system.dashpots.values()]
        flows += [("contact", link) for link in system.contacts.values() if link.element.friction is not None]
        flows += [("drag", index) for index in system.drags] + [("air", index) for index in system.airs]
        for kind, item in (reversed(flows) if reverse else flows):
            if kind in ("drag", "air"):
                speed = v[item].magnitude()
                if speed.value == 0.0:
                    continue
                if kind == "drag":
                    rate = system.drags[item] / masses[item]
                else:  # A9.27: kappa |v| over m, taken at the speed half the time on
                    grip = system.airs[item].coefficient() / masses[item]
                    rate = grip * (speed * exp(grip * speed * tau * -0.5))
                factor = exp(rate * tau * -1.0)
                lost = masses[item] * v[item].dot(v[item]) * ((1.0 - factor * factor) * 0.5)
                v[item] = v[item] * factor
            else:
                lost = self._pair(kind, item, x, v, tau)
                if lost is None:
                    continue
            if lost.value < 0.0:  # A9.34: a dissipative flow never adds energy
                raise ValueError(f"a dissipative flow added {lost} of kinetic energy (A9.34)")
            if book is not None:
                book.append(lost)
        return v

    def _pair(self, kind, link, x, v, tau):
        """One dashpot's or one contact's friction flow on its two ends, the velocities in v changed in place; the
        kinetic energy it took, or None where it acts on nothing (A9.34)."""
        masses, metric = self.system.masses, self.system.metric
        here, there = link.ends(x)
        i, j = link.first, link.second
        kappa = 1.0 / masses[i] if j is None else 1.0 / masses[i] + 1.0 / masses[j]
        far = Vector.zero(v[i].axes, v[i].dimension) if j is None else v[j]
        if kind == "dashpot":
            if link.element.damping.lower < 0.0:  # A9.34: the split's flows resist; a fed damping is not one
                raise ValueError("the Stormer-Verlet split takes no damping below zero (A9.3, A9.34)")
            _, along = elements.measured(there - here, metric)
            size = along.dot(along)
            if size.value == 0.0:
                return None
            rate = (far - v[i]).dot(along)
            factor = exp(link.element.damping * size * kappa * tau * -1.0)
            impulse = along * ((rate - rate * factor) / (size * kappa))
            lost = rate * rate * (1.0 - factor * factor) / (size * kappa * 2.0)
        else:
            contact = link.element
            length, along = elements.measured(there - here, metric)
            push = contact.push(length)
            if push.upper <= 0.0:
                return None
            normal = along * (1.0 / along.magnitude())
            moving = far - v[i]
            across = moving - normal * moving.dot(normal)
            sliding = across.magnitude()  # |w| by squares (A9.33)
            if sliding.value == 0.0:
                return None

            def grip(speed):  # A9.33: mu N / sqrt(|w|^2 + v_c^2)
                return contact.friction * push / sqrt(speed * speed + contact.creep * contact.creep)

            later = sliding * exp(kappa * grip(sliding) * tau * -0.5)  # the sliding half the time on
            factor = exp(kappa * grip(later) * tau * -1.0)
            impulse = across * ((1.0 - factor) / kappa)
            lost = across.dot(across) * (1.0 - factor * factor) / (kappa * 2.0)
        v[i] = v[i] + impulse * (1.0 / masses[i])
        if j is not None:
            v[j] = v[j] - impulse * (1.0 / masses[j])
        return lost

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


_MARGIN = 4.0  # A9.34: contacts within reach plus this many steps' travel at the fastest speed are watched for kinks


def _speed(velocities):
    """The largest nominal speed, in m/s, a float."""
    return max(math.sqrt(sum(c.value * c.value for c in w.components)) for w in velocities)


def _first_kink(kinks, x, v, a, span):
    """The first time in (0, span) at which a kink's form of a link's separation, f(s) = sum of sign s_i, crosses
    zero on the drift s + ds t + da t^2 / 2 (Stormer-Verlet's piece: kick by a t/2, drift by t), or None (A9.34).
    Nominal floats: the cut only chooses where a piece ends, and each piece takes one branch whatever the cut."""
    first = None
    for link, forms in kinks:
        i, j = link.first, link.second
        s = [c.value for c in (link.ends(x)[1] - x[i]).components]
        if j is None:
            dv = [-c.value for c in v[i].components]
            da = [-c.value for c in a[i].components]
        else:
            dv = [p.value - q.value for p, q in zip(v[j].components, v[i].components)]
            da = [p.value - q.value for p, q in zip(a[j].components, a[i].components)]
        for form in forms:
            f0 = sum(sign * s[k] for k, sign in form)
            if f0 == 0.0:  # on the kink: the branch ahead is taken by the piece's middle
                continue
            f1 = sum(sign * dv[k] for k, sign in form)
            f2 = sum(sign * da[k] for k, sign in form) * 0.5
            for root in _roots(f2, f1, f0):
                if KINK_FLOOR * span < root < span and (first is None or root < first):
                    first = root
    return first


def _roots(a, b, c):
    """The real roots of a t^2 + b t + c, by the form that keeps their digits."""
    if a == 0.0:
        return [] if b == 0.0 else [-c / b]
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        return []
    q = -0.5 * (b + math.copysign(math.sqrt(disc), b))
    return [] if q == 0.0 else [c / q, q / a]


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
