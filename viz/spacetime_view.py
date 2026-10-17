"""The spacetime diagram of one spatial axis: ct up, x along, read in a chosen frame.

It draws only what simulation/spacetime_readings.diagram returns: each body's world line as a band of its ranges,
each named event as its box, the light cone of the picked event, the boosted frame's ct′ and x′ axes with its line of
simultaneity through that event, and each pair of the picked event and the others marked timelike, spacelike,
lightlike or undecided. Light runs at 45°, a flash as a line at that slope. Dots on each world line mark its own
clock's ticks, at the chosen share of the run. The frame slider runs from −0.99 c to 0.99 c along x; the readout gives
β, γ and the rapidity (readings.moving_frame). The picker chooses the event whose cone and pairs are drawn; the check
boxes choose which overlays the reading returns. Nothing here moves or computes the motion: the view reads the scene.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QCheckBox, QComboBox, QHBoxLayout, QLabel, QSlider, QVBoxLayout, QWidget

from simulation import readings
from simulation import spacetime_readings as sr

INK, FAINT, LIGHT = QColor("#222222"), QColor("#BBBBBB"), QColor("#E69F00")
CONE, AXES, SIMULTANEOUS = QColor("#777777"), QColor("#0072B2"), QColor("#009E73")
KINDS = {"timelike": QColor("#222222"), "spacelike": QColor("#0072B2"), "lightlike": QColor("#E69F00"),
         "undecided": QColor("#888888")}  # fmt: skip
TICKS = 10  # clock ticks drawn on a world line over the run
MARGIN = 36  # pixels around the square diagram
BAND_ALPHA = 70  # the range band's opacity, out of 255
NOTE = "Choose Einstein's mechanics before a run: world lines are drawn in a relativistic scene."
NO_EVENT = "(no event)"


def _colour(name):
    """A body's colour from the scene (a name or a hex code), or a dark grey when it has none."""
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


class SpacetimeCanvas(QWidget):
    """The diagram itself: the readings of sr.diagram, in plain numbers."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 300)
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
        w, h, m = self.width(), self.height(), MARGIN
        size = min(w, h) - 2 * m
        square = QRectF(m, h - m - size, size, size)

        def at(ct, x):
            return QPointF(m + (x - x0) / (x1 - x0) * size, h - m - (ct - t0) / (t1 - t0) * size)

        painter.setPen(QPen(FAINT, 1))
        painter.drawRect(square)
        painter.setPen(INK)
        painter.drawText(int(m), int(h - m + 16), f"x (m), frame at {self.out['beta']:+.2f} c")
        painter.drawText(4, int(h - m - size - 6), "ct (m)")
        painter.save()
        painter.setClipRect(square)  # the overlays run past the square; they are cut at its edge
        self._draw_cone(painter, at)
        self._draw_frame(painter, at)
        self._draw_bands(painter, at)
        self._draw_lines(painter, at)
        painter.restore()
        self._draw_events(painter, at)
        self._draw_pairs(painter, at)

    def _polyline(self, painter, pen, points, at):
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolyline(QPolygonF([at(ct, x) for ct, x in points]))

    def _draw_cone(self, painter, at):
        """The light cone of the observer: ct - ct_e = ±(x - x_e), two dashed lines through it."""
        cone = self.out["cone"]
        if cone is None:
            return
        for name in ("future", "past"):
            self._polyline(painter, QPen(CONE, 1, Qt.PenStyle.DashLine), cone[name], at)
        observer = self._event(self.observer)
        if observer is not None:
            painter.setPen(QPen(INK, 1))
            painter.setBrush(INK)
            painter.drawEllipse(at(observer["ct"][0], observer["x"][0]), 4, 4)
            painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_frame(self, painter, at):
        """The boosted frame's ct′ axis (s, βs), its x′ axis (βs, s), and the line of simultaneity through the observer."""
        axes = self.out["axes"]
        if axes is not None:
            self._polyline(painter, QPen(AXES, 1, Qt.PenStyle.DashLine), axes["ct"], at)
            self._polyline(painter, QPen(AXES, 1, Qt.PenStyle.DotLine), axes["x"], at)
            ct_end, x_end = axes["ct"][-1]
            painter.setPen(AXES)
            painter.drawText(at(ct_end, x_end) + QPointF(4, -4), "ct′")
            ct_end, x_end = axes["x"][-1]
            painter.drawText(at(ct_end, x_end) + QPointF(4, -4), "x′")
        if self.out["simultaneity"] is not None:
            self._polyline(painter, QPen(SIMULTANEOUS, 1, Qt.PenStyle.DashDotLine), self.out["simultaneity"], at)

    def _draw_bands(self, painter, at):
        """Each world line as a band: between consecutive samples, the convex hull of their range boxes."""
        for line in self.out["lines"]:
            colour = QColor(LIGHT) if line["flash"] else _colour(line["color"])
            colour.setAlpha(BAND_ALPHA)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(colour)
            for p, q in zip(line["points"], line["points"][1:]):
                corners = _box_corners(p[0][0], p[0][1], p[1][0], p[1][1])
                corners += _box_corners(q[0][0], q[0][1], q[1][0], q[1][1])
                hull = _hull(corners)
                if len(hull) >= 3:
                    painter.drawPolygon(QPolygonF([at(ct, x) for ct, x in hull]))
            painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_lines(self, painter, at):
        for line in self.out["lines"]:
            colour = LIGHT if line["flash"] else _colour(line["color"])
            centres = [(p[0][0], p[1][0]) for p in line["points"]]
            if centres:
                self._polyline(painter, QPen(colour, 2), centres, at)
            self._ticks(painter, line, at, colour)
            if centres:
                painter.setPen(INK)
                ct, x = centres[-1]
                painter.drawText(at(ct, x) + QPointF(4, -4), line["name"])

    def _ticks(self, painter, line, at, colour):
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

    def _draw_events(self, painter, at):
        """Each named event as its box: its ct and place ranges, with its centre marked."""
        for e in self.out["events"]:
            (ct, rct), (x, rx) = e["ct"], e["x"]
            corner_a, corner_b = at(ct - rct, x - rx), at(ct + rct, x + rx)
            box = QRectF(corner_a, corner_b).normalized()
            if box.width() < 6:
                box = box.adjusted(-3, 0, 3, 0)
            if box.height() < 6:
                box = box.adjusted(0, -3, 0, 3)
            painter.setPen(QPen(INK, 1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(box)
            painter.setBrush(INK)
            painter.drawEllipse(at(ct, x), 2, 2)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(INK)
            painter.drawText(box.topRight() + QPointF(4, -4), e["name"])

    def _event(self, name):
        for e in self.out["events"]:
            if e["name"] == name:
                return e
        return None

    def _draw_pairs(self, painter, at):
        """The picked event against each other: a line in its kind's style, labelled with the kind."""
        if self.observer is None or not self.out["pairs"]:
            return
        origin = self._event(self.observer)
        if origin is None:
            return
        start = at(origin["ct"][0], origin["x"][0])
        for name, kind in self.out["pairs"].items():
            other = self._event(name)
            if other is None:
                continue
            end = at(other["ct"][0], other["x"][0])
            style = {"spacelike": Qt.PenStyle.DashLine, "undecided": Qt.PenStyle.DotLine}.get(kind, Qt.PenStyle.SolidLine)
            painter.setPen(QPen(KINDS[kind], 2, style))
            painter.drawLine(start, end)
            painter.setPen(KINDS[kind])
            painter.drawText((start + end) / 2 + QPointF(4, 12), f"{name}: {kind}")


class SpacetimeView(QWidget):
    """The diagram, the frame slider, the event picker, the overlay boxes and the mechanics' switches."""

    def __init__(self, window, parent=None):
        super().__init__(parent)
        self.window = window
        self.canvas = SpacetimeCanvas()
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(-99, 99)
        self.slider.setToolTip("Read the scene from a frame moving along x at this share of c")
        self.slider.valueChanged.connect(self.refresh)
        self.readout = QLabel()
        self.picker = QComboBox()
        self.picker.setToolTip("The event whose light cone is drawn, and from which each pair is marked")
        self.picker.currentIndexChanged.connect(self.refresh)
        self.cone = QCheckBox("Light cone of the picked event")
        self.frame = QCheckBox("Boosted ct′ and x′ axes, and the line of simultaneity")
        self.pairs = QCheckBox("Pair marks: timelike, spacelike, lightlike, undecided")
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
        row = QHBoxLayout()
        row.addWidget(QLabel("Seen from a frame moving at"))
        row.addWidget(self.slider, 1)
        row.addWidget(self.readout)
        picks = QHBoxLayout()
        picks.addWidget(QLabel("Event"))
        picks.addWidget(self.picker)
        picks.addWidget(self.cone)
        picks.addWidget(self.frame)
        picks.addWidget(self.pairs)
        picks.addStretch(1)
        layout = QVBoxLayout(self)
        layout.addWidget(self.einstein)
        layout.addWidget(self.gravity)
        layout.addLayout(row)
        layout.addLayout(picks)
        layout.addWidget(self.canvas, 1)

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

    def refresh(self):
        scene = self.window.scene
        for box, on in ((self.einstein, scene.relativistic),
                        (self.gravity, scene.gravity_at_light_speed)):  # fmt: skip
            box.blockSignals(True)
            box.setChecked(on)
            box.blockSignals(False)
        beta = self.slider.value() / 100.0
        if scene.axes == 1:
            self.readout.setText("")
            self.canvas.show_diagram(None, None, NOTE)
            return
        found = readings.moving_frame(scene, f"{beta:.2f}")
        self.readout.setText(
            f"β {beta:+.2f}, γ {found['gamma'].value:.4f}, rapidity {found['rapidity'].value:+.4f}"
        )
        if not scene.relativistic:
            self.canvas.show_diagram(None, None, NOTE)
            return
        self._sync_events(scene)
        observer = self._observer()
        out = sr.diagram(scene, found["velocity"], observer=observer, shown=self._shown())
        self.canvas.show_diagram(out, observer, NOTE)
