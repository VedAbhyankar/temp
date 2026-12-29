"""Constraints in a scene: Tier 8's solve, run after each step where Tier 7's contacts ran.

The scene's contacts, with each pair's friction, and its joints are solved together, island by
island, by the engine's sequential impulses with a memory: each persistent row starts from its
impulse of the step before, and the force each constraint gave a body acts on it through the
next step. Bodies are moved back onto their constraints where the scene asks, the distance
declared; each touched body's calculator keeps its closed form where the scene knows one, at
rest or sliding on a fixed face; and each island is logged and checked. Derivation:
docs/notes/tier_notes/tier8.md, "The constraint step".
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, require
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import NEWTON
from mathematics.core.units_energy import JOULE
from mathematics.core.units_rotation import NEWTON_METRE, RADIAN_PER_SECOND
from physics.collision.solver import ITERATIONS
from physics.rotation.body import turned
from mathematics.core.rounding import nominal, up
from physics.constraints.constraint import CORRECTIONS, FRACTION, SLOP, Settings, solve
from physics.constraints.contact import ContactConstraint, sticking
from physics.constraints.correction import project
from physics.constraints.friction import OURS, INVERTED, PUSHING, RULES, SLIDES
from physics.constraints.friction import checked_friction
from physics.constraints.joints import Anchor, DistanceJoint, PulleyJoint, RevoluteJoint
from physics.constraints.joints import RopeJoint
from mathematics.analysis import lohner
from physics.collision.impulse import inverse_mass
from mathematics.core.rounding import bound
from physics.collision.static import StaticBody
from physics.constraints.rows import FRICTION, NORMAL, along
from physics.collision import broad, outline
from simulation.mechanics import contacts
from simulation.epistemic import universe
from simulation.mechanics.surfaces import Surfaces

SOLVERS = ("tier 7", "tier 8")
FRAMES = ("lohner", "axes")  # A8.22: a joint island's error in Lohner's turned frame, or per axis
JOINTS = {"distance": DistanceJoint, "revolute": RevoluteJoint, "rope": RopeJoint}
HOLDING = True  # A8.19: a held stretch, its forces known to the passes' residual of two steps
STILL = 1e-9  # m/s and rad/s: a velocity this small at both ends of a step is rest (A8.19)


class JointRecord:
    """A joint as the scene holds it: its name and kind, its bodies by id, each anchor in its
    body's own frame or as a fixed place, and its length (A8.15)."""

    __slots__ = ("name", "kind", "first_id", "local_first", "second_id", "local_second", "length",
                 "axle", "radius", "wheel_id")  # fmt: skip

    def __init__(self, name, kind, first_id, local_first, second_id, local_second, length,
                 axle=None, radius=None, wheel_id=None):
        self.name, self.kind, self.first_id, self.local_first = name, kind, first_id, local_first
        self.second_id, self.local_second, self.length = second_id, local_second, length
        self.axle, self.radius = axle, radius  # A8.26: a pulley's wheel, its centre and radius
        self.wheel_id = wheel_id  # A8.27: a massive wheel's body, None for an ideal one

    def ids(self):
        return tuple(i for i in (self.first_id, self.second_id, self.wheel_id) if i is not None)

    def engine(self, index):
        """The engine's joint over the bodies' places in this step's list."""
        first = Anchor(index[self.first_id], self.local_first)
        if self.second_id is None:
            second = Anchor(place=self.local_second)
        else:
            second = Anchor(index[self.second_id], self.local_second)
        if self.kind == "revolute":
            return RevoluteJoint(first, second, key=self.name)
        if self.kind == "pulley":
            wheel = None if self.wheel_id is None else index[self.wheel_id]
            return PulleyJoint(first, second, self.axle, self.radius, self.length, key=self.name,
                               wheel=wheel)  # fmt: skip
        return JOINTS[self.kind](first, second, self.length, key=self.name)

    def __repr__(self):
        return f"JointRecord({self.name!r}, {self.kind})"


class Island:
    """One island of a step, as logged (A8.8, A8.10): its bodies by id, each row's kind, the
    bodies it acts between, its impulse, force, residual, power and its friction's state and
    ceiling; the largest residual after each pass; whether proven, and why not."""

    __slots__ = ("time", "ids", "rows", "passes", "proven", "reasons", "fixed")

    def __init__(self, time, ids, rows, passes, proven, reasons, fixed):
        self.time, self.ids, self.rows, self.passes = time, ids, rows, passes
        self.proven, self.reasons, self.fixed = proven, reasons, fixed

    def __repr__(self):
        return f"Island({self.ids}, at {self.time})"


class Constraints:
    """What a scene knows of its constraints: the solver and its settings, the surfaces, the
    joints, and the memory and forces carried from step to step."""

    def __init__(self):
        self.solver, self.memory, self.iterations = "tier 7", False, ITERATIONS
        self.correction, self.fraction, self.slop = "none", FRACTION, SLOP
        self.frame = "lohner"  # A8.22: how a joint island's error is carried
        self.surfaces = Surfaces()
        self.joints = {}  # name -> JointRecord
        self.reset()

    def reset(self):
        """Back to the start: no memory, no forces carried, an empty log."""
        self.carried = {}  # key -> impulses at the end of the last step (A8.6)
        self.turned = None  # the last solve's turned parts, by object id, and its widths (A8.8)
        self.forces = {}  # object id -> {name: (force, torque)} for the next step (A8.10)
        self.undone = {}  # object id -> what the last solve's passes left undone (A8.8, A8.10)
        self.touching = set()  # frozensets of two ids in contact at the last step
        self.rest = {}  # frozenset of two ids -> seconds their sliding has stayed at zero (A8.24)
        self.start = {}  # object id -> (v, omega) when the step began (A8.2)
        self.begun = {}  # object id -> (x, v) when the step began (A8.21)
        self.frames = {}  # island key -> (Frame, nominal state, radii) after the last step (A8.21)
        self.from_start = set()  # ids of bodies placed in contact at rest (A8.6, A8.19)
        self.held = {}  # object id -> the closed form its calculator keeps (A8.19)
        self.log = []
        self.heat = Quantity(0.0, JOULE)
        self.moved = Quantity(0.0, METRE)
        self.corrected = Quantity(0.0, JOULE)

    def settings(self):
        return Settings(self.iterations, self.memory, self.correction, self.fraction, self.slop)

    def engaged(self, scene):
        """Whether Tier 8's step runs: its solver chosen, and contacts or joints to solve."""
        return self.solver == "tier 8" and (scene.collision_kind == "contact" or self.joints)

    def forget(self, object_id):
        """A body set by hand: the last solve's turned parts no longer describe its error
        (A8.8), nor its frame (A8.21)."""
        self.turned = None
        self.frames = {}

    def removed(self, object_id):
        self.turned = None
        self.frames = {}
        self.surfaces.removed(object_id)
        self.joints = {
            name: j for name, j in self.joints.items() if object_id not in j.ids()
        }  # a joint goes with its body

    def joined(self):
        """The pairs of bodies a joint holds together, which pass through each other."""
        return {frozenset(j.ids()) for j in self.joints.values() if len(j.ids()) == 2}

    def force_on(self, object_id):
        """[(name, force)]: the forces the body's constraints gave it, acting through the next
        step (A8.10)."""
        return [(name, f) for name, (f, _) in sorted(self.forces.get(object_id, {}).items())]

    def torque_on(self, object_id):
        """The torque the body's constraints gave it, about its centre, or None."""
        total = None
        for _, (_, tau) in sorted(self.forces.get(object_id, {}).items()):
            total = tau if total is None else total + tau
        return total


def local(body, place):
    """A place in the scene, now, as a point of the body in its own frame:
    R(-theta) (place - x), nominal, a property of the body from then on."""
    return turned((place - body.x).nominal(), -nominal(body.orientation))


def capture(scene, at_start):
    """At a step's start: every body's velocity and spin, for sticking or sliding (A8.2); at
    the scene's start, the pairs already touching, whose contact began before the first step
    (A8.6)."""
    state = scene.constraint_state()
    state.start = {
        obj.id: (obj.particle.v, obj.particle.omega)
        for obj in scene.objects()
        if obj.shape is not None
    }
    state.begun = {
        obj.id: (obj.particle.x, obj.particle.v) for obj in scene.objects() if obj.shape is not None
    }  # A8.21: the start of the step a joint island's frame carries
    if at_start and state.memory:
        takers = [o for o in scene.objects() if contacts.takes_part(o)]
        if scene.collision_kind == "contact" and len(takers) >= 2:
            outlines = [contacts._outline(obj) for obj in takers]
            fixed = [obj.static for obj in takers]
            near = broad.pairs([outline.bounds(o) for o in outlines], fixed)
            state.touching = {
                frozenset((takers[i].id, takers[j].id))
                for i, j in near
                if _at_rest(takers[i]) and _at_rest(takers[j])
            }  # A8.6: bodies placed touching and at rest rest in contact from the start
            state.from_start = {i for pair in state.touching for i in pair}


def _at_rest(obj):
    """Whether a body is surely still: a static body, or one whose velocity and spin are zero."""
    if obj.static:
        return True
    v, omega = obj.particle.v, obj.particle.omega
    return all(q.lower == 0.0 == q.upper for q in list(v) + [omega])


def resolve(scene, was):
    """Tier 8's step after a scene's step: every island of contacts and joints solved, applied,
    corrected, logged and checked; returns the step's contact records (A8.20)."""
    if scene.rule("A7.5").value != 0.0:  # A7.5: Tier 8's rows keep one line for both pushes
        raise ValueError("Tier 8's solver solves contacts whose pushes act on one line (A7.5)")
    state, contact_state = scene.constraint_state(), scene.contact_state()
    takers = []
    if scene.collision_kind == "contact":
        takers = [o for o in scene.objects() if contacts.takes_part(o)]
    jointed = {i for j in state.joints.values() for i in j.ids()}
    members = takers + [o for o in scene.objects() if o.id in jointed and o not in takers]
    if not members:
        state.forces = {}
        return []
    index = {obj.id: k for k, obj in enumerate(members)}
    bodies = [obj.particle for obj in members]
    constraints, apart, touching = _constraints(scene, state, contact_state, takers, index)
    earlier = {i for pair in state.touching for i in pair}  # in contact the step before
    if not constraints:
        contact_state.apart, state.forces, state.touching = apart, {}, set()
        _released(scene, state, members, earlier)  # A8.25: a body whose contact ended flies on
        return []
    kept = {members[k].id for c in constraints for k in c.joins() if k is not None}
    _released(scene, state, [o for o in members if o.id not in kept], earlier)  # A8.25
    rates = [contacts._rates(scene, obj, was) for obj in members]
    start = {index[i]: v for i, v in state.start.items() if i in index}
    applied = _applied(scene, state, index)
    before = {k: (bodies[k].v, bodies[k].omega) for k, o in enumerate(members) if not o.static}
    turned = _turned(state, index)
    plus = {k: (bodies[k].x, bodies[k].v) for k, o in enumerate(members) if not o.static}
    solution = solve(bodies, constraints, scene.step_size, rates, start, applied, state.settings(),
                     turned)  # fmt: skip
    solution.apply(bodies)  # A7.21: each impulse moves the whole body at once
    moved = _correct(scene, state, members, bodies, constraints)
    _carry_frames(scene, state, members, bodies, solution, plus, moved)  # A8.21
    records = _log(scene, state, members, solution, before, touching)
    touched = {members[k].id for k in solution.velocities}
    _carry(scene, state, members, constraints, solution)
    _rest(state, constraints, scene.step_size)  # A8.24
    _keep_turned(state, members, solution)
    contact_state.apart = {key for key in apart if not key & touched}  # A7.16
    state.touching = {frozenset((members[c.a].id, members[c.b].id)) for c in constraints
                      if isinstance(c, ContactConstraint)}  # fmt: skip
    _heat(state, solution)
    _calculators(scene, state, members, bodies, solution, moved, applied)
    contact_state.log += records
    return records


def _constraints(scene, state, contact_state, takers, index):
    """This step's constraints: a ContactConstraint for each touching pair not held by a joint,
    with its friction and memory, and the scene's joints (A8.6, A8.16)."""
    apart, touching = set(), []
    if len(takers) >= 2:
        margin, kept = (state.slop.value, state.touching) if state.memory else (0.0, set())
        apart, touching = contacts._pairs(takers, contact_state, margin, kept,
                                                       scene)  # A8.6, A8.25
    joined = state.joined()
    found = []
    kept = []
    # A7.6: the restitution's range is the universe's, Tier 7's and Tier 8's solvers alike
    within, bent = contacts.restitution_rule(scene)
    for i, j, manifold, e in touching:
        a, b = takers[i], takers[j]
        key = frozenset((a.id, b.id))
        if key in joined:  # bodies joined by a joint pass through each other
            continue
        pair = state.surfaces.pair(a.id, b.id)  # A8.16: no row, frictionless
        keys = [(a.id, b.id) + tuple(p.feature or ()) for p in manifold.points]
        contact = ContactConstraint(
            index[a.id], index[b.id], manifold, e, None if pair is None else pair.friction,
            keys, began=key in state.touching, fresh=key in contact_state.apart,
            within=within, bent=bent, rest=state.rest.get(key, 0.0),
        )  # fmt: skip
        contact.pair = key  # A8.24: the pair whose rest time it reads
        found.append(contact)
        kept.append((i, j, manifold, e))
    for record in state.joints.values():
        found.append(record.engine(index))
    for constraint in found:
        constraint.carried = state.carried if state.memory else {}
    return found, apart, kept


def _rest(state, constraints, dt):
    """Each touching pair's rest time for the next step (A8.24): the seconds its relative sliding
    has stayed at zero, counted from the steps that began with every friction point of the pair
    sticking. A pair that slid at a step's start, or broke loose within it, starts again at zero,
    and a pair that stopped touching is forgotten."""
    kept = {}
    for constraint in constraints:
        key = getattr(constraint, "pair", None)
        rows = [row for row in constraint.rows() if row.kind == FRICTION]
        if key is None or not rows:
            continue
        kept[key] = state.rest.get(key, 0.0) + dt.value if sticking(rows) else 0.0  # A8.24
    state.rest = kept


def _framed(constraint, bodies):
    """Whether Lohner's frame carries a joint's island: a distance joint whose anchors lie at
    moving bodies' centres or at fixed places (A8.21)."""
    if type(constraint) is not DistanceJoint:
        return False
    for anchor in (constraint.first, constraint.second):
        if anchor.body is None:
            continue
        if isinstance(bodies[anchor.body], StaticBody):
            return False
        if any(c.value != 0.0 or c.radius != 0.0 for c in anchor.local):
            return False
    return True


def _point(anchor, bodies, places):
    """An anchor's nominal place, as floats: its body's centre, or its fixed place."""
    if anchor.body is None:
        return [c.value for c in anchor.place]
    return [c.value for c in places[anchor.body]]


def _carry_frames(scene, state, members, bodies, solution, plus, moved):
    """Each island held at its bodies' centres by distance joints carries its error in Lohner's
    turned frame, and its bodies' ranges are the frame's (A8.21): the step's Jacobian carries
    the frame, the step's own error is added, and a QR factorisation turns it. Where the frame
    cannot be carried, the island keeps the ranges per axis the solve declared."""
    if state.frame != "lohner":  # A8.22: the scene carries its errors per axis
        state.frames = {}
        return
    dt = scene.step_size
    frames = {}
    for island in solution.islands:
        joints = island["constraints"]
        ks = island["bodies"]
        if not joints or not ks or not all(_framed(c, bodies) for c in joints):
            continue
        ids = [members[k].id for k in ks]
        if any(i not in state.begun for i in ids):
            continue
        key = (tuple(ids), tuple(sorted(str(c.key) for c in joints)))
        start = [state.begun[i] for i in ids]
        nominal_start = [c.value for x, _ in start for c in x] + [
            c.value for _, v in start for c in v
        ]
        radii_start = [c.radius for x, _ in start for c in x] + [
            c.radius for _, v in start for c in v
        ]
        kept = state.frames.get(key)
        if kept is not None and kept[1] == nominal_start and kept[2] == radii_start:
            frame = kept[0]
        else:  # the first step, or a range set since by hand: the box per axis (A8.21)
            frame = lohner.Frame.axes(radii_start)
        at = {k: i for i, k in enumerate(ks)}
        rows = []
        for c in joints:
            row = c.units[0]
            here = {k: plus[k][0] for k in ks}
            p_a, p_b = _point(c.first, bodies, here), _point(c.second, bodies, here)
            gap = [q - p for p, q in zip(p_a, p_b)]
            now = {k: bodies[k].x for k in ks}
            n_a, n_b = _point(c.first, bodies, now), _point(c.second, bodies, now)
            after = [q - p for p, q in zip(n_a, n_b)]
            span_after = (after[0] ** 2 + after[1] ** 2) ** 0.5
            rows.append(lohner.Joint(
                at.get(row.a), at.get(row.b), (row.normal[0].value, row.normal[1].value),
                (gap[0] ** 2 + gap[1] ** 2) ** 0.5, row.impulse.value,
                (after[0] / span_after, after[1] / span_after), span_after,
                up(abs(span_after - c.length.value) + c.length.radius),
            ))  # fmt: skip
        x_local, v_local, w_after, moves, a_bound, residual = [], [], [], [], [], []
        for k, (x0, v0) in zip(ks, start):
            body = bodies[k]
            dx = moved.get(members[k].id, (None, None))[0]
            for axis in range(2):
                grown = plus[k][0][axis].radius - x0[axis].radius - dt.lower * v0[axis].radius
                x_local.append(up(max(grown, 0.0)))
                v_local.append(up(max(plus[k][1][axis].radius - v0[axis].radius, 0.0)))
                w_after.append(body.v[axis].value)
                moves.append(0.0 if dx is None else dx[axis].value)
                a_bound.append(bound(body.a[axis]))
                residual.append(solution.undone.get(k, (0.0, 0.0, 0.0))[axis])
        step = lohner.Step(
            dt=dt.value, dt_lower=dt.lower,
            inverse_masses=[inverse_mass(bodies[k]).value for k in ks],
            w_start=[c.value for _, v in start for c in v], w_after=w_after, x_local=x_local,
            v_local=v_local, residual=residual, moved=moves, a_bound=a_bound, joints=rows,
        )  # fmt: skip
        try:
            frame, hull, _ = lohner.advance(frame, step)
        except lohner.LohnerError:  # A8.21: the island keeps its ranges per axis this step
            continue
        size = 2 * len(ks)
        for i, k in enumerate(ks):
            body = bodies[k]
            body.x = Vector(*(Quantity(c.value, c.dimension, hull[2 * i + a])
                              for a, c in enumerate(body.x)))  # fmt: skip
            body.v = Vector(*(Quantity(c.value, c.dimension, hull[size + 2 * i + a])
                              for a, c in enumerate(body.v)))  # fmt: skip
        nominal = [c.value for k in ks for c in bodies[k].x]
        nominal += [c.value for k in ks for c in bodies[k].v]
        radii = [c.radius for k in ks for c in bodies[k].x]
        radii += [c.radius for k in ks for c in bodies[k].v]
        frames[key] = (frame, nominal, radii)
    state.frames = frames


def _turned(state, index):
    """The last solve's turned parts and widths over this step's body indices (A8.8)."""
    if state.turned is None:
        return None
    parts, floor = state.turned
    if any(i not in index for part in parts for i, _ in part):
        return None
    return (
        [{(index[i], axis): v for (i, axis), v in part.items()} for part in parts],
        {(index[i], axis): w for (i, axis), w in floor.items() if i in index},
    )


def _keep_turned(state, members, solution):
    """The solve's turned parts and widths, by object id, for the next step (A8.8)."""
    parts = [{(members[k].id, axis): v for (k, axis), v in part.items()}
             for part in solution.turned]  # fmt: skip
    floor = {(members[k].id, axis): w for (k, axis), w in solution.floor.items()}
    state.turned = (parts, floor) if parts else None


def _applied(scene, state, index):
    """body index -> (linear, angular) impulse the step applied of the last step's constraint
    forces, removed before the warm start (A8.6)."""
    found = {}
    dt = scene.step_size
    for object_id, forces in state.forces.items():
        if object_id not in index:
            continue
        linear = angular = None
        for force, torque in forces.values():
            linear = force if linear is None else linear + force
            angular = torque if angular is None else angular + torque
        found[index[object_id]] = (linear * dt, angular * dt)
    return found


def _correct(scene, state, members, bodies, constraints):
    """Projection where the scene asks: each body moved back onto its constraints, the distance
    and the potential energy it changed declared (A8.7)."""
    if state.correction != "projection":
        return {}
    moves = project(bodies, constraints, state.slop)
    for k, (dx, dtheta) in moves.items():
        obj = members[k]
        old = obj.particle.x
        obj.particle.x = old + dx  # A8.7: moved by no law of motion, declared
        obj.particle.orientation = obj.particle.orientation + dtheta
        state.moved = state.moved + dx.magnitude()
        here, there = scene.field_potential(obj.id, old), scene.field_potential(obj.id)
        if here is not None:
            state.corrected = state.corrected + (there - here)
    return {members[k].id: move for k, move in moves.items()}


def _carry(scene, state, members, constraints, solution):
    """The memory for the next step: each persisting row's impulse, and each body's force by
    constraint, impulse over dt, which acts on it through the next step (A8.6, A8.10). A row
    whose contact began within the step took an impact, restitution included: it acts within
    its step and is carried by neither."""
    state.carried = {}
    for constraint in constraints:
        state.carried.update(constraint.impulses())
    state.forces = {}
    if not state.memory:
        return
    dt = scene.step_size
    for constraint in constraints:
        name = _name(scene, members, constraint)
        for k in constraint.joins():
            if k is None or members[k].static:
                continue
            linear = angular = None
            for row in constraint.rows():
                if not row.persistent:  # A8.6: an impact acts within its step, carried by none
                    continue
                for body, sign, rn, side in ((row.b, 1.0, row.rn_b, "b"),
                                             (row.a, -1.0, row.rn_a, "a")):  # fmt: skip
                    if body == k:  # A8.4 as bent: each body pushed along its own direction
                        part = (sign * row.impulse) * along(row, side)
                        turn = sign * rn * row.impulse
                        linear = part if linear is None else linear + part
                        angular = turn if angular is None else angular + turn
            if linear is not None:
                forces = state.forces.setdefault(members[k].id, {})
                forces[name] = ((1.0 / dt) * linear, angular / dt)  # A8.10: force = P / dt
    before, state.undone = state.undone, {}
    for k, now in solution.undone.items():  # A8.8, A8.10: what the passes left
        state.undone[members[k].id] = now
        if members[k].static or members[k].id not in state.forces:
            continue
        # A8.10: P_n = P*_n + M (e_n - e_(n-1)): the impulse also took back the error the last
        # solve left, so the force is known to the undone of this step and of the step before
        last = before.get(members[k].id, (0.0, 0.0, 0.0))
        dvx, dvy, domega = (up(a + b) for a, b in zip(now, last))
        body, forces = members[k].particle, state.forces[members[k].id]
        name = sorted(forces)[0]
        force, torque = forces[name]
        m, inertia = body.mass, body.inertia
        reach = Vector(*(m * Quantity(d, METRE / SECOND) / dt for d in (dvx, dvy)))
        turn = inertia * Quantity(domega, RADIAN_PER_SECOND) / dt
        forces[name] = (force.widened_by(reach), torque.widened_by(turn))


def _name(scene, members, constraint):
    """A constraint's name in the forces it gives: a contact by its two bodies, a joint by its
    own."""
    if isinstance(constraint, ContactConstraint):
        return f"contact of {members[constraint.a].name} and {members[constraint.b].name}"
    return f"joint {constraint.key}"


def _heat(state, solution):
    """Friction's work turned to heat, -P_t times the sliding speed's mean over the step
    (A8.17)."""
    for row in solution.rows:
        if row.kind == FRICTION and row.impulse.value != 0.0:
            mean = (row.start + row.after) * 0.5
            state.heat = state.heat - row.impulse * mean


def _log(scene, state, members, solution, before, touching):
    """The step's records: a contact island as Tier 7 logs it, each checked (A7.17); every
    island, joints included, in the constraints' log (A8.8)."""
    records = []
    for island in solution.islands:
        rows = [r for c in island["constraints"] for r in c.rows()]
        ids = [members[k].id for k in island["bodies"]]
        state.log.append(Island(
            scene.time, ids, [_row_record(scene, members, r) for r in rows], island["passes"],
            island["proven"], island["reasons"], island["fixed"],
        ))  # fmt: skip
        if not island["manifolds"]:
            continue
        record = _contact(scene, members, island, solution, before, touching, rows)
        contacts._checked(record)  # A7.17
        records.append(record)
    return records


def _row_record(scene, members, row):
    """A row as logged: its kind, bodies, point, direction, impulse and its friction's state."""
    ids = tuple(None if k is None else members[k].id for k in (row.a, row.b))
    return {
        "kind": row.kind, "ids": ids, "position": row.position, "direction": row.normal,
        "impulse": row.impulse, "force": row.impulse / scene.step_size, "residual": row.residual,
        "power": row.impulse * row.residual / scene.step_size, "state": row.state,
        "mu": row.mu, "partner": None if row.partner is None else row.partner.impulse,
        "name": row.key[0] if row.kind in ("joint", "rope") and row.key else None,
    }  # fmt: skip


class FrictionPoint(contacts.PointRecord):
    """A contact point as logged with its friction: the friction impulse along the tangent, its
    state, sticking or sliding, and its ceiling, mu P_n (A8.1, A8.2)."""

    __slots__ = ("friction", "tangent", "state", "ceiling")


def _contact(scene, members, island, solution, before, touching, rows):
    """A contact island's record, Tier 7's Contact, its laws as friction and joints allow."""
    pairs = set(island["manifolds"])
    moving = [members[k] for k in island["bodies"]]
    static_ids = sorted({members[k].id for i, j in pairs for k in (i, j) if members[k].static})
    restitutions = [
        (members[c.a].id, members[c.b].id, c.e)
        for c in island["constraints"] if isinstance(c, ContactConstraint)
    ]  # fmt: skip
    points = []
    for row in rows:
        if row.kind != NORMAL:
            continue
        point = FrictionPoint(row.position, row.normal, row.manifold.points[row.index].depth,
                              row.impulse, (members[row.a].id, members[row.b].id))  # fmt: skip
        point.friction = point.tangent = point.state = point.ceiling = None
        for other in rows:
            if other.kind == FRICTION and other.partner is row:
                point.friction, point.tangent, point.state = (
                    other.impulse,
                    other.normal,
                    other.state,
                )
                point.ceiling = other.mu * row.impulse
        points.append(point)
    velocities_before = {members[k].id: before[k] for k in island["bodies"]}
    velocities_after = {members[k].id: solution.velocities[k] for k in island["bodies"]}
    record = contacts.Contact(scene.time, moving, static_ids, restitutions, points, island,
                              velocities_before, velocities_after)  # fmt: skip
    if island["fixed"]:  # A8.18: a fixed point pushes from outside
        record.expected["momentum"] = record.expected["angular momentum"] = False
    if any(r.kind == FRICTION and r.impulse.value != 0.0 for r in rows):  # A8.17
        record.expected["energy"] = False
    return record


def _calculators(scene, state, members, bodies, solution, moved, applied):
    """Each touched body's calculator: kept at rest or sliding where the scene knows the closed
    form, else a new stretch from the velocity the solve set (A8.19)."""
    for island in solution.islands:
        lagged = any(r.kind == NORMAL and not r.persistent
                     for c in island["constraints"] for r in c.rows())  # fmt: skip
        rest = all(_still(members[k], solution.velocities[k], state.start.get(members[k].id))
                   for k in island["bodies"]) and not lagged  # fmt: skip
        for k in island["bodies"]:
            obj = members[k]
            if obj.id in moved:
                state.held.pop(obj.id, None)
                scene.begin_after_correction(obj)
                continue
            if rest and HOLDING:
                scene.hold(obj, "rest")  # A8.19: held at rest by its constraints
                state.held[obj.id] = ("rest",)
                continue
            sliding = None if lagged or not HOLDING else _sliding(scene, members, island, k,
                                                                  solution)  # fmt: skip
            if sliding is not None:
                kind, acceleration, scale = sliding
                if state.held.get(obj.id) != kind:
                    scene.hold(obj, "slide", acceleration, scale)
                    state.held[obj.id] = kind
                continue
            state.held.pop(obj.id, None)
            if lagged:  # A7.15: a fresh contact sets a velocity in an instant
                scene.begin_after_contact(obj)
            else:  # A8.19: a persistent constraint's velocity is motion
                scene.continue_after_constraint(obj, _unforeseen(bodies, solution, applied, k,
                                                                 scene.step_size))  # fmt: skip


def _released(scene, state, members, was):
    """Bodies in contact the step before and in no constraint now, while other bodies may
    still touch: their contact's force ends, and their calculators begin free flight at this
    step's boundary, from the velocity and spin they have, under the pull the phase carries
    (A8.25)."""
    for obj in members:
        state.held.pop(obj.id, None)
        if obj.id in was and not obj.static:
            state.forces.pop(obj.id, None)  # A8.25: the contact's force ends with it
            scene.continue_after_constraint(obj)


def _unforeseen(bodies, solution, applied, k, dt):
    """What the calculator's last stretch left out of the body's place (A8.19): the stretch
    held the force the step carried, F = P_(n-1) / dt, constant; the step's constraint gave the
    impulse P_n, so the force it left out averages (P_n - P_(n-1)) / dt over the step, and the
    place it misses is at most |P_n - P_(n-1)| dt / (2 m) on each axis. At the first step
    nothing is carried, and the whole impulse is left out."""
    found = solution.impulses.get(k)
    if found is None:
        return None
    given = found[0] - applied[k][0] if k in applied else found[0]
    im = inverse_mass(bodies[k])
    return Vector(*((0.5 * dt * im * Quantity(bound(c), c.dimension)) for c in given))


def _still(obj, after, start):
    """Whether a body was at rest at both ends of the step: its velocity's and spin's ranges
    hold zero, and their values lie within STILL of it (A8.19)."""
    if start is None:
        return False
    for v, omega in (start, after):
        for c in list(v) + [omega]:
            if not (c.lower <= 0.0 <= c.upper) or abs(c.value) > STILL:
                return False
    return True


def _sliding(scene, members, island, k, solution):
    """((kind), a, scale) where a body slides on one fixed face, every point sliding the same
    way, and it does not turn: its closed form, a = a_free - (a_free . n) n + mu_k (a_free . n) s,
    with n the face's outward normal and s the direction it slides (A8.19); else None."""
    if len(island["constraints"]) != 1:
        return None
    constraint = island["constraints"][0]
    if not isinstance(constraint, ContactConstraint) or constraint.friction is None:
        return None
    other = constraint.a if constraint.b == k else constraint.b
    if not members[other].static or constraint.manifold.normal_from[0] != "face":
        return None
    if constraint.manifold.normal_from[1] != (0 if other == constraint.a else 1):
        return None  # the face must be the fixed body's own
    frictions = [r for r in constraint.rows() if r.kind == FRICTION]
    if not frictions or any(r.state != SLIDES for r in frictions):
        return None
    signs = {r.start.value > 0.0 for r in frictions} | {r.after.value > 0.0 for r in frictions}
    v_after, omega = solution.velocities[k]
    if len(signs) != 1 or abs(omega.value) > STILL or any(r.after.value == 0.0 for r in frictions):
        return None
    obj = members[k]
    outward = constraint.manifold.normal if other == constraint.a else -constraint.manifold.normal
    along = frictions[0].normal if other == constraint.a else -frictions[0].normal
    toward = 1.0 if signs == {True} else -1.0
    free = scene.free_acceleration(obj)
    pressing = free.dot(outward)
    if pressing.upper >= 0.0:
        return None
    mu = constraint.friction.kinetic
    acceleration = free - pressing * outward + (toward * mu * pressing) * along
    kind = ("slide", members[other].id, constraint.manifold.normal_from, toward)
    return kind, acceleration, 1.0 + mu.upper


def withheld(scene):
    """The laws constraints can break, each with its reason (A8.17, A8.18)."""
    state = scene.constraint_state()
    if not state.engaged(scene):
        return {}
    found = {}
    if any(pair.friction.static.upper > 0.0 for pair in state.surfaces.table.values()):
        found["energy"] = "friction turns work into heat where a pair with friction slides"
    if any(j.second_id is None for j in state.joints.values()):
        reason = "a joint holds a body to a fixed point, which pushes from outside the system"
        found["momentum"] = found["angular momentum"] = reason
    if state.correction != "none" and "energy" not in found:
        found["energy"] = (
            f"a position correction, {state.correction}, moves bodies by no law of motion"
        )
    return found


def checked_solver(kind):
    """Validate that constraint solver name `kind` is in `SOLVERS` and return it."""
    if kind not in SOLVERS:
        raise ValueError(f"a solver is one of {SOLVERS}, not {kind!r}")
    return kind


__all__ = ["DIMENSIONLESS", "NEWTON", "NEWTON_METRE", "Vector", "require"]


# --- Tier 8: Coulomb's coefficients (A8.3) ------------------------------------------------


def _friction_rule_checked(value):
    if value not in RULES:
        raise ValueError(f"the rule of friction is one of {RULES}, not {value!r}")
    return value


def _friction_rule(value):
    """This universe's rule for the coefficients, in words."""
    if value == PUSHING:
        return ("a kinetic coefficient may lie below zero: sliding friction pushes along the "
                "sliding, |mu_k| N, and does positive work")  # fmt: skip
    if value == INVERTED:
        return ("a kinetic coefficient may lie above the static one: a point that breaks loose "
                "meets more friction sliding than could hold it at rest")  # fmt: skip
    return "both coefficients at least zero, the kinetic at most the static"


def _friction_withholds(scene, value):
    """Energy, where a pair's sliding friction pushes along the sliding (A8.3 bent)."""
    if value != PUSHING:
        return {}
    for first, second, pair in scene.friction_table():
        if pair.kinetic.value.upper < 0.0:
            return {"energy": f"{first} on {second} slides with mu_k = "
                              f"{pair.kinetic.value.value:g}: sliding friction pushes along the "
                              "sliding and does positive work (A8.3 bent)"}  # fmt: skip
    return {}


def _friction_admits(scene, value):
    """Every row of the scene's table holds under the new rule (A8.3)."""
    for first, second, pair in scene.friction_table():
        try:
            checked_friction(pair.static.value, pair.kinetic.value, value)  # A8.3
        except ValueError as reason:
            raise ValueError(f"{first} on {second}: {reason}; set it within first") from reason


universe.register_bend(
    "A8.3",
    "Coulomb's friction coefficients",
    tier=8,
    ours="both coefficients at least zero, the kinetic at most the static",
    parameter="the rule of friction",
    kind="choice",
    choices=RULES,
    ours_value=OURS,
    allowed=", ".join(RULES),
    meaning="Friction that pushes: a sliding point is pushed along its sliding, and a block "
    "given a shove on a flat floor speeds up, its heat below zero. Static below kinetic: a "
    "point that breaks loose meets more friction sliding than could hold it, so it stops at "
    "once, and Coulomb's law gives it no motion it can keep.",
    checked=_friction_rule_checked,
    rule=_friction_rule,
    withholds=_friction_withholds,
    admits=_friction_admits,
)
