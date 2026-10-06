"""Springs, dashpots, drag and drives in a scene: Tier 9's support, a component the Scene holds.

The bodies a spring, a dashpot, drag or a drive acts on are held here (A9.17): they leave
Tier 5's World and are stepped together by Tier 9's SpringWorld under the scene's
integrator, with every other force the scene gives them (their weight, a planet's pull,
their named forces). No constant acceleration follows them, so the Scene's own calculator
passes them by (A5.9); a body held alone on one line by springs and dashpots to fixed points
has the oscillator's closed form, checked every step (A9.25). Masses that meet stick, and
each meeting is logged with the heat it made (A9.13).

Derivation: docs/tier_notes/tier9.md, "The simulation".
"""

from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, SECOND, Quantity
from engine.tier1_vectors.vector import Vector, agrees
from engine.tier3_energy.units import JOULE
from engine.tier9_oscillation import spring as elements
from engine.tier9_oscillation.stepping import SpringWorld
from engine.tier9_oscillation.system import SpringSystem
from simulation import oscillator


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
        self.springs, self.dashpots = {}, {}
        self.drags, self.drives = {}, {}  # id -> damping; (id, name) -> DrivingForce
        self.chains = {}  # name -> {"ids", "spacing", "mass", "stiffness", "ends", ...}
        self.world, self.order = None, []
        self.log = []  # (time, Meeting)
        self.heat = Quantity(0.0, JOULE)
        self.work = Quantity(0.0, JOULE)
        self.calculators, self.previous = {}, None

    # --- what is held --------------------------------------------------------------------

    def holds(self, object_id):
        """Whether a spring, a dashpot, drag or a drive acts on the body (A9.17)."""
        links = list(self.springs.values()) + list(self.dashpots.values())
        return (
            any(object_id in (r.first, r.second) for r in links)
            or object_id in self.drags
            or any(i == object_id for i, _ in self.drives)
        )

    def held(self, scene):
        """The bodies held, in the scene's order."""
        return [o for o in scene.objects() if o.mass is not None and self.holds(o.id)]

    def changed(self):
        """A spring, dashpot, drag or drive was added, changed or taken away: the stepper and
        every closed form begin again (A9.17)."""
        self.world, self.calculators, self.previous = None, {}, None

    def forces_changed(self):
        """A force or a field changed: each closed form begins a new stretch from its own
        state, as a constant-acceleration stretch does (A9.25)."""
        if self.calculators:
            self.previous, self.calculators = self.calculators, {}

    def restart(self, scene):
        """A held body moved or set by hand: the stepper's estimate begins again from the
        bodies as they are, and so does every closed form (A9.17)."""
        if self.world is not None:
            bodies = self.held(scene)
            self.world.restart([o.particle.x for o in bodies], [o.particle.v for o in bodies])
        self.calculators, self.previous = {}, None

    # --- building ------------------------------------------------------------------------

    def add(self, table, name, record):
        if name in self.springs or name in self.dashpots:
            raise ValueError(f"the scene already has a spring or a dashpot named {name!r}")
        table[name] = record
        self.changed()

    def remove(self, name):
        """Take a spring or a dashpot away (A9.17)."""
        if name not in self.springs and name not in self.dashpots:
            raise KeyError(f"no spring or dashpot named {name!r}")
        self.springs.pop(name, None)
        self.dashpots.pop(name, None)
        self.changed()

    def set_drag(self, object_id, damping):
        if damping is None:
            self.drags.pop(object_id, None)
        else:
            self.drags[object_id] = elements.checked_damping(damping)  # A9.3
        self.changed()

    def set_drive(self, object_id, name, drive):
        if drive is None:
            self.drives.pop((object_id, name), None)
        else:
            self.drives[(object_id, name)] = drive
        self.changed()

    def removed(self, object_id):
        """A body taken out of the scene takes its springs, dashpots, drag and drives along."""
        for table in (self.springs, self.dashpots):
            for name in [n for n, r in table.items() if object_id in (r.first, r.second)]:
                del table[name]
        self.drags.pop(object_id, None)
        self.drives = {key: d for key, d in self.drives.items() if key[0] != object_id}
        for name in [n for n, c in self.chains.items() if object_id in c["ids"]]:
            del self.chains[name]
        self.changed()

    def reset(self):
        """Back to the start: every lump undone, the log, the heat and the work cleared."""
        self.log, self.world, self.calculators, self.previous = [], None, {}, None
        self.heat, self.work = Quantity(0.0, JOULE), Quantity(0.0, JOULE)

    # --- the engine's system and stepper ---------------------------------------------------

    def system(self, scene, bodies):
        """The engine's SpringSystem of `bodies`, its springs and dashpots by index."""
        index = {o.id: i for i, o in enumerate(bodies)}
        made = SpringSystem([o.mass for o in bodies])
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
        for object_id, damping in self.drags.items():
            made.set_drag(index[object_id], damping)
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
                del self.calculators[obj.id]
        for obj, x, v in zip(bodies, places, speeds):
            obj.particle.x, obj.particle.v = x, v
        after = self._rates(scene, world, bodies, time + dt)
        self.heat = self.heat + (before[0] + after[0]) * (dt * 0.5)  # A9.18: the trapezoid
        self.work = self.work + (before[1] + after[1]) * (dt * 0.5)
        for meeting in meetings:
            self.heat = self.heat + meeting.heat
            self.log.append((time + dt, meeting))
        if meetings:
            self.calculators = {}
        return meetings

    def check(self, scene):
        """A9.25: each closed form against its body's ranges, or the step fails."""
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
            push = link.element.pull(here, there, vs[link.first], far)
            loss = loss - push.dot(vs[link.first] - far)
        for index, damping in system.drags.items():
            loss = loss + damping * vs[index].dot(vs[index])
        for (index, _), drive in system.drives.items():
            gain = gain + drive.at(time).dot(vs[index])
        return loss, gain

    # --- reading -----------------------------------------------------------------------

    def energy(self, scene, positions):
        """The springs' stored energy with the held bodies at `positions` ({id: place})."""
        bodies = self.held(scene)
        if not bodies or not self.springs:
            return Quantity(0.0, JOULE)
        system = self.stepper(scene).system
        return system.energy([positions.get(o.id, o.particle.x) for o in bodies])

    def acceleration(self, scene, obj):
        """A held body's acceleration now, from every force on it."""
        bodies = self.held(scene)
        found = self.stepper(scene).accelerations(
            [o.particle.x for o in bodies], [o.particle.v for o in bodies], scene.time
        )
        return found[bodies.index(obj)]

    def withheld(self, scene):
        """The laws the springs, dashpots, drag and drives keep the environment from promising,
        each with its reason (A9.18)."""
        found = {}
        names = {o.id: o.name for o in scene.objects()}
        if self.dashpots or self.drags:
            fed = [n for n, r in self.dashpots.items() if r.element.source is not None]
            found["energy"] = (
                f"the dashpot {fed[0]} is fed from outside, by {self.dashpots[fed[0]].element.source}"
                if fed else "dashpots and drag turn the motion's energy to heat"
            )  # fmt: skip
        elif self.drives:
            found["energy"] = "a driving force does work from outside"
        elif any(r.meets for r in self.springs.values()):
            found["energy"] = "masses that meet stick, and their meeting turns energy to heat"
        anchored = [n for n, r in list(self.springs.items()) + list(self.dashpots.items())
                    if r.second is None]  # fmt: skip
        outside = anchored or [f"drag on {names.get(i, i)}" for i in self.drags]
        outside = outside or [f"the drive {n}" for _, n in self.drives]
        if outside:
            why = f"{outside[0]} pushes from outside the bodies"
            found["momentum"] = why
            found["angular momentum"] = why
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
