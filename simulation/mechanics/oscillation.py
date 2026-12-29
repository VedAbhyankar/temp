"""Springs, dashpots, drag and drives in a scene: Tier 9's support, a component the Scene holds.

The bodies a spring, a dashpot, drag or a drive acts on are held here (A9.17): they leave
Tier 5's World and are stepped together by Tier 9's SpringWorld under the scene's
integrator, with every other force the scene gives them (their weight, a planet's pull,
their named forces). No constant acceleration follows them, so the Scene's own calculator
passes them by (A5.9); a body held alone on one line by springs and dashpots to fixed points
has the oscillator's closed form, checked every step (A9.25). Masses that meet stick, and
each meeting is logged with the heat it made (A9.13).

Derivation: docs/notes/tier_notes/tier9.md, "The simulation".
"""

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity
from mathematics.geometry.vector import Vector, agrees
from mathematics.core.units_energy import JOULE
from physics.oscillation import air_drag
from physics.oscillation import chain as chains
from physics.oscillation import spring as elements
from physics.oscillation.stepping import SPLIT, SpringWorld
from physics.oscillation.string import String
from physics.oscillation.system import SpringSystem
from mathematics.core.units_oscillation import LIGHT
from simulation.mechanics import oscillator
from simulation.epistemic import universe


class OscillationError(ValueError):
    """A spring step the scene cannot take; the scene raises it as a ValidationError."""


class Record:
    """A spring or a dashpot as the scene holds it: its engine element, the ids of its two
    ends (second None for a fixed point at `anchor`), whether its ends meet and stick
    (A9.13), and where its parameters come from: "chosen", or the dataset row (A9.21)."""

    __slots__ = ("element", "first", "second", "anchor", "meets", "provenance", "start")

    def __init__(self, element, first, second, anchor, meets=False, provenance="chosen"):
        self.element, self.first, self.second, self.anchor = element, first, second, anchor
        self.meets, self.provenance, self.start = meets, provenance, None


class Oscillation:
    """What a scene knows of springs: each spring and dashpot by name, each body's drag and
    drives, the chains it built, the stepper, its log of meetings, and the energy dashpots,
    drag and meetings have turned to heat and the drives have put in (A9.18)."""

    def __init__(self):
        self.springs, self.dashpots, self.contacts = {}, {}, {}
        self.drags, self.drives = {}, {}  # id -> damping; (id, name) -> DrivingForce
        self.airs = {}  # id -> AirDrag, drag as the square of the speed (A9.27)
        self.flags = {}  # id -> [{"start", "end", "low", "high", "reason"}] outside its regime
        self.chains = {}  # name -> {"ids", "spacing", "mass", "stiffness", "ends", ...}
        self.strings = {}  # name -> {"string", "origin", "along", "density"} (A9.8)
        self.world, self.order = None, []
        self.log = []  # (time, Meeting)
        self.heat = Quantity(0.0, JOULE)
        self.work = Quantity(0.0, JOULE)
        self.calculators, self.previous = {}, None
        self.past = {}  # id -> [(Calculator, end)]: the stretches that ended, as phases are kept
        self.reached = None  # the moment the closed forms were last advanced to
        self.known = None  # (the moment and the states, every held body's acceleration then)

    # --- what is held --------------------------------------------------------------------

    _held_ids, _held_stamp = None, None  # the bodies held, kept until a table changes

    def holds(self, object_id):
        """Whether a spring, a dashpot, drag or a drive acts on the body (A9.17).

        The set of held bodies is built once and kept until `changed` (which every addition,
        removal and setting calls) or a table's identity or size moves; a body is in the set
        exactly where the earlier scan over the links found it: the same membership test on the
        same ends, drags, air drags and drive owners, so the same answer for every id."""
        stamp = (id(self.springs), len(self.springs), id(self.dashpots), len(self.dashpots),
                 id(self.contacts), len(self.contacts), id(self.drags), len(self.drags),
                 id(self.airs), len(self.airs), id(self.drives), len(self.drives))  # fmt: skip
        if self._held_ids is None or self._held_stamp != stamp:
            held = {*self.drags, *self.airs, *(i for i, _ in self.drives)}
            for table in (self.springs, self.dashpots, self.contacts):
                for link in table.values():
                    held.add(link.first)
                    held.add(link.second)
            self._held_ids, self._held_stamp = held, stamp
        return object_id in self._held_ids

    def held(self, scene):
        """The bodies held, in the scene's order."""
        return [o for o in scene.objects() if o.mass is not None and self.holds(o.id)]

    def changed(self):
        """A spring, dashpot, drag or drive was added, changed or taken away: the stepper and
        every closed form begin again (A9.17)."""
        self.retire()
        self.world, self.calculators, self.previous, self.known = None, {}, None, None
        self._held_ids = None

    def retire(self, calculators=None, end=None):
        """Keep the stretches that end now, each with its last moment (A9.25), so that a
        moment before a change reads the form that held then, as a phase is kept (A0.32)."""
        end = self.reached if end is None else end
        if end is None:
            return  # never stepped: no form was ever advanced
        stretches = self.calculators if calculators is None else calculators
        for object_id, calculator in stretches.items():
            self.past.setdefault(object_id, []).append((calculator, end))

    def form_at(self, object_id, time, began=None):
        """The closed form of a held body for `time`: the last stretch begun at or before it
        (A9.25). `began` is the start of the phase a recorded sample belongs to: a sample taken
        before a change at this very moment reads the stretch the change ended (A0.32). A
        ValueError says why none covers that moment."""
        stretches = [*self.past.get(object_id, [])]
        if object_id in self.calculators:
            stretches.append((self.calculators[object_id], None))
        if not stretches:
            raise ValueError("a body held by springs without a closed form has no calculator")
        begun = [(c, end) for c, end in stretches if c.t0.value <= time.value]
        if not begun:
            raise ValueError("no closed form of this body began by this moment")
        if (len(begun) > 1 and began is not None and began.value < time.value
                and begun[-1][0].t0.value == time.value):  # sampled before the change at `time`
            begun.pop()
        found, end = begun[-1]
        if end is not None and time.value > end.value:
            raise ValueError("the closed form of this body ended before this moment")
        return found

    def forces_changed(self):
        """A force or a field changed: each closed form begins a new stretch from its own
        state, as a constant-acceleration stretch does (A9.25)."""
        self.known = None
        if self.calculators:
            self.retire()
            self.previous, self.calculators = self.calculators, {}

    def restart(self, scene):
        """A held body moved or set by hand: the stepper's estimate begins again from the
        bodies as they are, and so does every closed form (A9.17)."""
        self.retire()
        if self.world is not None:
            bodies = self.held(scene)
            self.world.restart([o.particle.x for o in bodies], [o.particle.v for o in bodies])
        self.calculators, self.previous, self.known = {}, None, None

    # --- building ------------------------------------------------------------------------

    def add(self, table, name, record):
        if name in self.springs or name in self.dashpots or name in self.contacts:
            raise ValueError(f"the scene already has a spring or a dashpot named {name!r}")
        table[name] = record
        self.changed()

    def remove(self, name):
        """Take a spring or a dashpot away (A9.17)."""
        if name not in self.springs and name not in self.dashpots and name not in self.contacts:
            raise KeyError(f"no spring or dashpot named {name!r}")
        for table in (self.springs, self.dashpots, self.contacts):
            table.pop(name, None)
        self.changed()

    def set_drag(self, object_id, damping):
        if damping is None:
            self.drags.pop(object_id, None)
        else:
            self.drags[object_id] = elements.checked_damping(damping)  # A9.3
        self.changed()

    def set_air_drag(self, object_id, drag):
        """A9.27: quadratic drag on the body, an AirDrag; None takes it away."""
        if drag is None:
            self.airs.pop(object_id, None)
        else:
            self.airs[object_id] = drag
        self.changed()

    def set_drive(self, object_id, name, drive):
        if drive is None:
            self.drives.pop((object_id, name), None)
        else:
            self.drives[(object_id, name)] = drive
        self.changed()

    def removed(self, object_id):
        """A body taken out of the scene takes its springs, dashpots, drag and drives along."""
        for table in (self.springs, self.dashpots, self.contacts):
            for name in [n for n, r in table.items() if object_id in (r.first, r.second)]:
                del table[name]
        self.drags.pop(object_id, None)
        self.airs.pop(object_id, None)
        self.flags.pop(object_id, None)
        self.drives = {key: d for key, d in self.drives.items() if key[0] != object_id}
        for name in [n for n, c in self.chains.items() if object_id in c["ids"]]:
            del self.chains[name]
        self.changed()

    def reset(self):
        """Back to the start: every lump undone, the log, the heat and the work cleared."""
        self.log, self.world, self.calculators, self.previous = [], None, {}, None
        self.past, self.reached, self.flags = {}, None, {}
        for held in self.strings.values():
            held["string"].restart()
        self.heat, self.work = Quantity(0.0, JOULE), Quantity(0.0, JOULE)

    # --- the engine's system and stepper ---------------------------------------------------

    def system(self, scene, bodies):
        """The engine's SpringSystem of `bodies`, its springs and dashpots by index."""
        index = {o.id: i for i, o in enumerate(bodies)}
        made = SpringSystem([o.mass for o in bodies], scene.rule("A2.2"))  # A2.2, as bent
        made.metric = scene.metric  # A1.3: bonds and contacts read the scene's distance
        for name, r in self.springs.items():
            reference = None
            if r.meets and r.second is not None:
                if r.start is None:  # A9.13: the separation it started with, nominal
                    start_first = scene.get_object(r.first).start[0]
                    r.start = (scene.get_object(r.second).start[0] - start_first).nominal()
                reference = r.start
            second = None if r.second is None else index[r.second]
            made.add_spring(name, r.element, index[r.first], second, r.anchor, reference)
        for name, r in self.dashpots.items():
            second = None if r.second is None else index[r.second]
            made.add_dashpot(name, r.element, index[r.first], second, r.anchor)
        for name, r in self.contacts.items():
            second = None if r.second is None else index[r.second]
            made.add_contact(name, r.element, index[r.first], second, r.anchor)  # A9.12
        for object_id, damping in self.drags.items():
            made.set_drag(index[object_id], damping)
        for object_id, drag in self.airs.items():
            made.set_air_drag(index[object_id], drag)  # A9.27
        for (object_id, name), drive in self.drives.items():
            made.set_drive(index[object_id], name, drive)
        return made

    def stepper(self, scene):
        """The SpringWorld stepping the held bodies, made afresh when the springs or the
        integrator change; its outside forces read the scene as it is at each step."""
        bodies = self.held(scene)
        ids = [o.id for o in bodies]
        if self.world is None or self.world.method != scene.integrator or self.order != ids:
            self.order = ids
            self.world = SpringWorld(self.system(scene, bodies), scene.integrator, None)
            self.world.restart([o.particle.x for o in bodies], [o.particle.v for o in bodies])
        self.world.outside = _outside(scene, bodies)
        return self.world

    # --- a step ------------------------------------------------------------------------

    def step(self, scene):
        """Step the held bodies by the scene's step (A9.6, A9.13), log the meetings, and book
        the heat and the work (A9.18). Returns the step's meetings."""
        self.step_strings(scene)
        bodies = self.held(scene)
        if not bodies:
            return []
        for obj in bodies:
            if obj.shape is not None:  # A9.17: a spring joins the centres of point bodies
                raise OscillationError(
                    f"{obj.name} has a shape: a spring here joins bodies with a mass and no "
                    "shape at their centres (A9.17)"
                )
            if scene._pulled_by_field(obj):  # A9.17: Tier 5's World alone steps gravitation
                raise OscillationError(
                    f"{obj.name} is on a spring and in gravitation between bodies: a held body "
                    "is stepped apart from Tier 5's World, which alone steps gravitation (A9.17)"
                )
        if not self.calculators:
            try:
                self.calculators = oscillator.closed_forms(scene, self, bodies, self.previous)
            except ValueError as reason:  # A9.7: a step past the stable limit is refused
                raise OscillationError(str(reason)) from reason
            self.previous = None
        world, dt, time = self.stepper(scene), scene.step_size, scene.time
        before = self._rates(scene, world, bodies, time)
        start = list(zip(*world.main))
        places, speeds, meetings = world.step(time, dt)
        for i, obj in enumerate(bodies):  # A9.6: a closed form's body carries the proven bound
            calculator = self.calculators.get(obj.id)
            if calculator is None or meetings:
                continue
            try:
                places[i], speeds[i] = calculator.advance(scene, obj, world, i, start[i], dt)
            except ValueError:  # A9.25: past an anchor the line's law ends, and so does its form
                self.retire({obj.id: self.calculators.pop(obj.id)}, time)
        for obj, x, v in zip(bodies, places, speeds):
            obj.particle.x, obj.particle.v = x, v
        after = self._rates(scene, world, bodies, time + dt)
        if world.method == SPLIT:  # A9.34: the split's flows booked the kinetic energy they took, exactly
            if world.heat is not None:
                self.heat = self.heat + world.heat
        else:
            self.heat = self.heat + (before[0] + after[0]) * (dt * 0.5)  # A9.18: the trapezoid
        self.work = self.work + (before[1] + after[1]) * (dt * 0.5)
        for meeting in meetings:
            self.heat = self.heat + meeting.heat
            self.log.append((time + dt, meeting))
        if meetings:
            self.retire(end=time)  # A9.25: the forms were not advanced past this step's start
            self.calculators = {}
        self.reached = time + dt
        self.note_regimes(scene, time, time + dt)
        return meetings

    def note_regimes(self, scene, start, end):
        """A9.28: each body whose Reynolds number left its drag's regime in the step is
        flagged, the span from the step's start extended while it stays outside; the run goes
        on, its drag held at the constant C_d it was given."""
        for object_id, drag in self.airs.items():
            speed = scene.get_object(object_id).particle.v.magnitude()
            spans = self.flags.setdefault(object_id, [])
            if drag.inside(speed):  # A9.28: inside the regime nothing is flagged
                if spans and spans[-1]["open"]:
                    spans[-1]["open"] = False
                continue
            re = drag.reynolds(speed).value
            if spans and spans[-1]["open"]:
                span = spans[-1]
                span["end"], span["low"], span["high"] = end, min(span["low"], re), max(span["high"], re)
            else:
                spans.append({"start": start, "end": end, "low": re, "high": re, "open": True})
            spans[-1]["reason"] = air_drag.regime_reason(drag, speed)

    def step_strings(self, scene):
        """Step every string by the scene's step, which must be the string's own (A9.8)."""
        for name, held in self.strings.items():
            string = held["string"]
            if not agrees(scene.step_size, string.dt):  # A9.8: one clock for the scene
                raise OscillationError(
                    f"the string {name} steps by {string.dt} at its Courant number "
                    f"{string.courant}; the scene's step is {scene.step_size} (A9.8)"
                )
            string.step()

    def check_strings(self):
        """A9.9: at r = 1 each string's nodes against d'Alembert's solution, within the
        string's rounding radius, or the step fails."""
        for name, held in self.strings.items():
            string = held["string"]
            exact = string.calculator()
            if exact is None:
                continue
            gap = max(abs(a - b) for a, b in zip(string.u, exact))
            if gap > string.radius:  # A9.9: at r = 1 the step is d'Alembert's, exactly
                raise OscillationError(
                    f"the string {name} after {string.steps} steps is {gap} m from d'Alembert's "
                    f"solution, beyond its rounding radius {string.radius} m (A9.9)"
                )

    def check(self, scene):
        """A9.25: each closed form against its body's ranges, or the step fails."""
        self.check_strings()
        for object_id, calculator in self.calculators.items():
            obj = scene.get_object(object_id)
            x, v = calculator.state(scene.time)
            if not (agrees(obj.particle.x, x) and agrees(obj.particle.v, v)):  # A9.25
                raise OscillationError(
                    f"{obj.name} at t = {scene.time}: simulated x = {obj.particle.x}, "
                    f"v = {obj.particle.v}; the oscillator's closed form x = {x}, v = {v}: the "
                    "declared error ranges do not overlap (A9.25)"
                )

    def _rates(self, scene, world, bodies, time):
        """The rate at which dashpots and drag turn energy to heat, and the drives' power, at
        the bodies' places and velocities now (A9.18)."""
        xs, vs = [o.particle.x for o in bodies], [o.particle.v for o in bodies]
        system, still = world.system, Vector.zero(scene.axes, METRE_PER_SECOND)
        loss, gain = Quantity(0.0, JOULE / SECOND), Quantity(0.0, JOULE / SECOND)
        for link in system.dashpots.values():
            here, there = link.ends(xs)
            far = still if link.second is None else vs[link.second]
            push = link.element.pull(here, there, vs[link.first], far, system.metric)  # A1.3: the scene's metric
            loss = loss - push.dot(vs[link.first] - far)
        for link in system.contacts.values():  # A9.33: friction at a contact turns the sliding's energy to heat
            if link.element.friction is None:
                continue
            here, there = link.ends(xs)
            far = still if link.second is None else vs[link.second]
            rub = link.element.rub(here, there, vs[link.first], far, system.metric)
            loss = loss - rub.dot(vs[link.first] - far)
        for index, damping in system.drags.items():
            loss = loss + damping * vs[index].dot(vs[index])
        for index, drag in system.airs.items():  # A9.27: kappa |v|^3
            loss = loss + drag.power(vs[index])
        for (index, _), drive in system.drives.items():
            gain = gain + drive.at(time).dot(vs[index])
        return loss, gain

    # --- reading -----------------------------------------------------------------------

    def energy(self, scene, positions):
        """The springs' stored energy with the held bodies at `positions` ({id: place})."""
        bodies = self.held(scene)
        if not bodies or not (self.springs or self.contacts):
            return Quantity(0.0, JOULE)
        system = self.stepper(scene).system
        return system.energy([positions.get(o.id, o.particle.x) for o in bodies])

    def acceleration(self, scene, obj, shared=None):
        """A held body's acceleration now, from every force on it.

        `shared`: the dict of the readings of one state (readings._readings_now, marked "fixed"):
        the held bodies and their accelerations are read once and each body reads its own entry.
        A recording loop's dict, which the step changes the state under, is not marked."""
        fixed = shared is not None and shared.get("fixed", False)
        if fixed:
            kept = shared.get("oscillation")
            if kept is not None:
                found, index = kept
                return found[index[id(obj)]]
        bodies = self.held(scene)
        key = (scene.time.value, tuple((id(o.particle.x), id(o.particle.v)) for o in bodies))
        if self.known is None or self.known[0] != key:  # every held body's, once a moment
            found = self.stepper(scene).accelerations(
                [o.particle.x for o in bodies], [o.particle.v for o in bodies], scene.time
            )
            self.known = (key, found)
        if fixed:
            shared["oscillation"] = (self.known[1], {id(o): i for i, o in enumerate(bodies)})
        return self.known[1][bodies.index(obj)]

    def withheld(self, scene):
        """The laws the springs, dashpots, drag and drives keep the environment from promising,
        each with its reason (A9.18)."""
        found = {}
        names = {o.id: o.name for o in scene.objects()}
        rubbing = [n for n, r in self.contacts.items() if r.element.friction is not None]  # A9.33
        if self.dashpots or self.drags or self.airs or rubbing:
            fed = [n for n, r in self.dashpots.items() if r.element.source is not None]
            found["energy"] = (
                f"the dashpot {fed[0]} is fed from outside, by {self.dashpots[fed[0]].element.source}"
                if fed else "dashpots and drag turn the motion's energy to heat" if not rubbing
                else f"friction at the contact {rubbing[0]} turns the sliding's energy to heat"
            )  # fmt: skip
        elif self.drives:
            found["energy"] = "a driving force does work from outside"
        elif any(r.meets for r in self.springs.values()):
            found["energy"] = "masses that meet stick, and their meeting turns energy to heat"
        anchored = [n for n, r in [*self.springs.items(), *self.dashpots.items(),
                                   *self.contacts.items()] if r.second is None]  # fmt: skip
        outside = anchored or [f"drag on {names.get(i, i)}" for i in [*self.drags, *self.airs]]
        outside = outside or [f"the drive {n}" for _, n in self.drives]
        if outside:
            why = f"{outside[0]} pushes from outside the bodies"
            found["momentum"] = why
            found["angular momentum"] = why
        elif rubbing:  # A9.33: a pair's friction is equal and opposite, across the line between its ends: a torque
            found["angular momentum"] = (f"friction at the contact {rubbing[0]} acts across the line between its "
                                         "ends, a couple on the pair")
        return found


def _outside(scene, bodies):
    """Every force on each held body besides the springs': its weight in a uniform field and
    its named forces, held through the step (A2.12), and a planet's pull at the place given."""
    held = [(scene._constant_force(obj), scene._planet_pull(obj)) for obj in bodies]

    def outside(positions, velocities, time):
        return [
            constant if pull is None else constant + pull(x)
            for (constant, pull), x in zip(held, positions)
        ]

    return outside


# --- chains, built from the Scene's public calls -------------------------------------------


def add_chain(scene, name, count, start, end, mass, stiffness, ends, rest_length=None,
              meets=False):  # fmt: skip
    """A9.13, A9.16: `count` bodies of `mass` from `start` to `end`, equally spaced, joined in
    order by springs of `stiffness` (rest length the spacing, unless given); a "fixed" end
    gains a spring to a wall one spacing beyond it, a "free" one none, and "fixed-free" is
    fixed at `start`. Returns the bodies' ids, from `start`."""
    if ends not in chains.ENDS:  # A9.16: the three ends whose modes are closed forms
        raise ValueError(f"a chain's ends are one of {', '.join(chains.ENDS)}, not {ends!r}")
    if count < 2:
        raise ValueError("a chain has at least two masses")
    step = (end - start) * (1.0 / (count - 1))
    spacing = step.magnitude()
    sound = chains.long_wave_speed(spacing, mass, stiffness) if stiffness.lower > 0.0 else None
    if sound is not None and scene.rule("A9.26") == SLOWER and sound.upper >= LIGHT.value:  # A9.26
        raise ValueError(f"the chain's speed of sound, {sound}, is not below the speed of light "
                         f"{LIGHT} (A9.26){scene.universe.named('A9.26')}")  # fmt: skip
    still = Vector.zero(scene.axes, METRE_PER_SECOND)
    ids = [
        scene.add_body(f"{name} {j + 1}", x=start + step * float(j), v=still, mass=mass).id
        for j in range(count)
    ]
    rest = spacing if rest_length is None else rest_length
    for j in range(count - 1):
        scene.add_spring(f"{name} spring {j + 1}", ids[j], stiffness, second_id=ids[j + 1],
                         rest_length=rest, meets=meets)  # fmt: skip
    if ends in ("fixed", "fixed-free"):  # A9.16: u_0 = 0, a wall one spacing before
        scene.add_spring(f"{name} wall", ids[0], stiffness, anchor=start - step, rest_length=rest)
    if ends == "fixed":  # A9.16: u_(N+1) = 0, a wall one spacing beyond
        scene.add_spring(f"{name} far wall", ids[-1], stiffness, anchor=end + step,
                         rest_length=rest)  # fmt: skip
    scene._oscillation.chains[name] = {
        "ids": ids, "spacing": spacing, "mass": mass, "stiffness": stiffness, "ends": ends,
        "rest": [start + step * float(j) for j in range(count)],
        "along": step * (1.0 / spacing),
    }  # fmt: skip
    return ids


def add_slinky(scene, name, mass, stiffness, count, top):
    """A9.13: an ideal slinky of `mass` and `stiffness` end to end, zero rest length and zero
    solid length, as `count` bodies hung in balance from the fixed point `top`: `count`
    springs of count k in series, the first named "<name> top", whose removal lets it go.
    Each spring carries the weight of the bodies below it, so each body sits that weight
    over count k below the one above, as vectors; placed again with the pull at the new
    places, the balance holds to rounding (A5.27). Returns the bodies' ids, from the top."""
    piece = mass * (1.0 / count)
    segment = stiffness * float(count)
    still = Vector.zero(scene.axes, METRE_PER_SECOND)
    ids = [scene.add_body(f"{name} {j + 1}", x=top, v=still, mass=piece).id for j in range(count)]
    for _ in range(3):  # the pull at each place, then the places from the pulls
        weights = [scene.weight(i) for i in ids]
        if any(w is None for w in weights):
            raise ValueError("a slinky hangs in a pull: set a planet or a uniform field first")
        below = weights[0]
        for w in weights[1:]:
            below = below + w
        place = top
        for i, w in zip(ids, weights):
            place = place + below * (1.0 / segment)  # A9.1: the stretch k x carries the weight
            scene.set_position(i, place)
            below = below - w
    zero = Quantity(0.0, METRE)
    scene.add_spring(f"{name} top", ids[0], segment, anchor=top, rest_length=zero)
    for j in range(count - 1):
        scene.add_spring(f"{name} spring {j + 1}", ids[j], segment, second_id=ids[j + 1],
                         rest_length=zero, meets=True)  # fmt: skip
    scene._oscillation.chains[name] = {
        "ids": ids, "spacing": None, "mass": piece, "stiffness": segment, "ends": "slinky",
    }  # fmt: skip
    return ids


def chain_modes(scene, name):
    """A9.16: [(w_n, energy_n)] of a chain's normal modes now, from the lowest: the state's
    projections onto the mode shapes, displacements read along the chain from the places
    the masses were built at."""
    found = scene._oscillation.chains[name]
    if found["ends"] not in chains.ENDS:
        raise ValueError(f"{name} is not a chain with closed-form modes (A9.16)")
    ids, m, k = found["ids"], found["mass"], found["stiffness"]
    if k.lower <= 0.0:  # A9.1 bent: below zero no mode swings; each grows as cosh
        raise ValueError(f"{name}'s stiffness {k} is not surely positive: it has no normal "
                         "modes, each grows as cosh sqrt(|k|/m) t (A9.1 bent)")  # fmt: skip
    bodies, along = [scene.get_object(i) for i in ids], found["along"]
    u = [(b.particle.x - rest).dot(along) for b, rest in zip(bodies, found["rest"])]
    v = [b.particle.v.dot(along) for b in bodies]
    modes = chains.normal_modes(len(ids), m, k, found["ends"])
    places, speeds = chains.mode_amplitudes(modes, u), chains.mode_amplitudes(modes, v)
    rows = []
    for (omega, shape), x, w in zip(modes, places, speeds):
        weight = sum((s * s for s in shape[1:]), shape[0] * shape[0])
        energy = (w * w + omega * omega * x * x) * (m * weight * 0.5)
        rows.append((omega, energy))
    return rows


# --- strings ---------------------------------------------------------------------------------


def add_string(scene, name, length, cells, wave_speed, ends, courant, start, direction,
               mass_per_length):  # fmt: skip
    """A9.8 to A9.10: a string named `name` laid from `start` along `direction`, its
    displacement drawn across it in the scene's plane, its mass per length kept for its
    energy."""
    if name in scene._oscillation.strings:
        raise ValueError(f"the scene already has a string named {name!r}")
    string = String(cells, length, wave_speed, ends, courant)
    along = direction * (1.0 / direction.magnitude())
    scene._oscillation.strings[name] = {
        "string": string, "origin": start, "along": along, "density": mass_per_length,
    }  # fmt: skip
    return string


# --- the bends of Tier 9 (A0.43): a stiffness below zero, a sound faster than light ------------


def _signs(value):
    if value not in elements.SIGNS:
        raise ValueError(f"a stiffness's sign is one of {', '.join(elements.SIGNS)}")
    return value


def _signs_rule(value):
    if value == elements.OURS:
        return "a spring pulls back toward its rest length: its stiffness is surely positive"
    return ("a spring's stiffness is of either sign: below zero it pushes its ends away from "
            "its rest length, and its balance is unstable")  # fmt: skip


def _signs_admit(scene, value):
    """Our universe's sign refuses a scene that holds a spring of a stiffness below zero (A9.1)."""
    if value != elements.OURS:
        return
    for name, record in scene._oscillation.springs.items():
        if record.element.stiffness.lower <= 0.0:  # A9.1: ours pulls back
            raise ValueError(f"the spring {name} has the stiffness {record.element.stiffness}, "
                             "below zero: take it away first (A9.1)")  # fmt: skip


universe.register_bend(
    "A9.1",
    "The sign of a spring's stiffness",
    tier=9,
    ours=_signs_rule(elements.OURS),
    parameter="the sign a stiffness may take",
    kind="choice",
    choices=elements.SIGNS,
    ours_value=elements.OURS,
    allowed=" or ".join(elements.SIGNS),
    meaning="A spring of stiffness below zero pushes harder the farther its ends are from its "
    "rest length. A body on it does not swing: it leaves its balance as cosh sqrt(|k|/m) t, "
    "and no shape built of such springs holds. Energy, momentum and angular momentum are kept.",
    checked=_signs,
    rule=_signs_rule,
    admits=_signs_admit,
)


SLOWER = "below the speed of light"
FASTER = "any speed"


def _sound(value):
    if value not in (SLOWER, FASTER):
        raise ValueError(f"a speed of sound is {SLOWER!r} or {FASTER!r}")
    return value


def _sound_rule(value):
    if value == SLOWER:
        return "a push crosses a body below the speed of light, c = 299792458 m/s"
    return "a push may cross a body at any speed, faster than light among them"


def _sound_admit(scene, value):
    """Our universe's bound refuses a scene that holds a chain whose sound outruns light (A9.26)."""
    if value != SLOWER:
        return
    for name, found in scene._oscillation.chains.items():
        if found["spacing"] is None or found["stiffness"].lower <= 0.0:
            continue
        sound = chains.long_wave_speed(found["spacing"], found["mass"], found["stiffness"])
        if sound.upper >= LIGHT.value:  # A9.26: below light in our universe
            raise ValueError(f"the chain {name} carries sound at {sound}, at or above light (A9.26)")


universe.register_bend(
    "A9.26",
    "A speed of sound below the speed of light",
    tier=9,
    ours=_sound_rule(SLOWER),
    parameter="the speeds of sound allowed",
    kind="choice",
    choices=(SLOWER, FASTER),
    ours_value=SLOWER,
    allowed=f"{SLOWER} or {FASTER}",
    meaning="A chain may carry a push faster than light. Newton's mechanics has no objection: "
    "every law it keeps is kept. Seen from a frame moving at more than c^2 / u along the chain, "
    "the far end moves before the near end is struck, and the push could carry a message into "
    "its sender's past.",
    checked=_sound,
    rule=_sound_rule,
    admits=_sound_admit,
)
