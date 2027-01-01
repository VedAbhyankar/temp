"""The track: the one straight line Tier 0's bodies move along, drawn upright
or across. Each body has its own lane beside the line so bodies at one place
stay visible; the lanes are drawing only and carry no second axis. A body is drawn
at its simulated position, with a bar for its error range, and a hollow ring
at the calculator's position; dashed lines mark watched places; strobe marks
show where each body was at equal intervals of time. Wheel to zoom, drag the
line to pan, double-click to fit.

A body is handled by the pointer: pressing on it selects it, and dragging it
moves it along the line, its position typed to the decimal place one pixel
spans and passed to the Scene's own set_position; the view holds still until
the drag ends. A right click offers to add a body at that place, and on a body
to set it at rest or remove it."""

import math
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal, localcontext

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QMenu, QToolTip, QWidget

from viz.overlays import watch_labels
from viz.views.graph_view import GraphView
from viz.chrome.formatting import number, ticks, typed, value_with_range

MARGIN = 46  # pixels between the widget's edge and the drawn line's ends
BODY = 8  # a body's radius in pixels
PICK = 14  # how close a click must be to select a body
NUDGE = 3  # pixels a press moves before it is a drag
HINT = "Drag a body along the line to move it; right-click to add a body, or to stop or remove one"


def _supported(part, digits):
    """The figures a reading's range supports: from its leading digit down to the leading digit of its radius (the
    last figure a range of that radius can tell), clamped to [`digits`, 9]: a label's figures, the Readings panel keeps the rest."""
    value, radius = abs(part["value"]), part.get("radius", 0.0)
    if value == 0.0 or radius <= 0.0:
        return digits
    return max(digits, min(9, math.floor(math.log10(value)) - math.floor(math.log10(radius)) + 1))


def _shown(part, digits):
    """A reading's midpoint to `digits` figures, or 0 where its range holds zero: a car stopped by
    a watch reads v = 0 m/s, where its midpoint is a rounding residue such as -9.1e-13; a range the
    inputs give (a speed of 10 ± 0.1 m/s) is written with its radius."""
    radius = part.get("radius", 0.0)
    if radius >= abs(part["value"]):
        return "0"
    if radius > 1e-6 * abs(part["value"]):  # a range from the inputs; a rounding residue is smaller
        return value_with_range(part, digits)  # the radius to two figures, rounded up
    return number(part["value"], _supported(part, digits))


def _ends(ends):
    """A range's two ends as their exact decimals to 18 figures, each rounded away from the range's inside:
    [1.30000000000000004, 1.30000000000000027] shows 1.3 outside a range of floats near 1.3 (A0.8 bent)."""
    lower, upper = (Decimal(end) for end in ends)
    with localcontext() as context:
        context.prec = 18
        context.rounding = ROUND_FLOOR
        low = +lower
        context.rounding = ROUND_CEILING
        high = +upper
    return f"[{low}, {high}]"


class TrackView(QWidget):
    object_clicked = Signal(str)
    edit_dragged = Signal(str, str, str, object)  # id, "position", "", {0: text}
    drag_started = Signal()
    drag_finished = Signal()
    add_requested = Signal(object, bool)  # [text] in m, with a mass
    rest_requested = Signal(str)
    remove_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 220)
        self.setMouseTracking(True)
        self.vertical = True
        self.show_calculator = True
        self.show_ranges = True
        self._bodies = []
        self._general_solvers = []
        self._watches = []
        self._watch_lines = {}  # {pixel along the line: [full labels]}, as last painted
        self._strobe = {}
        self._extents = {}
        self._selected = None
        self._range = None  # (low, high) in metres once a person zooms or pans
        self._drag = None
        self._grab = None  # the body being dragged: its id, where it began, the range held
        self.graph = GraphView()  # the run's x(t) and v(t), drawn in the room above the line (never shown itself)
        self.graph.show_slopes = False
        self.overlays = []  # drawn over the line: each overlay's paint_track(painter, track)

    # --- data -------------------------------------------------------------------------

    def show_state(self, snapshot, watch_rows, strobe=None, selected=None, extents=None):
        """Draw the scene as `snapshot` reads it; `extents` holds each body's
        lowest and highest recorded position, so the fitted view shows the whole
        run."""
        self._bodies = snapshot["objects"]
        self._general_solvers = snapshot.get("general_solvers") or []
        self._watches = [w for w in watch_rows if w["kind"] == "position"]
        self._strobe = strobe or {}
        self._extents = extents or {}
        self._selected = selected
        for overlay in self.overlays:
            overlay.show_state(snapshot)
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
        if high - low <= 0.0:  # nothing moves and nothing has a size: a metre about it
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
            spacing = min(110.0, max(28.0, (self._room() - 2 * MARGIN - 80) / count))
            return MARGIN + 70 + spacing * (index + 0.5)
        axis = self._axis_y()
        return axis - 34 - self._spacing() * index

    def _room(self):
        """The width the lanes of an upright line share: all of it, or the left part where the graphs stand
        at the right (wide canvases only)."""
        if self.vertical and self.graph._traces and self.width() >= 700:
            return 0.62 * self.width()
        return self.width()

    def _right_edge(self):
        """Where an upright line's watch lines and labels end: the canvas's edge, or the graphs' left."""
        area = self.graph_area()
        return self.width() - 6 if area is None else area.left() - 14

    def _spacing(self):
        """The distance between the lanes stacked above a line drawn across."""
        count = max(1, len(self._bodies))
        return min(60.0, max(22.0, (self.height() - MARGIN - 30) / count))

    def _axis_y(self):
        """The pixel of a line drawn across: the line with its lanes above it stands a little below the
        canvas's middle, under the watches' labels, so the canvas's height is shared above and below it."""
        foot = self.height() - MARGIN
        band = 34 + self._spacing() * max(1, len(self._bodies))
        return min(foot, max(0.5 * self.height() + 0.5 * band, band + 150.0))

    def _point(self, along, across):
        return QPointF(across, along) if self.vertical else QPointF(along, across)

    def line_point(self, along):
        """The pixel at `along` on the first body's lane, where an overlay draws what the bodies move through."""
        return self._point(along, self._lane(0))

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
        self._draw_graph(painter, ink)
        self._draw_watches(painter, quiet)
        for overlay in self.overlays:
            if hasattr(overlay, "paint_track"):
                overlay.paint_track(painter, self)
        for index, body in enumerate(self._bodies):
            self._draw_body(painter, index, body, ink)
        if self._bodies:
            painter.setPen(quiet)
            painter.drawText(QPointF(6, self.height() - 6), HINT)
        if not self._bodies and self._general_solvers:
            from viz.overlays.general_overlay import draw_general_solvers_2d

            draw_general_solvers_2d(painter, self.rect(), self._general_solvers, ink)
        elif not self._bodies:
            painter.setPen(quiet)
            painter.drawText(
                self.rect(), Qt.AlignmentFlag.AlignCenter, "No bodies: add one, or load a preset."
            )
        painter.end()

    LABELS = 92  # pixels above the lanes kept for the watches' labels
    LEAST_GRAPH = 90  # the least height of a plot worth drawing

    def graph_area(self):
        """The room the run's graphs take: across the line, from the title down to the watches' labels
        above the lanes; beside an upright line, right of its lanes. None where it is too small."""
        if not self._bodies or not self.graph._traces:
            return None
        if self.vertical:
            if self._room() >= self.width():
                return None
            left = self._room() + 24
            return QRectF(left, 40, self.width() - left - 16, self.height() - 40 - MARGIN - 40)
        band = 34 + self._spacing() * max(1, len(self._bodies))
        bottom = self._axis_y() - band - self.LABELS
        area = QRectF(70, 30, self.width() - 70 - 16, bottom - 34)
        return area if area.height() >= self.LEAST_GRAPH + 20 else None

    def _draw_graph(self, painter, ink):
        """x(t) above the line, and v(t) under it when a speed changes, with the bodies' colours, the
        calculator's dashes and each watch's moment marked (the events of the graphs' own panel)."""
        area = self.graph_area()
        if area is None:
            return
        names = ("x", "v") if self.graph.speed_changes() and area.height() >= 2 * self.LEAST_GRAPH + 40 else ("x",)
        painter.save()
        font = QFont(painter.font())
        font.setPointSizeF(max(7.0, font.pointSizeF() - 1))
        painter.setFont(font)
        self.graph.paint_plots(painter, area.adjusted(0, 0, 0, -18), names, ink)
        painter.restore()

    def _draw_axis(self, painter, ink, quiet):
        low, high = self.visible_range()
        axis = MARGIN + 34 if self.vertical else self._axis_y()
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

    def _body_label(self, metrics, index, body):
        """(text, left, baseline, rectangle) of body `index`'s label, as _draw_body writes it; the
        rectangle holds the label and the disc."""
        across = self._lane(index)
        along = self.to_screen(body["x"]["value"])
        if self.vertical and len(self._bodies) > 1:
            # Lanes side by side: a name centred above each disc, so labels never run into
            # the next lane; the readings are in the Readings panel.
            text = body["name"]
            wide = metrics.horizontalAdvance(text)
            left, base = across - wide / 2, along - BODY - 5
        else:
            x, v = _shown(body["x"], 5), _shown(body["v"], 4)
            text = f"{body['name']}  x = {x} m  v = {v} m/s"
            if "x_ends" in body:  # A0.8 bent: the ends' exact decimals, where the miss of the truth shows
                text = f"{body['name']}  x ∈ {_ends(body['x_ends'])} m  v = {v} m/s"
            wide = metrics.horizontalAdvance(text)
            if self.vertical:
                left = across + BODY + 8
                left = left if left + wide < self.width() - 4 else across - BODY - 8 - wide
                base = along + 4
            else:
                left = along + BODY + 4
                left = left if left + wide < self.width() - 4 else along - BODY - 4 - wide
                base = across - BODY - 2
        shown = QRectF(left, base - metrics.ascent(), wide, metrics.height())
        centre = self._point(along, across)
        disc = QRectF(centre.x() - BODY, centre.y() - BODY, 2 * BODY, 2 * BODY)
        return text, left, base, shown.united(disc)

    def _watch_colour(self, watch):
        """The colour of the body a watch is about, its key on the chip; None for none."""
        for body in self._bodies:
            if body["id"] in watch["object_ids"][:1]:
                return body["color"]
        return None

    def _draw_watches(self, painter, quiet):
        """A dashed line at each watched place, and its labels (viz.watch_labels): watches at one
        place share the line and their chip, a label too long for its place is shortened to what
        is watched with the body's colour as its key, and none is drawn over another label or a
        body. The pointer over a line names every watch on it."""
        pen = QPen(quiet, 1.0, Qt.PenStyle.DashLine)
        metrics = painter.fontMetrics()
        grouped = watch_labels.groups(
            self._watches, lambda w: round(self.to_screen(w["target"]["value"])), self._watch_colour
        )
        self._watch_lines = {}
        for along, _, fulls, _ in grouped:
            self._watch_lines.setdefault(along, []).extend(fulls)
        painter.setPen(pen)
        for along in self._watch_lines:
            if self.vertical:
                painter.drawLine(QPointF(MARGIN + 34, along), QPointF(self._right_edge(), along))
            else:
                graph = self.graph_area()
                painter.drawLine(QPointF(along, 6 if graph is None else graph.bottom() + 6), QPointF(along, self._axis_y()))
        taken = [
            self._body_label(metrics, i, b)[3].adjusted(-3, -2, 3, 2)
            for i, b in enumerate(self._bodies)
        ]
        if self.vertical:
            left = MARGIN + 34
            field = QRectF(left, 4, self._right_edge() - left - 4, self.height() - MARGIN - 6)
        else:
            band = 34 + self._spacing() * max(1, len(self._bodies))
            if self.graph_area() is None:
                field = QRectF(4, 24, self.width() - 8, 0.55 * self._axis_y() - 20)  # below the title
            else:  # the graphs above, the labels between them and the lanes
                field = QRectF(4, self._axis_y() - band - self.LABELS, self.width() - 8, self.LABELS - 4)

        def slots(along, wide, high):
            if self.vertical:  # level lines: labels at the right edge, above the line, then below
                left = self._right_edge() - wide
                for k in range(40):
                    yield QRectF(left, along - high - 2 - k * (high + 1), wide, high)
                    yield QRectF(left, along + 2 + k * (high + 1), wide, high)
            else:  # upright lines: labels at the top, right of the line, then left of it
                for k in range(40):
                    yield QRectF(along + 4, 24 + k * (high + 1), wide, high)
                    yield QRectF(along - 4 - wide, 24 + k * (high + 1), wide, high)

        ink = self.palette().text().color()
        for found in watch_labels.place_groups(painter, grouped, slots, taken, field):
            watch_labels.draw_chip(painter, found, ink)

    def watch_tip(self, position):
        """The full labels of the watches on the line under the pixel `position`, or None."""
        along = position.y() if self.vertical else position.x()
        for line, fulls in self._watch_lines.items():
            if abs(line - along) <= 4:
                return watch_labels.hover_text(fulls)
        return None

    def _draw_body(self, painter, index, body, ink):
        color = QColor(body["color"])
        across = self._lane(index)
        x = body["x"]
        along = self.to_screen(x["value"])
        faded = QColor(color)
        faded.setAlpha(110)
        for mark in self._strobe.get(body["id"], []):  # a ghost of the body, outlined, at each flash
            painter.setPen(QPen(color.darker(120), 1.0))
            painter.setBrush(QBrush(faded))
            painter.drawEllipse(self._point(self.to_screen(mark), across), BODY - 2.0, BODY - 2.0)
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
        metrics = painter.fontMetrics()
        text, left, base, _ = self._body_label(metrics, index, body)
        backing = QColor(self.palette().base().color())  # a watch line under the label stops at its edge
        backing.setAlpha(220)
        painter.fillRect(
            QRectF(left - 2, base - metrics.ascent(), metrics.horizontalAdvance(text) + 4, metrics.height()),
            backing,
        )
        painter.drawText(QPointF(left, base), text)

    # --- mouse ------------------------------------------------------------------------

    def _along(self, position):
        return position.y() if self.vertical else position.x()

    def wheelEvent(self, event):
        low, high = self.visible_range()
        anchor = self.to_position(self._along(event.position()))
        factor = 0.85 if event.angleDelta().y() > 0 else 1 / 0.85
        self._range = (anchor - (anchor - low) * factor, anchor + (high - anchor) * factor)
        self.update()

    def _picked(self, position):
        for index, body in enumerate(self._bodies):
            spot = self._point(self.to_screen(body["x"]["value"]), self._lane(index))
            if (spot - position).manhattanLength() <= PICK:
                return body
        return None

    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return
        body = self._picked(event.position())
        if body is not None:
            self.object_clicked.emit(body["id"])
            self._grab = {
                "id": body["id"], "start": self._along(event.position()),
                "began": body["x"]["value"], "held": self.visible_range(),
                "moving": False, "sent": None,
            }  # fmt: skip
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            return
        self._drag = (self._along(event.position()), self.visible_range())

    def dragging(self):
        """Whether a body is being dragged now."""
        return self._grab is not None and self._grab["moving"]

    def _carry(self, event):
        """A body dragged to the pointer: its position typed to the decimal place
        one pixel spans, sent once it differs from where it began."""
        grab = self._grab
        along = self._along(event.position())
        if not grab["moving"]:
            if abs(along - grab["start"]) < NUDGE:
                return
            grab["moving"] = True
            self._range = grab["held"]  # the view holds still while the body moves
            self.drag_started.emit()
        low, high = grab["held"]
        per_pixel = (high - low) / self._length()
        moved = (along - grab["start"]) * per_pixel
        text = typed(grab["began"] + (-moved if self.vertical else moved), per_pixel)
        if text != grab["sent"] and (grab["sent"] or text != typed(grab["began"], per_pixel)):
            grab["sent"] = text
            self.edit_dragged.emit(grab["id"], "position", "", {0: text})

    def mouseMoveEvent(self, event):
        if self._grab is not None:
            self._carry(event)
            return
        if self._drag is None:
            tip = self.watch_tip(event.position())
            if tip is not None:
                QToolTip.showText(event.globalPosition().toPoint(), tip, self)
            else:
                QToolTip.hideText()
            hovered = self._picked(event.position()) is not None
            self.setCursor(Qt.CursorShape.OpenHandCursor) if hovered else self.unsetCursor()
            return
        start, (low, high) = self._drag
        moved = (self._along(event.position()) - start) / self._length() * (high - low)
        shift = moved if self.vertical else -moved  # the content follows the pointer
        self._range = (low + shift, high + shift)
        self.update()

    def mouseReleaseEvent(self, event):
        self._drag = None
        grab, self._grab = self._grab, None
        self.unsetCursor()
        if grab is not None and grab["moving"]:
            self.drag_finished.emit()

    def context_actions(self, position):
        """[(text, action)]: what a right click at the pixel `position` offers."""
        found = []
        body = self._picked(position)
        if body is not None:
            object_id, name = body["id"], body["name"]
            found.append((f"Set {name} at rest", lambda: self.rest_requested.emit(object_id)))
            found.append((f"Remove {name}", lambda: self.remove_requested.emit(object_id)))
        low, high = self.visible_range()
        place = [typed(self.to_position(self._along(position)), (high - low) / self._length())]
        found.append(
            (f"Add a body at x = {place[0]} m", lambda: self.add_requested.emit(place, False))
        )
        return found

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        for text, act in self.context_actions(QPointF(event.pos())):
            menu.addAction(text).triggered.connect(act)
        menu.exec(event.globalPos())

    def mouseDoubleClickEvent(self, event):
        self.fit()
