"""Special relativity in a scene: Tier 13b's support, a component the Scene holds.

A scene chooses Newton's mechanics or Einstein's before a run (A13.19). In Einstein's, each
body is a RelativisticParticle stepped exactly along the force held through the step, its
calculator is the closed form of that force (closed_form.ConstantForce), and each body
carries its own clock (A13.20). Light moves as a flash at c (A13.18). Collisions keep the
4-momentum (A13.9). In Newton's, the readings declare each body's model error against
relativity, from its recorded velocities (A13.13).

Derivation: docs/notes/tier_notes/tier13b.md, "The simulation".
"""

from array import array
import functools
import math
from bisect import bisect_right

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    IndeterminateError,
    Quantity,
    between,
    decimal,
    require,
)
from mathematics.core.quantity import agrees as quantities_agree
from mathematics.geometry.vector import Vector, agrees
from physics.gravitation.units import G
from physics.relativity.special import closed_form, collisions, dynamics, gravity, limits
from mathematics.special import hyperbolic as functions
from physics.relativity.special import lorentz
from mathematics.geometry import spacetime
from mathematics.geometry.spacetime import C
from physics.relativity.general import clocks as weak_clocks

TOLERANCE = decimal("1e-3", DIMENSIONLESS)  # Newton's model error flagged past this (Q14)
BISECTIONS = 60  # halvings of a step that place a calculator's moment


class RelativityError(ValueError):
    """A choice a relativistic scene refuses, with the assumption that refuses it."""


RIGID_BODY = (
    "a rigid body is the limit of an elastic one whose sound speed is infinite (A7.21): its "
    "far side moves in the step its near side is pushed, a signal faster than light, which "
    "seen from a frame moving fast enough arrives before it is sent. Build the body as Tier "
    "9's elastic chain (scene.add_chain), whose push crosses it at its sound speed "
    "a sqrt(k/m), in a Newtonian scene where that speed is far below c; in a relativistic "
    "scene, as separate pieces (A13.14)"
)
SPRING_AT_ONCE = (
    "a massless spring pushes both its ends at once across its length, a signal at infinite "
    "speed. A spring is a body, and a push crosses it at its sound speed: Tier 9's chain "
    "(scene.add_chain) carries it at a sqrt(k/m), a the spacing, k each link's stiffness and m "
    "each mass, in a Newtonian scene where that speed is far below c (A13.15, A9.14)"
)
GRAVITY_AT_ONCE = (
    "Newton's gravitation acts at once (A5.1): move a source and every pull turns in the same "
    "instant, a signal at infinite speed; a planet's pull and a uniform field are the fields "
    "of sources the scene does not hold. A relativistic scene refuses them; "
    "scene.set_gravity_at_light_speed(True) pulls each body toward the retarded place of each "
    "other body with a mass, the pull's change carried at c (A13.16, A13.30)"
)


class RelativisticPhase:
    """A stretch of the calculator for a body in a relativistic scene: from t0 at x0 with
    velocity v0, its proper acceleration `a` constant, its clock reading tau0 at t0 (A13.10).
    A flash's stretch is a straight line at c (A13.18)."""

    __slots__ = (
        "t0", "x0", "v0", "a", "cause", "forces", "weight", "pulled_at", "planet", "model",
        "tau0", "_motion", "_light",
    )  # fmt: skip

    def __init__(self, t0, x0, v0, alpha, tau0, c, cause="start", forces=None, light=False):
        self.t0, self.x0, self.v0, self.a, self.tau0 = t0, x0, v0, alpha, tau0
        self.cause, self.forces = cause, forces or {}
        self.weight = self.pulled_at = self.planet = self.model = None
        self._light = light
        self._motion = (
            None
            if light
            else closed_form.ConstantForce(x0, lorentz.proper_velocity(v0, c), alpha, c)
        )

    def position(self, t):
        if self._light:
            return self.x0 + (t - self.t0) * self.v0
        return self._motion.position(t - self.t0)

    def velocity(self, t):
        return self.v0 if self._light else self._motion.velocity(t - self.t0)

    def state(self, t):
        return self.position(t), self.velocity(t)

    def proper_time(self, t):
        """The body's clock at t: tau0 and what the stretch adds (A13.10, A13.20); light's stays."""
        # A13.29: the rate from the speed alone, the height's part declared by gravity_left_out
        return self.tau0 if self._light else self.tau0 + self._motion.proper_time(t - self.t0)


class Collision:
    """Two bodies that met in a relativistic scene: their proper velocities and rest masses
    before and after, and whether the total 4-momentum was kept within its ranges (A13.9)."""

    __slots__ = ("time", "object_ids", "kind", "before", "after", "masses_before",
                 "masses_after", "momentum_kept", "energy_kept", "impulses", "momentum_before",
                 "momentum_after", "kinetic_before", "kinetic_after")  # fmt: skip

    def __init__(self, time, object_ids, kind, before, after, c=C):
        self.time, self.object_ids, self.kind = time, tuple(object_ids), kind
        (self.before, self.masses_before), (self.after, self.masses_after) = before, after
        totals = [_total(us, ms, c) for us, ms in (before, after)]
        self.momentum_kept = agrees(totals[0].space_part, totals[1].space_part)
        self.impulses = tuple(  # A2.18: what each body was given, m' u' - m u
            m1 * u1 - m0 * u0 for u0, m0, u1, m1 in zip(before[0], before[1], after[0], after[1])
        )
        self.energy_kept = quantities_agree(totals[0].time_part, totals[1].time_part)
        self.momentum_before, self.momentum_after = (t.space_part for t in totals)
        self.kinetic_before, self.kinetic_after = (  # Σ (γ - 1) m c^2: what heat may take
            _sum(lorentz.gamma_minus_one(u, c) * m * c * c for u, m in zip(us, ms))
            for us, ms in (before, after)
        )

    @property
    def velocities_before(self):
        return tuple(lorentz.velocity(u) for u in self.before)

    @property
    def velocities_after(self):
        return tuple(lorentz.velocity(u) for u in self.after)

    def __repr__(self):
        return f"Collision({self.kind!r}, {self.object_ids}, t={self.time})"


def _total(proper_velocities, masses, c=C):
    """The total 4-momentum of bodies of these rest masses and proper velocities."""
    return collisions.total(
        spacetime.FourVector.of(m * lorentz.gamma(u, c) * c, m * u)
        for u, m in zip(proper_velocities, masses)
    )


class Relativity:
    """What a scene knows of special relativity: whether its mechanics is Einstein's, its
    speed of light, the frame it is viewed from, Newton's model tolerance, each body's mean
    life at rest, the scene's named events, and each body's clock at every recorded step."""

    __slots__ = ("on", "c", "frame", "tolerance", "lifetimes", "events", "clocks",
                 "start_masses", "flashes", "light_clocks", "gravity_at_c", "clock_gravity",
                 "clock_gravity_error")  # fmt: skip

    def __init__(self):
        self.on, self.c, self.frame, self.tolerance = False, C, None, TOLERANCE
        self.gravity_at_c = False  # A13.30: each pull aimed at its source's retarded place
        self.lifetimes, self.events, self.clocks = {}, {}, {}
        self.start_masses, self.flashes = {}, {}  # flashes: id -> (direction, energy)
        self.light_clocks = {}  # name -> (first mirror's id, second's)
        self.clock_gravity = {}  # id -> the planet's weak field's added proper time, seconds (A15a.5)
        self.clock_gravity_error = {}  # id -> the declared error of that sum, seconds (A15a.5)

    # --- choices ---------------------------------------------------------------------------

    def refusals(self, scene):
        """Why the scene cannot be made relativistic now, or None (A13.19)."""
        if scene.axes == 1:  # A13.19: world lines are drawn against x along a plane's axis
            return "a relativistic scene needs two or three axes (A13.19)"
        if scene.gravity is not None or any(name != "planet" for name in scene.fields()):
            return GRAVITY_AT_ONCE  # A13.16: a pull at once
        if "planet" in scene.fields():  # A13.16 as 15a re-opens it (item 112): the weak field
            reason = scene.planet_refusal(scene.field("planet")["planet"])
            if reason is not None:
                return reason
        if any(o.shape is not None for o in scene.objects()):  # A13.14: infinite sound (A7.21)
            return RIGID_BODY
        if scene.springs():  # A13.15: a massless spring acts at once along its length
            return SPRING_AT_ONCE
        return None

    def adopt(self, obj, scene):
        """The body's particle made relativistic, from its start (A13.6, A13.27)."""
        x, v, a = obj.start
        if obj.id in self.flashes:  # A13.18: light, made again at its start
            obj.particle = dynamics.Flash(x, *self.flashes[obj.id], c=self.c)
        elif obj.mass is None:
            obj.particle = dynamics.RelativisticParticle(x, v, a=a, c=self.c)
        else:
            self.start_masses.setdefault(obj.id, obj.mass)
            obj.mass = self.start_masses[obj.id]
            obj.particle = dynamics.RelativisticParticle(x, v, obj.mass, c=self.c)
        self.clocks[obj.id] = (array("d"), array("d"))
        self.clock_gravity[obj.id] = 0.0  # A15a.5: the weak field's share starts at zero
        self.clock_gravity_error[obj.id] = 0.0

    def advance_gravity(self, object_id, start, end, dt, c, gm):
        """A15a.5: the clock's excess rate over Tier 13b's, added over the step by the trapezoid rule on the
        step's two ends, and its declared error: the trapezoid's h^3/12 times the bound on the excess's second
        derivative (clocks.excess_curvature), the larger of the two ends. start, end: (Φ, |v|^2, r, |a|^2).
        The bound is taken at the step's two ends, a labelled estimate of its largest value inside the step; the
        binary64 rounding of the running sum is not carried (about 10^-25 s a step near the Earth)."""
        phi_0, v2_0 = start[0], start[1]
        phi_1, v2_1 = end[0], end[1]
        excess_0 = weak_clocks.rate_excess(phi_0, v2_0, c)
        excess_1 = weak_clocks.rate_excess(phi_1, v2_1, c)
        step = dt.value
        self.clock_gravity[object_id] = self.clock_gravity.get(object_id, 0.0) + 0.5 * step * (
            excess_0 + excess_1)
        bounds = [weak_clocks.excess_curvature(gm.value, s[2].value, s[1].value, s[3].value, c.value)
                  for s in (start, end)]
        error = weak_clocks.trapezoid_error(step, max(bounds))
        self.clock_gravity_error[object_id] = self.clock_gravity_error.get(object_id, 0.0) + error

    # --- the calculator ---------------------------------------------------------------------

    def phase(self, scene, obj, x0, v0, cause, force):
        """The calculator's stretch from now: the force in force held, its clock continued."""
        now = scene.time
        tau0 = (
            obj.particle.proper_time
            if cause == "start" or not obj.phases
            else obj.phases[-1].proper_time(now)
        )
        if obj.id in self.flashes:
            zero = Vector.zero(len(x0), METRE_PER_SECOND_SQUARED)
            return RelativisticPhase(now, x0, v0, zero, tau0, self.c, cause, light=True)
        alpha = obj.particle.a if obj.mass is None else (1.0 / obj.mass) * force
        return RelativisticPhase(now, x0, v0, alpha, tau0, self.c, cause, dict(obj.forces))

    def acceleration(self, obj, force):
        """dv/dt now: (α - ((α · v)/c^2) v)/γ, with α the proper acceleration (A13.7)."""
        if obj.id in self.flashes:
            return Vector.zero(obj.particle.axes, METRE_PER_SECOND_SQUARED)
        p = obj.particle
        alpha = p.a if obj.mass is None else (1.0 / obj.mass) * force
        v = p.v
        return (1.0 / p.gamma) * (alpha - (alpha.dot(v) / (self.c * self.c)) * v)

    def roots(self, scene, watch, before, now):
        """The calculator's moments for the watch within the step from `before` to `now`,
        each a range found by bisecting the closed form where its sign surely changes."""
        if before is None or not before.value < now.value:
            return []
        f = self._difference(scene, watch)
        found = _crossing(f, before.value, now.value)
        return [] if found is None else [found]

    def _difference(self, scene, watch):
        axis = watch.axis or 0
        phases = [scene.get_object(i).phases[-1] for i in watch.object_ids]
        if watch.kind == "proper time":
            return lambda t: phases[0].proper_time(t) - watch.target
        if watch.kind == "position":
            return lambda t: phases[0].position(t)[axis] - watch.target
        if watch.kind == "velocity":
            return lambda t: phases[0].velocity(t)[axis] - watch.target
        return lambda t: phases[0].position(t)[axis] - phases[1].position(t)[axis]

    def validate(self, scene):
        """A0.29 for clocks: each body's proper time agrees with its calculator's (A13.10)."""
        for obj in scene.objects():
            reading = obj.phases[-1].proper_time(scene.time)
            if not quantities_agree(obj.particle.proper_time, reading):
                return (
                    f"{obj.name}'s clock reads {obj.particle.proper_time}, its calculator {reading}"
                )
        return None

    def record(self, obj, time):
        """The body's clock at this sample; a sample at the same moment replaces the last."""
        times, taus = self.clocks.setdefault(obj.id, (array("d"), array("d")))
        if times and times[-1] == time.value:
            times.pop()
            taus.pop()
        times.append(time.value)
        taus.append(obj.particle.proper_time.value)

    # --- the laws ---------------------------------------------------------------------------

    def totals(self, scene):
        """The system's momentum Σ p and energy Σ E, rest energy and light included (A13.9),
        and in a plane its angular momentum Σ x × p."""
        bodies = [o for o in scene.objects() if o.mass is not None or o.id in self.flashes]
        if not bodies:
            return {}
        found = {
            "momentum": _sum(o.particle.momentum for o in bodies),
            "energy": _sum(o.particle.energy for o in bodies),
        }
        if scene.axes == 2:
            found["angular momentum"] = _sum(
                scene.cross(o.particle.x, o.particle.momentum) for o in bodies  # A1.27
            )
        return found

    def collide(self, scene, first, second, kind):
        """Two bodies that touch while closing: stuck or bounced with the 4-momentum kept
        (A13.9). Stuck, they share the composite's rest mass in proportion to their own,
        so the heat books into rest mass (A13.8). Returns the logged collision."""
        p, q = first.particle, second.particle
        before = ((p.u, q.u), (p.mass, q.mass))
        if kind == "elastic":
            after_u = collisions.elastic(p, q, q.x - p.x)
            masses = (p.mass, q.mass)
        else:
            whole, u = collisions.sticking(p, q)
            share = whole / (p.mass + q.mass)
            after_u, masses = (u, u), (share * p.mass, share * q.mass)
        for obj, u, m in zip((first, second), after_u, masses):
            obj.particle.set_rest_mass(m)
            obj.particle.u = u
            obj.mass = m
        return Collision(scene.time, (first.id, second.id), kind, before, (after_u, masses), self.c)

    # --- clocks and lifetimes ---------------------------------------------------------------

    def survival(self, obj):
        """The share of a population with this body's motion still undecayed: e^(-τ/τ0)."""
        tau0 = self.lifetimes.get(obj.id)
        if tau0 is None:
            raise KeyError(f"{obj.name} has no mean life; set one with set_lifetime")
        return functions.exp(-(obj.particle.proper_time / tau0))

    # --- events in any frame ----------------------------------------------------------------

    def boost(self, frame=None):
        """The boost to the chosen frame, or None for the scene's own (A13.21)."""
        frame = self.frame if frame is None else frame
        if frame is None or all(p.value == 0.0 for p in frame.components):
            return None
        return lorentz.Boost(frame, c=self.c)  # A13.4: a frame below c

    def event(self, t, place, frame=None):
        """The event (t, place) as the chosen frame sees it: (t', place') (A13.21)."""
        e = spacetime.event(t, place, self.c)
        boost = self.boost(frame)
        if boost is not None:
            e = boost.event(e)
        return spacetime.time_of(e, self.c), e.space_part

    def order(self, first, second):
        """Whether two named events keep their order in every frame (A13.22)."""
        a, b = (spacetime.event(*self.events[name], self.c) for name in (first, second))
        kind = spacetime.separation_kind(a, b)
        return {
            "timelike": "kept in every frame",
            "spacelike": "depends on the frame",
            "undecided": "undecided",
        }[kind], kind


def _sum(values):
    found = None
    for value in values:
        found = value if found is None else found + value
    return found


def _sure_sign(q):
    return 1 if q.lower > 0.0 else -1 if q.upper < 0.0 else 0


def _crossing(f, lo, hi):
    """A range of moments between lo and hi holding a zero of f, where f's sign at lo and at
    hi differ; None where they agree. Where a sign is undecided the whole step is the range."""
    at = lambda t: f(Quantity(t, SECOND))  # noqa: E731
    first, last = at(lo), at(hi)
    if (first.value > 0.0) == (last.value > 0.0) and first.value != 0.0 and last.value != 0.0:
        return None
    s_lo, s_hi = _sure_sign(first), _sure_sign(last)
    if s_lo == 0 or s_hi == 0 or s_lo == s_hi:
        return between(Quantity(lo, SECOND), Quantity(hi, SECOND))
    for _ in range(BISECTIONS):
        mid = lo + 0.5 * (hi - lo)
        if not lo < mid < hi:
            break
        s = _sure_sign(at(mid))
        if s == s_lo:
            lo = mid
        elif s == s_hi:
            hi = mid
        else:
            lo, hi = _narrow(at, lo, mid, s_lo), _narrow(at, hi, mid, s_hi)
            break
    return between(Quantity(lo, SECOND), Quantity(hi, SECOND))


def _narrow(at, sure, unsure, sign):
    """The moment nearest `unsure` where f still surely has `sign`, from `sure`."""
    for _ in range(BISECTIONS):
        mid = sure + 0.5 * (unsure - sure)
        if mid in (sure, unsure):
            break
        if _sure_sign(at(mid)) == sign:
            sure = mid
        else:
            unsure = mid
    return sure


def _world_place(obj, t):
    """The body's place at the moment t, before the start too: there each body is taken to have
    moved uniformly at its start velocity (A13.30); after it, its calculator's."""
    x0, v0, _ = obj.start
    if t.upper <= 0.0:  # A13.30: before the start, uniform motion at the start velocity
        return x0 + t * v0
    if t.lower >= 0.0:
        return _over(obj, t, _place)
    return _join([x0 + t * v0, _over(obj, t, _place)])


def retarded_pulls(scene):
    """Gravity at light's speed (A13.30): for each body with a mass, each other body's pull
    toward its retarded place. [{"body", "source", "id", "source_id", "retarded", "delay_s",
    "force"}], the retarded moment a proven range."""
    now, c = scene.time, scene.speed_of_light
    massive = [o for o in scene.objects() if o.mass is not None]  # a flash has no mass (A13.18)
    found = []
    for obj in massive:
        here = obj.particle.x
        for source in massive:
            if source is obj:
                continue
            moment = gravity.retarded_moment(lambda t, s=source: _world_place(s, t), here, now, c)
            there = _world_place(source, moment)
            found.append(
                {
                    "body": obj.name,
                    "id": obj.id,
                    "source": source.name,
                    "source_id": source.id,
                    "retarded": moment,
                    "delay_s": (now - moment).value,
                    "force": gravity.retarded_pull(G, source.mass, obj.mass, here, there),
                }
            )
    return found


def gravity_rows(scene):
    """The retarded pulls now, one row for each pair, nominal values for reading (A13.30)."""
    if not (scene.relativistic and scene.gravity_at_light_speed):
        return []
    return [
        dict(row, force=[f.value for f in row["force"]], retarded=row["retarded"].value)
        for row in retarded_pulls(scene)
    ]


def newtonian_domain(scene, tolerance=None):
    """For each body with a mass in a Newtonian scene: its model error now, Newton's speed
    over relativity's for the same momentum less one, and the first recorded moment it
    surely passed the tolerance (A13.13, A13.19)."""
    if scene.relativistic:  # A13.19: Einstein's scene has no Newtonian model error
        return []
    tolerance = scene.model_tolerance if tolerance is None else tolerance
    rows = []
    for obj in scene.objects():
        if obj.mass is None:
            continue
        trace, flagged, error = scene.trace(obj.id), None, None
        for k in range(len(trace.time)):
            u = Vector(*(Quantity(trace.column("v", i)[k], METRE_PER_SECOND,
                                  trace.radii("v", i)[k]) for i in range(trace.axes)))  # fmt: skip
            error = limits.speed_error(u, scene.speed_of_light)  # A13.13
            if flagged is None and error.lower > tolerance.upper:  # A13.19: surely outside
                flagged = (Quantity(trace.time[k], SECOND, trace.time_radius[k]), u)
        rows.append({"id": obj.id, "name": obj.name, "error": error, "tolerance": tolerance,
                     "flagged": flagged})  # fmt: skip
    return rows


# --- world lines at any moment: simultaneity and signals -----------------------------------


def _over(obj, t, read):
    """read(stretch, moment) over the whole of t's range. Where the range crosses the start of a
    stretch, each stretch is read on its own part of the range and the parts are joined: a
    body's place and clock are continuous across a start, so the join holds the true value,
    where one stretch read past its end would not (A13.10)."""
    starts = [p.t0.value for p in obj.phases]
    first = max(bisect_right(starts, t.lower) - 1, 0)
    last = max(bisect_right(starts, t.upper) - 1, 0)
    if first == last:
        return read(obj.phases[first], t)
    parts = []
    for k in range(first, last + 1):
        lo = t.lower if k == first else starts[k]
        hi = t.upper if k == last else starts[k + 1]
        parts.append(read(obj.phases[k], between(Quantity(lo, SECOND), Quantity(hi, SECOND))))
    return _join(parts)


def _join(parts):
    """The smallest range holding every part: a quantity, or a vector axis by axis."""
    if isinstance(parts[0], Quantity):
        return functools.reduce(between, parts)
    axes = zip(*(p.components for p in parts))
    return type(parts[0])(*(functools.reduce(between, axis) for axis in axes))


def state_at(scene, object_id, t):
    """The body's place, velocity and own clock at the moment t, from its calculator."""
    obj = scene.get_object(object_id)
    return (
        _over(obj, t, lambda p, m: p.position(m)),
        _over(obj, t, lambda p, m: p.velocity(m)),
        _over(obj, t, lambda p, m: p.proper_time(m)),
    )


def _resting(obj):
    """Whether every stretch of the body's calculator holds it still."""
    return all(q.value == 0.0 for p in obj.phases for q in (*p.v0.components, *p.a.components))


def simultaneous_reading(scene, observer_id, other_id, t):
    """What the other body's clock reads at the event its world line shares with the line of
    simultaneity of the observer's momentary rest frame at the moment t (A13.21).

    The other rests at x_o in the scene's frame, its clock the scene's. The observer at x moving
    at v has c t' = γ (c t - (v/c) · x); the other's events of one t' satisfy
        t_o - (v · x_o)/c^2 = t - (v · x)/c^2,  so  t_o = t - (v · (x - x_o))/c^2."""
    other = scene.get_object(other_id)
    if not _resting(other):  # A13.21: the other's clock is the scene's for a body at rest in it
        raise ValueError(f"{other.name} moves; its clock is read here when it rests (A13.21)")
    x, v, _ = state_at(scene, observer_id, t)
    x_o = other.phases[0].position(t)
    c = scene.speed_of_light
    return t - v.dot(x - x_o) / (c * c)


def _place(phase, t):
    return phase.position(t)


def _clock(phase, t):
    return phase.proper_time(t)


def signals(scene, sender_id, receiver_id, every):
    """Flashes the sender sends each `every` of its own clock, from its start to now, and when
    each reaches the receiver: [{"sent": τ_k, "at": t_e, "received": t_r or None,
    "receiver_clock": τ_r or None}], each moment a proven range (A13.1, A13.20).

    Emission: the sender's clock rises with t, so τ(t) = k every has one root, bisected.
    Reception: a flash from (t_e, x_e) meets the receiver at x_r(t) where c (t - t_e) =
    |x_r(t) - x_e|; the difference rises with t, the receiver slower than light, so it has one
    root, bisected; a flash still on its way is received None."""
    require(every, SECOND, "a time between signals")
    sender, receiver = scene.get_object(sender_id), scene.get_object(receiver_id)
    c, now, rows = scene.speed_of_light, scene.time, []
    surely_sent = math.ceil(sender.particle.proper_time.lower / every.upper)  # τ_k below now
    for k in range(1, surely_sent):
        target = k * every
        sent = _crossing(lambda t: _over(sender, t, _clock) - target, 0.0, now.value)
        if sent is None:
            break
        x_e = _over(sender, sent, _place)

        def gap(t, sent=sent, x_e=x_e):
            return c * (t - sent) - (_over(receiver, t, _place) - x_e).magnitude()

        received = _crossing(gap, sent.upper, now.value)
        clock = None if received is None else _over(receiver, received, _clock)
        rows.append({"sent": target, "at": sent, "received": received, "receiver_clock": clock})
    return rows


def gravity_left_out(gm, r_clock, r_reference, c=C):
    """The share of a clock's rate a relativistic scene leaves out by setting it from speed
    alone (A13.29): a clock at r_clock beside one at r_reference, in the potential -G M/r of a
    sphere, runs faster by G M (1/r_reference - 1/r_clock)/c^2, the weak-field term of general
    relativity, valid while G M/(r c^2) is small (5 x 10^-10 at the Earth's surface)."""
    for r in (r_clock, r_reference):
        require(r, METRE, "a clock's distance from the centre")
        if r.lower <= 0.0:  # A13.29: a clock outside the centre, in the 1/r potential
            raise ValueError(
                f"a clock's distance from the centre is surely above zero, not {r} (A13.29)"
            )
    return gm * (1.0 / r_reference - 1.0 / r_clock) / (c * c)


def checked_speed_of_light(c):
    """A speed of light for a "what if" universe: metres per second, surely above zero (A13.25)."""
    require(c, METRE_PER_SECOND, "a speed of light")
    if c.lower <= 0.0:  # A13.25
        raise RelativityError(f"a speed of light is surely above zero, not {c}")
    return c


# --- readings ----------------------------------------------------------------------------


def body_rows(scene):
    """Each body's relativistic state now: β, γ, its proper velocity, momentum, energy,
    kinetic energy, rest mass, its clock and its lag behind the scene's (A13.20); a flash's
    energy and momentum; and a population's survival where a mean life is set."""
    c, rows = scene.speed_of_light, []
    rel = scene._relativity
    for obj in scene.objects():
        p = obj.particle
        row = {"id": obj.id, "name": obj.name, "flash": obj.id in rel.flashes}
        if row["flash"]:
            row.update(energy=p.energy, momentum=p.momentum)
        else:
            row.update(
                beta=p.v.magnitude() / c,
                gamma=p.gamma,
                proper_velocity=p.u,
                proper_time=scene.proper_time(obj.id),  # A13.20, A15a.5: with the planet's weak field
                lag=scene.time - scene.proper_time(obj.id),
                rest_mass=obj.mass,
            )
            if obj.mass is not None:
                row.update(momentum=p.momentum, energy=p.energy, kinetic_energy=p.kinetic_energy)
            if obj.id in rel.lifetimes:
                row["survival"] = rel.survival(obj)
        rows.append(row)
    return rows


def light_clock_rows(scene):
    """Each light clock now: its tick, γ 2L0/c, its mirrors' rest length L0, the round trips
    completed (None while the ranges leave the count undecided), and its flash's place and
    velocity; a clock its mirrors no longer make is a row with its refusal (A13.28)."""
    rows = []
    for name, mirrors in scene.light_clocks().items():
        try:
            clock = scene.light_clock(name)
        except ValueError as refused:  # A13.28: a clock its mirrors no longer make is shown refused
            rows.append({"name": name, "mirrors": mirrors, "refused": str(refused)})
            continue
        try:
            ticks = clock.ticks(scene.time)
        except IndeterminateError:
            ticks = None
        rows.append({"name": name, "length": clock.length, "rest_length": clock.proper_length,
                     "gamma": clock.gamma, "tick": clock.tick, "ticks": ticks, "flash": clock.flash(scene.time),
                     "flash_velocity": clock.flash_velocity(scene.time),
                     "mirrors": mirrors, "refused": None})  # fmt: skip
    return rows


def system_row(scene):
    """The system's total 4-momentum (E/c, p) and its rest mass, light included (A13.8)."""
    rel = scene._relativity
    parts = [
        o.particle.four_momentum
        for o in scene.objects()
        if o.mass is not None or o.id in rel.flashes
    ]
    if not parts:
        return None
    whole = collisions.total(parts)
    try:
        mass = collisions.rest_mass(whole, scene.speed_of_light)
    except ValueError:  # A13.8: light alone has no rest frame
        mass = None
    return {"four_momentum": whole, "rest_mass": mass}


def world_lines(scene, frame=None):
    """Each body's world line as plain numbers in the chosen frame: [(ct', x', y'), ...] from
    its recorded steps, nominal values for drawing (A13.23); and its clock's readings."""
    rel = scene._relativity
    boost = rel.boost(frame)
    c = scene.speed_of_light.value
    w = None if boost is None else [q.value / c for q in boost.proper_velocity]
    g = None if boost is None else boost.gamma.value
    lines = {}
    for obj in scene.objects():
        trace = scene.trace(obj.id)
        points = []
        for k, t in enumerate(trace.time):
            place = [trace.column("x", i)[k] for i in range(trace.axes)]
            ct = c * t
            if w is not None:
                along = sum(a * b for a, b in zip(w, place))
                place = [p + (along / (g + 1.0)) * wi - ct * wi for p, wi in zip(place, w)]
                ct = g * ct - along
            points.append((ct, *place))
        times, taus = scene.clock(obj.id)
        lines[obj.id] = {"name": obj.name, "color": obj.color, "points": points,
                         "clock": list(zip(times, taus)), "flash": obj.id in rel.flashes}  # fmt: skip
    for name, (t, place) in rel.events.items():  # A13.21: each named event, in the frame
        t_seen, place_seen = rel.event(t, place, frame)
        lines[f"event: {name}"] = {"name": name, "color": "#000000", "clock": [],
                                   "points": [(c * t_seen.value,
                                               *(q.value for q in place_seen.components))],
                                   "flash": False, "event": True}  # fmt: skip
    return lines


def start_totals(scene):
    """The system's momentum Σ p and energy Σ E at t = 0, from each body's start (A13.9)."""
    rel, c = scene._relativity, scene.speed_of_light
    momenta, energies = [], []
    for obj in scene.objects():
        x, v, _ = obj.start
        if obj.id in rel.flashes:
            flash = dynamics.Flash(x, *rel.flashes[obj.id], c=c)
            momenta.append(flash.momentum)
            energies.append(flash.energy)
        elif obj.mass is not None:
            m, u = rel.start_masses.get(obj.id, obj.mass), lorentz.proper_velocity(v, c)
            momenta.append(m * u)
            energies.append(lorentz.gamma(u, c) * m * c * c)
    if not momenta:
        return {}
    return {"momentum": _sum(momenta), "energy": _sum(energies)}


def frame_reading(scene, beta):
    """The frame moving along x at `beta`, decimal text such as "0.60": its velocity (None at
    zero), γ and rapidity, for the frame slider (A13.4, A13.21)."""
    share = decimal(beta, DIMENSIONLESS)
    along = share * scene.speed_of_light
    rest = [0.0 * METRE_PER_SECOND] * (scene.axes - 1)
    velocity = None if share.value == 0.0 else Vector(along, *rest)
    return {
        "velocity": velocity,
        "gamma": lorentz.gamma_of_speed(abs(along), scene.speed_of_light),  # A13.4
        "rapidity": functions.atanh(share),
    }
