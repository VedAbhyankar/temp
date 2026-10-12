"""The spacetime diagram: each body's world line, ct up and x along, read in a chosen frame.

It draws readings.spacetime(scene, frame): each body's recorded events, carried to the frame
the slider sets by Lorentz's transformation, nominal values for drawing (A13.23). Light runs
at 45°, a flash as a line at that slope. Dots on each world line mark its own clock's ticks,
at a chosen share of the run, so a moving clock's ticks spread apart. The frame slider runs
from −0.99 c to 0.99 c along x; the readout gives β, γ and the rapidity. Nothing here moves
or computes the motion: the view reads the scene.
"""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QLabel, QSlider, QVBoxLayout, QWidget

from simulation import readings

INK, FAINT, LIGHT = QColor("#222222"), QColor("#BBBBBB"), QColor("#E69F00")
TICKS = 10  # clock ticks drawn on a world line over the run
NOTE = "Choose Einstein's mechanics before a run: world lines are drawn in a relativistic scene."


class SpacetimeCanvas(QWidget):
    """The diagram itself: world lines from readings.spacetime, in plain numbers."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 300)
        self.lines, self.beta, self.note = {}, 0.0, NOTE

    def show_lines(self, lines, beta, note=None):
        self.lines, self.beta, self.note = lines, beta, note
        self.update()

    def _bounds(self):
        xs = [p[1] for line in self.lines.values() for p in line["points"]]
        cts = [p[0] for line in self.lines.values() for p in line["points"]]
        if not xs:
            return -1.0, 1.0, 0.0, 1.0
        span = max(max(xs) - min(xs), max(cts) - min(cts), 1e-12)
        mid_x, mid_ct = (max(xs) + min(xs)) / 2, (max(cts) + min(cts)) / 2
        half = 0.55 * span  # one scale on both axes keeps light at 45°
        return mid_x - half, mid_x + half, mid_ct - half, mid_ct + half

    def paintEvent(self, event):  # noqa: N802 (Qt's name)
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("white"))
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(INK)
        if self.note:
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.note)
            return
        x0, x1, t0, t1 = self._bounds()
        w, h, m = self.width(), self.height(), 36
        size = min(w, h) - 2 * m

        def at(ct, x):
            return QPointF(m + (x - x0) / (x1 - x0) * size, h - m - (ct - t0) / (t1 - t0) * size)

        painter.setPen(QPen(FAINT, 1))
        painter.drawRect(int(m), int(h - m - size), int(size), int(size))
        painter.setPen(INK)
        painter.drawText(int(m), int(h - m + 16), f"x (m), frame at {self.beta:+.2f} c")
        painter.drawText(4, int(h - m - size - 6), "ct (m)")
        for line in self.lines.values():
            points = line["points"]
            colour = LIGHT if line["flash"] else QColor(line["color"])
            painter.setPen(QPen(colour, 2))
            for a, b in zip(points, points[1:]):
                painter.drawLine(at(a[0], a[1]), at(b[0], b[1]))
            self._ticks(painter, line, at, colour)
            if line.get("event") and points:  # a named event: a dot where the frame puts it
                painter.setBrush(colour)
                painter.drawEllipse(at(points[0][0], points[0][1]), 4, 4)
                painter.setBrush(Qt.BrushStyle.NoBrush)
            if points:
                painter.setPen(INK)
                painter.drawText(at(points[-1][0], points[-1][1]) + QPointF(4, -4), line["name"])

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
                ct, x = p[0] + share * (q[0] - p[0]), p[1] + share * (q[1] - p[1])
                painter.drawEllipse(at(ct, x), 3, 3)
                k += 1


class SpacetimeView(QWidget):
    """The diagram, the frame slider and the mechanics' switch."""

    def __init__(self, window, parent=None):
        super().__init__(parent)
        self.window = window
        self.canvas = SpacetimeCanvas()
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(-99, 99)
        self.slider.setToolTip("Read the scene from a frame moving along x at this share of c")
        self.slider.valueChanged.connect(self.refresh)
        self.readout = QLabel()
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
        layout = QVBoxLayout(self)
        layout.addWidget(self.einstein)
        layout.addWidget(self.gravity)
        layout.addLayout(row)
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
            self.canvas.show_lines({}, beta, NOTE)
            return
        found = readings.moving_frame(scene, f"{beta:.2f}")
        self.readout.setText(
            f"β {beta:+.2f}, γ {found['gamma'].value:.4f}, rapidity {found['rapidity'].value:+.4f}"
        )
        if not scene.relativistic:
            self.canvas.show_lines({}, beta, NOTE)
            return
        self.canvas.show_lines(readings.spacetime(scene, found["velocity"]), beta)
