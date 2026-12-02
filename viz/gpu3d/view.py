"""The GPU 3D view: the scene's bodies as lit spheres in perspective, drawn by Qt Quick 3D.

A prototype of owner note 156. It reads the scene as the solid view reads it: show_state is
given the snapshot, the watch rows, the paths, the calculator's paths, the strobe marks, the
selected id and the extents, the same arguments and the same plain data (viz.refresh passes
both views what it read once), and it draws from them alone; it computes no physics.

A body is a sphere in its colour, lit by two lights, at its place; its size is its radius where
it has one, never smaller than DRAWN_LEAST of the scene's extent, and DRAWN_FIXED of it where it
has none: a size of the drawing, no reading. The scene is drawn at one scale, set when it is
first shown (and by fit()) so that its largest extent is EXTENT scene units; the y axis is up,
as in the solid view. The paths are lines in each body's colour fading toward the oldest end.
The three axes and the ground grid are lines. Drag with the left button to orbit, the wheel to
zoom, Shift+drag to pan (Qt Quick 3D's OrbitCameraController).
"""

import time
from array import array
from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtGui import QColor
from PySide6.QtQuickWidgets import QQuickWidget

from viz.gpu3d import items  # noqa: F401  (registers Gpu3D for QML)
from viz.gpu3d.items import BodyInstances, LineGeometry

QML = Path(__file__).with_name("scene.qml")
EXTENT = 200.0  # the scene's largest extent, in scene units, once fitted
DRAWN_LEAST = 0.010  # the least a drawn radius is, as a share of the extent
DRAWN_FIXED = 0.018  # a body without a radius: its drawn radius, as a share of the extent
FADE = 0.25  # a path's oldest end is this bright against its newest
AXES = (("#b03a2e", (1, 0, 0)), ("#2e7d32", (0, 1, 0)), ("#1f5fa8", (0, 0, 1)))  # x, y (up), z


def values_of(figure):
    """A vector figure's components as plain numbers, a flat scene's z = 0 added."""
    found = tuple(c["value"] for c in figure["components"][:3])
    return found + (0.0,) * (3 - len(found))


def rgb(colour):
    """A colour name or '#rrggbb' as three floats in 0..1."""
    c = QColor(colour)
    return (c.redF(), c.greenF(), c.blueF())


class FrameClock(QObject):
    """The time between frames the window actually swapped, in seconds."""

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
        self.root = root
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
        table = array("f")
        for body in objects:
            found = paths.get(body["id"], ())
            if len(found) < 2:
                continue
            red, green, blue = rgb(body["color"])
            last = len(found) - 1
            before = self._to_scene(found[0])
            for i in range(1, len(found)):
                after = self._to_scene(found[i])
                a0 = FADE + (1.0 - FADE) * (i - 1) / last
                a1 = FADE + (1.0 - FADE) * i / last
                table.extend((*before, red * a0, green * a0, blue * a0, 1.0,
                              *after, red * a1, green * a1, blue * a1, 1.0))  # fmt: skip
                before = after
        self.trails.set_segments(table)
        self.segment_count = len(table) // 14

    def _draw_axes(self):
        """The three axes through the scene's centre, and a ground grid at y = 0 (or the lowest
        plane of the scene where y = 0 lies outside it)."""
        half = 0.5 * EXTENT
        table = array("f")
        for colour, (ex, ey, ez) in AXES:
            red, green, blue = rgb(colour)
            table.extend((-half * ex, -half * ey, -half * ez, red, green, blue, 1.0,
                          half * ex, half * ey, half * ez, red, green, blue, 1.0))  # fmt: skip
        floor = -half
        grey = 0.82
        for i in range(-5, 6):
            t = i * half / 5
            table.extend((t, floor, -half, grey, grey, grey, 1.0, t, floor, half, grey, grey, grey, 1.0))
            table.extend((-half, floor, t, grey, grey, grey, 1.0, half, floor, t, grey, grey, grey, 1.0))
        self.axes.set_segments(table)
