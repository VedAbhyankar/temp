"""Bodies turning in three axes (Tier 6), drawn in the solid view: each body's three principal
axes from its centre, which stays put, each arrow named by its moment; its angular momentum L
and its angular velocity ω, in the scene's axes. Three switches in the Show menu, one for each.

Every direction and number is read from simulation.system_readings.spinning_rows: the axes as
the body's orientation turns them, L and ω in the scene's axes. The longer of L and ω is drawn
at a fixed reach, the other to the same scale, so their ratio reads from the picture; each
arrow's own size is its label.
"""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPen

from simulation.observables import system_readings
from viz.chrome.formatting import number

AXIS_COLOURS = (QColor(190, 40, 40), QColor(30, 130, 60), QColor(40, 80, 200))  # I1, I2, I3
MOMENTUM = QColor(130, 30, 150)  # L
VELOCITY = QColor(0, 130, 140)  # ω
REACH = 1.4  # the longer of L and ω, in the scene's units; the principal axes are unit vectors
PARTS = ("axes", "momentum", "velocity")


class SpinOverlay:
    """One part of the bodies turning in space: "axes", "momentum" or "velocity". Read with each
    snapshot from system_readings.spinning_rows of the scene `source()` gives; painted after the
    bodies, from the body's centre at the origin (A6.21)."""

    def __init__(self, source, part):
        if part not in PARTS:
            raise ValueError(f"a spin overlay is one of {PARTS}, not {part!r}")
        self.source, self.part = source, part
        self.rows = []

    def show_state(self, snapshot):
        self.rows = system_readings.spinning_rows(self.source())

    def points(self):
        """Each arrow's tip, for fitting the view."""
        return [tip for row in self.rows for tip, _, _ in self.arrows(row)]

    def arrows(self, row):
        """The arrows this part draws for a body: (tip, colour, label), each tip in the scene's
        axes from the centre; none where a vector is zero."""
        if self.part == "axes":
            for k, axis in enumerate(row["axes"]):
                tip = tuple(c["value"] for c in axis["components"])
                moment = number(row["moments"][k]["value"], 4)
                yield tip, AXIS_COLOURS[k], f"I{k + 1} = {moment} kg m²"
            return
        vector = row["angular_momentum"] if self.part == "momentum" else row["angular_velocity"]
        size = vector["magnitude"]["value"]
        longest = max(row["angular_momentum"]["magnitude"]["value"],
                      row["angular_velocity"]["magnitude"]["value"])  # fmt: skip
        if size <= 0.0 or longest <= 0.0:
            return
        scale = REACH * size / longest
        tip = tuple(scale * c["value"] / size for c in vector["components"])
        if self.part == "momentum":
            yield tip, MOMENTUM, f"L = {number(size, 4)} kg m²/s"
        else:
            yield tip, VELOCITY, f"ω = {number(size, 4)} rad/s"

    def paint(self, painter, projection, view):
        ink = view.palette().text().color()
        origin = QPointF(*projection.to_screen(0.0, 0.0, 0.0)[:2])
        for row in self.rows:
            if self.part == "axes":
                painter.setPen(ink)
                painter.drawText(origin + QPointF(6, 14), f"{row['name']}: its centre, fixed")
            for tip, colour, label in self.arrows(row):
                end = QPointF(*projection.to_screen(*tip)[:2])
                painter.setPen(QPen(colour, 2.0))
                painter.drawLine(origin, end)
                painter.setBrush(QBrush(colour))
                painter.drawEllipse(end, 3.0, 3.0)
                painter.setPen(ink)
                painter.drawText(end + QPointF(6, -4), label)
        painter.setBrush(Qt.BrushStyle.NoBrush)  # the views after it draw their own fills
