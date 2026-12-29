"""The action stage's output (docs/language/stages.md, stage 5): the ActionWorld of a program as terse tables.

`world.py stage action FILE` prints what the compiler made of the program before it makes the Scene's calls:

- the theory and its node of the tree (physics/theories/tree.py), with the node's action;
- the coordinates: each particle's place in the scene's axes and what holds it, then the generalized coordinates left
  after the holonomic constraints are eliminated (a rod leaves an angle);
- the Lagrangian's terms: T of each particle, each U, each term written by hand, as expressions;
- the constraints and how each is handled (eliminated by a coordinate, a prescribed path, a unilateral one with its
  impact law, a body held still);
- the non-variational parts, each labelled;
- the Euler-Lagrange equations in the generalized coordinates: written out where the terms are of a known form (a rod
  in the planet's pull gives theta'' = -(g/l) sin theta with its numbers; a particle in a uniform field gives x'' = a),
  checked against the compiler's equations at the start; else their structure M q'' = Q at the start;
- the integrator and the reason for it (A10.9);
- the subsystems (a body coarse-grained to a lumped one).

lines(world) gives the lines. Standard library, mathematics/, physics/ and the sibling modules of simulation/language.
"""

from __future__ import annotations

import math

from mathematics.core import numbers
from mathematics.core.quantity import Dimension, Quantity, SECOND
from simulation.language.lowering import action, form as F
from simulation.language.frontend import numbers as language_numbers
from simulation.language.frontend.table import columns, keys, num

GAP = "  "
SHOWN = 12  # the most coordinates the structure table shows; the rest are counted
DIGITS = 6


# ---- values and expressions ------------------------------------------------------------------------------------------


def _unit(dimension) -> str:
    if isinstance(dimension, tuple):
        length, time, mass, temperature, current = dimension
        dimension = Dimension(length, time, mass=mass, temperature=temperature, current=current)
    unit = language_numbers.coherent_unit(dimension)
    return "" if unit in ("", "1") else f" {unit}"


def value_text(value) -> str:
    """A form value as its middle and unit: `9.8 m/s^2`, `(0.6, -0.8) m`."""
    if value is None:
        return "-"
    if isinstance(value, F.Vector):
        parts = value.components
        return "(" + ", ".join(num(c.value, DIGITS) for c in parts) + ")" + _unit(parts[0].dimension)
    if isinstance(value, F.QuantityValue):
        return num(value.value, DIGITS) + _unit(value.dimension)
    if isinstance(value, Quantity):
        return num(value.value, DIGITS) + _unit(value.dimension)
    for name in ("text", "word"):
        if hasattr(value, name):
            return str(getattr(value, name))
    return str(value)


_PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2}


def expression(tree, constants=()) -> str:
    """An expression tree of the action's rows (simulation/action_world.py) as text."""
    return _expr(tree, constants, 0)


def _expr(tree, constants, outer) -> str:
    if "c" in tree:
        k = tree["c"]
        return value_text(constants[k]) if k < len(constants) else f"c{k}"
    if "place" in tree:
        return tree["place"]
    if "vel" in tree:
        return f"{tree['vel']}.v"
    if "coord" in tree:
        return tree["coord"]
    if "mom" in tree:
        return f"p({tree['mom']})"
    if "t" in tree:
        return "t"
    if "neg" in tree:
        return "-" + _expr(tree["neg"], constants, 3)
    if "pow" in tree:
        over = f"({tree['n']}/{tree['d']})" if "d" in tree else str(tree["n"])
        return f"{_expr(tree['pow'], constants, 4)}^{over}"
    if "part" in tree:
        return f"{_expr(tree['part'], constants, 4)}.{action.AXIS_NAMES[tree['i']]}"
    if "vec" in tree:
        return "(" + ", ".join(_expr(c, constants, 0) for c in tree["vec"]) + ")"
    if "op" in tree:
        rank = _PRECEDENCE[tree["op"]]
        right_rank = rank + 1 if tree["op"] in "-/" else rank
        text = f"{_expr(tree['a'], constants, rank)} {tree['op']} {_expr(tree['b'], constants, right_rank)}"
        return f"({text})" if rank < outer else text
    if "call" in tree:
        return f"{tree['call']}(" + ", ".join(_expr(a, constants, 0) for a in tree["args"]) + ")"
    return "?"


def _tree(part):
    tree = part.data.get("tree")
    return tree.get("tree") if isinstance(tree, dict) else None


# ---- the systems -----------------------------------------------------------------------------------------------------


def systems_of(world):
    """[(label, system, q, q_dot)] at the start: a world of the action's rows is one system; a world read from a form
    has a system for each group of particles whose action does not separate (action.systems)."""
    if world.form is None:
        from simulation.solvers import action_world
        try:
            system = action_world.build(action.encode(world))
        except ValueError:  # no degree of freedom (a fragment)
            return []
        q, q_dot = system.start
        return [("the world", system, list(q), list(q_dot))]
    return [(" and ".join(g.names), g.system, list(g.q), list(g.q_dot)) for g in action.systems(world)]


def _floats(xs):
    return [_middle(x) for x in xs]


def _middle(x):
    while not isinstance(x, (float, int)):
        x = x.value
    return float(x)


def _forces(system, q, q_dot, t):
    """(Q_U, Q_R) at a state, floats: -dU/dq_i and -dR/dq_dot_i (zero where the system has no Rayleigh function)."""
    p = system.p(False)
    qf, vf = _floats(q), _floats(q_dot)
    found_u, found_r = [], []
    rayleigh = getattr(system, "rayleigh", None)
    for i in range(len(qf)):
        tag = numbers.new_tag(False)
        qs = list(qf)
        qs[i] = numbers.seeded(qf[i], 1.0, tag)
        found_u.append(-_middle(numbers.slope(system.potential(qs, t, p), tag)))
        if rayleigh is None:
            found_r.append(0.0)
            continue
        tag = numbers.new_tag(False)
        vs = list(vf)
        vs[i] = numbers.seeded(vf[i], 1.0, tag)
        found_r.append(-_middle(numbers.slope(rayleigh(qf, vs, t, p), tag)))
    return found_u, found_r


# ---- the sections ----------------------------------------------------------------------------------------------------


def lines(world) -> list:
    """The action stage's output for an ActionWorld."""
    groups = systems_of(world)
    out = []
    out += _section("theory", _theory(world))
    out += _section("coordinates", _coordinates(world, groups))
    out += _section("lagrangian", _lagrangian(world))
    out += _section("constraints", _constraints(world))
    out += _section("non-variational", _nonvariational(world))
    out += _section("euler-lagrange", _equations(world, groups))
    out += _section("integrator", _integrator(world, groups))
    out += _section("subsystems", _subsystems(world))
    return out[:-1]


def _section(title, body):
    body = list(body) or ["none"]
    return [title] + [GAP + line for line in body] + [""]


def _theory(world):
    from physics.theories import tree
    node = tree.NODES.get(world.theory) or tree.NODES.get(tree.NEWTONIAN)
    pairs = [("node", f"{world.theory} ({node.name})"), ("action", node.action), ("axes", world.axes)]
    if world.bends:
        pairs.append(("bends", " ".join(world.bends)))
    return keys(pairs)


def _coordinates(world, groups):
    held = {"": "free", "rule": "by a constraint", "path": "prescribed path, 0 dof", "rate": "rate law, outside L",
            "static": "held still, 0 dof", "by": "place = r(q, t), 0 dof", "rocket": "rocket, engine",
            "spin": "orientation in SO(3)"}
    rows = []
    for p in world.particles:
        space = {1: "line", 2: "plane", 3: "space"}.get(world.axes, f"{world.axes} axes")
        if "rigid" in p.data:
            space += " + angle"
        rows.append((p.name, space, held.get(p.held, p.held), value_text(p.place), value_text(p.velocity),
                     value_text(p.mass) if p.mass is not None else "per unit mass"))
    for name, start, rate in world.coordinates:
        rows.append((name, "coordinate", "named", value_text(start), value_text(rate), "-"))
    out = columns(("name", "space", "held", "place", "velocity", "mass"), rows) if rows else ["none"]
    generalized = [n for _label, system, _q, _v in groups for n in system.coordinates.names]
    shown = " ".join(generalized[:SHOWN]) + (f" and {len(generalized) - SHOWN} more" if len(generalized) > SHOWN
                                             else "")
    out += keys([("generalized", f"{shown or '-'} ({len(generalized)} dof)")])
    return out


def _frame(world):
    """The turning frame's term of the world (decision A9.1), or None."""
    return next((t for t in world.terms if t.kind == "turning frame"), None)


def _kinetic(world):
    rows = []
    turning = _frame(world) is not None
    for p in world.particles:
        if p.held in ("path", "static", "by", "rate"):
            continue
        m = value_text(p.mass) if p.mass is not None else "1 (per unit mass)"
        if "rigid" in p.data:
            text = f"1/2 * {m} * |{p.name}.v|^2 + 1/2 * I * {p.name}.w^2"
        elif p.held == "spin":
            text = f"1/2 * Omega . I Omega ({p.name})"
        elif p.held == "rule":
            text = f"1/2 * {m} * |{p.name}.v|^2, v from the constraint's coordinate"
        elif turning:  # decision A9.1: v and r in the turning axes
            text = f"1/2 * {m} * |{p.name}.v + Omega x {p.name}|^2"
        else:
            text = f"1/2 * {m} * |{p.name}.v|^2"
        rows.append(("T", "kinetic", text))
    return rows


_TERM_TEXT = {
    "gravity field": lambda t: f"-m g . x, g = {value_text(t.data.get('g'))}",
    "scheduled field": lambda t: f"-m a . x from {value_text(t.data.get('time'))}, a = {value_text(t.data.get('a'))}",
    "gravitation": lambda t: "-sum G m_i m_j / |x_i - x_j|",
    "given torque": lambda t: f"-tau theta, tau = {value_text(t.data.get('torque'))}",
}


def _lagrangian(world):
    rows = _kinetic(world)
    for t in world.terms:
        tree = _tree(t)
        if tree is not None:
            sign = "L" if t.kind == "lagrangian" else ("H" if t.kind == "hamiltonian" else "U")
            rows.append((sign, f"{t.kind} {t.label}".strip(), expression(tree, world.constants)))
        elif t.kind == "planet field":
            planet = t.data["planet"].text
            centred = t.data.get("centred")
            rows.append(("U", f"planet field ({planet})", "-G M m / |x|" if centred else
                         "-G M m / |x - X| + G M m / R, X = (0, -R) the centre (A5.27)"))
        elif t.kind == "charge":  # decision A9.2: q enters -q phi and q A . v
            rows.append(("q", "charge", f"{t.bodies[0]}: q = {value_text(t.data.get('q'))}"))
        elif t.kind in ("uniform B", "wire", "loop", "magnet", "monopole"):  # decision A9.2: q A . v, a part of L
            rows.append(("L", t.kind, t.label))
        elif t.kind == "turning frame":  # decision A9.1: enters T directly
            rows.append(("T", "turning frame", f"{t.label}; T = 1/2 m |v + Omega x r|^2"))
        elif t.kind == "uniform field":
            rows.append(("U", "uniform field", f"-a . x per unit mass, a = {value_text(t.data.get('a'))}"))
        elif t.kind in _TERM_TEXT:
            rows.append(("U", t.kind, _TERM_TEXT[t.kind](t)))
        elif t.kind in ("given force", "pair force", "one-sided pair force"):
            rows.append(("U", t.kind, f"-F . x, F = {value_text(t.data.get('force'))} ({', '.join(t.bodies)})"))
        elif t.kind in ("spring", "contact spring", "drive"):
            rows.append(("U", t.kind, t.data.get("text", t.label)))
        else:
            rows.append(("U", t.kind, t.label))
    return columns(("part", "kind", "expression"), [(a, b, _short(c)) for a, b, c in rows])


def _short(text, width=96):
    text = str(text)
    return text if len(text) <= width else text[:width - 3] + "..."


def _constraints(world):
    rows = []
    for c in world.constraints:
        if c.kind == "rod":
            how = "eliminated: the angle " + c.label.split("the angle ")[-1] if "angle" in c.label else "eliminated"
            what = f"|{c.bodies[0]} - {c.data['anchor'].text}| = {expression(c.data['length']['tree'], world.constants)}"
            rows.append((c.kind, what, how))
        elif c.kind == "prescribed path":
            rows.append((c.kind, c.bodies[0], "x = x(t): no degree of freedom"))
        elif c.kind == "held still":
            rows.append((c.kind, c.bodies[0], "fixed place and angle (A7.8)"))
        else:
            rows.append((c.kind, ", ".join(c.bodies) or "-", _short(c.label, 72)))
    for p in world.particles:
        if p.held == "by":
            rows.append(("place =", p.name, "eliminated: the place is a function of the coordinates and t"))
    for n in world.nonvariational:
        if n.kind in ("impact law", "contact law"):
            rows.append(("unilateral", "g(q) >= 0", f"{n.kind}: Newton's restitution at the event, fitted"))
        elif n.kind in ("rope", "friction"):
            rows.append(("unilateral" if n.kind == "rope" else "set-valued", ", ".join(n.bodies) or "-",
                         _short(n.label, 72)))
    return columns(("kind", "what", "handled"), rows) if rows else ["none: every particle is free"]


def _nonvariational(world):
    rows = []
    for n in world.nonvariational:
        tree = _tree(n)
        rows.append((n.kind, expression(tree, world.constants) if tree is not None else _short(n.label, 96)))
    return columns(("kind", "what"), rows) if rows else ["none: the world is variational whole"]


# ---- the Euler-Lagrange equations ------------------------------------------------------------------------------------


def _equations(world, groups):
    out = []
    written = _written(world, groups)
    if written:
        out += columns(("equation", "with"), [(a, b) for a, b, _ in written])
        checks = [c for _, _, c in written if c]
        if checks:
            out += keys(checks)
    if not groups:
        out.append("no system: the bodies keep the engine's step (each part labelled above)")
        return out
    out += ["structure at the start, M q'' = Q_U + Q_R + (velocity terms)"]
    rows = []
    for _label, system, q, q_dot in groups:
        t = Quantity(0.0, SECOND)
        try:
            found = system.accelerations(q, q_dot, t)
            mass, _offset = system.mass_and_offset(_floats(q), 0.0)
            q_u, q_r = _forces(system, q, q_dot, 0.0)
        except (ValueError, ZeroDivisionError, ArithmeticError) as refused:
            out.append(f"{_label}: not evaluated at the start ({refused})")
            continue
        for i, name in enumerate(system.coordinates.names):
            if len(rows) >= SHOWN:
                break
            rows.append((name, num(_middle(mass[i][i]) + 0.0, DIGITS), num(q_u[i] + 0.0, DIGITS), num(q_r[i] + 0.0, DIGITS),
                         _enclosed(found[i])))
    total = sum(len(s.coordinates.names) for _l, s, _q, _v in groups)
    out += columns(("q", "M_ii", "Q_U", "Q_R", "q''"), rows)
    if total > len(rows):
        out.append(f"and {total - len(rows)} coordinates more")
    return out


def _enclosed(x) -> str:
    if isinstance(x, Quantity):
        return f"{num(x.value, DIGITS)} +- {num(x.radius, 2)}{_unit(x.dimension)}"
    return num(_middle(x), DIGITS)


def _written(world, groups):
    """[(equation, its numbers, (key, check) or None)]: the equations of a known form, written out."""
    found = []
    if world.form is None:
        found += _rod_in_planet(world, groups)
        return found
    for label, system, q, q_dot in groups:
        if len(label.split(" and ")) != 1 or "rigid" in world.particle(label).data:
            continue
        found += _single(world, world.particle(label))
    return found


def _rod_in_planet(world, groups):
    """A world of one particle on a rod in the planet's pull, no other term: theta'' = -(g/l) sin theta, g = G M /
    (R + y_A)^2 at the pivot, checked against the compiler's theta'' at the start."""
    rods = [c for c in world.constraints if c.kind == "rod"]
    planet = [t for t in world.terms if t.kind == "planet field"]
    others = [t for t in world.terms if t.kind != "planet field"]
    if len(rods) != 1 or len(planet) != 1 or others or world.nonvariational or len(world.particles) != 1 \
            or not groups:
        return []
    from physics.gravitation.units import PLANETS
    rod = rods[0]
    anchor = next(a for a in world.anchors if a.name == rod.data["anchor"].text)
    length = action_value(rod.data["length"]["tree"], world.constants)
    gm, radius = PLANETS[planet[0].data["planet"].text]
    height = anchor.place.components[1].to_quantity()
    g = gm / ((radius + height) * (radius + height))
    name = groups[0][1].coordinates.names[0]
    _label, system, q, q_dot = groups[0]
    theta = q[0]
    written = -(g / length) * Quantity.from_ends(math.sin(theta.value), math.sin(theta.lower), math.sin(theta.upper),
                                                 theta.dimension) if theta.lower == theta.upper else None
    compiled = system.accelerations(q, q_dot, Quantity(0.0, SECOND))[0]
    check = None
    if written is not None:
        gap = abs(_middle(compiled) - written.value) / max(abs(written.value), 1e-300)
        check = ("check at start", f"written {num(written.value, 8)}, compiled {num(compiled.value, 8)} 1/s^2; "
                                   f"gap {num(gap, 2)} of it: the pull changes over the swing, order 2 l/R = "
                                   f"{num(2.0 * length.value / radius.value, 2)}")
    return [(f"{name}'' = -(g/l) sin({name})",
             f"g = G M/(R + y_A)^2 = {num(g.value, 7)} m/s^2, l = {num(length.value, 6)} m, g/l = "
             f"{num(g.value / length.value, 7)} 1/s^2", check)]


def action_value(tree, constants):
    """A constant tree's value (a rod's length), a Quantity."""
    if "c" in tree:
        return constants[tree["c"]].to_quantity()
    raise ValueError("a rod's length is a constant")


def _single(world, particle):
    """One particle of a form's world, its terms of a known form summed: m x'' = the forces."""
    parts, numbers_ = [], []
    name = particle.name
    for t in world.terms:
        if t.bodies and name not in t.bodies:
            continue
        if t.kind == "uniform field":
            parts.append("a")
            numbers_.append(f"a = {value_text(t.data.get('a'))}")
        elif t.kind == "gravity field":
            parts.append("m g")
            numbers_.append(f"g = {value_text(t.data.get('g'))}")
        elif t.kind == "planet field":
            if t.data.get("centred"):
                parts.append("-G M m x/|x|^3")
            else:
                parts.append("-G M m (x - X)/|x - X|^3")
                numbers_.append("X = (0, -R)")
        elif t.kind == "given force":
            parts.append("F")
            numbers_.append(f"F = {value_text(t.data.get('force'))}")
        elif t.kind == "out of a field":
            continue
        else:
            return []
    if not parts:
        return []
    left = f"{name}.x''" if particle.mass is None else f"m {name}.x''"
    if particle.mass is not None:
        numbers_.insert(0, f"m = {value_text(particle.mass)}")
    return [(f"{left} = " + " + ".join(parts), ", ".join(numbers_), None)]


# ---- the integrator and the subsystems -------------------------------------------------------------------------------


WHY = {"stormer-verlet": "H = T(p) + U(q) with M constant: variational (Marsden and West 2001), A10.9",
       "implicit-midpoint": "M depends on q: variational, A10.8",
       "rk4": "a Rayleigh force or a negative mass, which a variational step cannot take, A10.10"}


def _integrator(world, groups):
    if world.form is None:
        if not groups:
            return keys([("method", "none: no degree of freedom")])
        from simulation.mechanics import lagrangian_systems
        system = groups[0][1]
        method = getattr(system, "method", None) or lagrangian_systems.default_method(system)
        pairs = [("method", method), ("why", WHY.get(method, "-"))]
        if getattr(system, "coulomb", False):
            pairs.append(("events", "Coulomb's R is of degree one: stepped event-driven, stick and slip (A19.10)"))
        return keys(pairs)
    from simulation.language.analysis import principles
    method, ids = principles.integrator(world, [(g[0], g[1], []) for g in groups], None)
    head, _, why = method.partition(", ")
    return keys([("method", head), ("why", why or "-"), ("ids", " ".join(ids) or "-")])


def _subsystems(world):
    rows = [(p.label, p.data["grain"].text, value_text(p.data.get("capacity")), value_text(p.data.get("temperature")))
            for p in world.subsystems]
    return columns(("name", "grain", "capacity", "temperature"), rows) if rows else ["none"]
