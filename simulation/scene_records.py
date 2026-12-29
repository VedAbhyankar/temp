"""Data records, constants, and crossing helpers used by simulation/scene.py and its mixins.

Kept in a leaf module so Scene and its mixins share Phase, Spin, SceneObject, Collision,
Occurrence, Reading, Trace, ValidationError, and the interval crossing helpers without cycles.
"""

import functools
import math
from array import array

from mathematics.core import quantity as _quantity
from mathematics.core.enforcement import decide, enforce
from mathematics.core.quantity import (
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    agrees as quantities_agree,
    between,
    decimal,
)
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.geometry.vector import Vector, agrees
from physics.dynamics import closed_form as dynamics
from physics.energy import energy as energies
from physics.kinematics import line_closed_form as closed_form
from physics.kinematics import vector_closed_form as vector_calculator
from physics.momentum import collisions as two_bodies
from physics.momentum import descartes
from physics.momentum import momentum as momenta
from physics.rotation import closed_form as turning
from simulation.scene_types import ScheduledForce, Watch  # noqa: F401


# Okabe-Ito colour-blind-safe palette: consecutive bodies stay distinguishable.
DEFAULT_COLOR_PALETTE = [
    "#E69F00",  # orange
    "#56B4E9",  # sky blue
    "#009E73",  # bluish green
    "#F0E442",  # yellow
    "#0072B2",  # blue
    "#D55E00",  # vermillion
    "#CC79A7",  # reddish purple
    "#000000",  # black
]
DEFAULT_STEP_SIZE = decimal("0.01", SECOND)
RUN_STEP_LIMIT = 2_000_000  # run() stops here whatever it waits for (A0.33)
LOOKAHEAD_STEP_LIMIT = 200_000  # how far a copy may run ahead to close an event's window
AXES = (1, 2, 3)  # a line, a flat scene, a solid one
MOST_AXES = 3  # our universe's space: three axes at most (A1.14); a universe may bend it to 4
COLLISIONS = (None, "elastic", "stick", "contact")  # what touching bodies do (A4.8, A7.13)
STATIC_COLOR = "#8c8c8c"  # a static body's colour unless chosen: a floor reads as grey
LAWS = ("energy", "momentum", "angular momentum")  # the conservation laws checked (A5.16)
QUARTER_TURN = 1.5707963267948966  # a pole's latitude, pi/2 rad (A5.30)


class ValidationError(Exception):
    """A body's simulated range stopped overlapping the calculator's: an error
    bound the engine declared was broken."""


class Phase:
    """A stretch of the calculator's motion for one body: from moment t0 it is
    at x0, moving at v0, with constant acceleration a, in closed form: Tier 0's
    calculator on a line, Tier 1's (the same arithmetic, axis by axis) for
    vectors. `cause` says what began it: "start", an edit by hand of "x", "v"
    or "a", or None for a change of force or a scheduled change. For a body
    with a mass it keeps the forces in force through it, its named forces and
    its weight, so the work each does can be counted (A3.10).

    In a planet's pull the constant acceleration is the pull where the stretch
    began, `pulled_at`, and the stretch carries `model`: how far the closed form
    may stand from the motion in the real field, (dx, dv) bounds axis by axis,
    grown each step by the field's variation over the places the body visits;
    every position and velocity it gives is widened by them (A5.28)."""

    __slots__ = (
        "t0", "x0", "v0", "a", "cause", "forces", "weight", "pulled_at", "planet", "model",
        "scale", "coupling",
    )  # fmt: skip

    def __init__(
        self, t0, x0, v0, a, cause="start", forces=None, weight=None, pulled_at=None, planet=None
    ):
        self.t0, self.x0, self.v0, self.a = t0, x0, v0, a
        self.cause, self.forces, self.weight = cause, forces, weight
        self.pulled_at, self.planet, self.model = pulled_at, planet, None
        self.coupling = None  # A1.5 bent: the rate k by which the first axis follows the second's velocity
        self.scale = 1.0  # A8.19: a sliding body's closed form varies by (1 + mu_k) the pull's

    def _calculator(self):
        return vector_calculator if isinstance(self.x0, Vector) else closed_form

    def position(self, t):
        x = self.state(t)[0] if self.coupling is not None else self._calculator().position_at(
            self.x0, self.v0, self.a, t - self.t0)
        return x if self.model is None else x.widened_by(self.model[0])

    def velocity(self, t):
        if self.coupling is not None:  # A1.5 bent: the velocity of the plane where the axes talk
            return self.state(t)[1]
        v = self._calculator().velocity_at(self.v0, self.a, t - self.t0)
        return v if self.model is None else v.widened_by(self.model[1])

    def state(self, t):
        """(x, v) at moment t, the time since t0 worked out once, each widened by
        the stretch's model error so far, if it has one (A5.28)."""
        elapsed, calculator = t - self.t0, self._calculator()
        if self.coupling is not None:  # A1.5 bent: the calculator of the plane where the axes talk
            x = calculator.coupled_position_at(self.x0, self.v0, self.a, self.coupling, elapsed)
            v = calculator.coupled_velocity_at(self.v0, self.a, self.coupling, elapsed)
        else:
            x = calculator.position_at(self.x0, self.v0, self.a, elapsed)
            v = calculator.velocity_at(self.v0, self.a, elapsed)
        if self.model is not None:
            x, v = x.widened_by(self.model[0]), v.widened_by(self.model[1])
        return (
            x,
            v,
        )


class Spin:
    """A stretch of the calculator's turning for one rigid body (Tier 6): from
    moment t0 at angle theta0, turning at omega0, with constant angular
    acceleration alpha, the torques in force through it kept, and what began it:
    "start", an edit of "orientation" or "omega", or None for a change of torque
    (A6.11)."""

    __slots__ = ("t0", "theta0", "omega0", "alpha", "cause", "torques")

    def __init__(self, t0, theta0, omega0, alpha, cause="start", torques=None):
        self.t0, self.theta0, self.omega0, self.alpha = t0, theta0, omega0, alpha
        self.cause, self.torques = cause, torques or {}

    def state(self, t):
        """(theta, omega) at moment t, in closed form (A6.4)."""
        elapsed = t - self.t0
        return (
            turning.orientation_at(self.theta0, self.omega0, self.alpha, elapsed),
            turning.angular_velocity_at(self.omega0, self.alpha, elapsed),
        )


class SceneObject:
    """A body in the scene. Its id, name and colour are authoring facts that
    change nothing physical (A0.34); its particle is the engine's, and moves
    it; start holds its position, velocity and acceleration at t = 0; phases
    are the calculator's motion for it, one per stretch of constant
    acceleration. A body with a mass (Tier 2) has its mass, the forces on it
    by name, and the forces it starts with; a body without one has mass None.
    Change it through the Scene's methods."""

    __slots__ = (
        "id", "name", "color", "particle", "start", "phases", "mass", "forces", "start_forces",
        "radius", "shape", "torques", "start_torques", "spins", "start_spin", "static", "gm",
        "given_a",
    )  # fmt: skip

    def __init__(self, object_id, name, color, particle, start, phases, mass=None):
        self.id, self.name, self.color = object_id, name, color
        self.particle, self.start, self.phases = particle, start, phases
        self.mass, self.forces, self.start_forces = mass, {}, {}
        # the acceleration the body is given (A0.26): its particle's acceleration is this plus
        # every scheduled change in force; a body with a mass has none, its forces act instead
        self.given_a = start[2] if mass is None else None
        self.radius = None  # a length, for collisions (Tier 4), or None: a point
        self.shape = None  # a rigid body's shape (Tier 6), or None: no orientation
        self.torques, self.start_torques, self.spins, self.start_spin = {}, {}, [], None
        self.static = False  # a static body (Tier 7): its particle a StaticBody
        self.gm = None  # its G M where its pull is given by it, else None: G m (A5.43)

    def __repr__(self):
        return f"SceneObject({self.id!r}, {self.name!r})"


class ScheduledAcceleration:
    """From `time` the body `object_id` adds `acceleration` to its given acceleration, until
    `until` if one is given: a contribution to the sum that is the body's acceleration (A0.26)."""

    __slots__ = ("time", "object_id", "acceleration", "until")

    def __init__(self, time, object_id, acceleration, until=None):
        self.time, self.object_id, self.acceleration = time, object_id, acceleration
        self.until = until

    def __repr__(self):
        ends = "" if self.until is None else f", until {self.until}"
        return (
            f"ScheduledAcceleration({self.object_id!r}, at {self.time}, "
            f"adds {self.acceleration}{ends})"
        )




class ScheduledField:
    """At `time`, the field `name` turns on or off (A5.15). `before` is whether it
    was on when the change was made, so that a reset can undo it."""

    __slots__ = ("time", "name", "on", "before")

    def __init__(self, time, name, on):
        self.time, self.name, self.on, self.before = time, name, on, None

    def __repr__(self):
        return f"ScheduledField({self.name!r}, at {self.time}, {'on' if self.on else 'off'})"


class Collision:
    """Two bodies that collided at the end of a step: when, which, how, and
    their velocities, total momentum and total kinetic energy before and after,
    with whether each was kept (A4.10)."""

    __slots__ = (
        "time", "object_ids", "kind", "velocities_before", "velocities_after",
        "momentum_before", "momentum_after", "kinetic_before", "kinetic_after",
        "momentum_kept", "energy_kept", "impulses", "reaction", "reaction_kept", "plan", "moment",
        "places",
    )  # fmt: skip

    def __init__(self, time, object_ids, kind, before, after, masses, reaction=two_bodies.PAIR,
                 signs=dynamics.POSITIVE, norm=None, energy_states=None):  # fmt: skip
        self.time, self.object_ids, self.kind = time, tuple(object_ids), kind
        self.velocities_before, self.velocities_after = before, after
        # A4.4 (item 108): how the contact was decided, and its moment's range (earliest, latest)
        self.plan, self.moment = "decided", None
        self.places = None  # A4.9: each body's place at the moment of contact, with its range
        self.impulses = tuple(
            momenta.of(m, v1 - v0, signs) for m, v0, v1 in zip(masses, before, after)
        )  # A2.18: what each body was given, m (v' - v), one end of a pair each
        self.momentum_before = momenta.total_momentum(zip(masses, before), signs)  # A2.2
        self.momentum_after = momenta.total_momentum(zip(masses, after), signs)  # A2.2
        # A4.6 is checked at the contact (audit section 4.4): energy_states are the velocities
        # there, (before, after), where momentum is checked at the step's end (A4.10)
        kinetic_before, kinetic_after = energy_states if energy_states is not None else (before, after)
        # A1.26: each K is ½ m |v|² by the universe's norm, Euclid's when `norm` is None
        self.kinetic_before = _sum_of(
            energies.kinetic(m, v, signs, norm) for m, v in zip(masses, kinetic_before)
        )  # A2.2, as the universe has it
        self.kinetic_after = _sum_of(
            energies.kinetic(m, v, signs, norm) for m, v in zip(masses, kinetic_after)
        )  # A2.2, as the universe has it
        self.momentum_kept = agrees(self.momentum_before, self.momentum_after)
        self.energy_kept = agrees(self.kinetic_before, self.kinetic_after)
        # A4.3 as the universe has it: the first body's impulse is -λ times the second's
        self.reaction = reaction
        self.reaction_kept = agrees(self.impulses[0], self.impulses[1] * (-1.0 * reaction))

    def __repr__(self):
        return f"Collision({self.object_ids}, {self.kind}, at {self.time})"


# A4.4 (owner notes, items 89 and 108): an undecided contact is re-stepped at dt/2, dt/4 and on,
# up to the cap `_halving_cap` derives from the inputs' own ranges. The cap is at most this many
# halvings, 2^13 - 2 sub-steps of the pair: the cost the scene accepts for one undecided step.
MOST_HALVINGS = 12

# binary64's unit roundoff doubled, 2^-52: one rounded addition moves a place by at most this
# share of its size, so a step's places carry at most this much rounding per step (A0.8).
ROUNDING = 2.0**-52


def _covering(a, b):
    """The smallest range holding both quantities' ranges, its nominal value kept (A0.8)."""
    return Quantity.from_ends(a.value, min(a.lower, b.lower), max(a.upper, b.upper), a.dimension)


def _hull_velocity(collided, free):
    """A velocity holding both outcomes of an undecided contact, axis by axis (A4.4)."""
    return type(collided)(*(_covering(a, b) for a, b in zip(collided, free)))


def _up(value):
    """The next binary64 number above `value`: an upper bound rounded outward (A0.8)."""
    return math.nextafter(value, math.inf)


def _down(value):
    """The next binary64 number below `value`: a lower bound rounded outward (A0.8)."""
    return math.nextafter(value, -math.inf)


def _widened(q, d):
    """A quantity whose ranges are widened by d on each side, rounded outward (A0.8, A5.6)."""
    if d == 0.0:
        return q
    return _quantity.Quantity.from_ends(q.value, _down(q.lower - d), _up(q.upper + d), q.dimension)


def _closing_time(gap, speed, size, pull, near):
    """The longest time, in seconds, a gap of `gap` metres takes to close (A4.4, item 108).

    The distance r(s) = |d(s)| between the centres, d(s) = d - s u + ½ s² w (A2.5), has
    r' = -(closing speed) and r'' = |u⊥(s)|²/r + w·n(s), so the closing speed changes by at
    most k(S) = |w| + (|u| + |w| S)²/r_min per second over a time S (`size` = |u|'s upper end,
    `pull` = |w|'s, `near` = r_min). With s₀ = gap/speed, over 2 s₀ the speed stays at least
    c = speed - 2 k s₀; where c >= speed/2 the gap closes within 2 s₀ at no less than c, so
    within gap/c. Every bound rounded outward. None where the speed may halve first."""
    if gap <= 0.0:
        return 0.0
    first = _up(gap / speed)
    rate = _up(pull + _up(_up(size + _up(pull * 2.0 * first)) ** 2) / near)
    slowest = _down(speed - _up(_up(2.0 * rate) * first))
    if slowest < 0.5 * speed:
        return None
    return _up(gap / slowest)


def _shortest_time(gap, speed, size, pull, near, longest):
    """The shortest time, in seconds, a gap of `gap` metres can take to close, the closing speed
    at most `speed` now and changing by at most the rate of `_closing_time` over `longest`
    seconds: gap / (speed + rate × longest), rounded down (A4.4, item 108)."""
    if gap <= 0.0:
        return 0.0
    rate = _up(pull + _up(_up(size + _up(pull * longest)) ** 2) / near)
    return max(0.0, _down(gap / _up(speed + _up(rate * longest))))


class _ContactPlan:
    """How a pair's contact in the step is taken (A4.4, A4.9; owner notes 89 and 108).

    kind: "decided" (surely touching while surely closing), "exact" (the places touch exactly,
    within the rounding the run has accumulated: decided as touching, a labelled estimate,
    A0.27, since the floor is an estimate and the ranges leave the touch open), "covering" (the ranges
    leave it open and the contact lies within a step: resolved now, the reading the range that
    covers both outcomes, the collided branch carried on), "open" (the contact may lie more
    than a step ahead: the reading covers both outcomes, the free branch carried on), and
    "estimate" (the closing undecided: the nominal values decide, a labelled estimate, A0.27).
    tau: the contact moment's range before the step's end, a Quantity in seconds; below zero
    where the contact may still lie ahead. halvings: how many the re-stepping took."""

    def __init__(self, kind, tau, halvings=0):
        self.kind, self.tau, self.halvings = kind, tau, halvings


def _reverses(d, before, after):
    """Whether the closing speed along d reverses whole, (v1' - v2') · d = -(v1 - v2) · d,
    the elastic rule that stands where a bend of A4.3 withdraws energy (A4.6)."""
    closing = (before[0] - before[1]).dot(d)
    return quantities_agree((after[0] - after[1]).dot(d), -1.0 * closing)  # A4.10


def _sum_of(quantities):
    """The sum of one or more quantities, in order."""
    total = None
    for quantity in quantities:
        total = quantity if total is None else total + quantity
    return total


# A4.16 bent: the least count of Descartes's "equal" (owner notes, item 79), two speeds whose
# difference is at most the speed count, and two sizes at most the mass count, being equal. The
# sandbox's default is a thousandth of a metre per second and of a kilogram, stated with its unit.
DESCARTES_LEAST_COUNT = (Quantity(1e-3, METRE_PER_SECOND), Quantity(1e-3, KILOGRAM))


def _descartes_after(first, second, least_speed, least_size):
    """A4.16 bent: Descartes's rules on the line of centres (art. 46 to 52), on the ranges of the
    places and velocities (A4.9), with "equal" decided against the least counts. The velocities
    along the line of centres n = (x1 - x2) / |x1 - x2| are the rules' one-dimensional motions:
    the body at the smaller place along n is a, the other b, each body's size its mass. Each
    velocity's part across n is kept, as Descartes keeps a body's direction apart from its
    quantity of motion. Returns the two velocities, first's then second's, and whether the
    scalar quantity of motion is kept (art. 40)."""
    gap = first.particle.x - second.particle.x
    size = gap.magnitude()
    # A4.16: two centres that may coincide have no line between them, in every mode
    enforce("A4.16", decide(size, ">", Quantity(0.0, size.dimension)),
            "Descartes's rules need a line between two bodies: their centres may coincide",
            ValueError)  # fmt: skip
    n = gap * (1 / size)
    left, right = second, first  # n runs from second to first: first lies farther along it
    ua = left.particle.v.dot(n)
    ub = right.particle.v.dot(n)
    ma, mb = left.mass, right.mass
    ua2, ub2, _ = descartes.collide(ma, ua, mb, ub, least_speed, least_size)  # A4.16, arts. 46-52
    left_after = left.particle.v + (ua2 - ua) * n
    right_after = right.particle.v + (ub2 - ub) * n
    before = descartes.quantity_of_motion([ma, mb], [ua, ub])
    after = descartes.quantity_of_motion([ma, mb], [ua2, ub2])
    kept = quantities_agree(before, after)  # A4.16, art. 40: the scalar quantity of motion
    if left is first:
        return (left_after, right_after), kept
    return (right_after, left_after), kept


# Watch is imported and re-exported from simulation.scene_types above.


class Occurrence:
    """One answer to a watch, the number-th.

    noticed: the time at the end of the step that crossed it, and states the
    bodies' (x, v) then: what the simulation saw. came_from: +1 if the watched
    difference was above zero before, -1 if below. window: the moment proven to
    hold the event, None while unproven; state_windows: each body's
    (x, v) ranges over that window. calculator, calculator_states: the
    calculator's moment for the event and the bodies' (x, v) then, None if it
    has none. validated: True when the window holds the calculator's moment and
    each body's ranges hold its states, False when they do not, None when
    undetermined; reason says why when it is not True. value: for an extremum watch (B6), the
    reading's hull over the window (a Quantity with its range); None for the other watches.
    """

    __slots__ = (
        "watch",
        "number",
        "noticed",
        "states",
        "came_from",
        "window_start",
        "window",
        "state_windows",
        "calculator",
        "calculator_states",
        "validated",
        "reason",
        "value",
    )

    def __init__(self, watch, number, noticed, states, came_from):
        self.watch, self.number, self.noticed, self.states = watch, number, noticed, states
        self.came_from, self.window_start = came_from, None
        self.window = self.calculator = self.validated = self.value = None
        self.state_windows, self.calculator_states, self.reason = {}, {}, ""

    def __repr__(self):
        return (
            f"Occurrence({self.watch!r} #{self.number}, noticed {self.noticed}, "
            f"validated={self.validated})"
        )


class Reading:
    """A body at the scene's present moment: the simulation's x, v, a (for a
    body with a mass, the acceleration its forces give now) and the
    calculator's x, v; its mass, or None; and its G M where its pull is given by it, or
    None (A5.43)."""

    __slots__ = ("x", "v", "a", "calculator_x", "calculator_v", "mass", "gm")

    def __init__(self, x, v, a, calculator_x, calculator_v, mass=None, gm=None):
        self.x, self.v, self.a = x, v, a
        self.calculator_x, self.calculator_v = calculator_x, calculator_v
        self.mass, self.gm = mass, gm


class Trace:
    """Everything one body did, a sample at each step boundary since it entered
    the scene or since Reset: time, and each axis of x, v and a, with their
    radii, each axis kept apart (A1.18), and the index of the calculator's phase
    in force. A body moved by hand mid-run gets a second sample at the same
    moment, after the jump.

    column(role, axis) and radii(role, axis) give one axis of x, v or a; on a
    line, x, x_radius, v, v_radius, a and a_radius name the one axis."""

    __slots__ = ("axes", "time", "time_radius", "phase", "_columns")

    def __init__(self, axes=1):
        self.axes = axes
        self.time, self.time_radius, self.phase = array("d"), array("d"), array("q")
        self._columns = {
            (role, axis, part): array("d")
            for role in ("x", "v", "a")
            for axis in range(axes)
            for part in ("value", "radius")
        }

    def append(self, time, x, v, a, phase):
        """A sample: the moment, x, v, the acceleration for the step ahead, and
        the calculator's phase in force."""
        self.phase.append(phase)
        self.time.append(time.value)
        self.time_radius.append(time.radius)
        for role, whole in (("x", x), ("v", v), ("a", a)):
            for axis, component in enumerate(_parts(whole)):
                self._columns[role, axis, "value"].append(component.value)
                self._columns[role, axis, "radius"].append(component.radius)

    def drop_last(self):
        for values in (self.time, self.time_radius, self.phase, *self._columns.values()):
            values.pop()

    def column(self, role, axis=0):
        """Every recorded value of one axis of x, v or a."""
        return self._columns[role, axis, "value"]

    def radii(self, role, axis=0):
        """Every recorded radius of one axis of x, v or a."""
        return self._columns[role, axis, "radius"]

    def _line(self, role, part):
        if self.axes != 1:
            raise AttributeError(f"a body of {self.axes} axes: use column() and radii() by axis")
        return self._columns[role, 0, part]

    x = property(lambda self: self._line("x", "value"))
    x_radius = property(lambda self: self._line("x", "radius"))
    v = property(lambda self: self._line("v", "value"))
    v_radius = property(lambda self: self._line("v", "radius"))
    a = property(lambda self: self._line("a", "value"))
    a_radius = property(lambda self: self._line("a", "radius"))


class _Tracker:
    """What a watch remembers between steps: the watched difference at the last
    boundary; the last boundary at which it was surely above zero and surely
    below (absent until it has been), and the moment tracking began, the
    earliest a window can start; and the calculator's moments for the current
    phases (None when they must be worked out again)."""

    __slots__ = ("previous", "last_sure", "began", "roots")

    def __init__(self, difference, now):
        self.began, self.roots, self.last_sure = now, None, {}
        self.observe(difference, now)

    def observe(self, difference, now):
        """The watched difference at the boundary `now`."""
        self.previous = difference
        side = _side(difference)
        if side:
            self.last_sure[side] = now


def _sign(value):
    """+1, -1 or 0: the side of zero a nominal value is on, as the simulation sees it."""
    return (value > 0.0) - (value < 0.0)


def _side(difference):
    """+1 surely above zero, -1 surely below, 0 if its range holds zero."""
    if difference.lower > 0.0:
        return 1
    if difference.upper < 0.0:
        return -1
    return 0


def _hull(quantities):
    """A quantity whose range holds every given quantity's range."""
    return functools.reduce(between, quantities)


def _parts(value):
    """A value's components: a vector's, or a quantity on its own."""
    return value.components if isinstance(value, Vector) else (value,)


def _whole(parts, axes):
    """Components put back together: one quantity on a line, else a vector."""
    return parts[0] if axes == 1 else Vector(*parts)


# B6 (Tier 0's re-opening of D26): an extremum watch's kind names its reading and its direction,
# +1 for a maximum (the reading rises to it and falls after) and -1 for a minimum. A position's
# extremum is where its velocity is zero; a velocity's, where its acceleration changes sign.
EXTREMUM_KINDS = {
    "position maximum": ("position", 1),
    "position minimum": ("position", -1),
    "velocity maximum": ("velocity", 1),
    "velocity minimum": ("velocity", -1),
}


def _extremum_reading(watch):
    """The reading an extremum watch asks about, or None for any other watch (B6)."""
    return EXTREMUM_KINDS[watch.kind][0] if watch.kind in EXTREMUM_KINDS else None


def _turns_toward(watch, came_from):
    """Whether a crossing from the side came_from is the watch's event: every crossing is one
    of a crossing watch; an extremum is the crossing in its own direction (B6)."""
    return watch.kind not in EXTREMUM_KINDS or came_from == EXTREMUM_KINDS[watch.kind][1]

def _embedded(quantity, axes):
    """A1.14, re-opened: the quantity along x as a vector of `axes` axes, zero on the others."""
    zero = Quantity(0.0, quantity.dimension)
    return Vector(quantity, *[zero] * (axes - 1))

def _with_axes(vector, axes):
    """A1.14: a vector of a plane given a z of exactly zero, or a vector of space
    with its z (checked zero) set aside."""
    if axes == 3:
        return Vector(*vector.components, Quantity(0.0, vector.dimension))
    return Vector(*vector.components[:2])

