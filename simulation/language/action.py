"""The action IR of the scene language (docs/project/plans/action_language.md, milestone A1): a world as mechanics
states it, a configuration space, an action on it and constraints, with every part that is not variational labelled.

A program lowers to one ActionWorld:

- particles: each a place in the scene's axes, its velocity and its mass (None: Tier 0's body with no mass, whose
  Lagrangian is per unit mass, L = 1/2 |v|^2 + a . x);
- anchors: fixed places the terms and constraints may name;
- terms: the potential and kinetic parts of L, each a kind (uniform field, scheduled field, planet field, potential,
  lagrangian) with its data;
- constraints: holonomic ones (a prescribed path fixes a body's place in time, leaving it no degree of freedom; a
  distance to an anchor leaves an angle), each eliminated by generalized coordinates;
- nonvariational: a rate law with no Lagrangian, an impact at a watch, a Rayleigh dissipation function, each labelled;
- apparatus: the calls that set the run up and read it (step, axes, watches, stops, model errors, clocks, bends),
  carried as they stand.

Two lowerings leave the IR. `calls` gives the Scene calls: a term the engine already steps exactly (a uniform field in
closed form, the planet's field by its own law) lowers to the engine's call with the term's data, so a Tier 0 or 1
program run through the IR is bit for bit today's run (tools/language_parity.py --action); a world written with the
action's own rows lowers to one `add_action_system` call, stepped by Tier 10's integrators. `systems` gives the
LagrangianSystem of each independent group of particles (physics.analytical.lagrangian, A10.1), whose Euler-Lagrange
equations, by nested duals, are checked against the Scene's accelerations (`equations_agree`) and read by the
principles report (simulation.language.principles).

Standard library, mathematics/, physics/ and the sibling modules of simulation/language.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace

from mathematics.quantity import DIMENSIONLESS, METRE, SECOND, Quantity
from mathematics.vector import Vector, agrees
from mathematics import numbers
from physics.analytical.coordinates import Coordinates
from physics.analytical.lagrangian import LagrangianSystem
from physics.analytical.potentials import planet_pull
from physics.gravitation.units import PLANETS
from simulation.language import form as F

AXIS_NAMES = ("x", "y", "z", "w")
# The calls of Tiers 0 and 1 and what each is in the action (section 1 of the plan).
PARTICLE_CALLS = ("add_object", "add_body", "add_rate_object", "add_path", "add_curve")
APPARATUS_CALLS = ("set_step_size", "set_axes", "carry_model_error", "watch_position", "watch_velocity",
                   "watch_meeting", "stop_when", "stop_at_time", "set_clock_register", "bend", "set_integrator")
FIELD_CALLS = ("set_planet", "schedule_acceleration")
NONVARIATIONAL_CALLS = ("rest_when",)
ACTION_TIERS = ("0", "1")  # the tiers whose programs lower through the IR in A1 (section 5)


class NotAction(Exception):
    """A program the IR does not hold yet: the reason names the call or the construct (docs/lab/language_cutover.md)."""


# ---- the IR ----------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Particle:
    """A point with a mass (or per unit mass, mass None): its place and velocity at the start (form values, a vector or
    one quantity on a line); `held` says what fixes it: "" free, "path" a prescribed path (no degree of freedom),
    "rate" a rate law (a first-order law, no Lagrangian), "rule" a constraint eliminated by coordinates."""

    name: str
    place: object
    velocity: object
    mass: object = None
    held: str = ""
    origin: int = -1  # the index of the form's call it came from; -1 for a row of the action's own


@dataclass(frozen=True)
class Anchor:
    name: str
    place: object  # F.Vector


@dataclass(frozen=True)
class Part:
    """A term of L, a constraint, a non-variational part or an apparatus call: its kind, its label, the bodies it names,
    its data by name (form values, or expression trees of the action's rows) and the call it came from."""

    kind: str
    label: str = ""
    bodies: tuple = ()
    data: dict = field(default_factory=dict)
    origin: int = -1


@dataclass(frozen=True)
class ActionWorld:
    theory: str
    axes: int
    particles: tuple = ()
    anchors: tuple = ()
    terms: tuple = ()
    constraints: tuple = ()
    nonvariational: tuple = ()
    apparatus: tuple = ()
    bends: tuple = ()  # the assumptions the program bends (an alternate universe), by id
    form: object = None  # the form the world was read from (Tiers 0 and 1), or None

    def particle(self, name):
        return next(p for p in self.particles if p.name == name)

    @property
    def free(self):
        """The particles with degrees of freedom of their own."""
        return tuple(p for p in self.particles if p.held in ("", "rule"))


# ---- from today's rows -----------------------------------------------------------------------------------------------


def _value(call, name):
    argument = call.args.get(name)
    return None if argument is None else argument.value


def _text(value):
    if isinstance(value, F.Word):
        return value.word
    return value.text if isinstance(value, F.Text) else value


def _ref_name(value):
    return value.name if isinstance(value, F.Reference) else None


def from_form(form: F.Form) -> ActionWorld:
    """The action of a Tier 0 or Tier 1 program from its form: every call is a particle, a term, a constraint, a
    non-variational part or apparatus. NotAction names the first call that is none of these."""
    if str(form.tier.needed) not in ACTION_TIERS and str(form.tier.stated) not in ACTION_TIERS:
        raise NotAction(f"tier {form.tier.stated or form.tier.needed}: A1 lowers Tiers 0 and 1 (section 5)")
    particles, terms, constraints, nonvariational, apparatus, bends = [], [], [], [], [], []
    for index, call in enumerate(form.calls):
        method = call.method
        if method in PARTICLE_CALLS:
            particle, made = _particle(call, index)
            particles.append(particle)
            terms.extend(made[0])
            constraints.extend(made[1])
            nonvariational.extend(made[2])
        elif method == "set_planet":
            planet = _text(_value(call, "planet"))
            if planet in (None, "none") or not isinstance(planet, str):
                apparatus.append(Part("setting", method, data={}, origin=index))
            else:
                terms.append(Part("planet field", f"the pull of {planet}", data={"planet": F.Text(planet)},
                                  origin=index))
        elif method == "schedule_acceleration":
            body = _ref_name(_value(call, "object_id"))
            data = {k: a.value for k, a in call.args.items() if k != "object_id"}
            terms.append(Part("scheduled field", f"a field added to {body}'s from a moment", (body,), data, index))
        elif method in NONVARIATIONAL_CALLS:
            body = _ref_name(_value(call, "object_id"))
            nonvariational.append(Part("impact", f"{body} comes to rest where its watch fires (a perfectly inelastic "
                                       "impact)", (body,), {}, index))
        elif method in APPARATUS_CALLS:
            apparatus.append(Part("apparatus", method, origin=index))
            if method == "bend":
                bends.append(_text(_value(call, "assumption")) or _text(_value(call, "rule")) or "a bend")
        else:
            raise NotAction(f"the call {method} (from `{call.word}`) has no place in the action yet")
    theory = "galilean" if bends else "newtonian"
    return ActionWorld(theory, form.axes, tuple(particles), (), tuple(terms), tuple(constraints),
                       tuple(nonvariational), tuple(apparatus), tuple(str(b) for b in bends), form)


def _particle(call, index):
    """A particle from a body's call, with the terms, constraints and non-variational parts the call carries."""
    name = _text(_value(call, "name"))
    method = call.method
    terms, constraints, nonvariational = [], [], []
    if method == "add_object":
        particle = Particle(name, _value(call, "x"), _value(call, "v"), None, "", index)
        terms.append(Part("uniform field", f"the field per unit mass on {name}", (name,), {"a": _value(call, "a")},
                          index))
    elif method == "add_body":
        particle = Particle(name, _value(call, "x"), _value(call, "v"), _value(call, "mass"), "", index)
    elif method == "add_rate_object":
        particle = Particle(name, _value(call, "x"), None, None, "rate", index)
        nonvariational.append(Part("rate law", f"{name}'s velocity is a rate times its place, v = k x: a first-order "
                                   "law with no Lagrangian", (name,), {"rate": _value(call, "rate")}, index))
    else:  # add_path, add_curve: the place is a function of the time, a holonomic constraint with no freedom left
        still = method == "add_curve"
        particle = Particle(name, None, None, None, "path", index)
        what = "a still guide curve (no rider)" if still else "a prescribed path: x = x(t) fixes every coordinate"
        constraints.append(Part("prescribed path", f"{name}: {what}", (name,), {}, index))
    return particle, (terms, constraints, nonvariational)


# ---- back to the Scene's calls ---------------------------------------------------------------------------------------


def calls(world: ActionWorld) -> tuple:
    """The Scene calls of a world read from a form, each made from the IR's part that owns it, in the form's order: a
    body's place, velocity and mass from its particle, a body's given acceleration from its uniform-field term, the
    planet from its field term, a path from its constraint; apparatus as it stands."""
    form = world.form
    if form is None:
        raise NotAction("a world of the action's own rows lowers by `lower_rows`, not from a form")
    field_of = {t.bodies[0]: t for t in world.terms if t.kind == "uniform field"}
    by_origin = {p.origin: p for p in world.particles}
    out = []
    for index, call in enumerate(form.calls):
        if index in by_origin:
            particle = by_origin[index]
            args = dict(call.args)
            for key, value in (("x", particle.place), ("v", particle.velocity), ("mass", particle.mass)):
                if key in args and value is not None:
                    args[key] = replace(args[key], value=value)
            if call.method == "add_object":
                args["a"] = replace(args["a"], value=field_of[particle.name].data["a"])
            out.append(replace(call, args=args))
        else:
            out.append(call)
    return tuple(out)


def through(form: F.Form):
    """(form, world): the form whose calls the action makes, and its world; (form, reason) where the IR does not hold
    the program yet, the form unchanged."""
    try:
        world = from_form(form)
    except NotAction as reason:
        return form, str(reason)
    return replace(form, calls=calls(world)), world


# ---- the Lagrangian of each group ------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Group:
    """Particles whose action does not separate, their LagrangianSystem and its start (q, q_dot) in quantities."""

    names: tuple
    system: object
    q: tuple
    q_dot: tuple


def _components(value, axes):
    if value is None:
        return None
    if isinstance(value, F.Vector):
        return tuple(c.to_quantity() for c in value.components)
    return (value.to_quantity(),) if axes == 1 else tuple(value.to_quantity() for _ in range(axes))


def _place_vector(q, offset, axes):
    return numbers.vector(*q[offset:offset + axes]) if axes > 1 else q[offset]


def _planet_terms(world):
    found = [t for t in world.terms if t.kind == "planet field"]
    return PLANETS[found[0].data["planet"].text] if found else None


def systems(world: ActionWorld) -> tuple:
    """The LagrangianSystem of each group of free particles of a world read from a form. Tier 0 and 1 bodies do not
    interact, so the action separates: each particle is its own group, L_k = 1/2 m |v|^2 - U_k (per unit mass where
    the body has no mass). A rate law and a path have no Lagrangian of this form and are left out (labelled)."""
    axes = world.axes
    planet = _planet_terms(world)
    groups = []
    for particle in world.free:
        q = _components(particle.place, axes)
        q_dot = _components(particle.velocity, axes)
        if q is None or q_dot is None:
            continue
        params = {"m": particle.mass.to_quantity() if particle.mass is not None else Quantity(1.0, DIMENSIONLESS),
                  "per_s2": Quantity(1.0, DIMENSIONLESS / (SECOND * SECOND))}
        uniform = next((t for t in world.terms if t.kind == "uniform field" and particle.name in t.bodies), None)
        scheduled = [t for t in world.terms if t.kind == "scheduled field" and particle.name in t.bodies]
        if uniform is not None:
            params["a"] = _vector(uniform.data["a"], axes)
        for k, term in enumerate(scheduled):
            params[f"a{k}"] = _vector(term.data["a"], axes)
            params[f"from{k}"] = term.data["time"].to_quantity()
            if isinstance(term.data.get("until"), F.QuantityValue):
                params[f"until{k}"] = term.data["until"].to_quantity()
        pulled = planet is not None and particle.mass is not None
        if pulled:
            params["gm"], params["radius"] = planet
        groups.append(Group((particle.name,), _single(particle.name, axes, params, uniform is not None,
                                                     len(scheduled), pulled), q, q_dot))
    return tuple(groups)


def _vector(value, axes):
    parts = _components(value, axes)
    return Vector(*parts) if axes > 1 else parts[0]


def _single(name, axes, params, uniform, scheduled, pulled):
    """One particle's system: q its place's components; U = -m a . x for a uniform field (per unit mass, m = 1), minus
    m a_k . x for each scheduled field while it acts, plus the planet's pull (A5.27)."""
    coordinates = Coordinates(*((f"{name}.{AXIS_NAMES[i]}", METRE) for i in range(axes)))

    def places(q, t, p):
        return [numbers.vector(*q[:axes])]

    def potential(q, t, p):
        x = _place_vector(q, 0, axes)
        total = 0.0 * (p.m * _dot(x, x) * p.per_s2)  # a zero of the kind and dimension of an energy
        if uniform:
            total = total - p.m * _dot(p.a, x)
        for k in range(scheduled):
            if _acts(t, getattr(p, f"from{k}"), getattr(p, f"until{k}", None)):
                total = total - p.m * _dot(getattr(p, f"a{k}"), x)
        if pulled:
            total = total + planet_pull(p.m, x, p.gm, p.radius)
        return total

    return LagrangianSystem(coordinates, params, potential, places=places, masses=("m",), name=name)


def _dot(a, b):
    return a.dot(b) if hasattr(a, "dot") else a * b


def _middle(x):
    """A value's middle as a float: a dual or jet by its value, a quantity by its middle."""
    while hasattr(x, "value") and not isinstance(x, (float, int)):
        x = x.value
    return float(x)


def _acts(t, start, until):
    """Whether a scheduled field acts at t (A0.26): from its moment on, until its end if it has one."""
    now = _middle(t)
    if now < _middle(start):
        return False
    return until is None or now < _middle(until)


# ---- the equations checked against the Scene ---------------------------------------------------------------------------


def equations_agree(world: ActionWorld, scene, names) -> list:
    """For each group, the Euler-Lagrange accelerations at the start (by nested duals, in the proven arithmetic) beside
    the Scene's acceleration of the body then: [(name, from the action, from the Scene, agree)]."""
    rows = []
    for group in systems(world):
        found = group.system.accelerations(list(group.q), list(group.q_dot), Quantity(0.0, SECOND))
        body = names.get(("body", group.names[0]))
        engine = scene.acceleration_now(getattr(body, "id", body))
        action = Vector(*found) if len(found) > 1 else found[0]
        rows.append((group.names[0], action, engine, bool(agrees(action, engine))))
    return rows


# ---- the IR as JSON (the form carries a world of the action's own rows as text) ---------------------------------------


def encode(world: ActionWorld) -> str:
    """The world as JSON text, every number by its three binary64 numbers (I4)."""

    def value(v):
        if isinstance(v, dict) and "tree" in v:
            return v
        return None if v is None else F.encode_value(v)

    def part(p):
        return {"kind": p.kind, "label": p.label, "bodies": list(p.bodies),
                "data": {k: value(v) for k, v in p.data.items()}}

    return json.dumps({
        "theory": world.theory, "axes": world.axes, "bends": list(world.bends),
        "particles": [{"name": p.name, "place": value(p.place), "velocity": value(p.velocity), "mass": value(p.mass),
                       "held": p.held} for p in world.particles],
        "anchors": [{"name": a.name, "place": value(a.place)} for a in world.anchors],
        "terms": [part(p) for p in world.terms], "constraints": [part(p) for p in world.constraints],
        "nonvariational": [part(p) for p in world.nonvariational],
    }, sort_keys=True)


def decode(text: str) -> ActionWorld:
    obj = json.loads(text)

    def value(v):
        if v is None or (isinstance(v, dict) and "tree" in v):
            return v
        return F.decode_value(v)

    def part(p):
        return Part(p["kind"], p["label"], tuple(p["bodies"]), {k: value(v) for k, v in p["data"].items()})

    return ActionWorld(
        obj["theory"], obj["axes"],
        tuple(Particle(p["name"], value(p["place"]), value(p["velocity"]), value(p["mass"]), p["held"])
              for p in obj["particles"]),
        tuple(Anchor(a["name"], value(a["place"])) for a in obj["anchors"]),
        tuple(part(p) for p in obj["terms"]), tuple(part(p) for p in obj["constraints"]),
        tuple(part(p) for p in obj["nonvariational"]), (), tuple(obj["bends"]))
