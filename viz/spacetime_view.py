"""The spacetime diagram of one spatial axis: ct up, x along, read in a chosen frame.

It draws only what simulation/spacetime_readings.diagram returns: each body's world line as a band of its ranges,
each named event as its box, numbered, the light cone of the picked event, the boosted frame's ct′ and x′ axes with its
line of simultaneity through that event, and each pair of the picked event and the others marked timelike, spacelike,
lightlike or undecided. The square diagram takes the height its panel gives it, with one scale on ct and x, so light
runs at 45°; a key beside it names each body's colour, each event's number and each overlay's line. The frame slider
runs from −0.99 c to 0.99 c along x; the readout gives β, γ and the rapidity (readings.moving_frame), and the title
names the frame. The picker chooses the event whose cone and pairs are drawn; the check boxes choose which overlays
the reading returns. Nothing here moves or computes the motion: the view reads the scene.
"""

from math import ceil, floor, log10

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from simulation import readings
from simulation import spacetime_readings as sr

INK, FAINT = QColor("#222222"), QColor("#BBBBBB")
FLASH = QColor("#E69F00")  # a flash of light, a line at 45°
CONE = QColor("#E0C23A")  # the observer's light cone: dashed, light yellow
AXES = QColor("#56B4E9")  # the boosted frame's ct′ and x′ axes
SIMULTANEOUS = QColor("#009E73")  # the line of simultaneity through the observer
BODY_COLOURS = [QColor(c) for c in ("#D55E00", "#CC79A7", "#332288", "#882255", "#8C564B", "#44AA99")]
KIND_COLOURS = {"timelike": INK, "spacelike": QColor("#0072B2"), "lightlike": FLASH,
                "undecided": QColor("#888888")}  # fmt: skip
KIND_STYLES = {"timelike": Qt.PenStyle.SolidLine, "spacelike": Qt.PenStyle.DashLine,
               "lightlike": Qt.PenStyle.SolidLine, "undecided": Qt.PenStyle.DotLine}  # fmt: skip
TICKS = 10  # clock ticks drawn on a world line over the run
TOP, BOTTOM, LEFT, GAP, RIGHT, KEY_WIDTH = 46, 46, 64, 28, 12, 260  # pixels around the square and beside it
BAND_ALPHA = 70  # the range band's opacity, out of 255
NOTE = "Choose Einstein's mechanics before a run: world lines are drawn in a relativistic scene."
NO_EVENT = "(no event)"


def _colour(name):
    """A colour from a name or a hex code, or a dark grey when it is not one."""
    colour = QColor(name) if name else QColor("#444444")
    return colour if colour.isValid() else QColor("#444444")


def _hull(points):
    """The convex hull of a few (x, y) points, counter-clockwise, by the monotone chain."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _box_corners(ct, rct, x, rx):
    """The four corners of an event's range box, in (ct, x)."""
    return [(ct + sc * rct, x + sx * rx) for sc in (-1.0, 1.0) for sx in (-1.0, 1.0)]


def _nice_step(span, target=6):
    """A step of 1, 2 or 5 times a power of ten, giving about `target` ticks across `span`."""
    raw = span / target
    magnitude = 10.0 ** floor(log10(raw))
    for multiple in (1.0, 2.0, 5.0, 10.0):
        if multiple * magnitude >= raw:
            return multiple * magnitude
    return 10.0 * magnitude


def _ticks_in(low, high, step):
    """The multiples of `step` in [low, high], at most 60 of them."""
    return [k * step for k in range(ceil(low / step), floor(high / step) + 1)][:60]


def _label(value):
    """A tick's number in metres: plain for everyday sizes, in powers of ten for the rest."""
    return f"{value:.1e}" if (abs(value) >= 1e4 or (value != 0 and abs(value) < 1e-2)) else f"{value:g}"


class SpacetimeCanvas(QWidget):
    """The diagram itself: the readings of sr.diagram, in plain numbers."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(420, 320)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.out, self.observer, self.note = None, None, NOTE

    def show_diagram(self, out, observer=None, note=NOTE):
        self.out, self.observer, self.note = out, observer, note
        self.update()

    def _bounds(self):
        """The square drawn: every world line's range and every event's box, on one scale for both axes."""
        cts, xs = [], []
        for line in self.out["lines"]:
            for (ct, rct), (x, rx) in line["points"]:
                cts += [ct - rct, ct + rct]
                xs += [x - rx, x + rx]
        for e in self.out["events"]:
            cts += [e["ct"][0] - e["ct"][1], e["ct"][0] + e["ct"][1]]
            xs += [e["x"][0] - e["x"][1], e["x"][0] + e["x"][1]]
        if not cts:
            return -1.0, 1.0, -1.0, 1.0
        span = max(max(xs) - min(xs), max(cts) - min(cts), 1e-12)
        mid_x, mid_ct = (max(xs) + min(xs)) / 2, (max(cts) + min(cts)) / 2
        half = 0.55 * span  # one scale on both axes keeps light at 45°
        return mid_x - half, mid_x + half, mid_ct - half, mid_ct + half

    def paintEvent(self, event):  # noqa: N802 (Qt's name)
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("white"))
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(INK)
        if self.out is None:
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.note or NOTE)
            return
        x0, x1, t0, t1 = self._bounds()
        w, h = self.width(), self.height()
        size = max(60.0, min(h - TOP - BOTTOM, w - LEFT - GAP - KEY_WIDTH - RIGHT))  # fills the height it can
        square = QRectF(LEFT, TOP, size, size)

        def at(ct, x):
            return QPointF(LEFT + (x - x0) / (x1 - x0) * size, TOP + size - (ct - t0) / (t1 - t0) * size)

        palette = {line["name"]: BODY_COLOURS[i % len(BODY_COLOURS)] for i, line in enumerate(self.out["lines"])}
        numbers = {e["name"]: i + 1 for i, e in enumerate(self.out["events"])}
        self._title(painter, LEFT, 24)
        painter.setPen(QPen(INK, 1))
        painter.drawText(QPointF(LEFT, TOP - 10), "ct (m)")
        painter.drawText(QPointF(LEFT + size - 40, TOP + size + 34), "x (m)")
        painter.setPen(QPen(FAINT, 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(square)
        self._axis_ticks(painter, at, x0, x1, t0, t1)
        painter.save()
        painter.setClipRect(square)  # the overlays run past the square; they are cut at its edge
        self._draw_cone(painter, at)
        names = self._draw_frame(painter, at, square)
        self._draw_bands(painter, at, palette)
        self._draw_lines(painter, at, palette)
        self._draw_pairs(painter, at)
        painter.restore()
        self._draw_names(painter, names, square)
        self._draw_events(painter, at, numbers)
        self._draw_key(painter, LEFT + size + GAP, TOP, palette, numbers)

    def _title(self, painter, x, y):
        font = painter.font()
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(INK)
        painter.drawText(QPointF(x, y), f"seen from the frame moving at {self.out['beta']:+.2f} c along x")
        font.setBold(False)
        painter.setFont(font)

    def _polyline(self, painter, pen, points, at):
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolyline(QPolygonF([at(ct, x) for ct, x in points]))

    def _axis_ticks(self, painter, at, x0, x1, t0, t1):
        """Ticks with their numbers on the bottom edge (x) and the left edge (ct)."""
        painter.setPen(QPen(INK, 1))
        for v in _ticks_in(x0, x1, _nice_step(x1 - x0)):
            p = at(t0, v)
            painter.drawLine(p, p + QPointF(0, 4))
            painter.drawText(QRectF(p.x() - 30, p.y() + 5, 60, 14), Qt.AlignmentFlag.AlignHCenter, _label(v))
        for v in _ticks_in(t0, t1, _nice_step(t1 - t0)):
            p = at(v, x0)
            painter.drawLine(p, p - QPointF(4, 0))
            painter.drawText(QRectF(p.x() - 62, p.y() - 7, 56, 14),
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, _label(v))  # fmt: skip

    def _draw_cone(self, painter, at):
        """The light cone of the observer: ct - ct_e = ±(x - x_e), two dashed lines through it."""
        cone = self.out["cone"]
        if cone is None:
            return
        for name in ("future", "past"):
            self._polyline(painter, QPen(CONE, 2, Qt.PenStyle.DashLine), cone[name], at)

    def _draw_frame(self, painter, at, square):
        """The boosted frame's ct′ axis (s, βs), its x′ axis (βs, s), and the line of simultaneity through the observer,
        each with its name inside the square at the end nearest the top or the edge."""
        axes = self.out["axes"]
        names = []
        if axes is not None:
            self._polyline(painter, QPen(AXES, 2, Qt.PenStyle.DashLine), axes["ct"], at)
            self._polyline(painter, QPen(AXES, 2, Qt.PenStyle.DotLine), axes["x"], at)
            names += [self._end_point(at, square, axes["ct"], "ct′", AXES),
                      self._end_point(at, square, axes["x"], "x′", AXES)]  # fmt: skip
        if self.out["simultaneity"] is not None:
            self._polyline(painter, QPen(SIMULTANEOUS, 1.5, Qt.PenStyle.DashDotLine), self.out["simultaneity"], at)
        return [name for name in names if name is not None]

    @staticmethod
    def _end_point(at, square, points, text, colour):
        """The name of an axis at its last point inside the square (the points run from far past to far future)."""
        for ct, x in reversed(points):
            p = at(ct, x)
            if square.contains(p):
                return p, text, colour
        return None

    @staticmethod
    def _draw_names(painter, names, square):
        """Axis names beside their points, outside the clip: to the right of a point, or to its left at the right edge."""
        for p, text, colour in names:
            x = p.x() + 6 if p.x() < square.right() - 40 else p.x() - 44
            painter.setPen(colour)
            painter.drawText(QPointF(x, p.y() - 6), text)

    def _draw_bands(self, painter, at, palette):
        """Each world line as a band: between consecutive samples, the convex hull of their range boxes."""
        for line in self.out["lines"]:
            colour = FLASH if line["flash"] else palette[line["name"]]
            fill = QColor(colour)
            fill.setAlpha(BAND_ALPHA)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(fill)
            for p, q in zip(line["points"], line["points"][1:]):
                corners = _box_corners(p[0][0], p[0][1], p[1][0], p[1][1])
                corners += _box_corners(q[0][0], q[0][1], q[1][0], q[1][1])
                hull = _hull(corners)
                if len(hull) >= 3:
                    painter.drawPolygon(QPolygonF([at(ct, x) for ct, x in hull]))
            painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_lines(self, painter, at, palette):
        for line in self.out["lines"]:
            colour = FLASH if line["flash"] else palette[line["name"]]
            centres = [(p[0][0], p[1][0]) for p in line["points"]]
            if centres:
                self._polyline(painter, QPen(colour, 2.5), centres, at)
            self._clock_ticks(painter, line, at, colour)

    def _clock_ticks(self, painter, line, at, colour):
        """Dots where the body's own clock reads k/TICKS of its last reading."""
        clock, points = line["clock"], line["points"]
        if line["flash"] or len(clock) < 2 or len(points) != len(clock) or clock[-1][1] <= 0:
            return
        painter.setPen(QPen(colour, 1))
        painter.setBrush(colour)
        step, k = clock[-1][1] / TICKS, 1
        for (_, tau_a), (_, tau_b), p, q in zip(clock, clock[1:], points, points[1:]):
            while k * step <= tau_b and k <= TICKS:
                share = 0.0 if tau_b == tau_a else (k * step - tau_a) / (tau_b - tau_a)
                ct = p[0][0] + share * (q[0][0] - p[0][0])
                x = p[1][0] + share * (q[1][0] - p[1][0])
                painter.drawEllipse(at(ct, x), 3, 3)
                k += 1
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_pairs(self, painter, at):
        """The picked event against each other: a line in its kind's colour and style (the key names the kinds)."""
        if self.observer is None or not self.out["pairs"]:
            return
        origin = self._event(self.observer)
        if origin is None:
            return
        start = at(origin["ct"][0], origin["x"][0])
        for name, kind in self.out["pairs"].items():
            other = self._event(name)
            if other is not None:
                painter.setPen(QPen(KIND_COLOURS[kind], 2, KIND_STYLES[kind]))
                painter.drawLine(start, at(other["ct"][0], other["x"][0]))

    def _draw_events(self, painter, at, numbers):
        """Each named event as its box, with its centre marked and its number beside it."""
        for e in self.out["events"]:
            (ct, rct), (x, rx) = e["ct"], e["x"]
            box = QRectF(at(ct - rct, x - rx), at(ct + rct, x + rx)).normalized()
            if box.width() < 6:
                box = box.adjusted(-3, 0, 3, 0)
            if box.height() < 6:
                box = box.adjusted(0, -3, 0, 3)
            painter.setPen(QPen(INK, 2 if e["name"] == self.observer else 1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(box)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(INK)
            painter.drawEllipse(at(ct, x), 2.5, 2.5)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            font = painter.font()
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(INK)
            painter.drawText(box.topRight() + QPointF(3, -3), str(numbers[e["name"]]))
            font.setBold(False)
            painter.setFont(font)

    def _key_row(self, painter, x, y, pen, text):
        """One key line: a short stroke in `pen` (None for text alone), then its text. Returns the next row's y."""
        if pen is not None:
            painter.setPen(pen)
            painter.drawLine(QPointF(x, y + 8), QPointF(x + 22, y + 8))
        painter.setPen(INK)
        painter.drawText(QPointF(x + 30, y + 12), text)
        return y + 16

    def _key_heading(self, painter, x, y, text):
        font = painter.font()
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(INK)
        painter.drawText(QPointF(x, y + 12), text)
        font.setBold(False)
        painter.setFont(font)
        return y + 21

    def _draw_key(self, painter, x, y, palette, numbers):
        """The key beside the square: each body's colour, each event's number, each overlay's line and the pair kinds."""
        y = self._key_heading(painter, x, y, "Key")
        for line in self.out["lines"]:
            colour = FLASH if line["flash"] else palette[line["name"]]
            label = line["name"] + (" (light)" if line["flash"] else "")
            y = self._key_row(painter, x, y, QPen(colour, 3), label)
        y += 8
        y = self._key_heading(painter, x, y, "Events")
        for e in self.out["events"]:
            mark = "  (observer)" if e["name"] == self.observer else ""
            y = self._key_row(painter, x, y, None, f"{numbers[e['name']]}  {e['name']}{mark}")
        y += 8
        y = self._key_heading(painter, x, y, "Overlays")
        if self.out["cone"] is not None:
            y = self._key_row(painter, x, y, QPen(CONE, 2, Qt.PenStyle.DashLine), "light cone of the observer")
        if self.out["axes"] is not None:
            y = self._key_row(painter, x, y, QPen(AXES, 2, Qt.PenStyle.DashLine), "frame's ct′ axis")
            y = self._key_row(painter, x, y, QPen(AXES, 2, Qt.PenStyle.DotLine), "frame's x′ axis")
        if self.out["simultaneity"] is not None:
            y = self._key_row(painter, x, y, QPen(SIMULTANEOUS, 1.5, Qt.PenStyle.DashDotLine), "simultaneity")
        if self.out["pairs"] and self.observer is not None:
            y += 8
            y = self._key_heading(painter, x, y, f"Pairs with {numbers[self.observer]}")
            for name, kind in self.out["pairs"].items():
                pen = QPen(KIND_COLOURS[kind], 2, KIND_STYLES[kind])
                y = self._key_row(painter, x, y, pen, f"{numbers[name]}  {name}: {kind}")

    def _event(self, name):
        for e in self.out["events"]:
            if e["name"] == name:
                return e
        return None


class SpacetimeWindow(QWidget):
    """The same diagram in its own window, which grows with the window's size: the panel's height is limited by the
    scene above it, so the larger picture is one click away."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Spacetime diagram")
        self.resize(1000, 760)
        self.canvas = SpacetimeCanvas()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(self.canvas)


class SpacetimeView(QWidget):
    """The diagram, the frame slider, the event picker, the overlay boxes and the mechanics' switches."""

    def __init__(self, window, parent=None):
        super().__init__(parent)
        self.window = window
        self.canvas = SpacetimeCanvas()
        self._own = None  # the diagram in its own window, made on the first click
        self.own_button = QPushButton("Diagram in its own window")
        self.own_button.setToolTip("The same diagram, in a window that grows with its size")
        self.own_button.clicked.connect(self._open_own_window)
        self.give_window = QCheckBox("Give the window to the diagram")
        self.give_window.setToolTip("Hide the scene's views above the drawer, so the diagram takes the height")
        self.give_window.toggled.connect(self._give_window)
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(-99, 99)
        self.slider.setToolTip("Read the scene from a frame moving along x at this share of c")
        self.slider.valueChanged.connect(self.refresh)
        self.readout = QLabel()
        self.picker = QComboBox()
        self.picker.setToolTip("The event whose light cone is drawn, and from which each pair is marked")
        self.picker.currentIndexChanged.connect(self.refresh)
        self.cone = QCheckBox("Light cone of the picked event")
        self.frame = QCheckBox("Frame's ct′, x′ axes and simultaneity")
        self.pairs = QCheckBox("Pair marks with the picked event")
        for box in (self.cone, self.frame, self.pairs):
            box.setChecked(True)
            box.toggled.connect(self.refresh)
        self.einstein = QCheckBox("Einstein's mechanics (chosen before a run)")
        self.einstein.setToolTip("Newton's mechanics or Einstein's, for every body (A13.19)")
        self.einstein.toggled.connect(self._mechanics)
        self.gravity = QCheckBox("Gravity at light's speed (chosen before a run)")
        self.gravity.setToolTip(
            "Each body pulled toward the others' retarded places, the pull's change at c (A13.30)"
        )
        self.gravity.toggled.connect(self._gravity)
        column = QVBoxLayout()  # the controls beside the diagram, so the diagram takes the panel's height
        column.addWidget(self.einstein)
        column.addWidget(self.gravity)
        column.addWidget(QLabel("Seen from a frame moving at"))
        column.addWidget(self.slider)
        column.addWidget(self.readout)
        column.addWidget(QLabel("Event"))
        column.addWidget(self.picker)
        column.addWidget(self.cone)
        column.addWidget(self.frame)
        column.addWidget(self.pairs)
        column.addWidget(self.own_button)
        column.addWidget(self.give_window)
        column.addStretch(1)
        controls = QWidget()
        controls.setLayout(column)
        controls.setMaximumWidth(340)
        layout = QHBoxLayout(self)
        layout.addWidget(self.canvas, 1)
        layout.addWidget(controls)

    def _give_window(self, on):
        """The window's "spacetime" layout: the scene's views step aside and the diagram takes the height (a window call)."""
        self.window.set_scene_layout("spacetime" if on else "full")

    def _mechanics(self, on):
        scene = self.window.scene
        if scene.relativistic == on:
            return
        try:
            scene.set_relativity(on)
        except ValueError as reason:  # a run under way, or a body the scene refuses (A13.19)
            self.einstein.blockSignals(True)
            self.einstein.setChecked(scene.relativistic)
            self.einstein.blockSignals(False)
            self.window.statusBar().showMessage(str(reason))
            return
        self.window.refresh()

    def _gravity(self, on):
        scene = self.window.scene
        if scene.gravity_at_light_speed == on:
            return
        try:
            scene.set_gravity_at_light_speed(on)
        except ValueError as reason:  # a Newtonian scene, or a run under way (A13.30)
            self.gravity.blockSignals(True)
            self.gravity.setChecked(scene.gravity_at_light_speed)
            self.gravity.blockSignals(False)
            self.window.statusBar().showMessage(str(reason))
            return
        self.window.refresh()

    def _sync_events(self, scene):
        """The picker lists the scene's named events, the first one picked when the last pick is gone."""
        names = list(scene.events().keys())
        current = self.picker.currentText()
        self.picker.blockSignals(True)
        self.picker.clear()
        self.picker.addItems([NO_EVENT] + names)
        if current in names:
            self.picker.setCurrentText(current)
        elif names:
            self.picker.setCurrentIndex(1)
        self.picker.blockSignals(False)

    def _observer(self):
        text = self.picker.currentText()
        return None if text in ("", NO_EVENT) else text

    def _shown(self):
        """The overlays the reading returns, as its check boxes ask."""
        shown = []
        if self.cone.isChecked():
            shown.append("cone")
        if self.frame.isChecked():
            shown += ["axes", "simultaneity"]
        if self.pairs.isChecked():
            shown.append("pairs")
        return tuple(shown)

    def _open_own_window(self):
        if self._own is None:
            self._own = SpacetimeWindow()
        self._own.show()
        self._own.raise_()
        self.refresh()

    def _show(self, out, observer=None):
        """Give the diagram's readings to this view's canvas, and to its own window when that is open."""
        self.canvas.show_diagram(out, observer, NOTE)
        if self._own is not None and self._own.isVisible():
            self._own.canvas.show_diagram(out, observer, NOTE)

    def refresh(self):
        scene = self.window.scene
        for box, on in ((self.einstein, scene.relativistic),
                        (self.gravity, scene.gravity_at_light_speed)):  # fmt: skip
            box.blockSignals(True)
            box.setChecked(on)
            box.blockSignals(False)
        self.give_window.blockSignals(True)
        self.give_window.setChecked(getattr(self.window, "scene_layout", "full") == "spacetime")
        self.give_window.blockSignals(False)
        beta = self.slider.value() / 100.0
        if scene.axes == 1:
            self.readout.setText("")
            self._show(None)
            return
        found = readings.moving_frame(scene, f"{beta:.2f}")
        self.readout.setText(
            f"β {beta:+.2f}, γ {found['gamma'].value:.4f}, rapidity {found['rapidity'].value:+.4f}"
        )
        if not scene.relativistic:
            self._show(None)
            return
        self._sync_events(scene)
        observer = self._observer()
        out = sr.diagram(scene, found["velocity"], observer=observer, shown=self._shown())
        self._show(out, observer)
