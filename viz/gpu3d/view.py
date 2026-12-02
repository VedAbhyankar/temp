"""The GPU 3D view: the scene's bodies as lit spheres in perspective, drawn by Qt Quick 3D.

A prototype of owner note 156. It reads the scene as the solid view reads it: show_state is
given the snapshot, the watch rows, the paths, the calculator's paths, the strobe marks, the
selected id and the extents, the same arguments and the same plain data (viz.refresh hands both views
the scene as read at the refresh), and it draws from them alone; it computes no physics.

A body is a glossy sphere in its colour at its place, lit by a key light that casts its shadow on
the ground, a fill and a rim light (scene.qml); its size is its radius where
it has one, at least DRAWN_LEAST of the scene's extent, and DRAWN_FIXED of it where it
has none: a size of the drawing, no reading. The scene is drawn at one scale, set when it is
first shown (and by fit()) so that its largest extent is EXTENT scene units; the y axis is up,
as in the solid view. The paths are lines in each body's colour, fading with age; a line drops
from each body to the ground, and its name rides beside it on a chip. The ground is a disc under
the scene's lowest place, fading into the sky at its rim, with a grid that fades with distance;
the three axes run through the scene's origin, as far as the scene reaches. Drag with the left button to orbit, the wheel to
zoom, Shift+drag to pan (Qt Quick 3D's OrbitCameraController).
"""

import time
from array import array
from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtGui import QColor
from PySide6.QtQuickWidgets import QQuickWidget

from viz.gpu3d import items  # noqa: F401  (registers Gpu3D for QML)
from viz.gpu3d.items import BodyInstances, GroundGeometry, LineGeometry

QML = Path(__file__).with_name("scene.qml")
EXTENT = 200.0  # the scene's largest extent, in scene units, once fitted
DRAWN_LEAST = 0.010  # the least a drawn radius is, as a share of the extent
DRAWN_FIXED = 0.024  # a body without a radius: its drawn radius, as a share of the extent
AXES = (("#b03a2e", (1, 0, 0)), ("#2e7d32", (0, 1, 0)), ("#1f5fa8", (0, 0, 1)))  # x, y (up), z
GROUND = "#b7b0a3"  # the ground disc's colour, a pale warm grey (viz.theme's soil, lit)
GRID = (0.42, 0.36, 0.28)  # the grid's colour, the theme's ground line
GROUND_REACH = 1.25  # the ground disc's radius, in extents
GRID_CELLS = 10  # grid cells across one extent
TRAIL_LEAST = 0.35  # a path's oldest place is drawn at this opacity, its newest at 1


def values_of(figure):
    """A vector figure's components as plain numbers, a flat scene's z = 0 added."""
    found = tuple(c["value"] for c in figure["components"][:3])
    return found + (0.0,) * (3 - len(found))


_PATTERNS = {}


def _segment_pattern(count):
    """The indices of a path of `count` places: 0 1, 1 2, 2 3, ..., kept for the next frame."""
    if count not in _PATTERNS:
        _PATTERNS[count] = [j for i in range(count - 1) for j in (i, i + 1)]
    return _PATTERNS[count]


def rgb(colour):
    """A colour name or '#rrggbb' as three floats in 0..1."""
    c = QColor(colour)
    return (c.redF(), c.greenF(), c.blueF())


class FrameClock(QObject):
    """The time between frames the window swapped, in seconds."""

    def __init__(self, window):
        super().__init__(window)
        self.stamps = []
        window.frameSwapped.connect(lambda: self.stamps.append(time.perf_counter()))

    def intervals(self):
        return [b - a for a, b in zip(self.stamps, self.stamps[1:])]


class Gpu3DView(QQuickWidget):
    """A view of a scene of three axes, drawn on the GPU."""

    shown = Signal()  # a state was handed to the scene graph

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
        self.setMinimumSize(320, 220)
        self.setSource(QUrl.fromLocalFile(str(QML)))
        if self.status() != QQuickWidget.Status.Ready:
            raise RuntimeError("the GPU view's scene did not load: " + "; ".join(
                e.toString() for e in self.errors()))  # fmt: skip
        root = self.rootObject()
        self.bodies = root.findChild(BodyInstances, "bodies")
        self.trails = root.findChild(LineGeometry, "trails")
        self.axes = root.findChild(LineGeometry, "axes")
        self.grid = root.findChild(LineGeometry, "grid")
        self.drops = root.findChild(LineGeometry, "drops")
        self.ground = root.findChild(GroundGeometry, "ground")
        self.root = root
        self._floor = -0.5 * EXTENT  # the ground's height, in scene units
        self._ids = None  # the bodies the fit was made for
        self._centre = (0.0, 0.0, 0.0)
        self._scale = 1.0  # scene units per metre
        self._paths_drawn = True
        self.sphere_count = 0
        self.segment_count = 0

    # --- the same call the solid view takes -----------------------------------------------

    def show_state(self, snapshot, watch_rows=None, paths=None, calculator_paths=None,
                   strobe=None, selected=None, extents=None):  # fmt: skip
        """Draw the scene as `snapshot` reads it; paths: {id: [(x, y, z), ...]}."""
        objects = snapshot["objects"]
        places = {body["id"]: values_of(body["x"]) for body in objects}
        paths = {
            key: found if not found or len(found[0]) == 3 else [(*p[:2], 0.0) for p in found]
            for key, found in (paths or {}).items()
        }  # a flat scene's paths lie in z = 0
        ids = tuple(places)
        if ids != self._ids:
            self._ids = ids
            self._fit(places, paths, extents)
        self._draw_bodies(objects, places)
        self._draw_trails(objects, paths)
        self._draw_drops_and_names(objects, places)
        self.shown.emit()

    def fit(self):
        """Forget the fit: the next state fits the scene anew."""
        self._ids = None

    # --- drawing ---------------------------------------------------------------------------

    def _fit(self, places, paths, extents):
        points = list(places.values())
        for found in paths.values():
            points += found
        for extent in (extents or {}).values():
            points += [tuple(low for low, _ in extent), tuple(high for _, high in extent)]
        points = [p for p in points if len(p) == 3]
        if not points:
            self._centre, self._scale = (0.0, 0.0, 0.0), 1.0
        else:
            lows = [min(p[i] for p in points) for i in range(3)]
            highs = [max(p[i] for p in points) for i in range(3)]
            self._centre = tuple(0.5 * (lows[i] + highs[i]) for i in range(3))
            span = max(highs[i] - lows[i] for i in range(3))
            self._scale = EXTENT / span if span > 0.0 else 1.0
        self._lows = [min(p[i] for p in points) for i in range(3)] if points else [0.0] * 3
        self._highs = [max(p[i] for p in points) for i in range(3)] if points else [0.0] * 3
        self._floor = self._to_scene((0.0, self._lows[1], 0.0))[1] - DRAWN_FIXED * EXTENT
        self._draw_axes()

    def _to_scene(self, point):
        c, k = self._centre, self._scale
        return (k * (point[0] - c[0]), k * (point[1] - c[1]), k * (point[2] - c[2]))

    def _draw_bodies(self, objects, places):
        least, fixed = DRAWN_LEAST * EXTENT, DRAWN_FIXED * EXTENT
        spheres = []
        for body in objects:
            x, y, z = self._to_scene(places[body["id"]])
            if "radius" in body:
                radius = max(least, self._scale * body["radius"]["value"])
            else:
                radius = fixed
            spheres.append((x, y, z, radius, rgb(body["color"])))
        self.bodies.set_bodies(spheres)
        self.sphere_count = len(spheres)

    def _draw_trails(self, objects, paths):
        """Each path as one vertex per place and two indices a segment. A body's three columns
        are made by comprehensions and laid into the interleaved table by slices, the colour as
        one repeated vertex, so the work per place stays small in Python."""
        table, indices = array("f"), array("I")
        (cx, cy, cz), k = self._centre, self._scale
        base = 0
        for body in objects:
            found = paths.get(body["id"], ())
            count = len(found)
            if count < 2:
                continue
            red, green, blue = (0.85 * c for c in rgb(body["color"]))  # a shade deeper, for the pale ground
            block = array("f", bytes(self.trails.STRIDE * count))
            block[0::7] = array("f", [k * (p[0] - cx) for p in found])
            block[1::7] = array("f", [k * (p[1] - cy) for p in found])
            block[2::7] = array("f", [k * (p[2] - cz) for p in found])
            block[3::7] = array("f", [red]) * count
            block[4::7] = array("f", [green]) * count
            block[5::7] = array("f", [blue]) * count
            last = max(count - 1, 1)
            block[6::7] = array("f", [TRAIL_LEAST + (1.0 - TRAIL_LEAST) * (i / last) ** 2
                                      for i in range(count)])  # fmt: skip
            table.extend(block)
            indices.extend(array("I", [base + j for j in _segment_pattern(count)]))
            base += count
        self.trails.set_segments(table, indices)
        self.segment_count = len(indices) // 2

    def _draw_drops_and_names(self, objects, places):
        """A faint line from each body down to the ground, and each body's name for its chip."""
        table, labels = array("f"), []
        least, fixed = DRAWN_LEAST * EXTENT, DRAWN_FIXED * EXTENT
        for body in objects:
            x, y, z = self._to_scene(places[body["id"]])
            table.extend((x, y, z, 0.35, 0.38, 0.43, 0.55, x, self._floor, z, 0.35, 0.38, 0.43, 0.15))
            radius = max(least, self._scale * body["radius"]["value"]) if "radius" in body else fixed
            labels.append({"name": body["name"], "x": x, "y": y + radius, "z": z,
                           "colour": QColor(body["color"]).name()})  # fmt: skip
        self.drops.set_segments(table, array("I", range(len(table) // 7)))
        self.root.setProperty("labels", labels)

    def _draw_axes(self):
        """The ground disc under the scene's lowest place with its grid, the grid's lines fading
        with their distance from the middle; and the three axes through the scene's origin, as far
        as the scene reaches along each, a little beyond it."""
        reach = GROUND_REACH * EXTENT
        floor = self._floor
        self.ground.set_disc(reach, floor - 0.05, rgb(GROUND))
        cell = EXTENT / GRID_CELLS
        lines = array("f")
        count = int(reach / cell)
        pieces = 16  # each grid line in pieces, so its fade follows the distance along it
        for i in range(-count, count + 1):
            t = i * cell
            for along in (True, False):
                for j in range(pieces):
                    a, b = -reach + 2 * reach * j / pieces, -reach + 2 * reach * (j + 1) / pieces
                    for u in (a, b):
                        x, z = (t, u) if along else (u, t)
                        share = min(1.0, (x * x + z * z) ** 0.5 / reach)
                        alpha = (0.30 if i % 5 == 0 else 0.16) * max(0.0, 1.0 - share) ** 1.5
                        lines.extend((x, floor, z, *GRID, alpha))
        self.grid.set_segments(lines, array("I", range(len(lines) // 7)))
        table = array("f")
        zero = self._to_scene((0.0, 0.0, 0.0))
        lows, highs = self._lows, self._highs
        for axis, (colour, _) in enumerate(AXES):
            red, green, blue = rgb(colour)
            low, high = min(lows[axis], 0.0), max(highs[axis], 0.0)
            margin = 0.06 * (high - low or 1.0)
            start, end = list(zero), list(zero)
            start[axis] = self._to_scene([low - margin] * 3)[axis]
            end[axis] = self._to_scene([high + margin] * 3)[axis]
            table.extend((*start, red, green, blue, 0.9, *end, red, green, blue, 0.9))
        self.axes.set_segments(table, array("I", range(len(table) // 7)))
