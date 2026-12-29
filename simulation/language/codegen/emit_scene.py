"""The emit stage for the Scene's own bodies (docs/project/plans/action_language.md, section 10.5).

A program of Tiers 0 to 2 lowers to the Scene's calls (simulation.language.action.calls). Two kinds of body step
there in closed steps the stage can write out:

- a body with no mass, its acceleration given: forward Euler on its particle, x1 = x + v h, v1 = v + a h (A0.16, A1.7);
- a body with a mass that steps by its action (A10.9, `step_by_action`): Stormer-Verlet in its velocity form,
  x1 = x + h v + (h^2 / 2) a(x), v1 = v + (h / 2)(a(x) + a(x1)), with a = -grad U / m, U the planet's pull in the
  ground's coordinates (A5.27), -F . x for each given force (A2.12) and -F . (x1 - x2) for a pair (A2.15);
- the bodies with a mass in gravitation, which Tier 5's World steps together by the scene's integrator (A5.5, A5.7):
  explicit Euler, symplectic Euler or velocity Verlet, with a_i = -sum_j G m_j (x_i - x_j) / |x_i - x_j|^3 (A5.3).

The emitted step encloses the exact value of each formula; the reference's floats take the same operations in the
same order, so each one lies inside (decision E13). The truncation the reference adds to its ranges (A0.16, A5.6) moves
no midpoint and is left out of the emitted step.

Standard library, mathematics/ and the sibling modules of simulation/language.
"""

from __future__ import annotations

import math

from mathematics.analysis import symbolic as S
from simulation.language.codegen.emit_program import (
    AXIS_NAMES,
    Emitted,
    NotEmitted,
    Program,
    _dot,
    planet_potential,
)

TERMS = ("uniform field", "planet field", "given force", "pair force", "gravitation", "gravity field", "scheduled field",
         "field switch")
WORLD_TERMS = ("gravitation", "gravity field")  # the fields the emitted World holds
WORLD_METHODS = ("explicit euler", "symplectic euler", "velocity verlet")
POWER_BENDS = {"A5.3", "A1.14"}  # gravitation's power of distance, and four axes (Gauss's law, power d - 1)


def _text(value):
    return getattr(value, "text", None) or getattr(value, "word", None) or str(value)


def power_of_distance(world, made_form):
    """n in F = G m1 m2 / r^2 (REACH / r)^(n - 2): 2 in our universe, A5.3's value where bent, d - 1 in d > 3 axes."""
    if world.axes > 3:  # A1.14, A5.3: Gauss's law in d axes
        return world.axes - 1
    for call in made_form.calls:
        if call.method == "bend" and _text(call.args["assumption_id"].value) == "A5.3":
            value = call.args["value"].value
            n = getattr(value, "n", None)
            if n is None or float(n) != int(n):
                raise NotEmitted(f"a power of distance {value} (the emitted step holds a whole power)")
            return int(n)
    return 2


def _floats(value):
    """The midpoint floats of a form value: a number or a vector."""
    if hasattr(value, "components"):
        return [float(c.value) for c in value.components]
    return [float(value.value)]


def _bodies(world, made_form):
    """(name, mass float or None, place, velocity, how) of each body, checked; how is the given acceleration of a body
    with no mass, "by action", or the World's integrator."""
    gravitation = any(t.kind == "gravitation" for t in world.terms)
    if world.bends and not (gravitation and set(world.bends) <= POWER_BENDS):
        raise NotEmitted(f"an alternate universe, {', '.join(world.bends)} bent (the emitted step holds our universe's "
                         "laws, and gravitation's power of distance)")
    if world.constraints:
        raise NotEmitted(f"the constraint {world.constraints[0].kind}")
    if world.nonvariational:
        raise NotEmitted(f"the non-variational part {world.nonvariational[0].kind}")
    for term in world.terms:
        if term.kind not in TERMS:
            raise NotEmitted(f"the term {term.kind}")
        if term.kind == "field switch" and term.data["name"] != "planet":
            raise NotEmitted(f"the {term.data['name']} switched on or off")
        if term.kind == "planet field" and term.data.get("centred"):
            raise NotEmitted("a centred planet: the World steps its bodies (decision A7.1)")
    if world.axes > 3 and not gravitation:
        raise NotEmitted(f"a scene of {world.axes} axes")
    method = "explicit euler"  # the Scene's integrator until a call names one
    for call in made_form.calls:
        if call.method == "set_integrator":
            method = getattr(call.args["method"].value, "text", None) or getattr(call.args["method"].value, "word", "")
            if method not in WORLD_METHODS:
                raise NotEmitted(f"the integrator {method} named in its own row")
        elif call.method == "bend" and _text(call.args["assumption_id"].value) in POWER_BENDS:
            continue
        elif call.method in ("set_third_law", "set_frame", "bend", "set_gravity_at_light_speed"):
            raise NotEmitted(f"the call {call.method}")
        if "shape" in call.args or ("radius" in call.args and not gravitation):
            raise NotEmitted("a body with a size (it may collide, A4.4)")
    by_action = {getattr(c.args["object_id"].value, "name", None) for c in made_form.calls
                 if c.method == "step_by_action"}
    given = {t.bodies[0]: t.data["a"] for t in world.terms if t.kind == "uniform field"}
    out = []
    for p in world.particles:
        if p.held or p.place is None or p.velocity is None:
            raise NotEmitted(f"a body held by {p.held or 'nothing it can step'}")
        if p.mass is not None and p.name not in by_action:  # the World steps it (A5.7)
            if any(t.kind not in WORLD_TERMS for t in world.terms if not t.bodies or p.name in t.bodies):
                raise NotEmitted(f"{p.name}, stepped by the World, under a field or force other than gravitation and "
                                 "the uniform field")
            out.append((p.name, float(p.mass.value), _floats(p.place), _floats(p.velocity), method))
        elif p.mass is None:
            if any(t.kind == "gravity field" for t in world.terms):
                raise NotEmitted(f"{p.name}, a body with no mass beside the uniform field")
            if p.name not in given:
                raise NotEmitted(f"{p.name}, a body with no mass and no acceleration")
            out.append((p.name, None, _floats(p.place), _floats(p.velocity), _floats(given[p.name])))
        else:
            if p.name in given or any(t.kind == "scheduled field" and p.name in t.bodies for t in world.terms):
                raise NotEmitted(f"{p.name}, a body with a mass and a given acceleration")
            out.append((p.name, float(p.mass.value), _floats(p.place), _floats(p.velocity), "by action"))
    if not out:
        raise NotEmitted("no body")
    if any(t.kind == "field switch" for t in world.terms) and any(b[4] != "by action" for b in out):
        raise NotEmitted("the planet switched on or off beside a body its action does not step")
    return out


def first_step_reaching(moment, dt):
    """The count of steps after which a change at `moment` is in force: the least k with the clock's range after k
    steps, 0 s + k dt, reaching the moment's lower end, as the Scene decides it (Scene._apply_due_changes, A0.26)."""
    from mathematics.core.quantity import SECOND
    k = max(0, int(moment.lower / dt.value) - 3)
    while True:
        clock = 0.0 * SECOND + k * dt
        if clock.upper >= moment.lower:
            return k
        k += 1


def force_phases(world, made_form):
    """[(first step, {body: [(sign, force floats)]}, {body: [acceleration floats]}, planet on)]: the given forces in
    force in each phase of the run, the scheduled accelerations in force on each body with no mass, earliest moment
    first, and whether the planet pulls; a phase begins at each step where a scheduled force or acceleration begins or
    ends, or the planet is switched (A0.26, A2.12, A2.15, A5.15)."""
    dt = next(c.args["dt"].value.to_quantity() for c in made_form.calls if c.method == "set_step_size")
    changes = []  # (first step, order, body, name, sign, floats or None)
    added = []  # (first step, last step or None, moment, order, body, floats): Scene._total_acceleration's terms
    switches = []  # (first step, order, on): the planet switched on or off (A5.15)
    for order, t in enumerate(world.terms):
        if t.kind == "field switch":
            switches.append((0 if t.data["time"] is None else first_step_reaching(t.data["time"].to_quantity(), dt),
                             order, bool(t.data["on"])))
            continue
        if t.kind == "scheduled field":
            until = t.data.get("until")
            added.append((first_step_reaching(t.data["time"].to_quantity(), dt),
                          None if until is None else first_step_reaching(until.to_quantity(), dt),
                          float(t.data["time"].value), order, t.bodies[0], _floats(t.data["a"])))
            continue
        if t.kind not in ("given force", "pair force"):
            continue
        first = 0 if t.data["time"] is None else first_step_reaching(t.data["time"].to_quantity(), dt)
        value = None if t.data["force"] is None else _floats(t.data["force"])
        for i, body in enumerate(t.bodies):
            changes.append((first, order, body, _text(t.data["name"]), 1 if i == 0 else -1, value))
    starts = {0} | {c[0] for c in changes} | {c[0] for c in switches} | {c[0] for c in added} | {c[1] for c in added if c[1] is not None}
    out = []
    for start in sorted(starts):
        held = {}
        for first, _, body, name, sign, value in sorted(changes):
            if first <= start:
                held[(body, name)] = None if value is None else (sign, value)
        acting = {}
        for (body, _), f in held.items():
            if f is not None:
                acting.setdefault(body, []).append(f)
        accelerating = {}
        for first, last, _, _, body, value in sorted(added, key=lambda c: (c[2], c[3])):
            if first <= start and (last is None or start < last):
                accelerating.setdefault(body, []).append(value)
        planet = True
        for first, _, on in sorted(switches):
            if first <= start:
                planet = on
        out.append((start, acting, accelerating, planet))
    return out


def _accelerations(world, name, mass, axes, forces=(), planet_on=True):
    """a = -grad U / m of a body stepped by its action, in the variables X0.. (its place); forces: (sign, floats) of
    each given force in force on it."""
    from physics.gravitation.units import PLANETS
    x = [S.variable(f"X{a}") for a in range(axes)]
    m = S.number(mass)
    potential = S.ZERO
    planet = next((t.data["planet"].text for t in world.terms if t.kind == "planet field"), None)
    if planet is not None and planet_on:
        if axes < 2:
            raise NotEmitted("the planet's pull on a line")
        gm, radius = PLANETS[planet]
        potential = planet_potential(m, x, S.number(float(gm.value)), S.number(float(radius.value)))
    for t in world.terms:
        if t.kind == "gravity field":  # U = -m g . x (A2.14)
            potential = S.subtract(potential, S.multiply(m, _dot([S.number(c) for c in _floats(t.data["g"])], x)))
    for sign, floats in forces:  # U = -F . x (A2.12); a pair's other end feels -F (A2.15, A2.18)
        f = _dot([S.number(c) for c in floats], x)
        potential = S.subtract(potential, f) if sign > 0 else S.add(potential, f)
    return [S.divide(S.negate(S.derivative(potential, f"X{a}")), m) for a in range(axes)]


def _gravitation(world, names, axes, power=2):
    """a_i = g - sum_j G m_j (x_i - x_j) / |x_i - x_j|^3 (REACH / r)^(n - 2) of each body of the World, in the variables
    Y{k}_{axis}: G m_j the exact product of the floats, or the body's own G M where the program gives it (A5.43);
    REACH = 1 m (physics/gravitation/fields.py, A5.3)."""
    from physics.gravitation.units import G
    by_name = {p.name: p for p in world.particles}
    pulls = []
    for name in names:
        p = by_name[name]
        gm = p.data.get("gm")
        pulls.append(S.number(float(gm.value)) if gm is not None
                     else S.multiply(S.number(float(G.value)), S.number(float(p.mass.value))))
    places = [[S.variable(f"Y{k}_{a}") for a in range(axes)] for k in range(len(names))]
    field = next((_floats(t.data["g"]) for t in world.terms if t.kind == "gravity field"), [0.0] * axes)
    mutual = any(t.kind == "gravitation" for t in world.terms)
    out, sizes = [], []
    for i in range(len(names)):  # a = 0 / m + g, the uniform field's g as itself (A2.7), and the pulls
        total, size = [S.number(c) for c in field], [S.ZERO] * axes
        for j in range(len(names)) if mutual else ():
            if j != i:
                d = [S.subtract(x, y) for x, y in zip(places[i], places[j])]
                scale = S.multiply(pulls[j], S.power(_dot(d, d), (-(power + 1), 2)))
                total = [S.subtract(t, S.multiply(scale, c)) for t, c in zip(total, d)]
                size = [S.add(z, S.multiply(scale, S.sqrt(S.power(c, 2)))) for z, c in zip(size, d)]
        out.append(total)
        sizes.append(size)
    return out, sizes


def reference_rounding(count, terms):
    """gamma_K = K u / (1 - K u), u = 2^-53, for K = 64 + 2 count + terms operations in a chain: a bound on the relative
    error of the reference's float evaluation of one pull, summed over the pulls (Higham, Accuracy and Stability of
    Numerical Algorithms, 2nd ed., section 3.1, lemma 3.1), with a wide margin on K (decision E18)."""
    k = 64 + 2 * count + terms
    u = (1, 2 ** 53)
    ku = S.r_mul((k, 1), u)
    gamma = S.r_mul(ku, S.r_inv(S.r_add(S.ONE_R, S.r_neg(ku))))
    return math.nextafter(gamma[0] / gamma[1], math.inf)


def _outside(step, world, made_form, pulled, places, axes):
    """A guard on each pair of the World with a radius: |x_i - x_j|^2 - R^2 surely at least 0 at the step's end, R the
    larger radius, where the reference refuses a place inside a radius (A5.47). A failed guard ends the run."""
    radii = {}
    for call in made_form.calls:
        if call.method == "add_body" and "radius" in call.args:
            radii[getattr(call.args["name"].value, "text", None)] = float(call.args["radius"].value.value)
    for i, first in enumerate(pulled):
        for second in pulled[i + 1:]:
            r = max(radii.get(first, 0.0), radii.get(second, 0.0))
            if r == 0.0:
                continue
            d = [S.subtract(S.variable(f"P{a}"), S.variable(f"Q{a}")) for a in range(axes)]
            gap = S.subtract(_dot(d, d), S.power(S.number(r), 2))
            env = {f"P{a}": places[first][a] for a in range(axes)}
            env.update({f"Q{a}": places[second][a] for a in range(axes)})
            step.emit("guard", step.value(gap, env), f"{first} may lie inside the radius of {second} (A5.47)")


def _step(world, made_form, bodies, state, laws, pulled, method, power, pulls, sizes, h, added=None):
    """The step program of one phase: Euler, Stormer-Verlet by the action, or the World's integrator, for each body."""
    axes = world.axes
    step = Program()
    env = {s: step.input(s) for s in state}
    hr = S.from_float(h)
    full, half, square = step.const(hr), step.const(S.r_mul(hr, (1, 2))), step.const(S.r_mul(S.r_mul(hr, hr), (1, 2)))
    x = {b[0]: [env[f"{b[0]}.x.{AXIS_NAMES[i]}"] for i in range(axes)] for b in bodies}
    v = {b[0]: [env[f"{b[0]}.v.{AXIS_NAMES[i]}"] for i in range(axes)] for b in bodies}
    new_x, new_v = {}, {}
    for b, mass, _, _, how in bodies:
        if mass is None:  # forward Euler, x + v h and v + a h (A0.16)
            new_x[b] = [step.add(x[b][i], step.mul(v[b][i], full)) for i in range(axes)]
            a = [step.const(S.from_float(c)) for c in how]
            for more in (added or {}).get(b, ()):  # the given a plus each one in force, in order (A0.26)
                a = [step.add(a[i], step.const(S.from_float(more[i]))) for i in range(axes)]
            new_v[b] = [step.add(v[b][i], step.mul(a[i], full)) for i in range(axes)]
        elif how == "by action":
            law = laws[b]
            near = step.emit("k", -ACTION_ROUNDING, ACTION_ROUNDING)

            def acceleration(c, places):
                """a(X), widened by gamma |a(X)|: the reference's nested duals divide m g by m (decision E18)."""
                found = step.value(c, {f"X{i}": places[i] for i in range(axes)})
                return step.add(found, step.mul(near, found))

            a0 = [acceleration(c, x[b]) for c in law]
            new_x[b] = [step.add(step.add(x[b][i], step.mul(full, v[b][i])), step.mul(square, a0[i]))
                        for i in range(axes)]
            a1 = [acceleration(c, new_x[b]) for c in law]
            new_v[b] = [step.add(v[b][i], step.mul(half, step.add(a0[i], a1[i]))) for i in range(axes)]
    if pulled:  # the World's step (simulation/world.py, World._advance), every body at once

        gamma = reference_rounding(power + axes, len(pulled))
        allowance = step.emit("k", -gamma, gamma)

        def pull(places):
            """Each pull, widened by gamma times the sum of the sizes of its terms: the enclosure then holds the
            reference's float evaluation too (decision E18)."""
            e = {f"Y{k}_{a}": places[n][a] for k, n in enumerate(pulled) for a in range(axes)}
            return {n: [step.add(step.value(c, e), step.mul(allowance, step.value(z, e)))
                        for c, z in zip(pulls[k], sizes[k])] for k, n in enumerate(pulled)}

        a0 = pull(x)
        for n in pulled:
            if method == "explicit euler":
                new_x[n] = [step.add(x[n][i], step.mul(v[n][i], full)) for i in range(axes)]
                new_v[n] = [step.add(v[n][i], step.mul(a0[n][i], full)) for i in range(axes)]
            elif method == "symplectic euler":
                new_v[n] = [step.add(v[n][i], step.mul(a0[n][i], full)) for i in range(axes)]
                new_x[n] = [step.add(x[n][i], step.mul(new_v[n][i], full)) for i in range(axes)]
            else:
                new_x[n] = [step.add(step.add(x[n][i], step.mul(v[n][i], full)), step.mul(a0[n][i], square))
                            for i in range(axes)]
        _outside(step, world, made_form, pulled, new_x, axes)
        if method == "velocity verlet":
            a1 = pull(new_x)
            for n in pulled:
                new_v[n] = [step.add(v[n][i], step.mul(step.add(a0[n][i], a1[n][i]), half)) for i in range(axes)]
    step.outputs = [c for b in bodies for c in new_x[b[0]]] + [c for b in bodies for c in new_v[b[0]]]
    step.outputs.append(step.add(env["t"], full))
    return step


ACTION_ROUNDING = math.nextafter(64 * 2.0 ** -53 / (1 - 64 * 2.0 ** -53), math.inf)  # gamma_64 (decision E18)


def emit_scene(world, made_form, h, name):
    """The Emitted of a world of the Scene's bodies: each body's place and velocity, and t; a step program for each
    phase of its given forces."""
    axes = world.axes
    bodies = _bodies(world, made_form)
    state = [f"{b[0]}.x.{AXIS_NAMES[a]}" for b in bodies for a in range(axes)]
    state += [f"{b[0]}.v.{AXIS_NAMES[a]}" for b in bodies for a in range(axes)]
    state.append("t")
    pulled = [b[0] for b in bodies if b[4] in WORLD_METHODS]
    method = next((b[4] for b in bodies if b[4] in WORLD_METHODS), None)
    power = power_of_distance(world, made_form) if pulled else 2
    pulls, sizes = _gravitation(world, pulled, axes, power) if pulled else ([], [])
    init = Program()
    init.outputs = [init.input(s) for s in state]
    phases = []
    for first, acting, added, planet_on in force_phases(world, made_form):
        laws = {b[0]: _accelerations(world, b[0], b[1], axes, acting.get(b[0], ()), planet_on)
                for b in bodies if b[4] == "by action"}
        phases.append((first, _step(world, made_form, bodies, state, laws, pulled, method, power, pulls, sizes, h,
                                    added)))
        if first == 0:
            first_laws = laws
    step, laws = phases[0][1], first_laws
    observe = Program()
    observe.outputs = [observe.input(s) for s in state][:-1]
    start = [c for b in bodies for c in b[2]] + [c for b in bodies for c in b[3]] + [0.0]
    listing = ["state  " + ", ".join(state)]
    for b, mass, _, _, how in bodies:
        if mass is None:
            listing.append(f"{b}: no mass, a = ({', '.join(repr(c) for c in how)}) m/s^2;  x' = x + h v;  v' = v + h a")
        elif how == "by action":
            listing.append(f"{b}: m = {mass!r} kg, by its action (Stormer-Verlet);  x' = x + h v + h^2/2 a(x);  "
                           f"v' = v + h/2 (a(x) + a(x'))")
            listing += [f"  a_{AXIS_NAMES[i]} = {S.text(c)}" for i, c in enumerate(laws[b])]
        else:
            listing.append(f"{b}: m = {mass!r} kg, in gravitation, stepped by the World ({how})")
    if len(phases) > 1:
        listing.append("a given force or acceleration begins or ends, or the planet is switched: a new step program from step " +
                       ", ".join(str(first) for first, _ in phases[1:]) + " (A0.26)")
    if pulled:
        listing.append(f"a_i = -sum_(j != i) G m_j (x_i - x_j) / |x_i - x_j|^{power + 1} (REACH = 1 m);  "
                       "Y_k = the place of body k: "
                       + ", ".join(f"Y{k} = {n}" for k, n in enumerate(pulled)))
    made = Emitted(name, "scene", h, state, init, step, observe, start, state[:-1], listing=listing,
                   compare=list(range(len(state) - 1)), phases=phases)
    made.scene_bodies = [b[0] for b in bodies]
    return made
