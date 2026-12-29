"""Readings of a wire and its test charge, in the lab and in the frame moving with the charge's start velocity.

frame_check works the force on the test charge at the start in both frames from every charge's own field, with
proven ranges (physics/relativity/special/wire.py), and sets the closed forms of the infinite wire beside them;
copper_wire works the same closed forms for a real copper wire from the conduction-electron count of
simulation/datasets/conduction.py; table prints the rows in the principles report's form.

The pictures (lab_picture, rest_picture, field_lines) are binary64 estimates for drawing, labelled so: places of
the charges at a time of either frame, the charge's path, and field lines traced through the summed field.
"""

import math

from mathematics.core.quantity import Quantity
from physics.electromagnetism.charge.units import ELEMENTARY_CHARGE, ELECTRON_MASS
from physics.relativity.special import wire as relativity_wire
from simulation.mechanics.charged_wire import K

LIGHT = 299792458.0  # m/s, exact (SI 2019)


def _parts(scene, wire, test):
    space = scene.moving_fields
    return space.wires[wire], space.test_charges[test], space.speed


def frame_check(scene, wire, test):
    """The force on the test charge at its start, from the wire's charges, in the lab and in the frame moving at the
    charge's start speed V along x: each a sum of the charges' own fields with proven ranges, plain SI quantities.
    Returns a dict: c, V, gamma, the start's distance r from the axis, the lattice's force in each frame (x, y), the
    ratio F'_y / (gamma F_y), the closed forms of the infinite wire, the spacings and the net charge per metre."""
    w, charge, c = _parts(scene, wire, test)
    place, velocity = charge.start
    V = velocity[0]
    charges = w.charges()
    lab = relativity_wire.force_from(charges, charge.charge, place, velocity, c)
    t_rest, place_rest = relativity_wire.event_seen(0.0, place, V, c)
    seen = relativity_wire.charges_seen(charges, t_rest, V, c)
    rest = relativity_wire.force_from(seen, charge.charge, place_rest, (0.0, 0.0, 0.0), c)
    g = relativity_wire.gamma(V, c)
    lam = Quantity(w.line_density)
    r = Quantity(math.hypot(place[1] - w.centre[1], place[2] - w.centre[2]))
    electron_spacing = w.spacing / w.around
    return {
        "c": Quantity(c), "V": Quantity(V), "gamma": g, "r": r, "charges": len(charges),
        "lab": lab, "rest": rest, "ratio": rest[1] / (g * lab[1]), "along": rest[0] - lab[0],
        "closed_lab": relativity_wire.line_force_lab(charge.charge, lam, V, r, c),
        "closed_rest": relativity_wire.line_force_rest(charge.charge, lam, V, r, c),
        "ion_spacing": (Quantity(w.spacing), Quantity(w.spacing) / g),
        "electron_spacing": (Quantity(electron_spacing), Quantity(electron_spacing) * g),
        "contraction": relativity_wire.contraction(V, c),
        "lambda": lam, "net_lambda": relativity_wire.net_line_density(lam, V, c),
    }  # fmt: skip


def copper_wire(current=10.0, area=1e-6, r=1e-2):
    """A copper wire of `area` (m^2) carrying `current` (A), and an electron moving beside it at the electrons' drift
    speed at `r` (m) from its axis, in our universe: the drift V = I / (n e A) from Ashcroft and Mermin's n, the
    contraction 1 - 1/gamma, the charge per metre of each species, the net charge per metre the moving electron sees,
    and the force in each frame (closed forms, physics/relativity/special/wire.py)."""
    from simulation.datasets.conduction import CONDUCTION

    n = CONDUCTION["copper, conduction electrons per cubic metre"].range
    e = ELEMENTARY_CHARGE.value
    lam = n * Quantity(e * area)  # n e A in C/m: n carries its unit, e A is plain SI
    lam = Quantity(lam.value, radius=lam.radius)  # as a plain SI quantity, as wire.py takes it
    V = Quantity(current) / lam
    q = -e
    return {
        "n": n, "area": Quantity(area), "current": Quantity(current), "V": V, "r": Quantity(r),
        "lambda": lam, "contraction": relativity_wire.contraction(V, LIGHT),
        "net_lambda": relativity_wire.net_line_density(lam, V, LIGHT),
        "lab": relativity_wire.line_force_lab(q, lam, V, r, LIGHT),
        "rest": relativity_wire.line_force_rest(q, lam, V, r, LIGHT),
        "gamma_minus_one": relativity_wire.contraction(V, LIGHT) * relativity_wire.gamma(V, LIGHT),
        "electron_mass": ELECTRON_MASS.value,
    }  # fmt: skip


def span(q, digits=6):
    """A range as 'value ± radius' with the radius to two figures."""
    if q.radius == 0.0:
        return f"{q.value:.{digits}g}"
    return f"{q.value:.{digits}g} ± {q.radius:.2g}"


def table(check, copper=None, title="Two frames, one force"):
    """The frame check's rows as the principles report prints its sections: a title, then indented aligned columns."""
    rows = [
        ("quantity", "lab frame", "charge's frame", "note"),
        ("speed of light c", span(check["c"]) + " m/s", span(check["c"]) + " m/s", "one c in both frames (A13.1)"),
        ("drift V, gamma", f"{span(check['V'])} m/s", f"gamma = {span(check['gamma'], 9)}",
         "the charge's frame moves at V"),
        ("ion spacing", f"{span(check['ion_spacing'][0])} m", f"{span(check['ion_spacing'][1])} m",
         "ions move at -V there: a / gamma"),
        ("electron spacing", f"{span(check['electron_spacing'][0])} m", f"{span(check['electron_spacing'][1])} m",
         "electrons at rest there: gamma b"),
        ("net charge per metre", "0 C/m", f"{span(check['net_lambda'])} C/m",
         "lambda gamma beta^2, no cancellation"),
        ("contraction 1 - 1/gamma", "-", span(check["contraction"]), "of each moving spacing"),
        (f"F_y, sum of {check['charges']} fields", f"{span(check['lab'][1])} N", f"{span(check['rest'][1])} N",
         "lab: magnetic; charge's frame: electric" if abs(check["lab"][1].value / check["closed_lab"].value - 1.0) < 0.2
         else "dominated by the lattice's granularity"),
        ("F_y, infinite wire", f"{span(check['closed_lab'])} N", f"{span(check['closed_rest'])} N",
         "2 k q lambda V^2/(c^2 r); 2 k q lambda'/r"),
        ("F'_y / (gamma F_y)", "-", span(check["ratio"], 12), "1 within the range: F' = gamma F"),
        ("F_x, sum", f"{span(check['lab'][0])} N", f"{span(check['rest'][0])} N", "along the wire: F'_x = F_x"),
    ]  # fmt: skip
    if copper is not None:
        rows += [
            ("copper wire, I / A", f"{span(copper['current'])} A / {span(copper['area'])} m^2", "-",
             "n = 8.47e28 per m^3 (Ashcroft and Mermin, Table 1.1)"),
            ("copper: drift V", f"{span(copper['V'], 4)} m/s", "-", "V = I / (n e A)"),
            ("copper: contraction", "-", span(copper["contraction"], 4), "1 - 1/gamma, of each moving spacing"),
            ("copper: charge per metre", f"{span(copper['lambda'], 4)} C/m", f"net {span(copper['net_lambda'], 4)} C/m",
             "each species; net in the moving frame"),
            ("copper: F on an electron at 1 cm", f"{span(copper['lab'], 4)} N", f"{span(copper['rest'], 4)} N",
             "magnetic; electric"),
        ]  # fmt: skip
    widths = [max(len(row[i]) for row in rows) for i in range(4)]
    lines = [title]
    for row in rows:
        lines.append("  " + "  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip())
    return "\n".join(lines)


# --- pictures: binary64 estimates for drawing ---------------------------------------------------------------------


def _gamma(V, c):
    return 1.0 / math.sqrt((1.0 - V / c) * (1.0 + V / c))


def lab_picture(scene, wire, test, t):
    """The lab at time t: the ions, the electrons, the charge's place and its path so far (floats, m)."""
    w, charge, _ = _parts(scene, wire, test)
    return {"ions": w.ions, "electrons": w.electrons_at(t), "charge": _path_at(charge.history, t),
            "trail": [h[1] for h in charge.history if h[0] <= t] + [_path_at(charge.history, t)]}  # fmt: skip


def _path_at(history, t):
    if not history:
        return (0.0, 0.0, 0.0)
    if t <= history[0][0]:
        return history[0][1]
    for (t0, x0, *_), (t1, x1, *_) in zip(history, history[1:]):
        if t0 <= t <= t1:
            s = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
            return tuple(a + s * (b - a) for a, b in zip(x0, x1))
    return history[-1][1]


def rest_history(scene, wire, test):
    """The charge's path seen from its rest frame at the start: the frame moving at its start velocity V along x,
    its origin the start event (t = 0, x0), so that t' = gamma (t - V (x - x0) / c^2), x' = x0 + gamma (x - x0 - V t).
    Returns ([(t', place')], V, gamma)."""
    w, charge, c = _parts(scene, wire, test)
    V, x0 = charge.start[1][0], charge.start[0][0]
    g = _gamma(V, c)
    return [(g * (t - V * (x[0] - x0) / (c * c)), (x0 + g * (x[0] - x0 - V * t), x[1], x[2]))
            for t, x, *_ in charge.history], V, g


def rest_picture(scene, wire, test, t_rest, boosted=None):
    """The charge's rest frame at the start (rest_history) at its time t': each charge's worldline boosted
    (physics/relativity/special/wire.py, worldline_seen, about the start event), so the ions move at -V with their
    spacing a / gamma and the electrons stand with theirs gamma b; the charge's place and path (floats, m)."""
    w, charge, c = _parts(scene, wire, test)
    path, V, g = boosted or rest_history(scene, wire, test)
    x0 = charge.start[0][0]
    ions = [(x0 + (x - x0) / g - V * t_rest, y, z) for x, y, z in w.ions]
    lean = 1.0 - w.drift * V / (c * c)
    u = (w.drift - V) / lean
    electrons = [(x0 + (x - x0) / (g * lean) + u * t_rest, y, z) for x, y, z in w.electrons0]
    events = [(tp, xp) for tp, xp in path]
    here = _path_at([(tp, xp) for tp, xp in events], t_rest)
    return {"ions": ions, "electrons": electrons, "charge": here,
            "trail": [xp for tp, xp in events if tp <= t_rest] + [here], "range": (events[0][0], events[-1][0])}  # fmt: skip


def _field(charges, x, c):
    """(E, B) at x of charges [(q, place now, u along x)], floats: Heaviside's field and B = u x̂ × E / c^2."""
    ex = ey = ez = bx = by = bz = 0.0
    for q, (cx, cy, cz), u in charges:
        dx, dy, dz = x[0] - cx, x[1] - cy, x[2] - cz
        squash = 1.0 - (u / c) ** 2
        q2 = dx * dx + squash * (dy * dy + dz * dz)
        s = K * q * squash / (q2 * math.sqrt(q2))
        ex, ey, ez = ex + s * dx, ey + s * dy, ez + s * dz
        k = u / (c * c)
        by, bz = by - k * s * dz, bz + k * s * dy
    return (ex, ey, ez), (bx, by, bz)


def _near(charges, x0, reach):
    return [ch for ch in charges if abs(ch[1][0] - x0) < reach]


def field_lines(scene, wire, test, frame, xs, radii, angles=8, points=48, reach=60):
    """Field lines for drawing: in the lab, the lines of B round the wire, traced from (x, r, 0) for each x and r; in
    the charge's frame, the lines of E out of the wire, traced from radius radii[0] at `angles` angles for each x.
    Charges within `reach` spacings of the seed are summed (the rest add a share below r / reach). Each line is a
    list of places (m). Floats: a picture."""
    w, charge, c = _parts(scene, wire, test)
    V = charge.start[1][0]
    if frame == "lab":
        charges = w.charges()
    else:
        g = _gamma(V, c)
        x0 = charge.start[0][0]
        charges = []
        for q, (x, y, z), u in w.charges():
            lean = 1.0 - u * V / (c * c)
            charges.append((q, (x0 + (x - x0) / (g * lean), y, z), (u - V) / lean))
    lines = []
    for x0 in xs:
        near = _near(charges, x0, reach * w.spacing)
        if frame == "lab":
            for r in radii:
                lines.append(_trace(near, (x0, r, 0.0), c, "B", 2.0 * math.pi * r / points, points + 1))
        else:
            for k in range(angles):
                a = 2.0 * math.pi * (k + 0.5 * (len(lines) % 2)) / angles
                start = (x0, radii[0] * math.cos(a), radii[0] * math.sin(a))
                lines.append(_trace(near, start, c, "E", (radii[1] - radii[0]) / points, points + 1))
    return lines


def _trace(charges, start, c, kind, h, count):
    """A line of E or B from `start`, `count` places `h` apart, by the midpoint rule on the field's direction."""

    def direction(x):
        E, B = _field(charges, x, c)
        f = B if kind == "B" else E
        n = math.sqrt(f[0] ** 2 + f[1] ** 2 + f[2] ** 2) or 1.0
        return (f[0] / n, f[1] / n, f[2] / n)

    line, x = [start], start
    sign = 1.0
    if kind == "E":  # outward from the wire, whatever the sign of its net charge
        d = direction(x)
        sign = 1.0 if d[1] * x[1] + d[2] * x[2] >= 0.0 else -1.0
    for _ in range(count - 1):
        d = direction(x)
        mid = tuple(a + 0.5 * h * sign * b for a, b in zip(x, d))
        d = direction(mid)
        x = tuple(a + h * sign * b for a, b in zip(x, d))
        line.append(x)
    return line


# --- the quotes a caption takes (simulation/language/lowering/film.py, READINGS) -------------------------------------------


def frame_speed(scene, frame):
    """The velocity along x of a shot's frame: 0 for the lab, a test charge's start velocity for its rest frame."""
    if frame is None or frame.get("kind") == "lab":
        return 0.0
    return scene.moving_fields.test_charges[frame["of"]].start[1][0]


def quote(scene, name, reading, frame, at_lab_time, checks):
    """A caption's quote `{name.reading}` in a shot's frame: (value, unit), the value a float (an estimate of the
    run) or a Quantity (a proven range). `at_lab_time` is the lab time of the event the shot shows; `checks` holds
    frame_check of each test charge by name. A name or a reading the scene has not is refused with a KeyError."""
    space = scene.moving_fields
    c = space.speed
    if name in space.test_charges:
        charge = space.test_charges[name]
        check = checks[name]
        if reading == "F":
            best = min(charge.history, key=lambda h: abs(h[0] - at_lab_time))
            return best[3][1], "N"
        if reading == "r":
            place = _path_at(charge.history, at_lab_time)
            wire = next(iter(space.wires.values()))
            return math.hypot(place[1] - wire.centre[1], place[2] - wire.centre[2]), "m"
        found = {"F_lab": (check["lab"][1], "N"), "F_rest": (check["rest"][1], "N"), "ratio": (check["ratio"], ""),
                 "gamma": (check["gamma"], "")}  # fmt: skip
        if reading in found:
            return found[reading]
    elif name in space.wires:
        wire = space.wires[name]
        V = frame_speed(scene, frame)
        if reading == "net":
            return (Quantity(0.0) if V == 0.0 else relativity_wire.net_line_density(wire.line_density, V, c)), "C/m"
        if reading == "contraction":
            return relativity_wire.contraction(wire.drift, c), ""
        if reading in ("ion_spacing", "electron_spacing"):
            u, spacing = (0.0, wire.spacing) if reading == "ion_spacing" else (wire.drift, wire.spacing / wire.around)
            lean = 1.0 - u * V / (c * c)
            moving = (u - V) / lean
            return spacing * _gamma(u, c) / _gamma(moving, c), "m"
    raise KeyError(f"the scene has no quote {{{name}.{reading}}}")
