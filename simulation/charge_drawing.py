"""What the sandbox draws of a scene's charges and currents: the sources and charged bodies as
marks, the lines of E and of B, equipotentials, and the sense of B across a flat scene (A11.16).

Everything here is drawing, traced from nominal samples of the scene's own fields
(scene.electric_field_at, scene.magnetic_field_at, scene.electric_potential_at) by fixed steps:
the midpoint rule along a line, marching squares across phi. No physics is computed or claimed
of a line or a contour (A11.16); the numbers a person reads are the field layers' and the
charges' (simulation.charge_readings). The viz package reads this module through
simulation.readings and draws what it returns.
"""

import math
import time
from itertools import zip_longest

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier11a_charge import electrostatics, magnetic
from simulation import charge_readings
from simulation.charges import Monopole

LINES = 12  # the lines of a field drawn from each source in a plane, at most
LINES_IN_SPACE = 6  # and in space
BUDGET = 3.0  # seconds a layer's lines may take: fewer lines, none the shorter
CELLS = 24  # the cells a side the equipotentials are traced on
LEVELS = 9  # the equipotentials drawn
MARKS = 9  # the marks a side that show B across a flat scene
SPAN = 4.0  # a line runs this many half-widths, at most
FIRST_RING = 0.04  # the seeds of a charge's lines lie this many half-widths from it


def _floats(vector):
    return [c.value for c in vector]


def _number(value):
    return value.value if isinstance(value, Quantity) else float(value)


def source_rows(scene):
    """Every source of E or B, and each charged body, as plain data for drawing: {"kind",
    "name", "x" (the place), and what the kind has: "q", "current", "end", "radius", "axis",
    "moment", "field", "strength"}. A uniform field has no place."""
    rows = []
    for name, (family, source) in scene.sources().items():
        row = {"name": name, "family": family}
        if isinstance(source, electrostatics.PointCharge):
            row |= {"kind": "point charge", "x": _floats(source.at), "q": source.charge.value}
        elif isinstance(source, electrostatics.Shell):
            row |= {"kind": "shell", "x": _floats(source.centre),
                    "radius": source.radius.value, "q": source.charge.value}  # fmt: skip
        elif isinstance(source, electrostatics.UniformElectricField):
            row |= {"kind": "uniform E", "field": _floats(source.field)}
        elif isinstance(source, magnetic.WireSegment):
            row |= {"kind": "wire", "x": _floats(source.start), "end": _floats(source.end),
                    "current": source.current.value, "radius": source.radius.value}  # fmt: skip
        elif isinstance(source, magnetic.Loop):
            axis = _floats(source.axis) if hasattr(source, "axis") else None
            row |= {"kind": "loop", "x": _floats(source.centre), "radius": source.radius.value,
                    "current": source.current.value, "axis": axis}  # fmt: skip
        elif isinstance(source, magnetic.PointDipole):
            moment = source.moment
            row |= {"kind": "magnet", "x": _floats(source.at),
                    "moment": _floats(moment) if isinstance(moment, Vector) else _number(moment)}  # fmt: skip
        elif isinstance(source, Monopole):
            row |= {"kind": "monopole", "x": _floats(source.at), "strength": source.strength.value}
        elif isinstance(source, magnetic.UniformMagneticField):
            field = source.field
            row |= {"kind": "uniform B",
                    "field": _floats(field) if isinstance(field, Vector) else _number(field)}  # fmt: skip
        else:
            continue
        rows.append(row)
    for object_id, charge in scene.charges().items():
        body = scene.get_object(object_id)
        rows.append({"kind": "charge", "name": body.name, "family": "electric",
                     "x": _floats(body.particle.x), "q": charge.value})  # fmt: skip
    return rows


def _anchors(scene, rows):
    """The places that say where the interesting part of the scene lies: every body and every
    finite source, and the point of each wire nearest the rest."""
    points = [_floats(o.particle.x) for o in scene.objects()]
    wires = []
    for row in rows:
        if row["kind"] == "wire":
            wires.append(row)
        elif "x" in row:
            reach = row.get("radius", 0.0) if row["kind"] in ("loop", "shell") else 0.0
            x = row["x"]
            points.append(x)
            for k in range(len(x)):
                for sign in (-1.0, 1.0):
                    points.append(x[:k] + [x[k] + sign * reach] + x[k + 1 :])
    for wire in wires:
        a, b = wire["x"], wire["end"]
        if points:
            mean = [compensated_sum(p[k] for p in points) / len(points) for k in range(len(a))]
            span = [e - s for s, e in zip(a, b)]
            size2 = compensated_sum(c * c for c in span)
            t = compensated_sum((m - s) * c for m, s, c in zip(mean, a, span)) / size2
            t = min(1.0, max(0.0, t))
            points.append([s + t * c for s, c in zip(a, span)])
        else:
            half = min(0.5 * math.dist(a, b), 1.0)
            middle = [0.5 * (s + e) for s, e in zip(a, b)]
            unit = [(e - s) / math.dist(a, b) for s, e in zip(a, b)]
            points += [[m + sign * half * u for m, u in zip(middle, unit)] for sign in (-1, 1)]
    return points


def region(scene, rows=None, half=None, centre=None):
    """(low, high, half): the box the drawing covers, by default the anchors' box with half
    as much again each side (at least a millimetre); in space the contours lie in the plane
    through its middle."""
    rows = source_rows(scene) if rows is None else rows
    points = _anchors(scene, rows) or [[0.0] * scene.axes]
    low = [min(p[k] for p in points) for k in range(scene.axes)]
    high = [max(p[k] for p in points) for k in range(scene.axes)]
    middle = [0.5 * (a + b) for a, b in zip(low, high)] if centre is None else list(centre)
    if half is None:
        half = max(0.75 * max(b - a for a, b in zip(low, high)), 1e-3)  # A11.16: drawing only
    return [m - half for m in middle], [m + half for m in middle], half


def _seeds_around(x, radius, axes, count, phase=0.0):
    """Points on a circle (a plane) or a sphere (space) of `radius` about x."""
    if axes == 2:
        return [
            [x[0] + radius * math.cos(phase + 2.0 * math.pi * k / count),
             x[1] + radius * math.sin(phase + 2.0 * math.pi * k / count)]  # fmt: skip
            for k in range(count)
        ]
    golden = math.pi * (3.0 - math.sqrt(5.0))
    found = []
    for k in range(count):
        z = 1.0 - 2.0 * (k + 0.5) / count
        ring = math.sqrt(max(0.0, 1.0 - z * z))
        found.append([x[0] + radius * ring * math.cos(golden * k),
                      x[1] + radius * ring * math.sin(golden * k), x[2] + radius * z])  # fmt: skip
    return found


def _trace(scene, kind, seed, step, low, high, both=False, sign=1.0, stops=()):
    """One line of E or B through `seed`, by `step` along the field (against it if `sign` is
    -1), and also the other way if `both`: it ends where the field is undefined, outside twice
    the box, near a stop, or back at the start. The nominal points as lists."""
    box_low = [a - 0.5 * (b - a) - step for a, b in zip(low, high)]
    box_high = [b + 0.5 * (b - a) + step for a, b in zip(low, high)]
    most = int(SPAN * half_of(low, high) / step) + 2
    pieces = []
    for way in (sign, -sign) if both else (sign,):
        points, here = [list(seed)], list(seed)
        for n in range(most):
            first = charge_readings._direction(scene, kind, here)
            if first is None:
                break
            middle = [h + 0.5 * way * step * d for h, d in zip(here, first)]
            slope = charge_readings._direction(scene, kind, middle)
            if slope is None:
                break
            here = [h + way * step * d for h, d in zip(here, slope)]
            if any(not (a <= h <= b) for h, a, b in zip(here, box_low, box_high)):
                break
            points.append(here)
            if any(math.dist(here, s) < step for s in stops):
                break
            if n > 8 and math.dist(here, seed) < 0.9 * step:  # a line of B that closes
                break
        pieces.append(points)
    if both:  # from where the field comes to where it goes
        return pieces[1][:0:-1] + pieces[0]
    return pieces[0][::-1] if sign < 0 else pieces[0]  # always along the field


def _run(scene, groups, low, high, budget, stops=()):
    """The lines of each group of jobs (kind, seed, step, how), the groups taken in turn one job
    at a time so that every source has lines early, until `budget` seconds are spent. Returns
    (the lines of more than two points, whether every job ran)."""
    ordered = [job for turn in zip_longest(*groups) for job in turn if job is not None]
    deadline, found = time.monotonic() + budget, []
    for kind, seed, step, how in ordered:
        if time.monotonic() > deadline:
            return [line for line in found if len(line) > 2], False
        found.append(_trace(scene, kind, seed, step, low, high, stops=stops, **how))
    return [line for line in found if len(line) > 2], True


def _lines_of_e(scene, rows, low, high, half, lines, budget):
    stops = [r["x"] for r in rows if r["kind"] in ("charge", "point charge")]
    kinds = ("charge", "point charge", "shell")
    positive = [r for r in rows if r["kind"] in kinds and r["q"] > 0]
    sources = positive or [r for r in rows if r["kind"] in kinds]
    sign = 1.0 if positive else -1.0  # from the pluses; with none, backward from the minuses
    step, groups = half / 32.0, []
    for row in sources:
        ring = FIRST_RING * half + (row["radius"] if row["kind"] == "shell" else 0.0)
        groups.append([("E", seed, step, {"sign": sign})
                       for seed in _seeds_around(row["x"], ring, scene.axes, lines)])  # fmt: skip
    for row in rows:
        if row["kind"] == "uniform E":  # parallel lines across the box, drawn both ways
            groups.append(_uniform_jobs(scene, "E", row["field"], low, high, half, lines, step))
    return _run(scene, groups, low, high, budget, stops)


def half_of(low, high):
    return 0.5 * max(b - a for a, b in zip(low, high)) or 1.0


def _uniform_jobs(scene, kind, field, low, high, half, lines, step):
    """Straight lines of a uniform field across the box, seeded on the line through the middle
    at right angles to the field in the plane of the view, each drawn both ways."""
    if not isinstance(field, list):
        return []
    size = math.sqrt(compensated_sum(c * c for c in field))
    if size == 0.0:
        return []
    middle = [0.5 * (a + b) for a, b in zip(low, high)]
    across = [-field[1] / size, field[0] / size] + [0.0] * (scene.axes - 2)
    jobs = []
    for k in range(lines):
        offset = (k + 0.5) / lines * 2.0 * half - half
        seed = [m + offset * c for m, c in zip(middle, across)]
        jobs.append((kind, seed, step, {"both": True}))
    return jobs


def _lines_of_b(scene, rows, low, high, half, lines, budget):
    """The lines of B in space, closing round wires, through loops and magnets, and out of
    poles; a flat scene's B is a number across the plane and is shown by marks instead."""
    if scene.axes != 3:
        return [], True
    step, groups = half / 32.0, []
    for row in rows:
        jobs = []
        if row["kind"] == "wire":
            a, b = row["x"], row["end"]
            span = [e - s for s, e in zip(a, b)]
            length = math.sqrt(compensated_sum(c * c for c in span))
            unit = [c / length for c in span]
            mean = [0.5 * (l + h) for l, h in zip(low, high)]
            t = compensated_sum((m - s) * u for m, s, u in zip(mean, a, unit))
            near = [s + t * u for s, u in zip(a, unit)]  # the foot of the middle on the wire
            helper = [1.0, 0.0, 0.0] if abs(unit[0]) < 0.9 else [0.0, 1.0, 0.0]
            side = _unit(_cross(unit, helper))
            other = _cross(unit, side)
            for radius in (0.3 * half, 0.6 * half, 0.9 * half):
                for direction in (side, other, [-c for c in side], [-c for c in other]):
                    seed = [n + radius * d for n, d in zip(near, direction)]
                    jobs.append(("B", seed, radius / 24.0, {}))  # 150 steps round a circle
        elif row["kind"] in ("loop", "magnet"):
            axis = row["axis"] if row["kind"] == "loop" else _unit(row["moment"])
            helper = [1.0, 0.0, 0.0] if abs(axis[0]) < 0.9 else [0.0, 1.0, 0.0]
            side = _unit(_cross(axis, helper))
            size = row.get("radius", 0.2 * half)
            for radius in (0.4, 0.8, 1.4, 2.2):
                seed = [x + radius * size * s for x, s in zip(row["x"], side)]
                jobs.append(("B", seed, step * 0.5, {"both": True}))
        elif row["kind"] == "monopole":
            ring = FIRST_RING * half
            jobs = [("B", seed, step, {}) for seed in _seeds_around(row["x"], ring, 3, lines)]
        elif row["kind"] == "uniform B":
            jobs = _uniform_jobs(scene, "B", row["field"], low, high, half, 5, step)
        groups.append(jobs)
    return _run(scene, [g for g in groups if g], low, high, budget)


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _unit(v):
    size = math.sqrt(compensated_sum(c * c for c in v))
    return [c / size for c in v]


def _levels(scene, low, high, cells, count):
    """`count` evenly spaced values of phi between the 5th and 95th percentile of its samples
    over the box (its middle plane in space), or none where phi is flat or undefined."""
    samples = []
    height = [0.5 * (low[2] + high[2])] if scene.axes == 3 else []
    for j in range(cells + 1):
        for i in range(cells + 1):
            point = [low[0] + (high[0] - low[0]) * i / cells,
                     low[1] + (high[1] - low[1]) * j / cells] + height  # fmt: skip
            at = charge_readings._place(point, scene.axes)
            try:
                samples.append(scene.electric_potential_at(at).value)
            except charge_readings.UNDEFINED:
                pass
    samples.sort()
    if len(samples) < 8:
        return []
    least, most = samples[len(samples) // 20], samples[-1 - len(samples) // 20]
    if most - least <= 0.0:
        return []
    return [least + (most - least) * (k + 0.5) / count for k in range(count)]


def _marks(scene, low, high, count):
    """B across a flat scene, sampled on a grid: (x, y, B_z), the nominal values."""
    found = []
    for j in range(count):
        for i in range(count):
            point = [low[0] + (high[0] - low[0]) * (i + 0.5) / count,
                     low[1] + (high[1] - low[1]) * (j + 0.5) / count]  # fmt: skip
            try:
                field = scene.magnetic_field_at(charge_readings._place(point, 2))
            except charge_readings.UNDEFINED:
                continue
            found.append((point[0], point[1], _number(field)))
    return found


def drawing(scene, layers=("E lines", "equipotentials", "B lines"), half=None, centre=None,
            lines=None, cells=CELLS, budget=BUDGET):  # fmt: skip
    """The sources and charges as marks, and the layers asked for, over a box (A11.16):

    {"axes", "low", "high" (the box), "half", "sources" (as source_rows), "E lines", "B lines"
    (lists of points), "equipotentials" ((level, p, q); in space in the plane through the box's
    middle), "levels", "B marks" ((x, y, B_z) across a flat scene), "complete" (whether each
    layer's lines all ran within `budget` seconds)}. A layer not asked for is empty. `lines`
    seeds a source's lines: 12 in a plane, 6 in space.
    """
    rows = source_rows(scene)
    low, high, half = region(scene, rows, half, centre)  # A11.16: drawing, nominal
    lines = lines or (LINES if scene.axes == 2 else LINES_IN_SPACE)
    found = {"axes": scene.axes, "low": low, "high": high, "half": half, "sources": rows,
             "E lines": [], "B lines": [], "equipotentials": [], "levels": [], "B marks": [],
             "complete": {}}  # fmt: skip
    electric = any(r["family"] == "electric" for r in rows)
    magnetic_ = any(r["family"] == "magnetic" for r in rows)
    if "E lines" in layers and electric:
        found["E lines"], found["complete"]["E lines"] = _lines_of_e(
            scene, rows, low, high, half, lines, budget
        )
    if "equipotentials" in layers and electric:
        found["levels"] = _levels(scene, low, high, cells, LEVELS)
        plane_low, plane_high = list(low), list(high)
        if scene.axes == 3:  # the contours lie in the plane through the box's middle
            plane_low[2] = plane_high[2] = 0.5 * (low[2] + high[2])
        found["equipotentials"] = charge_readings.equipotentials(
            scene, (charge_readings._place(plane_low, scene.axes),
                    charge_readings._place(plane_high, scene.axes)), cells, found["levels"]
        )  # fmt: skip
    if "B lines" in layers and magnetic_:
        if scene.axes == 3:
            found["B lines"], found["complete"]["B lines"] = _lines_of_b(
                scene, rows, low, high, half, lines, budget
            )
        else:
            found["B marks"] = _marks(scene, low, high, MARKS)
    return found
