"""Charges, fields and currents in a scene: Tier 11a's Lorentz force, stepped by Boris.

A body given a charge is held here and stepped apart from Tier 5's World, as Tier 9's springs
hold theirs: the magnetic force depends on the velocity, which the World's laws never read.
Each step drifts every held body by its half-step velocity, reads E and B at the new places,
and turns and kicks each velocity (A11.12). A shadow run at half the step estimates the
step's error (A5.6). The scene's other forces on a held body (its weight, the planet's pull at
its new place, its named forces) join the electric kick.

Derivation: docs/notes/tier_notes/tier11a.md, "The step that turns a velocity".
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    Dimension,
    IndeterminateError,
    Quantity,
    require,
)
from mathematics.special.angles import PI
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import NEWTON
from mathematics.analysis.calculus import sqrt
from physics.gravitation.fields import Environment
from physics.electromagnetism.charge import coulomb, electrostatics, lorentz, magnetic
from mathematics.special import elementary as functions
from physics.electromagnetism.charge.units import (
    AMPERE,
    AMPERE_METRE,
    COULOMB,
    MU0,
    SPEED_OF_LIGHT,
    TESLA,
    TESLA_METRE,
)
from simulation.epistemic import universe

ORDER = 2  # Boris is second order: the shadow's difference times 4/3 estimates the error (A5.6)
PATH_SAMPLES = 20000  # a charge's path keeps at most twice this many samples; past it, every second one goes
FAST = 0.01  # a charge's beta past which the Newtonian bound is flagged (A11.14)
VISCOSITY = Dimension(mass=1, length=-1, time=-1)  # pascal seconds


class ChargeError(ValueError):
    """A setting the charges cannot step; the scene raises it as a ValidationError."""


class Monopole:
    """A magnetic pole, in a universe with poles: B = (mu0 / 4 pi) g r / r^3 (A11.18).

    Ours has none: div B = 0 (A11.9). Space alone: its field leaves any plane (A11.7).
    """

    kind = "monopole"

    def __init__(self, at, strength):
        require(strength, AMPERE_METRE, "a pole's strength")
        if at.axes != 3:  # A11.7: a pole's field points away from it, out of any plane
            raise ValueError("a magnetic pole's field leaves the plane: it needs three axes")
        self.at, self.strength = at, strength

    def field_at(self, at):
        d = at - self.at
        r = sqrt(d.dot(d))
        return (MU0 / (4.0 * PI) * self.strength / (r * r * r)) * d

    def vector_potential_at(self, at):
        raise ValueError("a pole's field is the curl of no vector potential: div B is not 0")


class Charges:
    """The scene's charges, the fixed sources of E and B, and the Boris step (A11.1, A11.12).

    charges: object id -> charge; electric, magnetic: name -> source
    """

    def __init__(self):
        self.charges, self.start = {}, {}
        self.electric, self.magnetic = {}, {}
        self.law = coulomb.OURS
        self.interacting = True  # the charges push one another by Coulomb's law (A11.3)
        self.between = False  # the charges' slow-speed magnetic fields on one another (A11.13)
        self.along = 0.0  # the share of a magnetic force along v: A11.6's bend, 0 in ours
        self.leaks = {}  # object id -> rate, 1/s, where A11.1 is bent (A11.18)
        self.drags = {}  # object id -> Stokes's coefficient zeta, kg/s (A11.88)
        self.main = self.shadow = None
        self.order = []
        self.log = []  # (time, object id, electric force, magnetic force, magnetic power)
        self.paths = {}  # object id -> [(t, x, v, B)], binary64 middles of each step's end (a reading)
        self.strides, self.counts = {}, {}  # object id -> steps between two kept samples, steps since its start

    # --- what the scene holds ----------------------------------------------------------

    def holds(self, object_id):
        """Whether the body has a charge, so that Boris steps it (A11.1, A11.12)."""
        return object_id in self.charges

    def held(self, scene):
        return [o for o in scene.objects() if o.id in self.charges]

    def set_charge(self, scene, object_id, charge):
        """A11.1: a body's charge, any real number of coulombs; None takes it away."""
        if charge is None:
            self.charges.pop(object_id, None)
            self.start.pop(object_id, None)
            self.leaks.pop(object_id, None)
            self.drags.pop(object_id, None)  # A11.88: the drag belongs to a charged drop
        else:
            require(charge, COULOMB, "a charge")  # A11.1
            if scene.get_object(object_id).mass is None:  # A11.1: a charge moves by a force
                raise ValueError("a charge belongs to a body with a mass")
            self.charges[object_id] = charge
            if scene.time.upper == 0.0:
                self.start[object_id] = charge
        self.changed()

    def set_stokes_drag(self, object_id, radius, viscosity, slip):
        """A11.88: Stokes's drag on a charged drop, zeta = 6 pi eta a / (1 + slip); None ends it.

        slip: Cunningham's term A l / a, the drop's slip through a gas whose mean free path l is
            not small beside its radius a; zero is Stokes's own law
        """
        if radius is None:
            self.drags.pop(object_id, None)
            self.changed()
            return
        if object_id not in self.charges:  # A11.88: a drop is stepped with the charges
            raise ValueError("a drag acts on a charged drop: set its charge first (zero allowed)")
        require(radius, METRE, "a drop's radius")
        require(viscosity, VISCOSITY, "a viscosity")
        require(slip, DIMENSIONLESS, "Cunningham's slip term")
        if radius.lower <= 0.0 or viscosity.lower <= 0.0:  # A11.88: a drop in a viscous gas
            raise ValueError("a drop's radius and the gas's viscosity are above zero (A11.88)")
        if slip.lower < 0.0:  # A11.88: slip lowers the drag, so its term is zero or more
            raise ValueError(f"Cunningham's slip term is zero or more, not {slip} (A11.88)")
        self.drags[object_id] = 6.0 * PI * viscosity * radius / (1.0 + slip)  # A11.88
        self.changed()

    def share(self, scene, first, second):
        """A11.89: two equal conducting balls that touch take half their total charge each."""
        if first not in self.charges or second not in self.charges:  # A11.89: two charged balls
            raise ValueError("both balls carry a charge to share; zero is a charge (A11.89)")
        half = 0.5 * (self.charges[first] + self.charges[second])  # A11.89, A11.1: total kept
        self.charges[first] = self.charges[second] = half
        if scene.time.upper == 0.0:
            self.start[first] = self.start[second] = half
        self.changed()

    def add_source(self, name, source, table):
        """A11.15: a named source of E or B, added at any moment."""
        if name in self.electric or name in self.magnetic:
            raise ValueError(f"the scene has a source named {name!r}")
        table[name] = source
        self.changed()

    def remove_source(self, name):
        if self.electric.pop(name, None) is None and self.magnetic.pop(name, None) is None:
            raise ValueError(f"the scene has no source {name!r}")
        self.changed()

    def changed(self):
        """A11.15: a change begins the step afresh from the bodies as they are."""
        self.main = self.shadow = None

    def removed(self, object_id):
        for table in (self.charges, self.start, self.leaks, self.drags):
            table.pop(object_id, None)
        self.changed()

    def reset(self):
        self.charges = dict(self.start)
        self.log, self.main, self.shadow = [], None, None
        self.paths, self.strides, self.counts = {}, {}, {}

    def what_ifs(self):
        """A11.18: each bent law in force, as words for every reading's flag."""
        found = []
        if self.law.sign != 1.0:
            found.append("like charges attract")
        if self.law.bent and self.law.delta != 0.0:
            found.append(f"Coulomb's exponent is 2 + {self.law.delta:g}")
        if self.along:
            found.append(f"a magnetic force with {self.along:g} of its size along v")
        if self.leaks:
            found.append("charge leaks away")
        if any(isinstance(s, Monopole) for s in self.magnetic.values()):
            found.append("a magnetic pole")
        return found

    # --- fields at a place --------------------------------------------------------------

    def _interaction(self, scene, ids, places):
        """Tier 5's environment holding the charges' interaction, read per coulomb (A5.12)."""
        made = Environment(scene.metric)
        charges = {i: self.charges[k] for i, k in enumerate(ids)}
        made.add("electric", coulomb.ElectricInteraction(charges, law=self.law), set(charges))
        return made, [scene.get_object(k).mass for k in ids], places

    def electric_at(self, scene, at, skip=None, places=None):
        """E at `at` from the sources and every charge but `skip`, in V/m (A11.4, A11.8)."""
        total = electrostatics.field_of(list(self.electric.values()), at)
        if not self.interacting:
            return total
        places = places or {k: scene.get_object(k).particle.x for k in self.charges}
        for k, x in places.items():
            if k != skip:
                d = at - x
                r = scene.metric.length(d, sqrt)
                total = total + self.law.strength(self.charges[k], r) * (1.0 / r) * d
        return total

    def potential_at(self, scene, at):
        """phi at `at`, in volts, from the sources and the charges (A11.4, A11.5)."""
        total = electrostatics.potential_of(list(self.electric.values()), at)
        if self.interacting and self.charges:
            ids = list(self.charges)
            made, masses, places = self._interaction(
                scene, ids, [scene.get_object(k).particle.x for k in ids]
            )
            total = total + made.potential_at(at, masses, places, reads="electric")
        return total

    def magnetic_at(self, scene, at, skip=None, places=None, velocities=None):
        """B at `at`, in teslas: a vector in space, B_z in a plane (A11.4, A11.7)."""
        total = Vector.zero(3, TESLA) if at.axes == 3 else Quantity(0.0, TESLA)
        for source in self.magnetic.values():
            total = total + source.field_at(at)
        if self.between:  # A11.13: each moving charge's slow-speed field
            for k, x in (places or {}).items():
                if k != skip:
                    total = total + magnetic.SlowCharge(self.charges[k], x, velocities[k]).field_at(
                        at
                    )
        return total

    def vector_potential_at(self, scene, at):
        """A at `at`, in T m, from the sources (A11.9)."""
        total = Vector.zero(at.axes, TESLA_METRE) if at.axes == 3 else None
        for source in self.magnetic.values():
            part = source.vector_potential_at(at)
            total = part if total is None else total + part
        return total if total is not None else Vector.zero(2, TESLA_METRE)

    # --- the forces on the held bodies --------------------------------------------------

    def _other_force(self, scene, obj, at):
        """Every force but the Lorentz force, the planet's pull taken at `at` (A5.28)."""
        force = scene._net_force(obj, planet=False)
        if scene._acts_on("planet", obj):
            force = force + scene._fields["planet"].field_at(at, metric=scene.metric) * obj.mass
        return force

    def forces(self, scene, places, velocities):
        """Each held body's (electric force, B at its place, other force) (A11.4, A11.6)."""
        found = {}
        for k, x in places.items():
            obj, q = scene.get_object(k), self.charges[k]
            e = self.electric_at(scene, x, skip=k, places=places)
            b = self.magnetic_at(scene, x, skip=k, places=places, velocities=velocities)
            other = self._other_force(scene, obj, x)
            if self.along:  # A11.6, as the universe has it: a share of the force along v
                v = velocities[k]
                size = speed_of(lorentz.magnetic_part(v, b))
                speed = speed_of(v)
                if speed.value > 0.0:
                    other = other + (self.along * q * size / speed) * v
            found[k] = (q * e, b, other)
        return found

    # --- the step -----------------------------------------------------------------------

    def _turn(self, v, q, m, push, b, dt, zeta=None):
        """Boris: a half kick by `push`, the turn about B, a half kick (A11.12). A drop with a
        drag relaxes to its terminal velocity exactly (A11.88):

            v(t + dt) = push / zeta + (v - push / zeta) exp(-zeta dt / m)
        """
        if zeta is not None:  # A11.88: no turn, so the relaxation is the step's exact answer
            terminal = push * (1.0 / zeta)
            return terminal + (v - terminal) * functions.exp(-zeta * dt / m)
        kick = push * (0.5 * dt / m)
        before = v + kick
        if q.value == 0.0:
            return before + kick
        t = (q / m * (0.5 * dt)) * b
        s = (2.0 / (1.0 + _squared(t))) * t
        middle = before + lorentz.magnetic_part(before, t)
        return before + lorentz.magnetic_part(middle, s) + kick

    def _halves(self, scene, places, velocities, dt):
        """Each body's velocity half a step of `dt` on from `velocities` (A11.12)."""
        pushes, found = self.forces(scene, places, velocities), {}
        for k in places:
            zeta = self.drags.get(k)
            if zeta is not None and dt.value < 0.0:  # A11.88: step() runs a drop forward
                continue
            found[k] = self._turn(
                velocities[k],
                self.charges[k],
                scene.get_object(k).mass,
                pushes[k][0] + pushes[k][2],
                pushes[k][1],
                0.5 * dt,
                zeta,
            )
        return found

    def _advance(self, scene, state, dt):
        """One leapfrog step: drift by the half-step velocity, then turn and kick (A11.12)."""
        places, halves = state
        moved = {k: x + dt * halves[k] for k, x in places.items()}
        pushes = self.forces(scene, moved, halves)
        turned = {
            k: self._turn(halves[k], self.charges[k], scene.get_object(k).mass,
                          pushes[k][0] + pushes[k][2], pushes[k][1], dt, self.drags.get(k))
            for k in moved
        }  # fmt: skip
        return (moved, turned), pushes

    def _begin(self, scene, bodies):
        """The main run and its shadow, from the bodies' places and velocities now."""
        self.order = [o.id for o in bodies]
        places = {o.id: o.particle.x.nominal() for o in bodies}
        velocities = {o.id: o.particle.v.nominal() for o in bodies}
        dt = scene.step_size
        self.main = (places, _nominal(self._halves(scene, places, velocities, dt)))
        self.shadow = (dict(places), _nominal(self._halves(scene, places, velocities, 0.5 * dt)))

    def _refuse(self, scene, bodies):
        if self.drags and (self.magnetic or self.between):  # A11.88: Boris's turn has no drag
            raise ChargeError("a drop with Stokes's drag is stepped where no magnetic field acts "
                              "(A11.88)")  # fmt: skip
        for obj in bodies:
            if scene._oscillation.holds(obj.id):  # A11.15: one stepper holds a body
                raise ChargeError(f"{obj.name} has a charge and a spring: one stepper holds it")
            if scene._pulled_by_field(obj):  # A11.15: Tier 5's World alone steps gravitation
                raise ChargeError(
                    f"{obj.name} has a charge and is in gravitation between bodies, which Tier "
                    "5's World alone steps (A11.15)"
                )

    def step(self, scene):
        """Step the held bodies by the scene's step, their ranges widened by the estimate."""
        bodies = self.held(scene)
        if not bodies:
            return
        self._refuse(scene, bodies)
        self._start_paths(scene, bodies)
        if self.main is None or self.order != [o.id for o in bodies]:
            self._begin(scene, bodies)
        dt = scene.step_size
        before = self.main[1]
        (places, halves), pushes = self._advance(scene, self.main, dt)
        shadow, _ = self._advance(scene, self.shadow, 0.5 * dt)
        midway = shadow[1]
        shadow, shadow_pushes = self._advance(scene, _nominal_state(shadow), 0.5 * dt)
        self.main, self.shadow = (_nominal(places), _nominal(halves)), _nominal_state(shadow)
        now = scene.time + dt
        late = self._halves(scene, places, halves, -dt)  # the velocity at the step's end
        early = self._halves(scene, shadow[0], shadow[1], -0.5 * dt)
        for k, zeta in self.drags.items():  # A11.88: run forward, since back the drag explodes
            if k in places:
                m = scene.get_object(k).mass
                push, back = pushes[k][0] + pushes[k][2], shadow_pushes[k][0] + shadow_pushes[k][2]
                late[k] = self._turn(before[k], self.charges[k], m, push, None, 0.5 * dt, zeta)
                early[k] = self._turn(midway[k], self.charges[k], m, back, None, 0.25 * dt, zeta)
        factor = 2**ORDER / (2**ORDER - 1.0)
        for obj in bodies:
            k = obj.id
            x_error = (places[k] - shadow[0][k]).axis_sizes() * factor  # A5.6
            v_error = (late[k] - early[k]).axis_sizes() * factor
            obj.particle.x = places[k].widened_by(x_error)
            obj.particle.v = late[k].widened_by(v_error)
            e, b, _ = pushes[k]
            q = self.charges[k]
            self.log.append((now, k, e, q * lorentz.magnetic_part(late[k], b),
                             lorentz.magnetic_power(q, late[k], b)))  # fmt: skip
            self._keep(k, now, places[k], late[k], b)
        self._leak(dt)
        del self.log[: max(0, len(self.log) - 4 * len(bodies))]

    def _start_paths(self, scene, bodies):
        """Begin the path of each held body that has none with its place, velocity and B now."""
        for obj in bodies:
            if obj.id not in self.paths:
                x, v = obj.particle.x.nominal(), obj.particle.v.nominal()
                b = self.magnetic_at(scene, x, skip=obj.id)
                self.paths[obj.id] = [(float(scene.time.value), _middles(x), _middles(v), _middles(b))]
                self.strides[obj.id], self.counts[obj.id] = 1, 0

    def _keep(self, k, now, x, v, b):
        """Add the step's end to the body's path: the middles of t, x, v and B at x, a reading for the guiding centre
        (simulation/observables/gyration_readings.py) and the 3D film. A long run keeps every second sample, and the stride
        doubles."""
        self.counts[k] += 1
        if self.counts[k] % self.strides[k]:
            return
        path = self.paths[k]
        path.append((float(now.value), _middles(x), _middles(v), _middles(b)))
        if len(path) > 2 * PATH_SAMPLES:
            self.paths[k] = path[::2]
            self.strides[k] *= 2

    def _leak(self, dt):
        """A11.1 bent: each leaking charge keeps exp(-rate dt) of itself a step."""
        for k, rate in self.leaks.items():
            self.charges[k] = self.charges[k] * functions.exp(-rate * dt)
            self.main = self.shadow = None

    def acceleration(self, scene, obj, shared=None):
        """The acceleration the held body has now: the Lorentz force and the rest over m.

        `shared`: a recording loop's dict. Every held body's forces come from the same places
        and velocities, so the loop computes them once and each body reads its own entry.
        """
        forces = None if shared is None else shared.get("charges")
        if forces is None:
            places = {k: scene.get_object(k).particle.x for k in self.charges}
            velocities = {k: scene.get_object(k).particle.v for k in self.charges}
            forces = self.forces(scene, places, velocities)
            if shared is not None:
                shared["charges"] = forces
        e, b, other = forces[obj.id]
        q = self.charges[obj.id]
        velocity = scene.get_object(obj.id).particle.v
        if obj.id in self.drags:  # A11.88: Stokes's drag, -zeta v
            other = other - self.drags[obj.id] * velocity
        return (e + q * lorentz.magnetic_part(velocity, b) + other) * (1.0 / obj.mass)

    # --- energy and the laws ------------------------------------------------------------

    def energy(self, scene, places):
        """The held bodies' electric potential energy at `places`: q phi of the sources, and
        each pair's (A11.3)."""
        total = Quantity(0.0, NEWTON * METRE)
        ids = [k for k in self.charges if k in places]
        sources = list(self.electric.values())
        for n, k in enumerate(ids):
            q, x = self.charges[k], places[k]
            total = total + q * electrostatics.potential_of(sources, x)
            if self.interacting:
                for other in ids[n + 1 :]:
                    r = scene.metric.distance(x, places[other], sqrt)
                    total = total + q * self.law.potential(self.charges[other], r)
        return total

    def withheld(self, scene):
        """{law: reason} for each law the charges' forces do not promise (A11.13, A11.17)."""
        if not self.charges:
            return {}
        found = {}  # A11.6's and A11.1's bends withhold energy themselves, named (A0.43)
        if self.drags:  # A11.88: the drag turns the drop's energy into the gas's heat
            found["energy"] = "Stokes's drag turns a drop's energy into the gas's heat"
        outside = list(self.electric) + list(self.magnetic)
        if outside:  # A11.17: a fixed source pushes from outside the bodies
            found["momentum"] = f"the source {outside[0]!r} pushes from outside the bodies"
            found["angular momentum"] = f"the source {outside[0]!r} turns the bodies"
        elif self.between and len(self.charges) > 1:  # A11.13, A2.18: no equal, opposite pair
            reason = "magnetic forces between moving charges are no equal and opposite pair"
            found["momentum"] = found["angular momentum"] = reason
        return found  # a bent exponent stays central and keeps both (A11.18)

    def betas(self, scene):
        """Each held body's speed over c, and whether it is past FAST (A11.14)."""
        found = {}
        for k in self.charges:
            beta = speed_of(scene.get_object(k).particle.v) / SPEED_OF_LIGHT
            found[k] = (beta, beta.upper > FAST)
        return found


def _middles(vector):
    """A vector's components as binary64 middles, a tuple; a flat scene's number B_z as a tuple of one."""
    if isinstance(vector, Vector):
        return tuple(float(c.value) for c in vector)
    return (float(vector.value),)


def speed_of(v):
    """|v|, a range from zero where v's range holds rest (at a cycloid's cusp)."""
    try:
        return sqrt(v.dot(v))
    except IndeterminateError:  # v . v may be negative within its range: the size is near 0
        top = sum(max(abs(c.lower), abs(c.upper)) ** 2 for c in v) ** 0.5
        return Quantity(0.5 * top, v[0].dimension, 0.5 * top)


def _squared(t):
    return t.dot(t) if isinstance(t, Vector) else t * t


def _nominal(table):
    return {k: v.nominal() for k, v in table.items()}


def _nominal_state(state):
    return (_nominal(state[0]), _nominal(state[1]))


# --- the bends of Tier 11a's assumptions (A0.43, docs/notes/UNIVERSES.md) ------------------------


def _law_changed(scene):
    """A11.18: Coulomb's law as the universe has it, for the charges and every fixed source (A11.3,
    A11.81)."""
    law = coulomb.Law(
        scene.rule("A11.3").value,  # A11.3, as the universe has it: the exponent 2 + delta
        1.0 if scene.rule("A11.81") else -1.0,  # A11.81, as the universe has it: the sign
    )
    scene._charges.law = law
    for found in scene._charges.electric.values():
        if hasattr(found, "law"):
            found.law = law
    scene._charges.changed()
    scene._fields_changed()


def _excess(value):
    return Quantity(coulomb.checked_excess(value), DIMENSIONLESS)


def _excess_rule(delta):
    return (
        f"two charges push or pull with k q1 q2 (1 m / r)^{delta.value:g} / r², falling as "
        f"1 / r^{2.0 + delta.value:g}: Coulomb's at 1 m, and a charged shell's field inside is "
        "no longer zero"
    )


universe.register_bend(
    "A11.3",
    "The exponent of Coulomb's law",
    tier="11a",
    ours="two charges push or pull with k q1 q2 / r², the inverse square",
    parameter="the excess delta over 2",
    kind="number",
    ours_value=Quantity(0.0, DIMENSIONLESS),
    allowed="a plain number within -0.5 and 1",
    meaning="The force between two charges falls as 1 / r^(2 + delta), equal to Coulomb's at "
    "1 m. The force stays central, so energy, momentum and angular momentum are kept; but the "
    "field inside a charged shell is no longer zero, which Cavendish's null test of 1773 and "
    "every one since have looked for, bounding |delta| ever closer to zero (INVERSE_SQUARE).",
    checked=_excess,
    rule=_excess_rule,
    changed=_law_changed,
)


def _switch(value):
    if not isinstance(value, bool):
        raise ValueError(f"the switch is True (ours) or False, not {value!r}")
    return value


def _sign_rule(repel):
    if repel:
        return "like charges push apart and unlike pull together"
    return "like charges pull together and unlike push apart"


universe.register_bend(
    "A11.81",
    "Like charges repel",
    tier="11a",
    ours="like charges push apart and unlike pull together",
    parameter="like charges repel",
    kind="switch",
    ours_value=True,
    allowed="on (ours) or off",
    meaning="Off, two charges of one sign pull together and two of opposite signs push apart. "
    "Energy and momentum are kept, yet matter of one sign clumps, and an atom's electrons are "
    "pushed from its nucleus: no atom holds together.",
    checked=_switch,
    rule=_sign_rule,
    changed=_law_changed,
)


def _share(value):
    if isinstance(value, Quantity):
        if value.dimension != DIMENSIONLESS:
            raise ValueError(f"the share is a plain number, not {value}")
        number = value.value
    else:
        number = float(value)
    if not -1.0 <= number <= 1.0:  # A11.6: the share a bend allows
        raise ValueError(f"the share lies within -1 and 1, not {number:g}")
    return Quantity(number, DIMENSIONLESS)


def _share_rule(share):
    return f"the magnetic force has {share.value:g} of its size along v, and does work"


def _share_withholds(scene, share):
    """Energy, where a charge moves in a magnetic field (A11.6 bent)."""
    if not scene._charges.charges or not scene._charges.magnetic:
        return {}
    return {"energy": _share_rule(share)}


def _share_changed(scene):
    scene._charges.along = scene.rule("A11.6").value  # A11.6, as the universe has it
    scene._charges.changed()
    scene._fields_changed()


universe.register_bend(
    "A11.6",
    "The magnetic force at right angles to v",
    tier="11a",
    ours="the magnetic force q v × B is at right angles to v, and does no work",
    parameter="the share of the magnetic force along v",
    kind="number",
    ours_value=Quantity(0.0, DIMENSIONLESS),
    allowed="a plain number within -1 and 1",
    meaning="The magnetic force gains a part along v of the given share of its size. It does "
    "work: a charge circling in a uniform B speeds up every turn, or slows, with energy from "
    "nowhere. Our B does no work because q v × B is at right angles to v by the cross product.",
    checked=_share,
    rule=_share_rule,
    when=universe.AT_ANY_MOMENT,
    withholds=_share_withholds,
    changed=_share_changed,
)


def _leaks_admitted(scene, kept):
    """Our universe again only once no charge leaks (A11.1)."""
    if kept and scene._charges.leaks:  # A11.1: a leaking charge breaks our rule
        raise ValueError("a charge still leaks: set its leak to 0 first (A11.1)")


def _leaks_withhold(scene, kept):
    if not scene._charges.leaks:
        return {}
    return {"energy": "charge leaks away, and the electric energy with it"}


universe.register_bend(
    "A11.1",
    "No step changes a charge",
    tier="11a",
    ours="no step changes a body's charge: charge is conserved",
    parameter="charge is kept",
    kind="switch",
    ours_value=True,
    allowed="on (ours) or off",
    meaning="Off, a body's charge may leak away as exp(-rate t), a rate set for each body. The "
    "charge leaves no trace, so the electric energy goes with it; in our universe the total "
    "charge is the same at every moment, to every measurement made.",
    checked=_switch,
    rule=lambda kept: "charge is kept" if kept else "a body's charge may leak away",
    admits=_leaks_admitted,
    withholds=_leaks_withhold,
)


def _poles_admitted(scene, closed):
    """Our universe again only once no pole is held (A11.9)."""
    if closed and any(isinstance(s, Monopole) for s in scene._charges.magnetic.values()):
        raise ValueError("the scene holds a magnetic pole: remove it first (A11.9)")


def _poles_rule(closed):
    if closed:
        return "B's lines close"
    return "a magnetic pole may exist: B's lines may begin and end"


universe.register_bend(
    "A11.9",
    "B's lines close",
    tier="11a",
    ours="B's lines close: div B = 0, and there is no magnetic pole",
    parameter="B's lines close",
    kind="switch",
    ours_value=True,
    allowed="on (ours) or off",
    meaning="Off, a scene may hold a magnetic pole, whose B points away from it as 1 / r², "
    "like a charge's E. div B is no longer zero, no vector potential A exists, and a charge "
    "near the pole runs on a cone. Every search for a pole to date has found none.",
    checked=_switch,
    rule=_poles_rule,
    admits=_poles_admitted,
)
