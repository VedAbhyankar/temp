"""What the sandbox shows of an optical table, as plain data: its elements, each ray's path
with its optical length and its front, and the closed forms each element answers to.

Every angle is read in degrees, every length in metres. The closed forms are the engine's:
the critical and Brewster angles (A11.57), a drop's bows (A11.73), a prism's least deviation,
a lens's focal length by the lensmaker's formula (A11.72), and the road's strata (A11.61).
"""

import math

from mathematics.core.quantity import METRE, IndeterminateError, Quantity
from mathematics.geometry.vector import Vector2
from physics.electromagnetism.optics import deviation, fresnel, paraxial, rays
from mathematics.special import trigonometric as functions
from simulation.mixins.optics import LIGHT_SPEED, SODIUM_D, least_time_crossing

DEGREE = 180.0 / math.pi


def _fact(label, q, unit="", scale=1.0):
    return {"label": label, "value": q.value * scale, "radius": q.radius * abs(scale),
            "unit": unit}  # fmt: skip


def _degrees(label, angle):
    return _fact(label, angle, "°", DEGREE)


def _wavelengths(table):
    found = sorted({w.value for ray in table.rays.values() for w in ray["wavelengths"]})
    return [Quantity(w, METRE) for w in found] or [SODIUM_D]


def _relative(table, element, wavelength):
    inside = rays.index_at(table.index_of(element.medium, False), wavelength)
    outside = rays.index_at(table.index_of(table.ambient, False), wavelength)
    return inside / outside


def element_facts(table, element):
    """The closed forms an element answers to, at each wavelength its table's rays carry."""
    facts = []
    if element.kind in ("mirror", "screen"):
        return facts
    for w in _wavelengths(table):
        nm = f"{w.value * 1e9:.1f} nm"
        n = _relative(table, element, w)
        facts.append(_fact(f"n against the {table.ambient.name}, {nm}", n))
        if n.lower > 1.0:
            facts.append(_degrees(f"critical angle inside, {nm}",
                                  fresnel.critical_angle(n, Quantity(1.0))))  # fmt: skip
        if n.lower > 0.0:
            facts.append(_degrees(f"Brewster's angle, {nm}", fresnel.brewster_angle(1.0, n)))
        facts.extend(_shape_facts(element, n, nm))
    return facts


def _shape_facts(element, n, nm):
    d = element.details
    if element.kind == "drop" and n.lower > 1.0:
        return [_degrees(f"primary bow, {nm}", deviation.bow_radius(n, 1)),
                _degrees(f"secondary bow, {nm}", deviation.bow_radius(n, 2))]  # fmt: skip
    if element.kind == "prism" and n.lower > 1.0:
        return [_degrees(f"least deviation, {nm}", deviation.prism_least_deviation(n, d["apex"]))]
    if element.kind == "lens":
        f = paraxial.lensmaker(n, d["first radius"], -1.0 * d["second radius"], d["thickness"])
        return [_fact(f"focal length (lensmaker), {nm}", f, "m")]
    return []


def front(path, elapsed):
    """The point a path's light has reached after `elapsed`: where its optical length sum(n L)
    reaches c t (A11.77); None once it has run its whole path."""
    reach = (LIGHT_SPEED * elapsed).value
    done = 0.0
    for (a, b), n in zip(zip(path.points, path.points[1:]), path.indices):
        piece = (b - a).magnitude().value * abs(n.value)
        if done + piece >= reach:
            share = (reach - done) / piece if piece > 0.0 else 0.0
            return [a[k].value + share * (b[k].value - a[k].value) for k in range(a.axes)]
        done += piece
    return None


def path_row(table, path, wavelength, elapsed):
    """Plain-data dictionary of a traced optical ray or wave path at `elapsed` time (s) for views and reports."""
    row = {
        "wavelength": wavelength.value,
        "points": [[c.value for c in p] for p in path.points],
        "events": list(path.events),
        "power": path.power.value,
    }
    if isinstance(path, rays.Path):
        heading = path.direction
        row["optical length"] = path.optical_length.value
        row["travel time"] = (path.optical_length / LIGHT_SPEED).value
        row["front"] = front(path, elapsed)
        row["heading"] = math.atan2(heading[1].value, heading[0].value) * DEGREE
        row["pieces"] = [
            math.atan2(b[1].value - a[1].value, b[0].value - a[0].value) * DEGREE
            for a, b in zip(path.points, path.points[1:])
        ]
        focusing = any(e.kind == "lens" for e in table.elements.values())
        if table.axes == 2 and (focusing or "negative index" in table.what_ifs):
            row["axis crossing"] = _crossing(path)
    else:
        row["lowest"] = min(p[1] for p in row["points"])
        row["heading"] = path.angles[-1].value * DEGREE
    return row


def _crossing(path):
    """Where a path's last piece crosses the x axis, or None for one parallel to it."""
    try:
        zero = Quantity(0.0, METRE)
        found = rays.axis_crossing(path, Vector2(zero, zero), Vector2(Quantity(1.0), Quantity(0.0)))
    except IndeterminateError:  # A11.59: a ray along the axis never crosses it
        return None
    return found.value


def table_row(scene, name):
    """An optical table now, as plain data (A11.77 to A11.80)."""
    table = scene.optical_table(name)
    elapsed = table.elapsed()
    row = {
        "name": name,
        "kind": table.kind,
        "axes": table.axes,
        "ambient": table.ambient.name,
        "what ifs": sorted(table.what_ifs),
        "elapsed": elapsed.value,
        "elements": [],
        "rays": [],
        "road": None,
        "fermat": [fermat_row(r, name) for name, r in table.fermat.items()],
    }
    paths = table.paths()
    for element in table.elements.values():
        index = element.medium.at(SODIUM_D)
        row["elements"].append({
            "name": element.name, "kind": element.kind, "medium": element.medium.name,
            "centre": [c.value for c in element.centre],
            "provenance": element.medium.provenance, "index": index.value,
            "outline": element.outline, "facts": element_facts(table, element),
        })  # fmt: skip
    for ray_name, traced in paths.items():
        rows = [path_row(table, p, w, elapsed) for w, found in traced for p in found]
        start = table.rays[ray_name]["start"]
        row["rays"].append({"name": ray_name, "start": [c.value for c in start], "paths": rows})
    if table.road is not None:
        row["road"] = _road(table.road)
    return row


def fermat_row(record, name):
    """A path of least time across a boundary as plain data: its corners, the boundary, the
    straight line for comparison, and the figures Snell's law and Fermat's principle give
    (A11.86)."""
    start, end, point = record["start"], record["end"], record["point"]
    along = (1.0 / record["along"].magnitude()) * record["along"]
    speed1, speed2 = record["speeds"]
    cross, least = least_time_crossing(record)
    first, second = cross - start, end - cross
    sin1 = (first.dot(along) / first.magnitude())
    sin2 = (second.dot(along) / second.magnitude())
    side = Vector2(-along[1], along[0])
    d1, d2 = (start - point).dot(side), (end - point).dot(side)
    straight = start + (d1 / (d1 - d2)) * (end - start)
    slower = (straight - start).magnitude() / speed1 + (end - straight).magnitude() / speed2
    reach = max((start - point).magnitude(), (end - point).magnitude())
    return {
        "name": name,
        "start": [c.value for c in start],
        "end": [c.value for c in end],
        "crossing": [c.value for c in cross],
        "straight": [c.value for c in straight],
        "boundary": [[c.value for c in point - reach * along],
                     [c.value for c in point + reach * along]],
        "facts": [
            _fact("time of the path of least time", least, "s"),
            _fact("time of the straight line", slower, "s"),
            _fact("time the straight line loses", slower - least, "s"),
            _fact("sin(theta1), the angle to the normal on the first side", abs(sin1)),
            _fact("sin(theta2), on the second side", abs(sin2)),
            _fact("sin(theta1) / sin(theta2)", abs(sin1) / abs(sin2)),
            _fact("first speed over second speed", speed1 / speed2),
        ],
    }  # fmt: skip


def _road(road):
    ground, top = road.indices[0], road.indices[-1]
    rise = (top - ground) / road.thickness
    return {
        "name": road.name,
        "celsius": [road.celsius[0], road.celsius[-1]],
        "thickness": road.thickness.value,
        "length": road.length.value,
        "facts": [
            _fact("n at the road, 589.3 nm", ground),
            _fact("n above the layer, 589.3 nm", top),
            _fact("rise of n across the layer", top - ground),
            _fact("radius of a grazing ray, n / (dn/dy)", top / rise, "m"),
            _degrees("steepest ray turned back, acos(n_road / n_top)",
                     functions.acos(ground / top)),
        ],
    }  # fmt: skip


def report_lines(scene, name):
    """The table in words, the lines tools/run_preset.py prints."""
    row = table_row(scene, name)
    flags = f", what ifs: {', '.join(row['what ifs'])}" if row["what ifs"] else ""
    lines = [f"  {name}: an optical table of {row['axes']} axes in {row['ambient']}{flags}"]
    for element in row["elements"]:
        lines.append(f"    {element['kind']} {element['name']}: {element['medium']} "
                     f"({element['provenance']}), n = {element['index']:.7g} at 589.3 nm")  # fmt: skip
        lines.extend(f"      {_fact_text(f)}" for f in element["facts"])
    for found in row["fermat"]:
        lines.append(f"    path of least time {found['name']}: crosses at "
                     f"({found['crossing'][0]:.6g}, {found['crossing'][1]:.6g}) m")  # fmt: skip
        lines.extend(f"      {_fact_text(f)}" for f in found["facts"])
    if row["road"]:
        road = row["road"]
        lines.append(f"    road {road['name']}: {road['celsius'][0]:g} °C at the road, "
                     f"{road['celsius'][1]:g} °C from {road['thickness']:g} m up")  # fmt: skip
        lines.extend(f"      {_fact_text(f)}" for f in road["facts"])
    for ray in row["rays"]:
        for p in ray["paths"]:
            lines.append(f"    ray {ray['name']}, {p['wavelength'] * 1e9:.1f} nm: "
                         f"{'; '.join(_grouped(p['events']))}; power {p['power']:.4g}")  # fmt: skip
            end = ", ".join(f"{c:.6g}" for c in p["points"][-1])
            extra = [f"ends at ({end}) m", f"heading {p['heading']:.4f}°"]
            if len(p.get("pieces", ())) > 1:
                extra.append("pieces at " + ", ".join(f"{a:.4f}°" for a in p["pieces"][:6]))
            if "travel time" in p:
                extra.append(f"optical length {p['optical length']:.7g} m, "
                             f"{p['travel time'] * 1e9:.5g} ns")  # fmt: skip
            if p.get("front") is not None:
                extra.append("front at (" + ", ".join(f"{c:.5g}" for c in p["front"]) + ") m")
            if p.get("axis crossing") is not None:
                extra.append(f"crosses the axis at x = {p['axis crossing']:.6g} m")
            if "lowest" in p:
                extra.append(f"lowest {p['lowest']:.5g} m")
            lines.append("      " + ", ".join(extra))
    return lines


def _grouped(events):
    """Repeated events in a row as one, with their count: "total reflection at Rod x 7"."""
    found = []
    for event in events:
        if found and found[-1][0] == event:
            found[-1][1] += 1
        else:
            found.append([event, 1])
    return [e if k == 1 else f"{e} x {k}" for e, k in found]


def _fact_text(f):
    unit = f" {f['unit']}" if f["unit"] and f["unit"] != "°" else f["unit"]
    return f"{f['label']}: {f['value']:.7g}{unit} ± {f['radius']:.1g}"
