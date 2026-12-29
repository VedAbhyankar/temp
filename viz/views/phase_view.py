"""The view of a scene's systems in generalized coordinates (Tier 10): four panels.

- The system: each mass at its place, joined to the pivot and to one another as a chain.
- The phase portrait: the run's path in (q, p) of one coordinate over the contours of H on
  the simulation's grid, the level of the run's own H drawn darker, and each cloud.
- Poincare's section: the points where the run crossed the section, in (q, p) of the next
  coordinate, each shaded by the run's energy then.
- A program's `show phase_portrait` or `show section` (milestone A2) gives that one panel the whole view: the
  portrait with the separatrix through each saddle (simulation.solvers.action_world.portrait), the section of a driven world
  sampled at each drive period (simulation.solvers.action_world.section_points), one small panel a coordinate.
- The phase space in 3D: the path through (q_1, q_2, p_1) (or (q, p, t) for one coordinate)
  with the section's points on their plane, turned by dragging.

Every number is read from simulation.readings (lagrangian_systems, phase, section,
trajectory, twins); the view computes no physics: the contours are level lines drawn on
the grid of H the simulation computed. Dark text on white, as every view.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

from simulation.solvers import action_world
from simulation.observables import readings
from viz.chrome.formatting import number

MARGIN = 46
LEVELS = 9  # contours of H drawn on the phase portrait
TRAIL = 4000  # points of a path drawn at most; longer paths are thinned evenly
PATH = QColor("#1f4e9a")
SECTION = QColor("#a23b2a")
SEPARATRIX = QColor("#c0392b")
PANELS = ("phase portrait", "section", "system")  # the panels a program's `show` may give the whole view
FAINT = QColor("#9aa4b1")


def model(scene, focus=None, kept=None, panel=None):
    """What the view shows, read from simulation.readings: the focus system's row, its phase
    plane, its sections, its trajectory, and its twins. None with no system.

    kept: the model shown before, of the same system. While playing, the phase plane (the
    grid of H on the state now, hundreds of evaluations), the sections and the trajectory are
    read at the slow panels' rate (viz.refresh.SLOW_PANEL_PERIOD) and the frames between show the
    last read; the row, the twins and the laws are read every frame."""
    rows = [r for r in readings.lagrangian_systems(scene) if r["twin_of"] is None]
    if not rows:
        return None
    row = next((r for r in rows if r["name"] == focus), rows[0])
    name = row["name"]
    if kept is not None and kept["row"]["name"] == name and row["time"] >= kept["row"]["time"]:
        heavy = {key: kept.get(key) for key in ("phase", "sections", "trajectory", "strobe")}
    else:
        cuts = [
            readings.section(scene, cut)
            for cut in scene.lagrangian_component().sections
            if readings.section(scene, cut)["system"] == name
        ]
        heavy = {"phase": readings.phase(scene, name, 0), "sections": cuts,
                 "trajectory": readings.trajectory(scene, name)}  # fmt: skip
        record = scene.lagrangian_component().records[name]
        if panel == "phase portrait":  # A2: the grid wide enough for the separatrix
            heavy["phase"] = dict(heavy["phase"], **action_world.portrait(record))
        heavy["strobe"] = action_world.section_points(record) if panel == "section" else None
    record = scene.lagrangian_component().records[name]
    parts = (getattr(record.system, "world", None) or {}).get("particles", [])
    return {
        "row": row,
        "names": [part["name"] for part in parts],
        "others": [r["name"] for r in rows if r["name"] != name],
        **heavy,
        "twins": [t for t in readings.twins(scene) if t["of"] == name],
        "laws": [law for law in readings.laws(scene) if law.get("system") == name],
    }


def extent_of(scene, focus=None, zoom=()):
    """Every place (x, y) the focus system's particles took in the run `scene` holds, thinned: the box the drawing
    keeps while it plays."""
    rows = [r for r in readings.lagrangian_systems(scene) if r["twin_of"] is None]
    if not rows:
        return ()
    name = next((r["name"] for r in rows if r["name"] == focus), rows[0]["name"])
    record = scene.lagrangian_component().records[name]
    history = record.history
    stride = max(1, len(history) // 200)
    found = []
    for _, phase, _ in history[::stride] + [history[-1]]:
        places = record.system.places(list(phase.q), phase.t)
        names = [part["name"] for part in (getattr(record.system, "world", None) or {}).get("particles", [])]
        for name, place in zip(names or [None] * len(places), places):
            if not zoom or name in zoom:
                found.append(tuple(float(getattr(c, "value", c)) for c in place[:2]))
    return tuple(found)


class PhaseView(QWidget):
    """Four panels of one system: its drawing, its phase portrait, its section and its
    phase space in 3D, turned by dragging in the last panel."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(480, 360)
        self._model = None
        self._turn = (0.6, 0.35)  # the 3D panel's yaw and pitch, radians
        self._grab = None
        self._trail = []  # the focus system's places as shown, for its trace (no physics)
        self.panel = None  # A2: "phase portrait", "section" or "system" gives that panel the whole view; None, all four
        self.links = ()  # the header's `link` (rule 6.7.2): names of particles, in pairs
        self.zoom = ()  # the header's `zoom`: the particles the drawing is fitted to; the others may lie outside it
        self.extent = ()  # every place of the run previewed, (x, y), so the drawing holds still while it plays

    def overlay_shown(self):
        """The phase panels carry no field overlay."""
        return False

    def show_state(self, shown):
        """shown: model(scene), or None."""
        if (
            shown is None
            or self._model is None
            or (
                shown["row"]["name"] != self._model["row"]["name"]
                or shown["row"]["time"] < self._model["row"]["time"]
            )
        ):
            self._trail = []
        self._model = shown
        if shown is not None and shown["row"]["places"]:
            self._trail.append([p[:2] for p in shown["row"]["places"]])
            del self._trail[:-TRAIL]
        self.update()

    # --- turning the 3D panel ---------------------------------------------------------

    def _boxes(self):
        w, h = self.width() / 2.0, self.height() / 2.0
        inset = QRectF(MARGIN, 20, w - MARGIN - 12, h - 52)
        return [inset.translated(dx, dy) for dy in (0.0, h) for dx in (0.0, w)]

    def mousePressEvent(self, event):
        if self._boxes()[3].contains(event.position()):
            self._grab = (event.position(), self._turn)

    def mouseMoveEvent(self, event):
        if self._grab is None:
            return
        start, (yaw, pitch) = self._grab
        moved = event.position() - start
        pitch = max(-1.5, min(1.5, pitch + 0.01 * moved.y()))
        self._turn = (yaw + 0.01 * moved.x(), pitch)
        self.update()

    def mouseReleaseEvent(self, event):
        self._grab = None

    # --- painting ---------------------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        painter.fillRect(self.rect(), palette.base())
        ink = palette.text().color()
        if self._model is None:
            painter.setPen(ink)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No systems in the scene")
            painter.end()
            return
        if self.panel in PANELS:  # A2: one panel, the whole view
            whole = QRectF(MARGIN + 10, 30, self.width() - 2 * MARGIN - 20, self.height() - 70)
            if self.panel == "phase portrait":
                self._portrait(painter, whole, ink)
            elif self.panel == "system":
                self._system(painter, whole, ink)
            else:
                self._strobe(painter, whole, ink)
            painter.end()
            return
        boxes = self._boxes()
        self._system(painter, boxes[0], ink)
        self._portrait(painter, boxes[1], ink)
        self._section(painter, boxes[2], ink)
        self._space(painter, boxes[3], ink)
        painter.end()

    def _title(self, painter, box, text, ink):
        painter.setPen(ink)
        painter.drawText(QPointF(box.left(), box.top() - 6), text)

    def _system(self, painter, box, ink):
        row = self._model["row"]
        self._title(painter, box, f"{row['name']} ({row['kind']}, {row['method']})", ink)
        painter.setPen(QPen(FAINT, 1))
        painter.drawRect(box)
        places = [p[:2] for p in row["places"]]
        if not places:
            return
        trace = [p for shown in self._trail for p in shown] + list(self.extent)
        if self.zoom and self.extent:  # the zoomed particles' places over the run alone
            xs, ys = [p[0] for p in self.extent], [p[1] for p in self.extent]
        else:
            xs = [0.0] + [p[0] for p in places + trace]
            ys = [0.0] + [p[1] for p in places + trace]
        span = max(max(xs) - min(xs), max(ys) - min(ys), 1e-12) * 1.3
        cx, cy = 0.5 * (max(xs) + min(xs)), 0.5 * (max(ys) + min(ys))
        frame = _square(box, (cx - span / 2, cx + span / 2, cy - span / 2, cy + span / 2))
        chain = row["kind"] in ("pendulum", "double pendulum", "triple pendulum")
        painter.save()
        painter.setClipRect(box)
        for k in range(len(places)):
            _line(painter, box, frame, [shown[k] for shown in self._trail], QPen(FAINT, 1))
        points = [_map(box, frame, 0.0, 0.0)] + [_map(box, frame, *p) for p in places]
        painter.setPen(QPen(ink, 1))
        painter.drawLine(points[0] + QPointF(-5, 0), points[0] + QPointF(5, 0))
        painter.drawLine(points[0] + QPointF(0, -5), points[0] + QPointF(0, 5))
        if chain:
            painter.setPen(QPen(ink, 2))
            for a, b in zip(points, points[1:]):
                painter.drawLine(a, b)
        named = dict(zip(self._model["names"], points[1:]))
        painter.setPen(QPen(ink, 2.5))
        for a, b in zip(self.links[::2], self.links[1::2]):
            if a in named and b in named:
                painter.drawLine(named[a], named[b])
        painter.setPen(QPen(ink, 1))
        painter.setBrush(PATH)
        for point in points[1:]:
            painter.drawEllipse(point, 6, 6)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if self.panel == "system" and len(named) <= 12:
            painter.setPen(ink)
            for label, point in named.items():
                painter.drawText(point + QPointF(8, -8), label.replace("_", " "))
        painter.restore()
        lines = [f"t = {number(row['time'], 6)} s",
                 f"H = {number(row['hamiltonian'], 9)} J, drift {number(row['hamiltonian_drift'], 3)} J"]  # fmt: skip
        for twin in self._model["twins"]:
            lines.append(f"twin {twin['twin']}: apart {number(twin['separation'], 3)}")
        for law in self._model["laws"]:
            bent = f" ({', '.join(law['bent'])} bent)" if law["bent"] else ""
            lines.append(f"{law['law'].split(': ', 1)[-1]}: {law['verdict']}{bent}")
        painter.setPen(ink)
        for k, text in enumerate(lines):
            painter.drawText(QPointF(box.left() + 6, box.top() + 16 + 15 * k), text)

    def _portrait(self, painter, box, ink):
        phase = self._model["phase"]
        name = phase["coordinate"]
        self._title(painter, box, f"Phase portrait: {name} across, p_{name} up, H's contours", ink)
        frame = (*phase["q_range"], *phase["p_range"])
        _axes(painter, box, frame, ink, name, f"p_{name}")
        grid = phase["hamiltonian"]
        values = [v for line in grid for v in line if v is not None]
        if values:
            low, high = min(values), max(values)
            for k in range(1, LEVELS + 1):
                level = low + (high - low) * k / (LEVELS + 1)
                _contour(painter, box, frame, grid, level, QPen(FAINT, 1))
            _contour(painter, box, frame, grid, self._model["row"]["hamiltonian"], QPen(ink, 1.5))
            for q, p, level in phase.get("separatrix") or ():  # A2: the separatrix through each saddle
                pen = QPen(SEPARATRIX, 2)
                pen.setStyle(Qt.PenStyle.DashLine)
                _contour(painter, box, frame, grid, level, pen)
                painter.setPen(QPen(SEPARATRIX, 2))
                point = _map(box, frame, q, p)
                painter.drawLine(point + QPointF(-5, -5), point + QPointF(5, 5))
                painter.drawLine(point + QPointF(-5, 5), point + QPointF(5, -5))
            if phase.get("separatrix"):
                level = phase["separatrix"][0][2]
                painter.setPen(SEPARATRIX)
                painter.drawText(QPointF(box.right() - 330, box.top() - 6),
                                 f"separatrix (dashed): H = {number(level, 6)} J, saddles marked x")
        _line(painter, box, frame, _thinned(phase["path"]), QPen(PATH, 1.5))
        for cloud in phase["clouds"]:
            loop = cloud.get("loop") or []
            _line(painter, box, frame, [tuple(p) for p in loop], QPen(SECTION, 1))

    def _section(self, painter, box, ink):
        cuts = self._model["sections"]
        if not cuts:
            self._title(
                painter, box, "Poincare's section: none (add one in the Systems panel)", ink
            )
            painter.setPen(QPen(FAINT, 1))
            painter.drawRect(box)
            return
        cut = cuts[0]
        names = cut["names"]
        other = next((k for k, n in enumerate(names) if n != cut["coordinate"]), 0)
        title = (f"Section {cut['name']}: {cut['coordinate']} = {number(cut['value'], 3)}, "
                 f"{len(cut['points'])} points in ({names[other]}, p_{names[other]})")  # fmt: skip
        self._title(painter, box, title, ink)
        turn = cut.get("period")  # an angle that winds is drawn on its circle

        def shown(q):
            return q if not turn else (q + turn / 2) % turn - turn / 2

        points = [(shown(pt["q"][other]), pt["p"][other], pt["energy"]) for pt in cut["points"]]
        if not points:
            _axes(painter, box, (-1.0, 1.0, -1.0, 1.0), ink, names[other], f"p_{names[other]}")
            return
        frame = _framed([(q, p) for q, p, _ in points])
        _axes(painter, box, frame, ink, names[other], f"p_{names[other]}")
        energies = [e for _, _, e in points]
        low, high = min(energies), max(energies)
        painter.setPen(Qt.PenStyle.NoPen)
        for q, p, e in points:
            share = 0.0 if high == low else (e - low) / (high - low)
            painter.setBrush(_shade(share))
            painter.drawEllipse(_map(box, frame, q, p), 2.5, 2.5)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _strobe(self, painter, box, ink):
        """A2: the section of a driven world, the state at each drive period, one small panel a coordinate."""
        strobe = self._model.get("strobe")
        if not strobe or strobe.get("refused"):
            why = strobe["refused"] if strobe else "the world has no one drive period cos(omega t)"
            self._title(painter, box, f"Poincare's section: none ({why})", ink)
            painter.setPen(QPen(FAINT, 1))
            painter.drawRect(box)
            return
        names, points = strobe["names"], strobe["points"]
        count = len(names)
        gap = MARGIN + 14.0
        width = (box.width() - gap * (count - 1)) / count
        side = min(width, box.height() - 40)
        self._title(painter, box, f"Poincare's section: the state at t = k T, T = {number(strobe['period'], 6)} s, "
                                  f"{len(points[0])} periods; each coordinate across, its momentum up", ink)
        p_all = [p for column in points for _, p in column]
        span = max(abs(min(p_all)), abs(max(p_all))) * 1.08 or 1.0
        for k, name in enumerate(names):
            panel = QRectF(box.left() + k * (width + gap), box.top() + 24, side, side)
            frame = (-math.pi, math.pi, -span, span)
            _axes(painter, panel, frame, ink, name, f"p_{name}")
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(PATH)
            for q, p in points[k]:
                painter.drawEllipse(_map(panel, frame, q, p), 2.2, 2.2)
            painter.setBrush(Qt.BrushStyle.NoBrush)

    def _space(self, painter, box, ink):
        path = self._model["trajectory"]
        names = path["names"]
        if len(names) >= 2:
            axes = (f"{names[0]}", f"{names[1]}", f"p_{names[0]}")
            points = [(q[0], q[1], p[0]) for q, p in zip(path["q"], path["p"])]
        else:
            axes = (names[0], f"p_{names[0]}", "t")
            points = [(q[0], p[0], t) for q, p, t in zip(path["q"], path["p"], path["times"])]
        self._title(painter, box, f"Phase space in 3D: {', '.join(axes)} (drag to turn)", ink)
        painter.setPen(QPen(FAINT, 1))
        painter.drawRect(box)
        if len(points) < 2:
            return
        lows = [min(p[k] for p in points) for k in range(3)]
        highs = [max(p[k] for p in points) for k in range(3)]

        def scaled(point):
            return [
                2.0 * (v - lo) / ((hi - lo) or 1.0) - 1.0 for v, lo, hi in zip(point, lows, highs)
            ]

        project = _projector(box, *self._turn)
        corners = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        painter.setPen(QPen(FAINT, 1))
        for a in corners:
            for b in corners:
                if sum(u != v for u, v in zip(a, b)) == 1 and a < b:
                    painter.drawLine(project(a), project(b))
        for k, label in enumerate(axes):
            tip = [-1.0, -1.0, -1.0]
            tip[k] = 1.15
            painter.setPen(ink)
            painter.drawText(project(tip), label)
        trail = [project(scaled(p)) for p in _thinned(points)]
        line = QPainterPath(trail[0])
        for point in trail[1:]:
            line.lineTo(point)
        painter.setPen(QPen(PATH, 1))
        painter.drawPath(line)
        if len(names) >= 2:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(SECTION)
            for cut in self._model["sections"]:
                for pt in cut["points"]:
                    at = scaled((pt["q"][0], pt["q"][1], pt["p"][0]))
                    painter.drawEllipse(project(at), 2.5, 2.5)
            painter.setBrush(Qt.BrushStyle.NoBrush)


# --- drawing helpers --------------------------------------------------------------------


def _map(box, frame, x, y):
    x0, x1, y0, y1 = frame
    u = box.left() + (x - x0) / ((x1 - x0) or 1.0) * box.width()
    v = box.bottom() - (y - y0) / ((y1 - y0) or 1.0) * box.height()
    return QPointF(u, v)


def _square(box, frame):
    """The frame widened on one axis so that a metre is as long across as up."""
    x0, x1, y0, y1 = frame
    per_x, per_y = (x1 - x0) / box.width(), (y1 - y0) / box.height()
    if per_x > per_y:
        grow = 0.5 * (per_x * box.height() - (y1 - y0))
        return x0, x1, y0 - grow, y1 + grow
    grow = 0.5 * (per_y * box.width() - (x1 - x0))
    return x0 - grow, x1 + grow, y0, y1


def _framed(points):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    dx = 0.1 * (max(xs) - min(xs)) or 0.1 * max(abs(xs[0]), 1.0)
    dy = 0.1 * (max(ys) - min(ys)) or 0.1 * max(abs(ys[0]), 1.0)
    return min(xs) - dx, max(xs) + dx, min(ys) - dy, max(ys) + dy


def _axes(painter, box, frame, ink, x_label, y_label):
    painter.setPen(QPen(ink, 1))
    painter.drawRect(box)
    x0, x1, y0, y1 = frame
    painter.drawText(QPointF(box.left(), box.bottom() + 14), number(x0, 3))
    painter.drawText(QPointF(box.right() - 40, box.bottom() + 14), number(x1, 3))
    painter.drawText(QPointF(box.left() + box.width() / 2 - 20, box.bottom() + 14), x_label)
    painter.drawText(QPointF(box.left() - MARGIN + 2, box.top() + 10), number(y1, 3))
    painter.drawText(QPointF(box.left() - MARGIN + 2, box.bottom()), number(y0, 3))
    painter.drawText(QPointF(box.left() + 4, box.top() + 14), y_label)


def _line(painter, box, frame, points, pen):
    if len(points) < 2:
        return
    path = QPainterPath(_map(box, frame, *points[0][:2]))
    for point in points[1:]:
        path.lineTo(_map(box, frame, *point[:2]))
    painter.setPen(pen)
    painter.drawPath(path)


def _thinned(points):
    if len(points) <= TRAIL:
        return list(points)
    stride = len(points) / TRAIL
    return [points[int(k * stride)] for k in range(TRAIL)] + [points[-1]]


def _contour(painter, box, frame, grid, level, pen):
    """The level line of the grid's values at `level`, by marching squares: in each cell,
    each edge whose ends straddle the level holds one crossing, placed by proportion, and
    the crossings are joined in pairs. A drawing of the simulation's numbers, no physics."""
    x0, x1, y0, y1 = frame
    n = len(grid) - 1
    painter.setPen(pen)

    def at(i, j):
        return x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n

    for i in range(n):
        for j in range(n):
            corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            values = [grid[a][b] for a, b in corners]
            if any(v is None for v in values):
                continue
            found = []
            for k in range(4):
                (a, b), (c, d) = corners[k], corners[(k + 1) % 4]
                u, v = values[k], values[(k + 1) % 4]
                if (u - level) * (v - level) < 0.0:
                    share = (level - u) / (v - u)
                    xa, ya = at(a, b)
                    xc, yc = at(c, d)
                    found.append(_map(box, frame, xa + share * (xc - xa), ya + share * (yc - ya)))
            for start, end in zip(found[::2], found[1::2]):
                painter.drawLine(start, end)


def _shade(share):
    """Blue for the lowest energy to red for the highest, both dark enough on white."""
    return QColor(int(40 + 160 * share), 60, int(200 - 160 * share))


def _projector(box, yaw, pitch):
    """Orthographic projection of the cube [-1, 1]^3 turned by yaw about the vertical and
    pitch about the horizontal, into the box."""
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    scale = 0.3 * min(box.width(), box.height())
    centre = box.center()

    def project(point):
        x, y, z = point
        u = cy * x - sy * y
        w = sy * x + cy * y
        v = cp * z - sp * w
        return QPointF(centre.x() + scale * u, centre.y() - scale * v)

    return project
