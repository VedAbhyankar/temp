"""The track: the one straight line Tier 0's bodies move along, drawn upright
or across. Each body has its own lane beside the line so bodies at one place
stay visible; the lanes are drawing only, never a second axis. A body is drawn
at its simulated position, with a bar for its error range, and a hollow ring
at the calculator's position; dashed lines mark watched places; strobe marks
show where each body was at equal intervals of time. Wheel to zoom, drag to
pan, double-click to fit, click a body to select it."""

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from viz.formatting import number, ticks

MARGIN = 46  # pixels between the widget's edge and the drawn line's ends
BODY = 8  # a body's radius in pixels
PICK = 14  # how close a click must be to select a body


class TrackView(QWidget):
    object_clicked = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 220)
        self.setMouseTracking(True)
        self.vertical = True
        self.show_calculator = True
        self.show_ranges = True
        self._bodies = []
        self._watches = []
        self._strobe = {}
        self._extents = {}
        self._selected = None
        self._range = None  # (low, high) in metres once a person zooms or pans
        self._drag = None

    # --- data -------------------------------------------------------------------------

    def show_state(self, snapshot, watch_rows, strobe=None, selected=None, extents=None):
        """Draw the scene as `snapshot` reads it; `extents` holds each body's
        lowest and highest recorded position, so the fitted view shows the whole
        run."""
        self._bodies = snapshot["objects"]
        self._watches = [w for w in watch_rows if w["kind"] == "position"]
        self._strobe = strobe or {}
        self._extents = extents or {}
        self._selected = selected
        self.update()

    def set_vertical(self, vertical):
        self.vertical = vertical
        self.update()

    def fit(self):
        """Forget any zoom or pan: show everything again."""
        self._range = None
        self.update()

    # --- geometry ---------------------------------------------------------------------

    def _auto_range(self):
        values = []
        for body in self._bodies:
            x = body["x"]
            values += [
                x["value"] - x["radius"],
                x["value"] + x["radius"],
                body["calculator_x"]["value"],
            ]
        values += [w["target"]["value"] for w in self._watches]
        for low, high in self._extents.values():
            values += [low, high]
        for marks in self._strobe.values():
            values += marks
        if not values:
            return -1.0, 10.0
        low, high = min(values), max(values)
        if high - low < 1.0:
            middle = 0.5 * (low + high)
            low, high = middle - 0.5, middle + 0.5
        pad = 0.08 * (high - low)
        return low - pad, high + pad

    def visible_range(self):
        return self._range or self._auto_range()

    def _length(self):
        return (self.height() if self.vertical else self.width()) - 2 * MARGIN

    def to_screen(self, x):
        """The pixel along the line for position x."""
        low, high = self.visible_range()
        fraction = (x - low) / (high - low)
        if self.vertical:
            return self.height() - MARGIN - fraction * self._length()
        return MARGIN + fraction * self._length()

    def to_position(self, pixel):
        low, high = self.visible_range()
        if self.vertical:
            fraction = (self.height() - MARGIN - pixel) / self._length()
        else:
            fraction = (pixel - MARGIN) / self._length()
        return low + fraction * (high - low)

    def _lane(self, index):
        """The pixel across the line for body `index`'s lane: lanes side by side
        beside an upright line, stacked just above a line drawn across."""
        count = max(1, len(self._bodies))
        if self.vertical:
            spacing = min(110.0, max(28.0, (self.width() - 2 * MARGIN - 80) / count))
            return MARGIN + 70 + spacing * (index + 0.5)
        axis = self.height() - MARGIN
        spacing = min(60.0, max(22.0, (axis - 30) / count))
        return axis - 34 - spacing * index

    def _point(self, along, across):
        return QPointF(across, along) if self.vertical else QPointF(along, across)

    # --- drawing ----------------------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        painter.fillRect(self.rect(), palette.base())
        ink = palette.text().color()
        quiet = QColor(ink)
        quiet.setAlpha(110)
        self._draw_axis(painter, ink, quiet)
        self._draw_watches(painter, quiet)
        for index, body in enumerate(self._bodies):
            self._draw_body(painter, index, body, ink)
        if not self._bodies:
            painter.setPen(quiet)
            painter.drawText(
                self.rect(), Qt.AlignmentFlag.AlignCenter, "No bodies: add one, or load a preset."
            )
        painter.end()

    def _draw_axis(self, painter, ink, quiet):
        low, high = self.visible_range()
        axis = MARGIN + 34 if self.vertical else self.height() - MARGIN
        painter.setPen(QPen(ink, 1.5))
        painter.drawLine(
            self._point(self.to_screen(low), axis), self._point(self.to_screen(high), axis)
        )
        font = QFont(painter.font())
        font.setPointSizeF(max(7.0, font.pointSizeF() - 1))
        painter.setFont(font)
        for value in ticks(low, high, 8):
            along = self.to_screen(value)
            painter.setPen(QPen(ink if value == 0.0 else quiet, 2.0 if value == 0.0 else 1.0))
            painter.drawLine(self._point(along, axis - 5), self._point(along, axis + 5))
            label = f"{number(value, 6)} m"
            if self.vertical:
                painter.drawText(
                    QRectF(2, along - 8, axis - 9, 16),
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                    label,
                )
            else:
                painter.drawText(
                    QRectF(along - 40, axis + 7, 80, 16), Qt.AlignmentFlag.AlignCenter, label
                )
        painter.setPen(ink)
        title = "x (m), up is +x" if self.vertical else "x (m) →"
        painter.drawText(QRectF(4, 4, 220, 18), Qt.AlignmentFlag.AlignLeft, title)

    def _draw_watches(self, painter, quiet):
        """A dashed line at each watched place; watches at one place share the line and
        stack their labels."""
        pen = QPen(quiet, 1.0, Qt.PenStyle.DashLine)
        stacked = {}
        for watch in self._watches:
            along = round(self.to_screen(watch["target"]["value"]))
            row = stacked.setdefault(along, 0)
            stacked[along] += 1
            painter.setPen(pen)
            if self.vertical:
                if row == 0:
                    painter.drawLine(QPointF(MARGIN + 34, along), QPointF(self.width() - 6, along))
                top = along - 17 - 15 * row
                painter.drawText(
                    QRectF(self.width() - 260, top, 254, 15),
                    Qt.AlignmentFlag.AlignRight,
                    watch["label"],
                )
            else:
                if row == 0:
                    painter.drawLine(QPointF(along, 6), QPointF(along, self.height() - MARGIN))
                painter.drawText(
                    QRectF(along + 4, 6 + 15 * row, 260, 15),
                    Qt.AlignmentFlag.AlignLeft,
                    watch["label"],
                )

    def _draw_body(self, painter, index, body, ink):
        color = QColor(body["color"])
        across = self._lane(index)
        x = body["x"]
        along = self.to_screen(x["value"])
        faded = QColor(color)
        faded.setAlpha(90)
        for mark in self._strobe.get(body["id"], []):
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(faded))
            painter.drawEllipse(self._point(self.to_screen(mark), across), 3.0, 3.0)
        if self.show_ranges:
            low, high = self.to_screen(x["value"] - x["radius"]), self.to_screen(
                x["value"] + x["radius"]
            )
            if abs(high - low) >= 1.0:
                painter.setPen(QPen(color, 3.0))
                painter.drawLine(
                    self._point(low, across + BODY + 4), self._point(high, across + BODY + 4)
                )
        if self.show_calculator:
            painter.setPen(QPen(ink, 1.2, Qt.PenStyle.DotLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(
                self._point(self.to_screen(body["calculator_x"]["value"]), across),
                BODY + 3,
                BODY + 3,
            )
        painter.setPen(QPen(ink, 2.5 if body["id"] == self._selected else 0.8))
        painter.setBrush(QBrush(color))
        painter.drawEllipse(self._point(along, across), BODY, BODY)
        painter.setPen(ink)
        v = body["v"]["value"]
        if self.vertical and len(self._bodies) > 1:
            # Lanes side by side: a name centred above each disc, so labels never run into
            # the next lane; the readings are in the Readings panel.
            wide = painter.fontMetrics().horizontalAdvance(body["name"])
            painter.drawText(QPointF(across - wide / 2, along - BODY - 5), body["name"])
            return
        text = f"{body['name']}  x = {number(x['value'], 5)} m  v = {number(v, 4)} m/s"
        wide = painter.fontMetrics().horizontalAdvance(text)
        if self.vertical:
            left = across + BODY + 8
            left = left if left + wide < self.width() - 4 else across - BODY - 8 - wide
            painter.drawText(QPointF(left, along + 4), text)
        else:
            left = along + BODY + 4
            left = left if left + wide < self.width() - 4 else along - BODY - 4 - wide
            painter.drawText(QPointF(left, across - BODY - 2), text)

    # --- mouse ------------------------------------------------------------------------

    def _along(self, position):
        return position.y() if self.vertical else position.x()

    def wheelEvent(self, event):
        low, high = self.visible_range()
        anchor = self.to_position(self._along(event.position()))
        factor = 0.85 if event.angleDelta().y() > 0 else 1 / 0.85
        self._range = (anchor - (anchor - low) * factor, anchor + (high - anchor) * factor)
        self.update()

    def mousePressEvent(self, event):
        for index, body in enumerate(self._bodies):
            spot = self._point(self.to_screen(body["x"]["value"]), self._lane(index))
            if (spot - event.position()).manhattanLength() <= PICK:
                self.object_clicked.emit(body["id"])
                return
        self._drag = (self._along(event.position()), self.visible_range())

    def mouseMoveEvent(self, event):
        if self._drag is None:
            return
        start, (low, high) = self._drag
        moved = (self._along(event.position()) - start) / self._length() * (high - low)
        shift = moved if self.vertical else -moved  # the content follows the pointer
        self._range = (low + shift, high + shift)
        self.update()

    def mouseReleaseEvent(self, event):
        self._drag = None

    def mouseDoubleClickEvent(self, event):
        self.fit()
