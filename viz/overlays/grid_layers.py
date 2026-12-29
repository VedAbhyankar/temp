"""The field layers of a Yee grid on the plane: E and c B drawn as the run plays (Tier 11c).

For each field, the component across the plane is a colour map (blue below zero, white at
zero, red above, symmetric about zero) and the components in the plane are arrows, longest
where the field is largest. One map is drawn at a time, either field's; each field's arrows
are a switch of their own. A legend names the field, its unit, the value at each end of the
map's bar and the value of the longest arrow. Beside it, in the Fields page, the share of the
field held as E and as B, so that a disturbance in E is seen making B and back.

Drawing only: every number is readings.grid_layers' (simulation/fields_that_move.py); nothing
is computed here but pixels. GridLayersOverlay joins the plane's overlays (viz.space_view), its
switch in the Show menu, and GridLayersPage the drawer's Readings.
"""

import math
import time

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QImage, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QCheckBox, QComboBox, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from simulation.observables import readings
from viz.chrome.formatting import number
from viz.chrome.widgets import caption

NEGATIVE = (33, 102, 172)  # the map's blue, below zero
POSITIVE = (178, 24, 43)  # the map's red, above zero
ARROW_COLOURS = {"E": QColor(180, 83, 9), "B": QColor(27, 120, 55)}
WASH = 150  # the map's opacity, so the grid lines and bodies stay seen
NAMES = {"E": "E", "B": "c B"}
BAR = (150, 10)  # pixels: the legend bar's length and height


def shade(share):
    """The map's colour at `share` of the largest value, from -1 to 1: white at 0."""
    share = max(-1.0, min(1.0, share))
    end = POSITIVE if share >= 0.0 else NEGATIVE
    mix = abs(share)
    red, green, blue = (round(255 + mix * (e - 255)) for e in end)
    return QColor(red, green, blue, round(WASH * min(1.0, 0.15 + 0.85 * mix)))


class GridLayersOverlay:
    """E and c B of the scene's grid, drawn over the plane after the bodies."""

    def __init__(self):
        self.reading = None  # readings.grid_layers' answer, or None
        self.map_of = "B"  # "E", "B" or None
        self.arrows_of = {"E": True, "B": False}

    def show_state(self, snapshot):
        """GridLayersPage gives the overlay its reading; the snapshot has none."""

    def show_layers(self, reading):
        self.reading = reading

    def points(self):
        """The grid's two corners, so that a fitted view shows the whole grid."""
        if self.reading is None:
            return []
        (x0, x1), (y0, y1) = self.reading["extent"]
        return [(x0, y0), (x1, y1)]

    def paint(self, painter, projection, view):
        reading = self.reading
        if reading is None:
            return
        ink = view.palette().text().color()
        (x0, x1), (y0, y1) = reading["extent"]
        corner, far = projection.to_screen(x0, y1), projection.to_screen(x1, y0)
        painter.setPen(QPen(ink, 1.0, Qt.PenStyle.DashLine))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(QRectF(QPointF(*corner), QPointF(*far)))
        legend = []
        shown = self.map_of
        if shown and reading[shown]["map"] is None:  # a grid holds the component for one field
            shown = next((f for f in ("E", "B") if reading[f]["map"] is not None), None)
        if shown:
            layer = reading[shown]["map"]
            _draw_map(painter, projection, layer, layer["largest"])
            legend.append(("map", shown, layer["largest"]))
        for field in ("E", "B"):
            vectors = reading[field]["arrows"]
            if self.arrows_of[field] and vectors:
                _draw_arrows(
                    painter, projection, vectors, reading[field]["largest_in_plane"], field
                )
                legend.append(("arrows", field, reading[field]["largest_in_plane"]))
        _draw_legend(painter, view, ink, legend, reading)


def _draw_map(painter, projection, layer, largest):
    values = layer["values"]
    ny, nx = len(values), len(values[0])
    image = QImage(nx, ny, QImage.Format.Format_ARGB32)
    for j, row in enumerate(values):
        for i, value in enumerate(row):
            image.setPixelColor(i, ny - 1 - j, shade(value / largest if largest > 0.0 else 0.0))
    x0, y0 = layer["origin"]
    half = 0.5 * layer["cell_m"]
    left, top = projection.to_screen(x0 - half, y0 + (ny - 1) * layer["cell_m"] + half)
    right, bottom = projection.to_screen(x0 + (nx - 1) * layer["cell_m"] + half, y0 - half)
    painter.drawImage(QRectF(QPointF(left, top), QPointF(right, bottom)), image)


def _draw_arrows(painter, projection, vectors, largest, field):
    if largest <= 0.0 or len(vectors) < 2:
        return
    spacing = abs(vectors[1][0] - vectors[0][0]) or abs(vectors[-1][1] - vectors[0][1])
    reach = 0.9 * spacing * projection.scale  # pixels: the longest arrow fills its place
    colour = ARROW_COLOURS[field]
    painter.setPen(QPen(colour, 1.4))
    painter.setBrush(QBrush(colour))
    for x, y, vx, vy in vectors:
        size = math.hypot(vx, vy)
        if size <= 1e-3 * largest:
            continue
        start = QPointF(*projection.to_screen(x, y))
        length = reach * size / largest
        unit = QPointF(vx / size, -vy / size)  # the screen's y runs down
        tip = QPointF(start.x() + unit.x() * length, start.y() + unit.y() * length)
        painter.drawLine(start, tip)
        head = min(6.0, 0.5 * length)
        back = QPointF(-unit.x() * head, -unit.y() * head)
        side = QPointF(-unit.y() * 0.5 * head, unit.x() * 0.5 * head)
        painter.drawPolygon(QPolygonF([tip, tip + back + side, tip + back - side]))
    painter.setBrush(Qt.BrushStyle.NoBrush)


def _draw_legend(painter, view, ink, legend, reading):
    """A card at the foot of the view: each layer drawn, its unit and its largest value, and
    the grid's time."""
    if not legend:
        return
    metrics = painter.fontMetrics()
    line = metrics.height()
    lines = [
        f"grid {reading['name']}: t = {number(reading['time_s'], 5)} s, "
        f"{reading['steps']} steps, c = {number(reading['speed_m_per_s'], 6)} m/s"
    ]
    for kind, field, largest in legend:
        what = "colour map of the component across the plane" if kind == "map" else "arrows"
        lines.append(f"{NAMES[field]} (V/m), {what}: largest {number(largest, 3)}")
    for flag in reading["what_ifs"]:
        lines.append(f"what if: {flag}")
    bar_wide, bar_high = BAR
    wide = max(metrics.horizontalAdvance(text) for text in lines) + 14
    high = (
        len(lines) * line
        + 8
        + (bar_high + line + 4 if any(k == "map" for k, _, _ in legend) else 0)
    )
    card = QRectF(8, view.height() - 24 - high, wide, high)
    backing = QColor(view.palette().base().color())
    backing.setAlpha(232)
    painter.setPen(QPen(QColor(ink.red(), ink.green(), ink.blue(), 70), 0.8))
    painter.setBrush(QBrush(backing))
    painter.drawRoundedRect(card, 4, 4)
    painter.setPen(ink)
    top = card.top() + 4
    for text in lines:
        painter.drawText(QPointF(card.left() + 7, top + metrics.ascent()), text)
        top += line
    for kind, field, largest in legend:
        if kind != "map":
            continue
        bar = QRectF(card.left() + 7, top + 2, bar_wide, bar_high)
        for k in range(int(bar_wide)):
            painter.fillRect(QRectF(bar.left() + k, bar.top(), 1.0, bar_high),
                             shade(2.0 * k / (bar_wide - 1) - 1.0))  # fmt: skip
        painter.setPen(QPen(ink, 0.8))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(bar)
        painter.drawText(
            QPointF(bar.left(), bar.bottom() + metrics.ascent() + 1), f"-{number(largest, 3)}"
        )
        label = f"{number(largest, 3)}"
        painter.drawText(QPointF(bar.right() - metrics.horizontalAdvance(label),
                                 bar.bottom() + metrics.ascent() + 1), label)  # fmt: skip
        painter.drawText(QPointF(bar.right() + 6, bar.bottom()), f"{NAMES[field]}, V/m")


class ShareBar(QWidget):
    """The shares of the field held as E and as B, one bar split in two."""

    def __init__(self):
        super().__init__()
        self.shares = (0.0, 0.0)
        self.setMinimumHeight(22)

    def show_shares(self, shares):
        self.shares = shares
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        ink = self.palette().text().color()
        width, height = self.width() - 2, self.height() - 4
        electric = self.shares[0] * width
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(ARROW_COLOURS["E"]))
        painter.drawRect(QRectF(1, 2, electric, height))
        painter.setBrush(QBrush(ARROW_COLOURS["B"]))
        painter.drawRect(QRectF(1 + electric, 2, width - electric, height))
        painter.setPen(QColor(255, 255, 255))
        painter.drawText(QRectF(4, 2, width, height), Qt.AlignmentFlag.AlignVCenter,
                         f"E {100 * self.shares[0]:.1f}%")  # fmt: skip
        painter.drawText(QRectF(1, 2, width - 3, height),
                         Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight,
                         f"B {100 * self.shares[1]:.1f}%")  # fmt: skip
        painter.setPen(QPen(ink, 0.8))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(QRectF(0.5, 1.5, width + 1, height + 1))
        painter.end()


class GridLayersPage(QWidget):
    """The Fields page: which layers are drawn, and the numbers the run reads now."""

    MAPS = (("c B across the plane", "B"), ("E across the plane", "E"), ("no map", None))

    def __init__(self, window, overlay):
        super().__init__()
        self.window, self.overlay = window, overlay
        self.heading = caption()
        self.numbers = caption()
        self.map_choice = QComboBox()
        for text, field in self.MAPS:
            self.map_choice.addItem(text, field)
        self.map_choice.activated.connect(lambda _: self._chosen())
        self.arrows = {}
        row = QHBoxLayout()
        row.addWidget(QLabel("Colour map:"))
        row.addWidget(self.map_choice)
        for field in ("E", "B"):
            box = QCheckBox(f"{NAMES[field]} arrows")
            box.setChecked(overlay.arrows_of[field])
            box.clicked.connect(lambda _=False: self._chosen())
            self.arrows[field] = box
            row.addWidget(box)
        row.addStretch(1)
        self.share_bar = ShareBar()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 8)
        layout.addWidget(self.heading)
        layout.addLayout(row)
        layout.addWidget(self.share_bar)
        layout.addWidget(self.numbers)
        layout.addStretch(1)
        self._due = 0.0

    def _chosen(self):
        self.overlay.map_of = self.map_choice.currentData()
        for field, box in self.arrows.items():
            self.overlay.arrows_of[field] = box.isChecked()
        self.window.plane.update()

    def refresh(self, scene, playing=False):
        """Read the grid again, and while playing no more often than reading it allows."""
        if playing and time.monotonic() < self._due and self.overlay.reading is not None:
            return
        started = time.monotonic()
        found = readings.grid_layers(scene)
        self._due = time.monotonic() + max(0.1, 3.0 * (time.monotonic() - started))
        self.overlay.show_layers(found)
        if found is None:
            return
        self.heading.setText(
            "E and c B, both in V/m, on the plane of the grid. Where E changes in time, "
            "Ampère-Maxwell's law makes B round it; where B changes, Faraday's law makes E "
            "round that: the bar shows the field held as E and as B, estimated (plain sums of "
            "squares at the nodes), trading as the disturbance spreads at c."
        )
        self.share_bar.show_shares(found["energy_shares"])
        self.numbers.setText(
            f"t = {number(found['time_s'], 6)} s after {found['steps']} steps of "
            f"{number(found['courant'] * found['cell_m'] / found['speed_m_per_s'], 4)} s "
            f"(S = {number(found['courant'], 3)}, cell {number(found['cell_m'], 4)} m, "
            f"{found['boundary'][0]} edges); largest value of either field "
            f"{number(found['largest_V_per_m'], 4)} V/m."
        )
        self.window.plane.update()
