"""A patch of starting states carried by the integrator's map, beside the scene (A5.44).

Three panels, every number read from simulation.readings.phase_patch:

- The phase plane: the body's place x along the axis across, its momentum p up; the exact
  motion's ellipse through the start, faint; the patch after each whole step so far, its
  outline fainter the older it is, the present one filled; its area over the start's.
- The step in progress, stage by stage: the start's square, then each shear of the map in its
  own colour (a kick a vertical shear, a drift a horizontal one), each stage's area beside its
  label. Forward Euler's drift and kick alone from the start are dashed: its step adds the two
  moves, and its parallelogram is the larger.
- The area over the start's against the step count: measured, dots; the step's determinant
  to the power n, derived for a linear force, a line.

The view computes no physics: it chooses where to draw what the reading gives. Dark text on
white, as every view. Its controls are Scene calls, made through the window.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QPushButton, QVBoxLayout, QWidget

from simulation.observables import readings
from viz.chrome.formatting import number, ticks

MARGIN, GAP, TITLE = 50, 14, 18  # pixels
MAPS = (
    ("velocity verlet", "Leapfrog: half kick, drift, half kick"),
    ("symplectic euler", "Symplectic Euler: kick, drift"),
    ("explicit euler", "Forward Euler"),
    ("rk4", "RK4"),
)
STAGE_COLOURS = {
    "start": "#6a6a6a",
    "half kick": "#1f4e9a",
    "kick": "#1f4e9a",
    "kick alone": "#1f4e9a",
    "drift": "#b4560f",
    "drift alone": "#b4560f",
    "step: both moves added": "#a23b2a",
    "step": "#6b3fa0",
}
SECOND_KICK = "#2e7d4f"  # the leapfrog's second half kick, apart from its first
SHEARS = {
    "half kick": "vertical shear",
    "kick": "vertical shear",
    "kick alone": "vertical shear",
    "drift": "horizontal shear",
    "drift alone": "horizontal shear",
}
PATCH = QColor("#1f4e9a")
ORBIT = QColor("#9aa4b1")


class PatchView(QWidget):
    """The patch's controls over its three panels."""

    def __init__(self, window, parent=None):
        super().__init__(parent)
        self.window = window
        self.setMinimumWidth(420)
        column = QVBoxLayout(self)
        column.setContentsMargins(4, 4, 4, 0)
        row = QHBoxLayout()
        self.chooser = QComboBox()
        for key, text in MAPS:
            self.chooser.addItem(text, key)
        self.chooser.setToolTip("The map that carries the patch, one step after another")
        self.chooser.currentIndexChanged.connect(self._carry)
        self.carry = QPushButton("Carry a patch")
        self.carry.setToolTip(
            "A square of starting states about the selected body's start, carried by the map "
            "chosen (Scene.show_phase_patch)"
        )
        self.carry.clicked.connect(self._carry)
        self.hide_button = QPushButton("Hide")
        self.hide_button.clicked.connect(self._hide)
        row.addWidget(self.chooser, 1)
        row.addWidget(self.carry)
        row.addWidget(self.hide_button)
        column.addLayout(row)
        self.canvas = PatchCanvas()
        column.addWidget(self.canvas, 1)

    def _carry(self, *_):
        scene, body = self.window.scene, self.window.selected
        if body is None:
            return
        shown = scene.phase_patch()
        method = self.chooser.currentData()
        body = shown.body if shown is not None else body

        def call():
            if shown is None:
                return scene.show_phase_patch(body, method=method)
            return scene.show_phase_patch(body, shown.half_place, shown.half_momentum, method,
                                          shown.step, shown.steps, shown.axis)  # fmt: skip

        self.window._attempt("A patch", call)

    def _hide(self):
        self.window._attempt("Hiding the patch", self.window.scene.hide_phase_patch)

    def refresh(self):
        found = readings.phase_patch(self.window.scene)
        if found is not None:
            index = self.chooser.findData(found["method"])
            self.chooser.blockSignals(True)
            self.chooser.setCurrentIndex(index)
            self.chooser.blockSignals(False)
        self.canvas.show_state(found)


class PatchCanvas(QWidget):
    """The three panels, drawn from one reading."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(360)
        self._found = None

    def show_state(self, found):
        self._found = found
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), self.palette().base())
        ink = self.palette().text().color()
        found = self._found
        if found is None:
            painter.setPen(ink)
            painter.drawText(
                self.rect().adjusted(12, 12, -12, -12),
                Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap,
                "No patch. Select a body held by springs and press Carry a patch: a square of "
                "starting states about its start, carried by the map chosen.",
            )
            return
        w, h = self.width(), self.height()
        top = self._headline(painter, ink, found) + TITLE
        plane = QRectF(MARGIN, top, 0.5 * w - MARGIN - GAP, h - top - 36)
        right = plane.right() + GAP + MARGIN
        legend = 15 * len(found["stages"]) + 4
        tall = h - top - legend - 2 * 36 - TITLE
        stages = QRectF(right, top + legend, w - right - 10, 0.55 * tall)
        areas = QRectF(right, stages.bottom() + 36 + TITLE, w - right - 10, 0.45 * tall)
        self._plane(painter, ink, plane, found)
        self._stages(painter, ink, stages, found)
        self._areas(painter, ink, areas, found)

    def _headline(self, painter, ink, found):
        painter.setPen(ink)
        now = found["patches"][found["now"]]
        text = (
            f"{found['body']} carried by {found['name']}, h = {number(found['step'], 4)} s"
            + (f", h ω = {number(found['theta'], 4)}" if found["theta"] is not None else "")
            + f": after {now['n']} steps the area is {number(now['ratio'], 10)} of the start's"
        )
        wrap = Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap
        box = painter.boundingRect(QRectF(8, 2, self.width() - 16, 60), wrap, text)
        painter.drawText(box, wrap, text)
        bottom = box.bottom() + 4
        flags = found["flags"]
        if flags:
            painter.setPen(QColor("#b3261e"))
            note = "Outside A5.44, drawn still: " + "; ".join(flags)
            box = painter.boundingRect(QRectF(8, bottom, self.width() - 16, 60), wrap, note)
            painter.drawText(box, wrap, note)
            bottom = box.bottom() + 4
        return bottom

    def _plane(self, painter, ink, rect, found):
        upto = found["patches"][: found["now"] + 1]
        points = [p for patch in found["patches"] for p in patch["points"]]
        points += found["orbit"] or []
        to = _frame(painter, ink, rect, points, "x (m)", "p (kg m/s)")
        _title(painter, ink, rect, "phase plane: the patch after each step")
        if found["orbit"]:
            painter.setPen(QPen(ORBIT, 1.2, Qt.PenStyle.DashLine))
            painter.drawPolyline(QPolygonF([to(p) for p in found["orbit"]]))
        painter.setPen(ink)
        key = (
            "dashed: the exact motion's ellipse through the patch's centre"
            if found["orbit"]
            else "no exact orbit drawn: the force is not linear across the patch"
        )
        painter.drawText(QRectF(rect.left() + 6, rect.top() + 4, rect.width() - 12, 16),
                         Qt.AlignmentFlag.AlignLeft, key)  # fmt: skip
        current = upto[-1]
        count = len(upto)
        for k, patch in enumerate(upto):
            shade = QColor(PATCH)
            shade.setAlpha(40 + int(140 * (k + 1) / count))
            painter.setPen(QPen(shade, 1.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPolygon(QPolygonF([to(p) for p in patch["points"]]))
        fill = QColor(PATCH)
        fill.setAlpha(70)
        painter.setPen(QPen(PATCH, 2.0))
        painter.setBrush(QBrush(fill))
        painter.drawPolygon(QPolygonF([to(p) for p in current["points"]]))
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _stages(self, painter, ink, rect, found):
        stages = found["stages"]
        points = [p for stage in stages for p in stage["points"]]
        to = _frame(painter, ink, rect, points, "x (m)", "p (kg m/s)")
        line = rect.top() - 15 * len(stages) - 4
        _title(painter, ink, QRectF(rect.left(), line, rect.width(), 1),
               f"step {found['stage_step']}, stage by stage")  # fmt: skip
        for k, stage in enumerate(stages):
            second = stage["label"] == "half kick" and k > 1  # the leapfrog's closing half kick
            colour = QColor(SECOND_KICK if second else STAGE_COLOURS.get(stage["label"], "#1c1c1c"))
            dashed = stage["label"].endswith("alone")
            pen = QPen(colour, 1.6 if k else 1.2)
            if dashed:
                pen.setStyle(Qt.PenStyle.DashLine)
            fill = QColor(colour)
            fill.setAlpha(0 if dashed or k == 0 else 28)
            painter.setPen(pen)
            painter.setBrush(QBrush(fill))
            painter.drawPolygon(QPolygonF([to(p) for p in stage["points"]]))
            painter.setPen(colour)
            shear = SHEARS.get(stage["label"])
            name = stage["label"] + (f" ({shear})" if shear else "")
            label = f"{k}. {name}: area {number(stage['area'], 10)} J s"
            painter.drawText(QRectF(rect.left(), line, rect.width(), 16),
                             Qt.AlignmentFlag.AlignLeft, label)  # fmt: skip
            line += 15
        # One state followed through the step: the square's lower left corner, an arrow from
        # where each stage takes it from (the stage before for a composition of shears, the
        # step's start for forward Euler's moves and RK4) to where it puts it.
        chained = found["method"] in ("velocity verlet", "symplectic euler")
        corner = to(stages[0]["points"][0])
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(STAGE_COLOURS["start"])))
        painter.drawEllipse(corner, 3.0, 3.0)
        for k in range(1, len(stages)):
            stage = stages[k]
            second = stage["label"] == "half kick" and k > 1
            colour = QColor(SECOND_KICK if second else STAGE_COLOURS.get(stage["label"], "#1c1c1c"))
            tail = to(stages[k - 1 if chained else 0]["points"][0])
            _arrow(painter, tail, to(stage["points"][0]), colour)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _areas(self, painter, ink, rect, found):
        patches = found["patches"]
        n_max = max(1, patches[-1]["n"])
        values = [p["ratio"] - 1.0 for p in patches] + [
            p["predicted"] - 1.0 for p in patches if p["predicted"] is not None
        ]
        low, high = min(values + [0.0]), max(values + [0.0])
        if high - low < 1e-13:
            low, high = -1e-13, 1e-13
        pad = 0.08 * (high - low)
        low, high = low - pad, high + pad
        _title(painter, ink, rect, "area over the start's, less 1, against the step count")
        painter.setPen(QPen(ink, 1.0))
        painter.drawRect(rect)

        def to(n, value):
            return QPointF(
                rect.left() + rect.width() * n / n_max,
                rect.bottom() - rect.height() * (value - low) / (high - low),
            )

        for value in ticks(low, high, 4):
            y = to(0, value).y()
            painter.drawText(QRectF(rect.left() - MARGIN, y - 8, MARGIN - 4, 16),
                             Qt.AlignmentFlag.AlignRight, number(value, 3))  # fmt: skip
        for n in ticks(0, n_max, 5):
            x = to(n, low).x()
            painter.drawText(QRectF(x - 20, rect.bottom() + 2, 40, 14),
                             Qt.AlignmentFlag.AlignHCenter, number(n, 4))  # fmt: skip
        predicted = [
            to(p["n"], p["predicted"] - 1.0) for p in patches if p["predicted"] is not None
        ]
        if predicted:
            painter.setPen(QPen(ORBIT, 1.6))
            painter.drawPolyline(QPolygonF(predicted))
        painter.setPen(Qt.PenStyle.NoPen)
        for p in patches:
            painter.setBrush(QBrush(PATCH if p["n"] <= found["now"] else ORBIT))
            painter.drawEllipse(to(p["n"], p["ratio"] - 1.0), 2.6, 2.6)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(ink)
        det = found["per_step"]
        note = (
            f"dots: measured; line: det^n - 1, det = {number(det, 10)} a step"
            if det is not None
            else "dots: measured; the force is not linear across the patch: no det"
        )
        painter.drawText(QRectF(rect.left(), rect.bottom() + 16, rect.width(), 16),
                         Qt.AlignmentFlag.AlignLeft, note)  # fmt: skip


def _arrow(painter, tail, head, colour):
    """A straight arrow from `tail` to `head` in pixels, its head a filled triangle."""
    dx, dy = head.x() - tail.x(), head.y() - tail.y()
    length = (dx * dx + dy * dy) ** 0.5  # pixels: where to draw, no physics
    if length < 4.0:
        return
    ux, uy = dx / length, dy / length
    painter.setPen(QPen(colour, 1.6))
    painter.drawLine(tail, head)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(colour))
    back = QPointF(head.x() - 9.0 * ux, head.y() - 9.0 * uy)
    painter.drawPolygon(QPolygonF([
        head,
        QPointF(back.x() - 4.0 * uy, back.y() + 4.0 * ux),
        QPointF(back.x() + 4.0 * uy, back.y() - 4.0 * ux),
    ]))  # fmt: skip


def _title(painter, ink, rect, text):
    painter.setPen(ink)
    painter.drawText(QRectF(rect.left(), rect.top() - TITLE - 2, rect.width(), TITLE),
                     Qt.AlignmentFlag.AlignLeft, text)  # fmt: skip


def _frame(painter, ink, rect, points, x_name, p_name):
    """Draw the panel's box and ticks round `points`; return the map from (x, p) to pixels."""
    xs, ps = [p[0] for p in points], [p[1] for p in points]
    x0, x1, p0, p1 = min(xs), max(xs), min(ps), max(ps)
    dx, dp = (x1 - x0) or 1.0, (p1 - p0) or 1.0
    x0, x1, p0, p1 = x0 - 0.06 * dx, x1 + 0.06 * dx, p0 - 0.06 * dp, p1 + 0.06 * dp
    painter.setPen(QPen(ink, 1.0))
    painter.drawRect(rect)

    def to(point):
        return QPointF(
            rect.left() + rect.width() * (point[0] - x0) / (x1 - x0),
            rect.bottom() - rect.height() * (point[1] - p0) / (p1 - p0),
        )

    quiet = QColor(ink)
    quiet.setAlpha(60)
    for value in ticks(x0, x1, 5):
        x = to((value, p0)).x()
        painter.setPen(quiet)
        painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
        painter.setPen(ink)
        painter.drawText(QRectF(x - 30, rect.bottom() + 2, 60, 14),
                         Qt.AlignmentFlag.AlignHCenter, number(value, 4))  # fmt: skip
    for value in ticks(p0, p1, 5):
        y = to((x0, value)).y()
        painter.setPen(quiet)
        painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
        painter.setPen(ink)
        painter.drawText(QRectF(rect.left() - MARGIN, y - 8, MARGIN - 4, 16),
                         Qt.AlignmentFlag.AlignRight, number(value, 4))  # fmt: skip
    painter.drawText(QRectF(rect.left(), rect.bottom() + 14, rect.width(), 14),
                     Qt.AlignmentFlag.AlignHCenter, x_name)  # fmt: skip
    painter.save()
    painter.translate(rect.left() - MARGIN + 2, rect.center().y())
    painter.rotate(-90)
    painter.drawText(QRectF(-60, 0, 120, 14), Qt.AlignmentFlag.AlignHCenter, p_name)
    painter.restore()
    return to
