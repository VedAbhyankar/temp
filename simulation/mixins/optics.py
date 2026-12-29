"""Optical tables in the Scene: glass, water and mirrors set out in air, and rays traced
through them by Tier 11d's engine.

A table is a system the Scene holds by name (simulation.mixins.systems). Its elements are shapes of
a medium: a slab, a prism, a drop, a lens, a mirror, a screen, or a layer of air over a hot
road. Its rays leave their sources at time zero; each is traced through the elements by
Snell's law and Fresnel's weights (A11.59), and its front stands where its optical length
reaches c t (A11.77). Media come from the datasets with their ranges, or are typed and
labelled "chosen" (A11.78). Elements may not overlap (A11.79).

Derivation: docs/notes/tier_notes/tier11d.md, "Where rays come from".
"""

import math

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    decimal,
    require,
    sqrt,
)
from mathematics.geometry.vector import Vector2
from mathematics.special import trigonometric as functions
from physics.electromagnetism.optics import graded, rays
from physics.electromagnetism.optics.indices import Dispersion
from simulation.datasets import optics as data

LIGHT_SPEED = decimal("299792458", METRE / SECOND)  # exact, by the SI's definition of the metre
SODIUM_D = decimal("589.3e-9", METRE)  # the wavelength a medium's index is read at
MEDIA = ("vacuum", "air", "water", "N-BK7", "MgF2")
WHAT_IFS = ("negative index", "colourless")


class Medium:
    """A medium's name, its index (a number or a function of the vacuum wavelength) and its
    provenance: "dataset" or "chosen" (A11.78). `traced` is the index rays are traced with: a
    formula's own value, its stated accuracy left to the closed forms read beside the rays."""

    def __init__(self, name, index, provenance):
        self.name, self.index, self.provenance = name, index, provenance
        self.traced = index
        if isinstance(index, Dispersion) and index.spread:  # A11.78: accuracy in the readings
            self.traced = Dispersion(index.name, index.formula, index.shortest, index.longest)

    def at(self, wavelength):
        return rays.index_at(self.index, wavelength)


def medium(spec):
    """A medium from a name in MEDIA or a typed index, a Quantity, labelled chosen (A11.78)."""
    if isinstance(spec, Medium):
        return spec
    if isinstance(spec, Quantity):
        require(spec, DIMENSIONLESS, "an index")
        return Medium(f"chosen, n = {spec.value:g}", spec, "chosen")
    makers = {"vacuum": lambda: 1.0, "air": data.air, "water": data.water, "N-BK7": data.n_bk7,
              "MgF2": data.mgf2}
    if spec not in makers:  # A11.78: a medium is a dataset's, or typed and labelled chosen
        raise ValueError(f"a medium is one of {MEDIA} or a typed index, not {spec!r} (A11.78)")
    return Medium(spec, makers[spec](), "dataset")


class Element:
    """A shape of one medium on a table: its kind, its surfaces for the tracer, its outline
    for the view, and the circle that holds it, for the overlap check (A11.79)."""

    def __init__(self, name, kind, medium_, centre, reach, build):
        self.name, self.kind, self.medium = name, kind, medium_
        self.centre, self.reach, self.build = centre, reach, build
        self.surfaces, self.outline, self.details = [], [], {}


class OpticalTable:
    """Elements in an ambient medium and rays from sources, on the scene's clock (A11.77)."""

    kind = "optical table"

    def __init__(self, name, axes, ambient, size):
        self.name, self.axes, self.ambient, self.size = name, axes, ambient, size
        self.elements, self.rays, self.what_ifs = {}, {}, set()
        self.road = None  # a layer of air over a hot road, traced by strata (A11.80)
        self.fermat = {}  # paths of least time across a boundary, by name (A11.86)
        self.origin, self.now, self._paths = 0.0, 0.0, None

    def begin(self, time):
        self.origin = self.now = time.value

    def reset(self):
        self.now = self.origin

    def advance_to(self, time):
        """A11.77: the paths stand; the fronts move with the clock."""
        self.now = time.value

    def elapsed(self):
        return Quantity(max(0.0, self.now - self.origin), SECOND)

    def changed(self):
        self._paths = None

    def index_of(self, medium_, traced=True):
        """A medium's index as the table uses it, for tracing or with its stated accuracy;
        held at the sodium line when the colourless what-if is on (A11.78)."""
        index = medium_.traced if traced else medium_.index
        if "colourless" in self.what_ifs and callable(index):
            return index(SODIUM_D)
        return index

    def surfaces(self):
        found = []
        for element in self.elements.values():
            found.extend(element.build(self, element))
        return found

    def paths(self):
        """Every ray's traced paths, wavelength by wavelength: {ray: [(wavelength, [Path])]}."""
        if self._paths is None:
            surfaces = self.surfaces()
            self._paths = {
                name: [(w, self._trace(ray, w, surfaces)) for w in ray["wavelengths"]]
                for name, ray in self.rays.items()
            }
        return self._paths

    def _trace(self, ray, wavelength, surfaces):
        if self.road is not None:
            return [self.road.trace(ray)]
        ambient = self.index_of(self.ambient)
        found = []
        for start in ray["starts"]:
            found += rays.trace(start, ray["direction"], surfaces, ambient, wavelength,
                                split=ray["split"])  # fmt: skip
        for path in found:
            if path.events[-1] == "escaped":
                _run_out(path, self.size)
        return found


def _run_out(path, size):
    """An escaped path carried on to the table's edge, a circle of `size` about the origin, so
    that it is drawn and timed across the table."""
    p, d = path.points[-1], path.direction
    b, q = -p.dot(d), p.dot(p) - size * size
    if q.upper >= 0.0:
        return
    t = b + sqrt(b * b - q)
    path.points.append(p + t * d)
    path.optical_length = path.optical_length + path.indices[-1] * t


class HotRoad:
    """Air over a road, its temperature linear in height from the road to the top of the
    layer, uniform above; each stratum's index by the Edlen equation at its mean temperature,
    dry, at 101 325 Pa (A11.80). The equation's error is common to the layers: it scales every
    difference of index by at most 7e-4 of itself, declared in the readings."""

    def __init__(self, road_celsius, air_celsius, thickness, top, length, layers):
        self.length, self.thickness, self.top = length, thickness, top
        self.celsius = []
        heights, indices = [], []
        for k in range(layers + 1):
            share = k / layers
            t = road_celsius + (air_celsius - road_celsius) * share
            heights.append(thickness * share)
            # A11.80: the equation's 1.9e-7 is common to every layer, a share of 7e-4 of the
            # refractivity; the strata take its value, and the share is declared in the readings
            indices.append(data.air(_celsius_text(t)).formula(SODIUM_D))
            self.celsius.append(t)
        heights.append(top)
        indices.append(indices[-1])
        self.strata = graded.layered_air(heights, indices)
        self.indices = indices

    def trace(self, ray):
        start = ray["starts"][0]
        angle = functions.atan2(ray["direction"][1], ray["direction"][0])
        points, ending = graded.trace_strata(self.strata, start[1], angle, self.length)
        return RoadPath(start[0], points, ending)


class RoadPath:
    """A ray through the road's air: its corners (x, y, angle) and how it ended (A11.61)."""

    def __init__(self, x0, points, ending):
        self.points = [Vector2(x0 + x, y) for x, y, _ in points]
        self.angles = [a for _, _, a in points]
        self.events = [ending]
        self.power, self.optical_length = Quantity(1.0), None


def _celsius_text(t):
    return f"{t:.6f}"


def _circle(centre, radius, count=48):
    """A circle's outline for the view: drawing, no physics."""
    x, y, r, turn = centre[0].value, centre[1].value, radius.value, 2.0 * math.pi / count
    return [(x + r * math.cos(k * turn), y + r * math.sin(k * turn)) for k in range(count + 1)]


def _plane(points):
    return [(p[0].value, p[1].value) for p in points]


def _flats(points, front, back, name, negative, kind="refract"):
    """Flat surfaces round a closed polygon given anticlockwise: each normal points out."""
    found = []
    for a, b in zip(points, points[1:] + points[:1]):
        edge = b - a
        size = edge.magnitude()
        normal = Vector2(edge[1] / size, -(edge[0] / size))
        middle = a + 0.5 * edge
        reach = 0.5 * edge.magnitude()
        found.append(rays.Surface(rays.Flat(middle, normal, reach), front, back, kind, name,
                                  negative))  # fmt: skip
    return found


class OpticsMixin:
    """The Scene's calls for optical tables."""

    def add_optical_table(self, name, axes=2, ambient="air", size=None):
        """A table of `axes` axes in an ambient medium, its light leaving now (A11.77); its
        edge a circle of `size` about the origin, 1 m unless given."""
        if axes not in (2, 3):  # A11.59: rays are traced in a plane or in space
            raise ValueError(f"an optical table has 2 or 3 axes, not {axes!r}")
        size = Quantity(1.0, METRE) if size is None else require(size, METRE, "a table's size")
        if self.axes < axes and not self._objects:  # decision A10.5: a scene of a table alone takes its axes
            self.set_axes(axes)
        return self.add_system(OpticalTable(name, axes, medium(ambient), size))

    def optical_table(self, name):
        table = self.system(name)
        if table.kind != "optical table":
            raise ValueError(f"{name!r} is a {table.kind}; these calls take an optical table")
        return table

    def set_optics_what_if(self, table, what, on=True):
        """Bend a law on this table, flagged in its readings: "negative index" lets a typed
        index below zero stand (A11.71); "colourless" holds every index at 589.3 nm (A11.78)."""
        table = self.optical_table(table)
        if what not in WHAT_IFS:  # A11.78
            raise ValueError(f"a what-if is one of {WHAT_IFS}, not {what!r}")
        (table.what_ifs.add if on else table.what_ifs.discard)(what)
        table.changed()

    # --- elements ------------------------------------------------------------------------

    def _place(self, table, element):
        """A11.79: an element's circle may not meet another's: the media would be ambiguous."""
        if element.name in table.elements:
            raise ValueError(f"the table already holds an element named {element.name!r}")
        for other in table.elements.values():
            gap = (element.centre - other.centre).magnitude() - element.reach - other.reach
            if gap.upper <= 0.0:  # A11.79: elements may not overlap
                raise ValueError(f"{element.name} would overlap {other.name} (A11.79)")
        table.elements[element.name] = element
        table.changed()
        return element

    def add_slab(self, table, name, centre, width, height, medium_="N-BK7"):
        """A rectangle of a medium, `width` along x and `height` along y, in a plane."""
        table = self.optical_table(table)
        half = Vector2(0.5 * width, 0.5 * height)
        element = Element(name, "slab", medium(medium_), centre, half.magnitude(), _slab)
        element.details = {"width": width, "height": height}
        return self._place(table, element)

    def add_prism(self, table, name, centre, side, apex, medium_="N-BK7"):
        """An isosceles prism, its base centred on `centre` along x, its two equal sides of
        length `side` meeting at the apex angle `apex` above it."""
        table = self.optical_table(table)
        element = Element(name, "prism", medium(medium_), centre, side, _prism)
        element.details = {"side": side, "apex": apex}
        return self._place(table, element)

    def add_drop(self, table, name, centre, radius, medium_="water"):
        """A round drop: a circle in a plane, a sphere in space."""
        table = self.optical_table(table)
        element = Element(name, "drop", medium(medium_), centre, radius, _drop)
        element.details = {"radius": radius}
        return self._place(table, element)

    def add_lens(self, table, name, centre, first_radius, second_radius, thickness, aperture,
                 medium_="N-BK7"):  # fmt: skip
        """A biconvex lens on an axis along x through `centre`: faces of radii R1 and R2, a
        thickness on the axis and an aperture, the half-height of its faces."""
        table = self.optical_table(table)
        reach = Vector2(0.5 * thickness, aperture).magnitude()
        element = Element(name, "lens", medium(medium_), centre, reach, _lens)
        element.details = {"first radius": first_radius, "second radius": second_radius,
                           "thickness": thickness, "aperture": aperture}  # fmt: skip
        return self._place(table, element)

    def add_mirror(self, table, name, centre, normal, reach, radius=None):
        """A mirror: flat, a segment of half-length `reach` facing `normal`; or curved, a cap
        of `radius` whose centre of curvature lies along `normal` from `centre`."""
        table = self.optical_table(table)
        element = Element(name, "mirror", table.ambient, centre, reach, _mirror)
        element.details = {"normal": normal, "reach": reach, "radius": radius}
        return self._place(table, element)

    def add_screen(self, table, name, centre, normal, reach):
        """A screen that stops every ray it meets, a segment of half-length `reach`."""
        table = self.optical_table(table)
        element = Element(name, "screen", table.ambient, centre, reach, _screen)
        element.details = {"normal": normal, "reach": reach}
        return self._place(table, element)

    def add_hot_road(self, table, name, road_celsius, air_celsius, thickness, top, length,
                     layers=8):  # fmt: skip
        """Air over a road of `length`: road_celsius at the road, air_celsius from `thickness`
        up to `top` (A11.80). Rays on this table are traced through its strata (A11.61)."""
        table = self.optical_table(table)
        if table.elements or table.axes != 2:  # A11.80: the road's air is the table's medium
            raise ValueError("a hot road takes a table of two axes with no other elements")
        if not 1 <= layers <= 64:  # A11.80
            raise ValueError(f"the road's air has 1 to 64 layers, not {layers}")
        road, air = (require(t, DIMENSIONLESS, "a temperature in °C").value
                     for t in (road_celsius, air_celsius))  # fmt: skip
        table.road = HotRoad(road, air, thickness, top, length, layers)
        table.road.name = name
        table.changed()
        return table.road

    def add_fermat_path(self, table, name, start, end, point, along, first_speed,
                        second_speed):  # fmt: skip
        """The path of least time from `start` to `end` across the straight boundary through
        `point` along `along`, travelled at `first_speed` on start's side and `second_speed`
        on end's (A11.86). The speeds are typed, labelled chosen: a lifeguard's on sand and in
        water. The path bends at the boundary by Snell's law, with the speeds for the indices."""
        found = self.optical_table(table)
        if name in found.fermat:
            raise ValueError(f"the table already holds a path named {name!r}")
        for speed in (first_speed, second_speed):
            require(speed, METRE / SECOND, "a speed")
            if speed.lower <= 0.0:  # A11.86: a path is travelled at a surely positive speed
                raise ValueError(f"a speed must be surely positive, not {speed!r} (A11.86)")
        record = {"start": start, "end": end, "point": point, "along": along,
                  "speeds": (first_speed, second_speed)}  # fmt: skip
        least_time_crossing(record)  # A11.86: the ends lie on opposite sides of the boundary
        found.fermat[name] = record
        found.changed()
        return record

    def move_fermat_point(self, table, name, which, at):
        """Move a Fermat path's "start" or "end" to `at` (A11.86 checked again)."""
        found = self.optical_table(table)
        record = found.fermat[name]
        if which not in ("start", "end"):  # A11.86: a path has two ends
            raise ValueError(f"a path has a start and an end, not {which!r}")
        old, record[which] = record[which], at
        try:
            least_time_crossing(record)
        except Exception:
            record[which] = old
            raise
        found.changed()

    def move_element(self, table, name, centre):
        """Move an element to a new centre (A11.79 checked again)."""
        found = self.optical_table(table)
        element = found.elements.pop(name)
        old, element.centre = element.centre, centre
        try:
            self._place(found, element)
        except ValueError:
            element.centre = old
            found.elements[name] = element
            raise

    def set_element_medium(self, table, name, medium_):
        """Fill an element with another medium (A11.78)."""
        found = self.optical_table(table)
        found.elements[name].medium = medium(medium_)
        found.changed()

    # --- rays ----------------------------------------------------------------------------

    def add_ray(self, table, name, start, direction, wavelengths=(SODIUM_D,), split=False):
        """A ray from `start` along `direction`, one path per vacuum wavelength (A11.59)."""
        return self.add_beam(table, name, start, direction, None, 1, wavelengths, split)

    def add_beam(self, table, name, start, direction, width, count, wavelengths=(SODIUM_D,),
                 split=False):  # fmt: skip
        """`count` parallel rays across `width`, centred on `start`, along `direction`."""
        found = self.optical_table(table)
        if name in found.rays:
            raise ValueError(f"the table already holds a ray named {name!r}")
        if start.axes != found.axes:  # A11.59: a ray lives in its table's axes
            raise ValueError(f"a ray on a table of {found.axes} axes starts at a point of as many")
        for w in wavelengths:
            require(w, METRE, "a wavelength")
        found.rays[name] = {
            "start": start, "direction": direction, "width": width, "count": count,
            "wavelengths": tuple(wavelengths), "split": split,
            "starts": _starts(start, direction, width, count),
        }  # fmt: skip
        found.changed()
        return found.rays[name]

    def set_ray_direction(self, table, name, direction):
        found = self.optical_table(table)
        ray = found.rays[name]
        ray["direction"] = direction
        ray["starts"] = _starts(ray["start"], direction, ray["width"], ray["count"])
        found.changed()

    def move_ray(self, table, name, start):
        found = self.optical_table(table)
        ray = found.rays[name]
        ray["start"] = start
        ray["starts"] = _starts(start, ray["direction"], ray["width"], ray["count"])
        found.changed()

    def set_ray_wavelengths(self, table, name, wavelengths):
        found = self.optical_table(table)
        found.rays[name]["wavelengths"] = tuple(wavelengths)
        found.changed()


def least_time_crossing(record):
    """Where the path of least time crosses its boundary, and its time (A11.86): the engine's
    bisection on the stationary optical length, with slowness 1/speed for the index."""
    along = (1.0 / record["along"].magnitude()) * record["along"]
    side = Vector2(-along[1], along[0])
    d1 = (record["start"] - record["point"]).dot(side)
    d2 = (record["end"] - record["point"]).dot(side)
    if not (d1.upper < 0.0 < d2.lower or d2.upper < 0.0 < d1.lower):  # A11.86: opposite sides
        raise ValueError("a path of least time across a boundary starts and ends on opposite "
                         "sides of it (A11.86)")  # fmt: skip
    slow_first, slow_second = (1.0 / s for s in record["speeds"])
    return rays.fermat_crossing(record["start"], record["end"], record["point"],
                                record["along"], slow_first, slow_second)  # fmt: skip


def _starts(start, direction, width, count):
    """The sources of a beam: `count` points across `width`, square to `direction`."""
    if width is None or count == 1:
        return [start]
    if start.axes != 2:  # A11.59: a beam's spread is drawn in a plane
        raise ValueError("a beam of several rays is spread in a plane")
    size = direction.magnitude()
    across = Vector2(-direction[1] / size, direction[0] / size)
    step = width / (count - 1)
    return [start + ((k - 0.5 * (count - 1)) * step) * across for k in range(count)]


def _sides(table, element):
    n = table.index_of(element.medium)
    negative = "negative index" in table.what_ifs
    return table.index_of(table.ambient), n, negative


def _slab(table, element):
    out, n, negative = _sides(table, element)
    c, w, h = element.centre, element.details["width"], element.details["height"]
    corners = [c + Vector2(sx * 0.5 * w, sy * 0.5 * h) for sx, sy in ((-1, -1), (1, -1), (1, 1),
                                                                      (-1, 1))]  # fmt: skip
    element.outline = _plane(corners + corners[:1])
    found = []
    for sx, sy, reach in ((0, -1, 0.5 * w), (1, 0, 0.5 * h), (0, 1, 0.5 * w), (-1, 0, 0.5 * h)):
        normal = Vector2(Quantity(float(sx)), Quantity(float(sy)))  # exact: the faces are square
        middle = c + Vector2(sx * 0.5 * w, sy * 0.5 * h)
        found.append(rays.Surface(rays.Flat(middle, normal, reach), out, n, "refract",
                                  element.name, negative))  # fmt: skip
    return found


def _prism(table, element):
    out, n, negative = _sides(table, element)
    c, s, apex = element.centre, element.details["side"], element.details["apex"]
    half = 0.5 * apex
    across, up = s * functions.sin(half), s * functions.cos(half)
    zero = 0.0 * s
    corners = [c + Vector2(-across, zero), c + Vector2(across, zero), c + Vector2(zero, up)]
    element.outline = _plane(corners + corners[:1])
    return _flats(corners, out, n, element.name, negative)


def _drop(table, element):
    out, n, negative = _sides(table, element)
    element.outline = _circle(element.centre, element.details["radius"])
    shape = rays.Round(element.centre, element.details["radius"])
    return [rays.Surface(shape, out, n, "refract", element.name, negative)]


def _lens(table, element):
    out, n, negative = _sides(table, element)
    d = element.details
    c, t, a = element.centre, d["thickness"], d["aperture"]
    zero = 0.0 * t
    left = Vector2(Quantity(-1.0), Quantity(0.0))
    first = rays.Round(c + Vector2(-0.5 * t + d["first radius"], zero), d["first radius"],
                       left, a)  # fmt: skip
    second = rays.Round(c + Vector2(0.5 * t - d["second radius"], zero), d["second radius"],
                        -1.0 * left, a)  # fmt: skip
    element.outline = _lens_outline(c, d)
    return [rays.Surface(first, out, n, "refract", f"{element.name} (front)", negative),
            rays.Surface(second, out, n, "refract", f"{element.name} (back)", negative)]  # fmt: skip


def _lens_outline(c, d, count=16):
    """The lens's two arcs, for drawing."""
    x0, y0 = c[0].value, c[1].value
    t, a = d["thickness"].value, d["aperture"].value
    r1, r2 = d["first radius"].value, d["second radius"].value
    points = []
    for k in range(count + 1):
        y = -a + 2.0 * a * k / count
        points.append((x0 - 0.5 * t + r1 - (r1 * r1 - y * y) ** 0.5, y0 + y))
    for k in range(count + 1):
        y = a - 2.0 * a * k / count
        points.append((x0 + 0.5 * t - r2 + (r2 * r2 - y * y) ** 0.5, y0 + y))
    return points + points[:1]


def _mirror(table, element):
    d, c = element.details, element.centre
    normal = (1.0 / d["normal"].magnitude()) * d["normal"]
    if d["radius"] is None:
        across = Vector2(-normal[1], normal[0])
        ends = [c - d["reach"] * across, c + d["reach"] * across]
        element.outline = _plane(ends)
        shape = rays.Flat(c, normal, d["reach"])
    else:
        centre = c + d["radius"] * normal
        shape = rays.Round(centre, d["radius"], -1.0 * normal, d["reach"])
        element.outline = _arc(centre, d["radius"], -1.0 * normal, d["reach"])
    out = table.index_of(table.ambient)
    return [rays.Surface(shape, out, out, "mirror", element.name)]


def _arc(centre, radius, axis, aperture, count=24):
    ax, ay = axis[0].value, axis[1].value
    r, a = radius.value, aperture.value
    points = []
    for k in range(count + 1):
        h = -a + 2.0 * a * k / count
        along = (r * r - h * h) ** 0.5
        points.append(
            (centre[0].value + along * ax - h * ay, centre[1].value + along * ay + h * ax)
        )
    return points


def _screen(table, element):
    d, c = element.details, element.centre
    normal = (1.0 / d["normal"].magnitude()) * d["normal"]
    across = Vector2(-normal[1], normal[0])
    element.outline = _plane([c - d["reach"] * across, c + d["reach"] * across])
    out = table.index_of(table.ambient)
    return [rays.Surface(rays.Flat(c, normal, d["reach"]), out, out, "absorb", element.name)]
