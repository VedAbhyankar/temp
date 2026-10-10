"""The Scene's rockets: bodies that shed mass to an exhaust and drop their stages (A4.13 to A4.15).

A rocket is a body with a mass and a stack of stages, each a dry mass, a propellant, a mass
flow mdot and an exhaust speed c. The stage burning throws out one parcel a step, dm = mdot
h, the last one the propellant left, at the velocity u = -c d relative to the body, d the
thrust's direction, a unit vector. For the step the parcel leaves in, the body carries the
force T = (dm / h) c d; forward Euler gives it the velocity T h / m = (dm / m) c d, the
velocity a parcel's exact momentum balance gives (engine/tier4_momentum/rocket.py, shed).
After the step the body is lighter by dm (rocket.lightened), and the calculator starts a new
stretch of constant acceleration from its own state. A stage whose propellant is spent drops
its dry mass at the body's place and velocity (rocket.dropped), and the next stage lights on
the next step.

The continuous rocket, m dv/dt = u dm/dt + F, is the limit of small parcels; each reading
carries the bracket of ln(m_0 / m) between the left and right sums of dm / m, and the
logarithm itself as a range from Tier 9's log, so the step's error is read from each run.

Derivation: docs/tier_notes/tier4.md, "A body that sheds mass".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    require,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier4_momentum import momentum as momenta
from engine.tier4_momentum import rocket as shedding
from engine.tier9_oscillation.functions import log

_LAST = 1e-9  # a parcel within this fraction of a full one is the stage's last


class Stage:
    """One stage: its dry mass, its propellant at the start and now, its flow and exhaust speed."""

    __slots__ = ("dry", "propellant", "flow", "exhaust_speed", "left", "burnt_out")

    def __init__(self, dry, propellant, flow, exhaust_speed):
        self.dry, self.propellant, self.flow = dry, propellant, flow
        self.exhaust_speed = exhaust_speed
        self.left, self.burnt_out = propellant, None


class Rocket:
    """A body's engine: its stages in firing order, its thrust direction, and its record."""

    __slots__ = ("object_id", "direction", "start_direction", "stages", "start_mass", "burning",
                 "parcel", "masses", "gains", "drops", "history", "shed", "turning")  # fmt: skip

    def __init__(self, object_id, direction, mass):
        self.object_id = object_id
        self.direction = self.start_direction = direction
        self.stages, self.start_mass = [], mass
        self.burning, self.parcel = 0, None  # the stage index; the parcel planned for the step
        self.masses = [[mass]]  # per stage: the masses parcel after parcel (A4.13)
        self.gains = []  # per stage: (c, the masses) once it burns out
        self.drops = []  # (t, the stage's dry mass, place, velocity) for each stage let go
        self.history = [(0.0, mass.value)]  # (t, m) for the mass graph
        self.shed = None  # the momentum carried off by the exhaust and the dropped stages
        self.turning = None  # (angle at t = 0, rate): a direction turning in a plane


def _unit(direction, axes):
    """`direction` scaled to length 1, a dimensionless vector of `axes` axes (A4.15)."""
    if not isinstance(direction, Vector) or direction.axes != axes:
        raise ValueError(f"a thrust's direction is a vector of {axes} axes, not {direction!r}")
    size = direction.magnitude()
    if size.lower <= 0.0:  # A4.15: a direction surely not zero
        raise ValueError(f"a thrust's direction must be surely nonzero, not {direction!r} (A4.15)")
    return (1.0 / size) * direction


class RocketsMixin:
    """The Scene's calls for rockets (A4.15)."""

    def _rocket_table(self):
        if not hasattr(self, "_rockets_held"):
            self._rockets_held = {}
        return self._rockets_held

    def add_rocket(self, name, x, v, payload, direction, color=None, radius=None):
        """A body of mass `payload` with an engine pointing along `direction`; its stages are
        added with add_stage, the first added burning first (A4.15)."""
        body = self.add_body(name, x, v, mass=payload, color=color, radius=radius)
        unit = _unit(direction * 1.0, self.axes)
        self._rocket_table()[body.id] = Rocket(body.id, unit, body.mass)
        return body

    def add_stage(self, rocket_id, dry_mass, propellant, flow, exhaust_speed):
        """A stage under those added before: its dry mass, its propellant, its mass flow
        mdot (kg/s) and its exhaust speed c (m/s), chosen before a run (A4.15)."""
        held = self._rocket(rocket_id)
        if not self._at_start():  # A4.15: a rocket's stages are chosen before a run
            raise ValueError("a rocket's stages are chosen before a run (A4.15)")
        require(dry_mass, KILOGRAM, "a stage's dry mass")
        require(propellant, KILOGRAM, "a stage's propellant")
        require(flow, shedding.KILOGRAM_PER_SECOND, "a mass flow")
        require(exhaust_speed, METRE_PER_SECOND, "an exhaust speed")
        if dry_mass.lower < 0.0 or propellant.lower <= 0.0 or flow.lower <= 0.0:  # A4.15
            raise ValueError("a stage has a dry mass of 0 kg or more and a surely positive "
                             "propellant and flow (A4.15)")  # fmt: skip
        if exhaust_speed.lower <= 0.0:  # A4.15: the exhaust leaves the body
            raise ValueError(f"an exhaust speed is surely positive, not {exhaust_speed!r} (A4.15)")
        obj = self.get_object(rocket_id)
        self.set_mass(rocket_id, obj.mass + dry_mass + propellant)
        held.stages.append(Stage(dry_mass, propellant, flow, exhaust_speed))
        held.start_mass = self.get_object(rocket_id).mass
        held.masses, held.history = [[held.start_mass]], [(0.0, held.start_mass.value)]
        self._plan(held)
        return held.stages[-1]

    def set_thrust_direction(self, rocket_id, direction):
        """The thrust's direction from now, a vector scaled to length 1 (A4.15)."""
        held = self._rocket(rocket_id)
        held.direction = _unit(direction * 1.0, self.axes)
        if self._at_start():
            held.start_direction = held.direction
        self._plan(held)

    def set_thrust_turning(self, rocket_id, angle, rate):
        """In a plane: the thrust's direction at `angle` above the x axis at t = 0, turning at
        `rate` (rad/s), so at angle + rate t; None for `rate` ends the turning (A4.15). Each
        step holds the direction of its middle, so a step of h misses the turn within it by
        at most |rate| h / 2 either side."""
        held = self._rocket(rocket_id)
        if self.axes != 2:  # A4.15: a turn of the thrust is in a plane
            raise ValueError("a thrust turns at a rate in a plane, a scene of two axes (A4.15)")
        if rate is None:
            held.turning = None
        else:
            require(angle, DIMENSIONLESS, "an angle in radians")
            require(rate, DIMENSIONLESS / SECOND, "a turning rate in rad/s")
            held.turning = (angle, rate)
        self._plan(held)

    def _replan_rockets(self):
        """At the start, each first parcel planned again for a new step size (A4.15)."""
        if self._at_start():
            for held in self._rocket_table().values():
                if held.stages:
                    self._plan(held)

    def start_mass(self, object_id):
        """A body's mass at the start: a rocket's full, any other body's as it is (A4.15)."""
        held = self._rocket_table().get(object_id)
        return self.get_object(object_id).mass if held is None else held.start_mass

    def rockets(self):
        """Every rocket, by its body's id."""
        return dict(self._rocket_table())

    def rocket(self, rocket_id):
        """The rocket of a body."""
        return self._rocket(rocket_id)

    def _rocket(self, rocket_id):
        try:
            return self._rocket_table()[rocket_id]
        except KeyError:
            raise KeyError(f"{rocket_id} has no engine") from None

    def _plan(self, held):
        """The parcel the burning stage throws out over the next step, and the thrust that
        carries it, T = (dm / h) c d (A4.13); none once every stage is spent."""
        obj = self.get_object(held.object_id)
        stage = held.stages[held.burning] if held.burning < len(held.stages) else None
        h = self.step_size
        if held.turning is not None:  # A4.15: the direction at the step's middle
            angle, rate = held.turning
            held.direction = angles.polar(1.0, angle + rate * (self.time + 0.5 * h))
            if self._at_start():
                held.start_direction = held.direction
        if stage is None:
            held.parcel, force = None, None
        else:
            full = stage.flow * h
            held.parcel = stage.left if stage.left.value <= full.value * (1.0 + _LAST) else full
            exhaust = (-stage.exhaust_speed) * held.direction
            force = shedding.thrust(held.parcel / h, exhaust)  # A4.13: T = -mdot u
        self._put_force(obj, "thrust", force)
        if self._at_start():
            obj.start_forces = dict(obj.forces)
            self._restart(obj)
        else:
            self._begin_phase(obj)

    def _burn_rockets(self):
        """After a step: each rocket lighter by the parcel it threw out (A2.1, A4.13), a
        spent stage dropped (A4.14), and the next parcel planned (A4.15)."""
        for held in self._rocket_table().values():
            if held.parcel is None:
                continue
            obj = self.get_object(held.object_id)
            stage = held.stages[held.burning]
            last = held.parcel is stage.left  # the propellant left, planned whole
            obj.particle = shedding.lightened(obj.particle, held.parcel)  # A2.1, A4.13
            exhaust = obj.particle.v - stage.exhaust_speed * held.direction  # v' + u
            self._book(held, momenta.of(held.parcel, exhaust))  # A4.13: the parcel's m v
            stage.left = stage.left - held.parcel
            held.masses[-1].append(obj.particle.mass)
            if last:
                stage.left, stage.burnt_out = Quantity(0.0, KILOGRAM), self.time
                held.gains.append((stage.exhaust_speed, held.masses[-1]))
                held.burning += 1
                if stage.dry.value > 0.0 and stage.dry.upper < obj.particle.mass.lower:  # A4.14
                    (rest, v), _ = shedding.dropped(obj.particle.mass, obj.particle.v, stage.dry)
                    held.drops.append((self.time, stage.dry, obj.particle.x, v))  # A4.14
                    obj.particle = Particle(obj.particle.x, v, rest, obj.particle.signs)
                    self._book(held, momenta.of(stage.dry, v))  # A4.14: the stage's m v
                held.masses.append([obj.particle.mass])
            obj.mass = obj.particle.mass
            held.history.append((self.time.value, obj.mass.value))
            self._plan(held)

    @staticmethod
    def _book(held, p):
        held.shed = p if held.shed is None else held.shed + p

    def shed_momentum(self):
        """The momentum the rockets' exhaust and dropped stages carried off, as each left
        (A4.13, A4.14); None where nothing has left. The system's laws count it (A5.16)."""
        total = None
        for held in self._rocket_table().values():
            if held.shed is not None:
                total = held.shed if total is None else total + held.shed
        return total

    def rockets_withheld(self):
        """What a rocket withdraws from the laws (A4.15): energy, since its propellant's
        chemical energy is not booked; angular momentum, since its exhaust's is not. Its
        momentum is booked, parcel by parcel and stage by stage, and stays promised."""
        if not any(h.stages for h in self._rocket_table().values()):
            return {}
        return {
            "energy": "an engine turns its propellant's chemical energy (unbooked here) "
                      "into the motion of body and exhaust (A4.15)",
            "angular momentum": "the exhaust's angular momentum is not booked (A4.15)",
        }  # fmt: skip

    def _reset_rockets(self):
        """Each rocket full at the start, its first stage lit (A0.24, A4.15)."""
        for held in self._rocket_table().values():
            for stage in held.stages:
                stage.left, stage.burnt_out = stage.propellant, None
            obj = self.get_object(held.object_id)
            obj.mass, held.burning, held.direction = held.start_mass, 0, held.start_direction
            held.masses, held.gains, held.drops = [[held.start_mass]], [], []
            held.shed = None
            held.history = [(0.0, held.start_mass.value)]
            h = self.step_size
            stage = held.stages[0] if held.stages else None
            if stage is not None:
                full = stage.flow * h
                held.parcel = stage.left if stage.left.value <= full.value * (1 + _LAST) else full


def speed_gain(held):
    """The speed the engine has given so far, along its direction, three ways (A4.13):
    the stepped sum c dm / m, the continuous c ln(m_0 / m) by Tier 9's log, and the
    bracket [c sum dm / m_k, c sum dm / m_(k+1)] that holds the continuous one.

    Returns (stepped, logarithm, (lower, upper)), each in m/s, summed over the stages."""
    zero = Quantity(0.0, METRE_PER_SECOND)
    stepped, continuous, lower, upper = zero, zero, zero, zero
    runs = list(held.gains)
    if held.burning < len(held.stages) and len(held.masses[-1]) > 1:
        runs.append((held.stages[held.burning].exhaust_speed, held.masses[-1]))
    for c, masses in runs:
        if len(masses) < 2:
            continue
        low, high = shedding.log_bracket(masses)  # A4.13: the sums that hold ln(m_0 / m)
        stepped, lower, upper = stepped + c * low, lower + c * low, upper + c * high
        continuous = continuous + c * log(masses[0] / masses[-1])
    return stepped, continuous, (lower, upper)


def rows(scene):
    """Each rocket as plain data for the sandbox: its mass, the stage burning, the propellant
    left, the thrust, the speed gained three ways, its drops, and its mass against time."""
    found = []
    for held in scene.rockets().values():
        obj = scene.get_object(held.object_id)
        stepped, continuous, (lower, upper) = speed_gain(held)
        stage = held.stages[held.burning] if held.burning < len(held.stages) else None
        thrust = obj.forces.get("thrust")
        found.append({
            "id": held.object_id,
            "name": obj.name,
            "mass": obj.mass.value,
            "stage": None if stage is None else held.burning + 1,
            "propellant left": 0.0 if stage is None else stage.left.value,
            "thrust": 0.0 if thrust is None else thrust.magnitude().value,
            "gain stepped": stepped.value,
            "gain continuous": continuous.value,
            "gain bracket": (lower.value, upper.value),
            "drops": [(t.value, m.value) for t, m, _, _ in held.drops],
            "history": list(held.history),
        })  # fmt: skip
    return found


def tsiolkovsky(mass_ratio, exhaust_speed):
    """Tsiolkovsky's Δv = c ln(m_0 / m_1), as a range by Tier 9's log (A4.13)."""
    require(mass_ratio, DIMENSIONLESS, "a mass ratio")
    return exhaust_speed * log(mass_ratio)


def burn_state(t, x0, v0, g, mass, flow, exhaust_velocity):
    """The continuous rocket's place and velocity at time t into a burn of constant flow, in
    a uniform field g (zero in free space), from m dv/dt = u dm/dt + m g (A4.13):

        v = v0 + g t + u ln(mu),  x = x0 + v0 t + g t^2 / 2 + (m_0 / mdot)(mu - 1 - mu ln mu) u,

    mu = m(t) / m_0 = 1 - mdot t / m_0, u the exhaust's velocity relative to the body."""
    require(t, SECOND, "a time")
    mu = 1.0 - flow * t / mass
    ln_mu = log(mu)
    v = v0 + t * g + ln_mu * exhaust_velocity
    x = (
        x0
        + t * v0
        + (0.5 * t * t) * g
        + ((mass / flow) * (mu - 1.0 - mu * ln_mu)) * exhaust_velocity
    )
    return x, v
