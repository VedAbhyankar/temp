"""The GPU 3D view: the scene's bodies as lit spheres in perspective, drawn by Qt Quick 3D.

Owner note 156. It reads the scene as the solid view reads it: show_state is given the snapshot,
the watch rows, the paths, the calculator's paths, the strobe marks, the selected id and the
extents, the same arguments and the same plain data (viz.refresh hands both views the scene as
read at the refresh), and it draws from them alone; it computes no physics.

What is drawn. A body is a glossy sphere in its colour at its place, lit by a key light that casts
its shadow on the ground, a fill and a rim light (scene.qml); its size is its radius where it has
one, at least DRAWN_LEAST of the scene's extent, and DRAWN_FIXED of it where it has none: a size of
the drawing, no reading. The scene is drawn at one scale, set when it is first shown (and by Fit)
so that its largest extent is EXTENT scene units; the y axis is up, as in the solid view. A
path is a ribbon that faces the eye, a few pixels thick however the scene is turned, in its body's
colour and fading with age (trail.vert); a prescribed path (Tier 1) is drawn whole, with its body
riding it, and its unit tangent and normal where the Show menu asks for them. A body's velocity,
acceleration and forces are arrows (arrows.py) when the Show menu asks for them, on one scale for
each quantity, with their key; a line drops from each body to the ground, and its name rides beside
it on a chip. The ground is a disc under the scene's lowest place, fading into the sky at its rim,
with a grid that fades with distance; the three axes run through the scene's origin, as far as
the scene reaches.

Handling, as the solid view has it. A click on a body selects it (object_clicked, the signal the
other views send), and the chosen body wears a ring in the accent colour. A body dragged moves in
the horizontal plane through it (in the plane z = 0 in a flat scene), sent as edit_dragged with the
components typed to the decimal place one pixel spans, as the other views send them. Drag empty
space to orbit, Shift+drag (or the right or middle button) to pan, the wheel to zoom, double-click
or Fit to frame every path; the camera glides to each goal (camera.py). Follow keeps the followed
body, the program's `follow` or the body chosen, at the middle of the view.

The feed is incremental: a path's ribbon is grown by its new places only (trails.py), so a thousand
bodies stay smooth.
"""

import math
import re
import time
from array import array
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QVector3D
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QHBoxLayout, QToolButton, QWidget

from viz.chrome import theme
from viz.chrome.formatting import number, typed
from viz.gpu3d import items  # noqa: F401  (registers Gpu3D for QML)
from viz.gpu3d.arrows import ARROW_LEN, UNITS, ArrowBuilder, nice_reference
from viz.gpu3d.camera import CameraRig, distance_to_frame
from viz.gpu3d.items import ArrowInstances, BodyInstances, GroundGeometry, LineGeometry, TrailGeometry
from viz.gpu3d.trails import TrailBuilder
from viz.views.space_view import force_arrows_of
from viz.overlays.vector_arrows import FORCE_ORDER, KINDS

QML = Path(__file__).with_name("scene.qml")
EXTENT = 200.0  # the scene's largest extent, in scene units, once fitted
DRAWN_LEAST = 0.010  # the least a drawn radius is, as a share of the extent
DRAWN_FIXED = 0.024  # a body without a radius: its drawn radius, as a share of the extent
AXES = (("#b03a2e", (1, 0, 0)), ("#2e7d32", (0, 1, 0)), ("#1f5fa8", (0, 0, 1)))  # x, y (up), z
GROUND = "#b7b0a3"  # the ground disc's colour, a pale warm grey (viz.theme's soil, lit)
GRID = (0.42, 0.36, 0.28)  # the grid's colour, the theme's ground line
GROUND_REACH = 1.25  # the ground disc's radius, in extents
GRID_CELLS = 10  # grid cells across one extent
TRAIL_HALF = 0.0045  # a path's half-width, in extents (at least 2 pixels)
TRAIL_SHADE = 0.66  # a path's colour, as a share of its body's
TRAIL_ALPHA = 1.0  # a path's opacity at its newest place
TRAIL_BUDGET = 50_000  # places drawn in all the paths: a scene of many bodies draws each sparser
TRAIL_LEAST = 40  # but no path fewer places than this
LABELS_MOST = 40  # names drawn on chips: more bodies than this show the chosen body's only
FORCES_MOST = 150  # more bodies than this draw the forces of the chosen body only
CROWD = 300  # more bodies than this: ambient occlusion and shadows are left out, to keep the frame short
NUDGE = 4  # minimum pixel movement that turns a press into a drag
PICK_SLACK = 6  # pixels beyond a body's drawn edge that still pick it
TANGENT_LEN = 0.07  # a path's unit tangent or normal, as a share of the extent
FOLLOW = re.compile(r'^[ \t]*follow[ \t]+(?:"([^"\n]+)"|(\S+))', re.MULTILINE)  # the program's follow line
PATH_PARTS = {"tangent": ("tangent", "#2a78d6"), "normal": ("unit_normal", "#eb6834")}
VIEWS = (("Turned", (32.0, -24.0)), ("Front x–y", (0.0, 0.0)), ("Top x–z", (0.0, -89.0)),
         ("Side z–y", (90.0, 0.0)))  # fmt: skip


def values_of(figure):
    """A vector figure's components as plain numbers, a flat scene's z = 0 added."""
    found = tuple(c["value"] for c in figure["components"][:3])
    return found + (0.0,) * (3 - len(found))


_RGB, _NAMES = {}, {}


def rgb(colour):
    """A colour name or '#rrggbb' as three floats in 0..1 (each read once)."""
    found = _RGB.get(colour)
    if found is None:
        c = QColor(colour)
        found = _RGB[colour] = (c.redF(), c.greenF(), c.blueF())
    return found


def _name(colour):
    """A colour as '#rrggbb', for the QML chips."""
    found = _NAMES.get(colour)
    if found is None:
        found = _NAMES[colour] = QColor(colour).name()
    return found


_HUES = {}


def _hue(kind, colour=None):
    """An arrow kind's colour (r, g, b, a), as viz.vector_arrows names it, made once."""
    name = colour or KINDS[kind][0]
    if name not in _HUES:
        c = QColor(name)
        _HUES[name] = (c.redF(), c.greenF(), c.blueF(), 1.0)
    return _HUES[name]


def _flat(point):
    """A place as three numbers: a flat scene's lie in z = 0."""
    return tuple(point) if len(point) == 3 else (*point[:2], 0.0)


class Shows:
    """What the Show menu asks the 3D views to draw (the sandbox's choice, read each frame)."""

    def __init__(self):
        self.velocity, self.acceleration, self.forces = True, False, True
        self.parts = set()  # the prescribed paths' parts: "tangent", "normal"
        self.follow = None  # the name of the body the program follows, or None


class FrameClock(QObject):
    """The time between frames the window swapped, in seconds."""

    def __init__(self, window):
        super().__init__(window)
        self.stamps = []
        window.frameSwapped.connect(lambda: self.stamps.append(time.perf_counter()))

    def intervals(self):
        return [b - a for a, b in zip(self.stamps, self.stamps[1:])]


class Grab:
    """A press on a body: a click, or a drag once it has moved."""

    def __init__(self, body_id, press, plane, level, offset, resolution, began):
        self.body_id, self.press = body_id, press
        self.plane, self.level, self.offset = plane, level, offset  # the plane dragged in
        self.resolution, self.began = resolution, began  # metres a pixel spans; where it began
        self.moving, self.touched, self.sent = False, set(), None


class Gpu3DView(QQuickWidget):
    """A view of a scene of three axes, drawn on the GPU."""

    shown = Signal()  # a state was handed to the scene graph
    object_clicked = Signal(str)
    edit_dragged = Signal(str, str, str, object)  # id, "position", "", {axis: text}
    drag_started = Signal()
    drag_finished = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
        self.setMinimumSize(320, 220)
        self.setMouseTracking(True)
        self.setSource(QUrl.fromLocalFile(str(QML)))
        if self.status() != QQuickWidget.Status.Ready:
            raise RuntimeError("the GPU view's scene did not load: " + "; ".join(
                e.toString() for e in self.errors()))  # fmt: skip
        root = self.rootObject()
        self.bodies = root.findChild(BodyInstances, "bodies")
        self.shafts = root.findChild(ArrowInstances, "shafts")
        self.heads = root.findChild(ArrowInstances, "heads")
        self.trails = root.findChild(TrailGeometry, "trails")
        self.axes = root.findChild(LineGeometry, "axes")
        self.grid = root.findChild(LineGeometry, "grid")
        self.drops = root.findChild(LineGeometry, "drops")
        self.ground = root.findChild(GroundGeometry, "ground")
        self.root = root
        for name, value in (("accent", theme.ACCENT), ("paper", theme.PAPER), ("ink", theme.INK),
                            ("line", theme.LINE), ("trailHalf", TRAIL_HALF * EXTENT)):  # fmt: skip
            root.setProperty(name, QColor(value) if isinstance(value, str) else value)
        self.rig = CameraRig()
        self.rig.set_range(0.03 * EXTENT, 40.0 * EXTENT)
        self.builder = TrailBuilder()
        self.shows = Shows()
        self.follow_on = False
        self._follow_name = None  # the follow the program asked for, once seen
        self._chosen = False  # a body was chosen here: follow it in preference to the program's
        self._followed = None  # (key, place) at the last frame
        self._autoframe = True  # frame the whole scene until a hand moves the camera
        self._floor = -0.5 * EXTENT  # the ground's height, in scene units
        self._ids = None  # the bodies the fit was made for
        self._ease_fit = False
        self._centre = (0.0, 0.0, 0.0)
        self._scale = 1.0  # scene units per metre
        self._lows, self._highs = [0.0] * 3, [0.0] * 3
        self._drawn = {}  # {body id: (x, y, z, radius)} in scene units, for picking
        self._axes_of_scene = 3
        self._grab = None
        self._pan = None  # the last pixel of a pan or an orbit under way
        self._hover_at = 0.0
        self._clock = time.perf_counter()
        self._timer = QTimer(self)
        self._timer.setInterval(15)
        self._timer.timeout.connect(self._tick)
        self.sphere_count = 0
        self.segment_count = 0  # segments of ribbon drawn: one less than a path's places
        self.arrow_count = 0
        self.fed_places = 0  # places written to the ribbons the last frame: the work of the feed
        self._buttons = self._make_buttons()
        self._apply_camera()

    # --- the controls ----------------------------------------------------------------------

    def _make_buttons(self):
        box = QWidget(self)
        box.setObjectName("Group")  # one control, drawn by viz.theme
        box.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        row = QHBoxLayout(box)
        row.setContentsMargins(2, 2, 2, 2)
        row.setSpacing(2)
        fit = QToolButton()
        fit.setText("Fit")
        fit.setToolTip("Frame every body and path (or double-click empty space)")
        fit.clicked.connect(lambda _=False: self.fit())
        row.addWidget(fit)
        self.follow_button = QToolButton()
        self.follow_button.setText("Follow")
        self.follow_button.setCheckable(True)
        self.follow_button.setToolTip("Keep the followed body (the program's follow, or the body "
                                      "you chose) at the middle of the view")  # fmt: skip
        self.follow_button.toggled.connect(self.set_follow)
        row.addWidget(self.follow_button)
        for text, (yaw, pitch) in VIEWS:
            button = QToolButton()
            button.setText(text)
            button.setToolTip(f"Turn the view to azimuth {number(yaw)}°, elevation {number(-pitch)}°")
            button.clicked.connect(lambda _=False, y=yaw, p=pitch: self.turn_to(y, p))
            row.addWidget(button)
        box.adjustSize()
        box.show()
        return box

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._buttons.adjustSize()
        self._buttons.move(self.width() - self._buttons.width() - 6, 4)
        if self._autoframe and self._ids is not None:
            self._frame_all(jump=True)

    def set_follow(self, on):
        """Follow the followed body, or let the camera stay where it is."""
        self.follow_on = bool(on)
        self.follow_button.blockSignals(True)
        self.follow_button.setChecked(self.follow_on)
        self.follow_button.blockSignals(False)
        self._followed = None
        if self.follow_on:
            self._autoframe = False

    def turn_to(self, yaw, pitch):
        """Turn the camera to `yaw` and `pitch` degrees, gliding there."""
        self._autoframe = False
        self.rig.turn_to(yaw, pitch)
        self._kick()

    def sync(self, source):
        """Read what the sandbox shows and follows (its solid view's Show switches, the prescribed
        paths' overlays, the preset's follow). `source` is the sandbox window; None leaves the
        view's own defaults."""
        if source is None:
            return
        solid = getattr(source, "solid", None)
        if solid is not None:
            self.shows.velocity = bool(getattr(solid, "show_velocity", True))
            self.shows.acceleration = bool(getattr(solid, "show_acceleration", False))
            self.shows.forces = bool(getattr(solid, "show_forces", True))
            self.shows.parts = {o.part for o in getattr(solid, "overlays", ())
                                if type(o).__name__ == "PathOverlay" and o.part in PATH_PARTS}  # fmt: skip
        preset = getattr(source, "preset", None)
        follow = getattr(preset, "focus", None)
        written = FOLLOW.search(getattr(preset, "explainer", "") or "")
        if written:  # a program's `follow` (Preset._program keeps only its first body)
            follow = written.group(1) or written.group(2)
        if follow != self._follow_name:
            self._follow_name = follow
            self._chosen = False
            self.shows.follow = follow
            self.set_follow(bool(follow))

    # --- the same call the solid view takes -----------------------------------------------

    def show_state(self, snapshot, watch_rows=None, paths=None, calculator_paths=None,
                   strobe=None, selected=None, extents=None):  # fmt: skip
        """Draw the scene as `snapshot` reads it; paths: {id: [(x, y, z), ...]}."""
        objects = snapshot["objects"]
        places = {body["id"]: values_of(body["x"]) for body in objects}
        paths = {key: found if not found or len(found[0]) == 3 else [_flat(p) for p in found]
                 for key, found in (paths or {}).items()}  # a flat scene's paths lie in z = 0  # fmt: skip
        prescribed = snapshot.get("paths", [])
        self._axes_of_scene = snapshot.get("axes", 3)
        ids = tuple(places) + tuple("path:" + row["name"] for row in prescribed)
        if ids != self._ids:
            self._ids = ids
            self._fit(places, paths, extents, prescribed)
        scene = self._draw_bodies(objects, places, prescribed)
        self._draw_trails(objects, paths, prescribed)
        self._draw_arrows(objects, scene, prescribed, selected)
        self._draw_drops_and_names(objects, scene, selected)
        self._follow(places, prescribed, selected)
        self.shown.emit()

    def fit(self):
        """Frame the scene anew: every place and path, at a fresh scale; the camera glides to it."""
        self._ids = None
        self._autoframe = True
        self._ease_fit = True  # the camera glides smoothly to the fit
        self.set_follow(False)

    # --- fitting ---------------------------------------------------------------------------

    def _fit(self, places, paths, extents, prescribed):
        points = list(places.values())
        for found in paths.values():
            points += found
        for row in prescribed:
            points += [_flat(p) for p in row["trace"]] + [values_of(row["r"])]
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
        self.builder.set_frame(self._centre, self._scale)
        self._draw_axes()
        self._frame_all(jump=not self._ease_fit)
        self._ease_fit = False

    def _frame_all(self, jump=False):
        """Aim the camera so that the fitted scene fills the view (the angles kept)."""
        half = [0.5 * self._scale * (h - low) for low, h in zip(self._lows, self._highs)]
        reach = math.sqrt(sum(h * h for h in half)) + DRAWN_FIXED * EXTENT
        width, height = max(self.width(), 320), max(self.height(), 220)
        self.rig.frame((0.0, 0.0, 0.0), distance_to_frame(reach, width, height))
        if jump:
            self.rig.jump()
        self._kick()

    def _to_scene(self, point):
        c, k = self._centre, self._scale
        return (k * (point[0] - c[0]), k * (point[1] - c[1]), k * (point[2] - c[2]))

    # --- drawing ---------------------------------------------------------------------------

    def _radius(self, body):
        if "radius" in body:
            return max(DRAWN_LEAST * EXTENT, self._scale * body["radius"]["value"])
        return DRAWN_FIXED * EXTENT

    def _draw_bodies(self, objects, places, prescribed):
        """The spheres: the bodies, then the bodies riding prescribed paths. Returns
        {key: (x, y, z, radius, name, colour)} in scene units, the drawn places."""
        spheres, scene = [], {}
        for body in objects:
            x, y, z = self._to_scene(places[body["id"]])
            radius = self._radius(body)
            spheres.append((x, y, z, radius, rgb(body["color"])))
            scene[body["id"]] = (x, y, z, radius, body["name"], _name(body["color"]))
        for row in prescribed:
            x, y, z = self._to_scene(values_of(row["r"]))
            radius = 0.8 * DRAWN_FIXED * EXTENT
            spheres.append((x, y, z, radius, rgb(row["color"])))
            scene["path:" + row["name"]] = (x, y, z, radius, row["name"], _name(row["color"]))
        self.bodies.set_bodies(spheres)
        self.sphere_count = len(spheres)
        self.root.setProperty("crowd", len(spheres) > CROWD)
        self._drawn = {key: v[:4] for key, v in scene.items() if not key.startswith("path:")}
        return scene

    def _draw_trails(self, objects, paths, prescribed):
        """The paths' ribbons, each grown by its new places only."""
        builder = self.builder
        series = [(body["id"], paths.get(body["id"], ()), body["color"], True) for body in objects]
        series += [("path:" + row["name"], [_flat(p) for p in row["trace"]], row["color"], False)
                   for row in prescribed]  # fmt: skip
        series = [s for s in series if len(s[1]) >= 2]
        cap = max(TRAIL_LEAST, TRAIL_BUDGET // max(len(series), 1))
        builder.begin()
        newest = 1
        for key, found, colour, fade in series:
            red, green, blue = (TRAIL_SHADE * c for c in rgb(colour))  # deeper than the body, to read on the pale ground
            stride = -(-len(found) // cap)
            found = found if isinstance(found, list) else list(found)
            builder.update(key, found, (red, green, blue, TRAIL_ALPHA), fade, stride)
            if fade:
                newest = max(newest, len(found) // stride)
        if builder.finish():
            reach = 3.0 * EXTENT
            self.trails.set_blocks(builder.blocks(), (-reach,) * 3, (reach,) * 3)
        self.root.setProperty("trailHead", float(newest))
        self.fed_places = builder.written
        self.segment_count = max(0, builder.places - len(builder.series))

    def _draw_arrows(self, objects, scene, prescribed, selected=None):
        """The vectors the Show menu asks for as arrows, one scale to a quantity, and their key.
        A crowd (more than FORCES_MOST bodies) draws the forces of the chosen body only."""
        shows = self.shows
        forces = shows.forces
        crowd = len(objects) > FORCES_MOST
        found = []  # (quantity, kind, (x, y, z), key, size)
        largest = {}
        sqrt, isfinite = math.sqrt, math.isfinite

        def note(quantity, kind, figure, key):
            c = figure["components"]
            x = c[0]["value"]
            y = c[1]["value"] if len(c) > 1 else 0.0
            z = c[2]["value"] if len(c) > 2 else 0.0
            size = sqrt(x * x + y * y + z * z)
            if isfinite(size):
                found.append((quantity, kind, (x, y, z), key, size))
                if size > largest.get(quantity, 0.0):
                    largest[quantity] = size

        for body in objects:
            key = body["id"]
            if shows.velocity and body.get("v") is not None:
                note("velocity", "velocity", body["v"], key)
            if shows.acceleration and body.get("a") is not None:
                note("acceleration", "acceleration", body["a"], key)
            if forces and (not crowd or key == selected):
                for kind, _, figure in force_arrows_of(body):
                    note("force", kind, figure, key)
        for row in prescribed:
            if shows.velocity and row.get("v") is not None:
                note("velocity", "velocity", row["v"], "path:" + row["name"])
        reference = {q: nice_reference(m) for q, m in largest.items()}
        builder, drawn_kinds = ArrowBuilder(), set()
        for quantity, kind, (vx, vy, vz), key, size in found:
            ref = reference.get(quantity)
            if not ref or size == 0.0:
                continue
            x, y, z, radius = scene[key][:4]
            length = ARROW_LEN / ref
            tip = (length * vx, length * vy, length * vz)
            reach = length * size
            lift = radius / reach  # the arrow starts on the body's surface
            builder.add((x + tip[0] * lift, y + tip[1] * lift, z + tip[2] * lift), tip, _hue(kind),
                        2.4 if kind == "net" else (0.8 if kind == "acceleration" else 1.0),
                        reach)  # fmt: skip
            drawn_kinds.add(kind)
        for part in sorted(shows.parts):  # a prescribed path's unit tangent and normal
            field, hue = PATH_PARTS[part]
            for row in prescribed:
                if row.get(field) is None:
                    continue
                x, y, z, _ = scene["path:" + row["name"]][:4]
                unit = values_of(row[field])
                tip = tuple(TANGENT_LEN * EXTENT * c for c in unit)
                builder.add((x, y, z), tip, _hue(None, hue), 0.8)
        self.shafts.set_table(builder.shafts)
        self.heads.set_table(builder.heads)
        self.arrow_count = builder.count
        order = ["velocity", "acceleration"] + [k for k in reversed(FORCE_ORDER)]
        legend = []
        for kind in order:
            if kind in drawn_kinds:
                quantity = "force" if kind in FORCE_ORDER else kind
                legend.append({"colour": KINDS[kind][0],
                               "text": f"{number(reference[quantity], 4)} {UNITS[quantity]}: {KINDS[kind][3]}"})  # fmt: skip
        self.root.setProperty("legend", legend)

    def _draw_drops_and_names(self, objects, scene, selected):
        """A faint line from each body down to the ground, each body's name for its chip, and the
        chosen body's ring."""
        table, labels = array("f"), []
        ranked = list(scene.items())
        if len(ranked) > LABELS_MOST:  # a crowd keeps the chosen body's name only
            ranked = [(k, v) for k, v in ranked if k == selected]
        names = {key for key, _ in ranked}
        for key, (x, y, z, radius, name, colour) in scene.items():
            table.extend((x, y, z, 0.35, 0.38, 0.43, 0.55, x, self._floor, z, 0.35, 0.38, 0.43, 0.15))
            if key in names:
                labels.append({"name": name, "x": x, "y": y + radius, "z": z, "colour": colour})
        self.drops.set_segments(table, array("I", range(len(table) // 7)))
        self.root.setProperty("labels", labels)
        picked = scene.get(selected)
        self.root.setProperty("selection", {"on": picked is not None,
                                            "x": picked[0] if picked else 0.0,
                                            "y": picked[1] if picked else 0.0,
                                            "z": picked[2] if picked else 0.0,
                                            "radius": picked[3] if picked else 1.0})  # fmt: skip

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

    # --- the camera -------------------------------------------------------------------------

    def _kick(self):
        self._clock = time.perf_counter()
        if not self._timer.isActive():
            self._timer.start()

    def _tick(self):
        now = time.perf_counter()
        moved = self.rig.step(now - self._clock)
        self._clock = now
        self._apply_camera()
        if not moved:
            self._timer.stop()

    def _apply_camera(self):
        rig, root = self.rig, self.root
        root.setProperty("target", QVector3D(*rig.target))
        root.setProperty("yaw", rig.yaw)
        root.setProperty("pitch", rig.pitch)
        root.setProperty("distance", rig.distance)

    def _follow(self, places, prescribed, selected):
        """The followed place (the chosen body's, or the program's follow) kept at the middle: the
        camera moves with it, and the rest of the way eases."""
        if not self.follow_on or (self._grab is not None and self._grab.moving):
            return  # a body in the hand is not followed
        key = selected if self._chosen and selected in places else self._follow_key(places, prescribed, selected)
        if key is None:
            return
        place = self._to_scene(places[key] if key in places else self._path_place(key, prescribed))
        if self._followed is not None and self._followed[0] == key:
            self.rig.shift(tuple(place[i] - self._followed[1][i] for i in range(3)))
        self._followed = (key, place)
        self.rig.goal_target = list(place)
        self._kick()

    def _follow_key(self, places, prescribed, selected):
        name = self.shows.follow
        for row in prescribed:
            if row["name"] == name:
                return "path:" + name
        for key in places:
            if name is not None and key == name:
                return key
        return selected if selected in places else (next(iter(places), None))

    @staticmethod
    def _path_place(key, prescribed):
        row = next(r for r in prescribed if "path:" + r["name"] == key)
        return values_of(row["r"])

    # --- picking and handling -----------------------------------------------------------------

    def _pick(self, px, py):
        """The body drawn at the pixel, the nearest to the eye of those it falls within, or None."""
        width, height = self.width(), self.height()
        best = None
        for key, (x, y, z, radius) in self._drawn.items():
            hit = self.rig.project((x, y, z), width, height)
            if hit is None:
                continue
            reach = radius * self.rig.pixels_per_unit(hit[2], height) + PICK_SLACK
            if (hit[0] - px) ** 2 + (hit[1] - py) ** 2 <= reach * reach and (best is None or hit[2] < best[1]):
                best = (key, hit[2])
        return None if best is None else best[0]

    def _plane_of(self, key):
        """(axis, level): the plane a body is dragged in, through its place: horizontal in space,
        the plane z = 0 in a flat scene."""
        x, y, z, _ = self._drawn[key]
        return (2, z) if self._axes_of_scene == 2 else (1, y)

    def _begin_grab(self, key, position):
        axis, level = self._plane_of(key)
        origin, direction = self.rig.ray(position.x(), position.y(), self.width(), self.height())
        hit = self.rig.on_plane(origin, direction, axis, level)
        place = self._drawn[key][:3]
        offset = tuple(place[i] - hit[i] for i in range(3)) if hit else (0.0, 0.0, 0.0)
        per_pixel = self.rig.distance * 2.0 * math.tan(math.radians(38.0) / 2.0) / max(self.height(), 1)
        resolution = per_pixel / self._scale
        began = tuple(self._centre[i] + place[i] / self._scale for i in range(3))
        self._grab = Grab(key, (position.x(), position.y()), axis, level, offset, resolution, began)
        self.setCursor(Qt.CursorShape.ClosedHandCursor)

    def _carry(self, position):
        """A drag of a body under way: the components it now has, typed to the pixel's decimal
        place, sent once they differ from those it began with."""
        grab = self._grab
        if not grab.moving:
            if abs(position.x() - grab.press[0]) + abs(position.y() - grab.press[1]) < NUDGE:
                return
            grab.moving = True
            self._autoframe = False
            self.drag_started.emit()
        origin, direction = self.rig.ray(position.x(), position.y(), self.width(), self.height())
        hit = self.rig.on_plane(origin, direction, grab.plane, grab.level)
        if hit is None:
            return
        moved = [i for i in (0, 1, 2) if i != grab.plane]
        changes = {}
        for axis in moved:
            now = self._centre[axis] + (hit[axis] + grab.offset[axis]) / self._scale
            text = typed(now, grab.resolution)
            if axis in grab.touched or text != typed(grab.began[axis], grab.resolution):
                grab.touched.add(axis)
                changes[axis] = text
        if changes and changes != grab.sent:
            grab.sent = changes
            self.edit_dragged.emit(grab.body_id, "position", "", changes)

    def mousePressEvent(self, event):
        position = event.position()
        if event.button() == Qt.MouseButton.LeftButton and not event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            key = self._pick(position.x(), position.y())
            if key is not None:
                self._begin_grab(key, position)
                return
        self._pan = (position.x(), position.y(), self._moves_target(event))
        self._autoframe = False
        event.accept()

    @staticmethod
    def _moves_target(event):
        """Whether a drag pans (Shift, the right or the middle button); an unmodified left drag orbits."""
        return bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier
                    or event.buttons() & (Qt.MouseButton.RightButton | Qt.MouseButton.MiddleButton))  # fmt: skip

    def mouseMoveEvent(self, event):
        position = event.position()
        if self._grab is not None:
            self._carry(position)
            return
        if self._pan is not None:
            x, y, pans = self._pan
            dx, dy = position.x() - x, position.y() - y
            if pans:
                self.rig.pan(dx, dy, self.height())
                if self.follow_on:
                    self.set_follow(False)  # a hand on the camera lets go of the body
            else:
                self.rig.orbit(dx, dy)
            self._pan = (position.x(), position.y(), pans)
            self._kick()
            return
        now = time.perf_counter()
        if now - self._hover_at > 0.04:  # the pointer over a body: an open hand
            self._hover_at = now
            if self._pick(position.x(), position.y()) is None:
                self.unsetCursor()
            else:
                self.setCursor(Qt.CursorShape.OpenHandCursor)

    def mouseReleaseEvent(self, event):
        grab, self._grab, self._pan = self._grab, None, None
        if grab is None:
            return
        self.unsetCursor()
        if grab.moving:
            self.drag_finished.emit()
        else:
            self._chosen = True
            self.object_clicked.emit(grab.body_id)

    def mouseDoubleClickEvent(self, event):
        position = event.position()
        if self._pick(position.x(), position.y()) is None:
            self.fit()

    def wheelEvent(self, event):
        steps = event.angleDelta().y() / 120.0
        if steps:
            self._autoframe = False
            self.rig.zoom(steps)
            self._kick()
        event.accept()
