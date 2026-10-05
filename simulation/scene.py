"""The Scene: bodies on one line, one clock, and the questions asked of them.

A Scene holds bodies (SceneObject), each moved by an engine Particle1D. step()
is the one place time advances: every body takes the same step at once, on the
scene's one clock (S0.1), each on its own particle with no effect on any other
(S0.2). After each step the scene checks every body against the calculator,
which follows the same history in closed form (S0.11), and raises
ValidationError if a body's range no longer overlaps the calculator's (S0.8).

A watch asks when something happens: a body reaching a position or a velocity,
or two bodies meeting. The scene notices an event at the end of the step that
crosses it (S0.6). It then proves a window around it: from the last moment the
watched difference was surely on one side to the first it was surely on the
other, running a copy of itself forward when the second moment lies ahead
(S0.7). The calculator's own moment for the event, and the bodies' states,
must lie inside the window for the event to be validated (S0.9).

A scene starts at t = 0 (S0.3). Edits at the start set the start; edits later
change the motion from that moment, and Reset discards them (S0.4). A
scheduled change of acceleration takes effect at the first step whose time
reaches its moment (S0.5). Nothing stops a body at a place or at another body
(S0.10). run() steps to the scene's stop, and never forever (S0.12).
"""

import copy
import logging
from array import array

from engine.tier0_kinematics_scalar import Particle1D, closed_form
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    IndeterminateError,
    Quantity,
    agrees,
    between,
    decimal,
    require,
)

logger = logging.getLogger(__name__)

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
RUN_STEP_LIMIT = 2_000_000  # run() stops here whatever it waits for (S0.12)
LOOKAHEAD_STEP_LIMIT = 200_000  # how far a copy may run ahead to close an event's window


class ValidationError(Exception):
    """A body's simulated range stopped overlapping the calculator's: an error
    bound the engine declared was broken."""


class Phase:
    """A stretch of the calculator's motion for one body: from moment t0 it is
    at x0, moving at v0, with constant acceleration a, in closed form."""

    __slots__ = ("t0", "x0", "v0", "a")

    def __init__(self, t0, x0, v0, a):
        self.t0, self.x0, self.v0, self.a = t0, x0, v0, a

    def position(self, t):
        return closed_form.position_at(self.x0, self.v0, self.a, t - self.t0)

    def velocity(self, t):
        return closed_form.velocity_at(self.v0, self.a, t - self.t0)


class SceneObject:
    """A body in the scene. Its id, name and colour are authoring facts that
    change nothing physical (S0.13); its particle is the engine's, and moves
    it; start holds its position, velocity and acceleration at t = 0; phases
    are the calculator's motion for it, one per stretch of constant
    acceleration. Change it through the Scene's methods."""

    __slots__ = ("id", "name", "color", "particle", "start", "phases")

    def __init__(self, object_id, name, color, particle, start, phases):
        self.id, self.name, self.color = object_id, name, color
        self.particle, self.start, self.phases = particle, start, phases

    def __repr__(self):
        return f"SceneObject({self.id!r}, {self.name!r})"


class ScheduledAcceleration:
    """At `time`, the body `object_id` takes acceleration `acceleration`."""

    __slots__ = ("time", "object_id", "acceleration")

    def __init__(self, time, object_id, acceleration):
        self.time, self.object_id, self.acceleration = time, object_id, acceleration

    def __repr__(self):
        return f"ScheduledAcceleration({self.object_id!r}, at {self.time}, a = {self.acceleration})"


class Watch:
    """A question asked of the motion. kind "position": when does the body
    object_ids[0] reach `target`, a position? "velocity": when does it reach
    `target`, a velocity? "meeting": when are the bodies object_ids[0] and [1]
    at the same place (target None)?"""

    __slots__ = ("kind", "object_ids", "target")

    def __init__(self, kind, object_ids, target):
        self.kind, self.object_ids, self.target = kind, tuple(object_ids), target

    def __repr__(self):
        return f"Watch({self.kind!r}, {self.object_ids}, {self.target})"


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
    undetermined; reason says why when it is not True.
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
    )

    def __init__(self, watch, number, noticed, states, came_from):
        self.watch, self.number, self.noticed, self.states = watch, number, noticed, states
        self.came_from, self.window_start = came_from, None
        self.window = self.calculator = self.validated = None
        self.state_windows, self.calculator_states, self.reason = {}, {}, ""

    def __repr__(self):
        return (
            f"Occurrence({self.watch!r} #{self.number}, noticed {self.noticed}, "
            f"validated={self.validated})"
        )


class Reading:
    """A body at the scene's present moment: the simulation's x, v, a and the
    calculator's x, v."""

    __slots__ = ("x", "v", "a", "calculator_x", "calculator_v")

    def __init__(self, x, v, a, calculator_x, calculator_v):
        self.x, self.v, self.a = x, v, a
        self.calculator_x, self.calculator_v = calculator_x, calculator_v


class Trace:
    """Everything one body did, a sample at each step boundary since it entered
    the scene or since Reset: time, x, v and a with their radii, and the index
    of the calculator's phase in force. A body moved by hand mid-run gets a
    second sample at the same moment, after the jump."""

    __slots__ = ("time", "time_radius", "x", "x_radius", "v", "v_radius", "a", "a_radius", "phase")

    def __init__(self):
        for name in self.__slots__:
            setattr(self, name, array("q" if name == "phase" else "d"))

    def append(self, time, particle, phase):
        self.phase.append(phase)
        for values, radii, quantity in (
            (self.time, self.time_radius, time),
            (self.x, self.x_radius, particle.x),
            (self.v, self.v_radius, particle.v),
            (self.a, self.a_radius, particle.a),
        ):
            values.append(quantity.value)
            radii.append(quantity.radius)

    def drop_last(self):
        for name in self.__slots__:
            getattr(self, name).pop()


class _Tracker:
    """What a watch remembers between steps: the watched difference at the last
    boundary; the last boundary at which it was surely above zero and surely
    below (absent until it has been), and the moment tracking began, the
    earliest a window can start; and the calculator's moments for the current
    phases (None when they must be worked out again)."""

    __slots__ = ("previous", "last_sure", "began", "roots")

    def __init__(self, previous, now):
        self.previous, self.began, self.roots = previous, now, None
        side = _side(previous)
        self.last_sure = {side: now} if side else {}


def _side(difference):
    """+1 surely above zero, -1 surely below, 0 if its range holds zero."""
    if difference.lower > 0.0:
        return 1
    if difference.upper < 0.0:
        return -1
    return 0


def _hull(quantities):
    """A quantity whose range holds every given quantity's range."""
    found = quantities[0]
    for quantity in quantities[1:]:
        found = between(found, quantity)
    return found


class Scene:
    """Bodies on one straight line, moved together on one clock."""

    def __init__(self, step_size=DEFAULT_STEP_SIZE):
        self._objects = {}
        self._next_id = 1
        self._next_color = 0
        self._step_size = self._checked_step_size(step_size)
        self._epoch = 0.0 * SECOND
        self._steps_in_epoch = 0
        self._steps = 0
        self._time = 0.0 * SECOND
        self._schedule = []
        self._applied = set()
        self._watches = []
        self._trackers = {}
        self._occurrences = {}
        self._calculator_moments = {}
        self._stop = None
        self._stopped = False
        self._lookahead = False
        self._traces = {}

    # --- the clock -------------------------------------------------------------------------

    @property
    def time(self):
        """The scene's one clock (S0.1)."""
        return self._time

    @property
    def step_size(self):
        return self._step_size

    def set_step_size(self, dt):
        """The time each step advances, surely positive (S0.14); a change
        mid-run takes effect from the next step."""
        self._step_size = self._checked_step_size(dt)
        self._epoch, self._steps_in_epoch = self._time, 0
        logger.info("set_step_size: %s", self._step_size)

    @staticmethod
    def _checked_step_size(dt):
        require(dt, SECOND, "a step size")
        if dt.lower <= 0.0:  # S0.14, as the engine's T0.13
            raise ValueError(f"a step size must be a surely positive time, not {dt!r}")
        return dt

    def _at_start(self):
        return self._steps == 0

    # --- bodies -----------------------------------------------------------------------------

    def add_object(self, name, x, v, a, color=None):
        """A new body at position x, moving at v, with acceleration a. Its start
        is these values: at t = 0, whenever it was added."""
        particle = Particle1D(x=x, v=v, a=a)
        object_id = f"obj{self._next_id}"
        self._next_id += 1
        if color is None:
            color = DEFAULT_COLOR_PALETTE[self._next_color % len(DEFAULT_COLOR_PALETTE)]
            self._next_color += 1
        phases = [Phase(self._time, particle.x, particle.v, particle.a)]
        obj = SceneObject(object_id, name, color, particle, (x, v, a), phases)
        self._objects[object_id] = obj
        self._traces[object_id] = Trace()
        self._traces[object_id].append(self._time, particle, 0)
        logger.info("add_object: %s %r x=%s v=%s a=%s", object_id, name, x, v, a)
        return obj

    def remove_object(self, object_id):
        """Takes a body out, with every watch, scheduled change and stop that
        depends on it (S0.16)."""
        del self._objects[object_id]
        del self._traces[object_id]
        for watch in [w for w in self._watches if object_id in w.object_ids]:
            self.unwatch(watch)
        self._schedule = [c for c in self._schedule if c.object_id != object_id]
        logger.info("remove_object: %s", object_id)

    def get_object(self, object_id):
        return self._objects[object_id]

    def objects(self):
        return list(self._objects.values())

    def set_name(self, object_id, name):
        self._objects[object_id].name = name  # S0.13: an authoring fact
        logger.info("set_name: %s %r", object_id, name)

    def set_color(self, object_id, color):
        self._objects[object_id].color = color  # S0.13: an authoring fact
        logger.info("set_color: %s %s", object_id, color)

    def set_position(self, object_id, x):
        self._edit(object_id, "x", require(x, METRE, "a position x"))

    def set_velocity(self, object_id, v):
        self._edit(object_id, "v", require(v, METRE_PER_SECOND, "a velocity v"))

    def set_acceleration(self, object_id, a):
        self._edit(object_id, "a", require(a, METRE_PER_SECOND_SQUARED, "an acceleration a"))

    def _edit(self, object_id, name, value):
        """S0.4: at the start an edit sets the start; later it changes the motion
        from now on, and the calculator follows it (S0.11)."""
        obj = self._objects[object_id]
        setattr(obj.particle, name, value)
        if self._at_start():
            obj.start = (obj.particle.x, obj.particle.v, obj.particle.a)
            obj.phases = [Phase(self._time, *obj.start)]
            trace = self._traces[object_id]
            trace.drop_last()
            trace.append(self._time, obj.particle, 0)
        else:
            self._begin_phase(obj, **({name: value} if name in ("x", "v") else {}))
            self._traces[object_id].append(self._time, obj.particle, len(obj.phases) - 1)
        self._refresh_watches(object_id, teleported=name in ("x", "v"))
        logger.info("set_%s: %s %s at t=%s", name, object_id, value, self._time)

    def _begin_phase(self, obj, x=None, v=None):
        """S0.11: the calculator starts a new stretch now, from its own state, or
        from an edited position or velocity, with the body's acceleration."""
        last = obj.phases[-1]
        x0 = last.position(self._time) if x is None else x
        v0 = last.velocity(self._time) if v is None else v
        obj.phases.append(Phase(self._time, x0, v0, obj.particle.a))

    # --- scheduled changes ----------------------------------------------------------------

    def schedule_acceleration(self, object_id, time, a):
        """From `time` on, body `object_id` has acceleration a: it takes effect
        at the first step whose time reaches `time` (S0.5)."""
        require(time, SECOND, "a moment")
        require(a, METRE_PER_SECOND_SQUARED, "an acceleration")
        self._objects[object_id]  # a body that is there
        if time.upper < self._time.lower:
            raise ValueError(f"{time} has passed (t = {self._time}); edit the acceleration instead")
        change = ScheduledAcceleration(time, object_id, a)
        self._schedule.append(change)
        logger.info("schedule_acceleration: %s", change)
        self._apply_due_changes()
        return change

    def unschedule(self, change):
        self._schedule.remove(change)
        self._applied.discard(change)
        logger.info("unschedule: %s", change)

    def scheduled_changes(self, object_id=None):
        """Every scheduled change (or one body's), earliest first."""
        found = [c for c in self._schedule if object_id is None or c.object_id == object_id]
        return sorted(found, key=lambda c: c.time.value)

    def _apply_due_changes(self):
        """S0.5: each change whose moment the clock's range has reached, once a run."""
        for change in self.scheduled_changes():
            if change not in self._applied and self._time.upper >= change.time.lower:
                self._applied.add(change)
                obj = self._objects[change.object_id]
                obj.particle.a = change.acceleration
                if self._at_start():
                    obj.phases = [Phase(self._time, obj.particle.x, obj.particle.v, obj.particle.a)]
                    if obj.id in self._traces:  # the start's sample shows the acceleration in force
                        self._traces[obj.id].drop_last()
                        self._traces[obj.id].append(self._time, obj.particle, 0)
                else:
                    self._begin_phase(obj)
                self._refresh_watches(change.object_id, teleported=False)

    # --- watches ----------------------------------------------------------------------------

    def watch_position(self, object_id, x):
        """When does the body reach position x?"""
        return self._add_watch(Watch("position", [object_id], require(x, METRE, "a position")))

    def watch_velocity(self, object_id, v):
        """When does the body reach velocity v?"""
        target = require(v, METRE_PER_SECOND, "a velocity")
        return self._add_watch(Watch("velocity", [object_id], target))

    def watch_meeting(self, first_id, second_id):
        """When are the two bodies at the same place?"""
        if first_id == second_id:
            raise ValueError("a body is always where it is: a meeting needs two bodies")
        return self._add_watch(Watch("meeting", [first_id, second_id], None))

    def _add_watch(self, watch):
        for object_id in watch.object_ids:
            self._objects[object_id]  # bodies that are there
        self._watches.append(watch)
        self._occurrences[watch], self._calculator_moments[watch] = [], []
        self._trackers[watch] = _Tracker(self._difference(watch), self._time)
        logger.info("watch: %s", watch)
        return watch

    def unwatch(self, watch):
        self._watches.remove(watch)
        for table in (self._trackers, self._occurrences, self._calculator_moments):
            del table[watch]
        if self._stop is watch:
            self._stop = None
        logger.info("unwatch: %s", watch)

    def watches(self):
        return list(self._watches)

    def occurrences(self, watch=None):
        """The events the simulation noticed, each with its window and its
        validation (all watches' in order of watch, or one watch's)."""
        if watch is not None:
            return list(self._occurrences[watch])
        return [o for w in self._watches for o in self._occurrences[w]]

    def calculator_moments(self, watch):
        """The calculator's moments for a watch so far: (time, {id: (x, v)})."""
        return list(self._calculator_moments[watch])

    def _difference(self, watch):
        """The watched difference, zero at the event."""
        first = self._objects[watch.object_ids[0]].particle
        if watch.kind == "position":
            return first.x - watch.target
        if watch.kind == "velocity":
            return first.v - watch.target
        return first.x - self._objects[watch.object_ids[1]].particle.x

    def _refresh_watches(self, object_id, teleported):
        """After a change to a body: the calculator's moments for its watches
        must be worked out again; and after an edit of its position or velocity,
        a jump that is no motion, its watches start over from now, so the jump
        is no crossing and no window reaches back across it (S0.15)."""
        for watch in self._watches:
            if object_id in watch.object_ids:
                if teleported:
                    self._trackers[watch] = _Tracker(self._difference(watch), self._time)
                else:
                    self._trackers[watch].roots = None

    def _calculator_roots(self, watch):
        """The calculator's moments for the watch, from the current phases."""
        tracker = self._trackers[watch]
        if tracker.roots is None:
            try:
                tracker.roots = self._roots_from_phases(watch)
            except IndeterminateError as reason:
                logger.warning("the calculator cannot answer %s: %s", watch, reason)
                tracker.roots = []
        return tracker.roots

    def _roots_from_phases(self, watch):
        first = self._objects[watch.object_ids[0]].phases[-1]
        if watch.kind == "position":
            found = closed_form.times_at_position(first.x0, first.v0, first.a, watch.target)
            return [first.t0 + t for t in found]
        if watch.kind == "velocity":
            found = closed_form.time_at_velocity(first.v0, first.a, watch.target)
            return [] if found is None else [first.t0 + found]
        second = self._objects[watch.object_ids[1]].phases[-1]
        common = first.t0 if first.t0.value >= second.t0.value else second.t0
        found = closed_form.meeting_times(
            first.position(common), first.velocity(common), first.a,
            second.position(common), second.velocity(common), second.a,
        )  # fmt: skip
        return [common + t for t in found]

    def _calculator_states(self, watch, time):
        return {
            i: (
                self._objects[i].phases[-1].position(time),
                self._objects[i].phases[-1].velocity(time),
            )
            for i in watch.object_ids
        }

    # --- stopping and running ---------------------------------------------------------------

    @property
    def stop(self):
        """What run() stops at: a moment (a time quantity), a watch, or None."""
        return self._stop

    @property
    def stopped(self):
        """Whether the last step reached the stop."""
        return self._stopped

    def stop_at_time(self, time):
        self._stop = require(time, SECOND, "a stopping time")
        logger.info("stop_at_time: %s", time)

    def stop_when(self, watch):
        if watch not in self._watches:
            raise ValueError(f"{watch} is not one of this scene's watches")
        self._stop = watch
        logger.info("stop_when: %s", watch)

    def clear_stop(self):
        self._stop = None

    def run(self, limit=None):
        """Steps until the stop is reached and returns True; or, at `limit` (a
        time) or after RUN_STEP_LIMIT steps, stops and returns False (S0.12)."""
        if limit is not None:
            require(limit, SECOND, "a time limit")
        for _ in range(RUN_STEP_LIMIT):
            self.step()
            if self._stopped:
                return True
            if limit is not None and self._time.upper >= limit.lower:
                logger.info("run: reached the limit %s before the stop %s", limit, self._stop)
                return False
        logger.warning("run: %d steps without reaching the stop %s", RUN_STEP_LIMIT, self._stop)
        return False

    def reset(self):
        """S0.3: back to t = 0, every body at its start, every record cleared."""
        self._epoch, self._steps_in_epoch, self._steps = 0.0 * SECOND, 0, 0
        self._time = 0.0 * SECOND
        self._applied.clear()
        for obj in self._objects.values():
            obj.particle.x, obj.particle.v, obj.particle.a = obj.start
            obj.phases = [Phase(self._time, *obj.start)]
            self._traces[obj.id] = Trace()
            self._traces[obj.id].append(self._time, obj.particle, 0)
        self._apply_due_changes()
        for watch in self._watches:
            self._occurrences[watch], self._calculator_moments[watch] = [], []
            self._trackers[watch] = _Tracker(self._difference(watch), self._time)
        self._stopped = False
        logger.info("reset")

    def step(self):
        """Every body takes one step of the same size at once, on the one clock
        (S0.1), each on its own particle, reading no other body (S0.2); nothing
        stops a body at a place or at another body (S0.10). Returns the events
        noticed in this step."""
        before = self._time
        for obj in self._objects.values():
            obj.particle.step(self._step_size)
        self._steps += 1
        self._steps_in_epoch += 1
        self._time = self._epoch + self._steps_in_epoch * self._step_size
        noticed = self._watch_step(before)
        self._validate()
        self._apply_due_changes()
        if not self._lookahead:
            for obj in self._objects.values():
                self._traces[obj.id].append(self._time, obj.particle, len(obj.phases) - 1)
            for occurrence in noticed:
                self._finish(occurrence)
        self._stopped = self._stop_reached(before, noticed)
        return noticed

    def _stop_reached(self, before, noticed):
        if self._stop is None:
            return False
        if isinstance(self._stop, Watch):
            return any(o.watch is self._stop for o in noticed)
        return self._time.upper >= self._stop.lower > before.upper

    def _validate(self):
        """S0.8: every body's ranges overlap the calculator's, or the step fails."""
        for obj in self._objects.values():
            phase, particle = obj.phases[-1], obj.particle
            x, v = phase.position(self._time), phase.velocity(self._time)
            if not (agrees(particle.x, x) and agrees(particle.v, v)):
                raise ValidationError(
                    f"{obj.name} at t = {self._time}: "
                    f"simulated x = {particle.x}, v = {particle.v}; "
                    f"calculator x = {x}, v = {v}: the declared error ranges do not overlap"
                )

    def _watch_step(self, before):
        """S0.6: the events crossed in the step just taken, noticed at its end;
        and the calculator's moments in the same interval."""
        noticed = []
        for watch in self._watches:
            tracker = self._trackers[watch]
            for root in self._calculator_roots(watch):
                if before.value < root.value <= self._time.value:
                    states = self._calculator_states(watch, root)
                    self._calculator_moments[watch].append((root, states))
            difference = self._difference(watch)
            previous = tracker.previous.value
            if previous != 0.0 and (
                difference.value == 0.0 or (difference.value > 0.0) != (previous > 0.0)
            ):
                states = {
                    i: (self._objects[i].particle.x, self._objects[i].particle.v)
                    for i in watch.object_ids
                }
                number = len(self._occurrences[watch]) + 1
                occurrence = Occurrence(
                    watch, number, self._time, states, 1 if previous > 0.0 else -1
                )
                occurrence.window_start = tracker.last_sure.get(occurrence.came_from, tracker.began)
                self._occurrences[watch].append(occurrence)
                noticed.append(occurrence)
            tracker.previous = difference
            side = _side(difference)
            if side:
                tracker.last_sure[side] = self._time
        return noticed

    # --- proving and validating an event (S0.7, S0.9) ---------------------------------------

    def _finish(self, occurrence):
        """S0.7: prove the event's window, from the last boundary surely on the
        side it came from to the first surely on the other, running a copy ahead
        if that lies in the future; then S0.9: validate it against the
        calculator."""
        watch = occurrence.watch
        past = self._states_since(watch, occurrence.window_start)
        end_time, future, calculator = self._run_ahead(
            watch, -occurrence.came_from, occurrence.number
        )
        if end_time is None:
            occurrence.reason = "the window did not close within the lookahead"
        else:
            occurrence.window = between(occurrence.window_start, end_time)
            occurrence.state_windows = self._state_windows(watch, past, future)
        if calculator is not None:
            occurrence.calculator, occurrence.calculator_states = calculator
        occurrence.validated, occurrence.reason = self._verdict(occurrence)
        logger.info(
            "%s #%d noticed at t = %s; window %s; calculator %s; validated %s%s",
            watch, occurrence.number, occurrence.noticed, occurrence.window, occurrence.calculator,
            occurrence.validated, f" ({occurrence.reason})" if occurrence.reason else "",
        )  # fmt: skip

    def _indices_at(self, time):
        """Each body's trace index for the boundary at `time`."""
        found = {}
        for object_id, trace in self._traces.items():
            for index in range(len(trace.time) - 1, -1, -1):
                if trace.time[index] <= time.value:
                    found[object_id] = index
                    break
        return found

    def _states_since(self, watch, start_time):
        """Each watched body's (x, v, a) at every recorded boundary from
        start_time to now."""
        states = {}
        for object_id in watch.object_ids:
            trace = self._traces[object_id]
            first = self._indices_at(start_time).get(object_id, 0)
            states[object_id] = [
                (
                    Quantity(trace.x[i], METRE, trace.x_radius[i]),
                    Quantity(trace.v[i], METRE_PER_SECOND, trace.v_radius[i]),
                    Quantity(trace.a[i], METRE_PER_SECOND_SQUARED, trace.a_radius[i]),
                )
                for i in range(first, len(trace.time))
            ]
        return states

    def _run_ahead(self, watch, toward, number):
        """A copy of the scene, stepped on until the watched difference is surely
        on the `toward` side and the calculator has its number-th moment. Returns
        (that boundary's time or None, the watched bodies' states on the way,
        the calculator's moment or None). The scene itself does not move (S0.7).
        The k-th event noticed is paired with the calculator's k-th moment (S0.17)."""
        ahead = self._lookahead_copy()
        twin = ahead._watches[self._watches.index(watch)]
        future = {i: [] for i in watch.object_ids}
        end_time = self._time if _side(self._difference(watch)) == toward else None
        moments = ahead._calculator_moments[twin]
        for _ in range(LOOKAHEAD_STEP_LIMIT):
            if end_time is not None and len(moments) >= number:
                break
            ahead.step()
            if end_time is None:
                for i in watch.object_ids:
                    p = ahead._objects[i].particle
                    future[i].append((p.x, p.v, p.a))
                if _side(ahead._difference(twin)) == toward:
                    end_time = ahead._time
        calculator = moments[number - 1] if len(moments) >= number else None
        return end_time, future, calculator

    def _lookahead_copy(self):
        traces, self._traces = self._traces, {}
        try:
            ahead = copy.deepcopy(self)
        finally:
            self._traces = traces
        ahead._lookahead, ahead._stop = True, None
        return ahead

    def _state_windows(self, watch, past, future):
        """Each watched body's (x, v) ranges over the window. v is linear within
        a step, so its range is the hull of its boundary ranges; x may bulge
        between boundaries by up to |a|*dt**2/8, so its hull is widened by that."""
        windows = {}
        for object_id in watch.object_ids:
            states = past[object_id] + future[object_id]
            steepest = _hull([abs(a) for _, _, a in states]).upper
            bulge = steepest * METRE_PER_SECOND_SQUARED * self._step_size * self._step_size / 8.0
            x_window = _hull([x for x, _, _ in states]).widened_by(bulge)
            windows[object_id] = (x_window, _hull([v for _, v, _ in states]))
        return windows

    @staticmethod
    def _verdict(occurrence):
        """S0.9: validated when the window holds the calculator's moment and every
        body's ranges hold the calculator's states; undetermined without both."""
        if occurrence.window is None:
            return None, occurrence.reason
        if occurrence.calculator is None:
            return False, "the calculator has no such moment"
        if not agrees(occurrence.window, occurrence.calculator):
            return False, "the calculator's moment lies outside the proven window"
        for object_id, (x, v) in occurrence.calculator_states.items():
            x_window, v_window = occurrence.state_windows[object_id]
            if not agrees(x_window, x):
                return False, f"{object_id}'s position lies outside its range"
            if not agrees(v_window, v):
                return False, f"{object_id}'s velocity lies outside its range"
        return True, ""

    # --- reading the scene ------------------------------------------------------------------

    def reading(self, object_id):
        """The body now: the simulation's state and the calculator's."""
        obj = self._objects[object_id]
        phase, particle = obj.phases[-1], obj.particle
        return Reading(
            particle.x,
            particle.v,
            particle.a,
            phase.position(self._time),
            phase.velocity(self._time),
        )

    def trace(self, object_id):
        return self._traces[object_id]

    def recorded(self, object_id, index):
        """The moment of a body's index-th sample, and the calculator phase then."""
        trace = self._traces[object_id]
        return Quantity(trace.time[index], SECOND, trace.time_radius[index]), trace.phase[index]

    def calculator_state(self, object_id, time, phase=None):
        """The calculator's (x, v) for a body at `time`: on the given phase, or on
        the last phase begun at or before `time` (S0.11)."""
        phases = self._objects[object_id].phases
        if phase is None:
            phase = max((i for i, p in enumerate(phases) if p.t0.value <= time.value), default=0)
        return phases[phase].position(time), phases[phase].velocity(time)

    def agrees_with_calculator(self, object_id):
        """Whether the body's ranges overlap the calculator's now (S0.8)."""
        reading = self.reading(object_id)
        return agrees(reading.x, reading.calculator_x) and agrees(reading.v, reading.calculator_v)

    def copy(self):
        """An independent copy of the scene, records and all."""
        return copy.deepcopy(self)
