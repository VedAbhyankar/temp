"""Charges and currents drawn over the plane or the solid: each charge a disc marked + or -, each
wire a line with the sense of its current, each loop a circle, each magnet a bar, and the layers
simulation.readings.charge_drawing returns: the lines of E (crimson, an arrowhead along the field),
the lines of B (blue), the equipotentials (grey), and, across a flat scene, B as dots and crosses.

Drawing only: every point is the simulation's, traced there from nominal samples (A11.16). The
sense of B across a flat scene follows the axes (A1.10): z points out of the page, so a dot is B
toward the viewer and a cross B away from them.
"""

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainterPath, QPen, QPolygonF

from viz.overlays.projection import SolidProjection

E_INK = QColor(178, 24, 43)  # the lines of E, and a positive charge
B_INK = QColor(33, 102, 172)  # the lines of B, and a negative charge
CONTOUR = QColor(110, 110, 110, 170)
WIRE_INK = QColor(40, 40, 40)
CHARGE_RADIUS = 6.0  # pixels
ARROWHEAD = 7.0  # pixels


class ChargeOverlay:
    """The drawing the Charges page hands over, painted after the bodies in a view that shows
    the overlay; its box joins the region a fitted view shows."""

    def __init__(self):
        self.drawing = None

    def set_drawing(self, drawing):
        self.drawing = drawing

    def show_state(self, snapshot):
        if not snapshot.get("charged"):
            self.drawing = None

    def points(self):
        """The corners of the box drawn, for fitting the view."""
        if not self.drawing:
            return []
        low, high = self.drawing["low"], self.drawing["high"]
        return [tuple(low), tuple(high)]

    def paint(self, painter, projection, view):
        if not self.drawing:
            return
        ink = view.palette().text().color()
        to_screen = _screen_of(projection)
        painter.save()
        _contours(painter, to_screen, self.drawing)
        _lines(painter, to_screen, self.drawing["E lines"], E_INK)
        _lines(painter, to_screen, self.drawing["B lines"], B_INK)
        _marks(painter, to_screen, self.drawing["B marks"])
        for row in self.drawing["sources"]:
            _source(painter, to_screen, row, ink, self.drawing)
        _legend(
            painter, self.drawing, ink, 62.0 if isinstance(projection, SolidProjection) else 38.0
        )
        painter.restore()


def _screen_of(projection):
    """A function of a point's coordinates, two or three, giving its pixel."""
    if isinstance(projection, SolidProjection):

        def screen(point):
            padded = list(point) + [0.0] * (3 - len(point))
            return QPointF(*projection.to_screen(*padded[:3])[:2])

        return screen

    def flat(point):
        return QPointF(*projection.to_screen(point[0], point[1]))

    return flat


def _contours(painter, to_screen, drawing):
    middle = 0.5 * (drawing["low"][2] + drawing["high"][2]) if drawing["axes"] == 3 else None
    painter.setPen(QPen(CONTOUR, 1.0))
    for _, first, second in drawing["equipotentials"]:
        a, b = list(first), list(second)
        if middle is not None:
            a, b = a + [middle], b + [middle]
        painter.drawLine(to_screen(a), to_screen(b))


def _lines(painter, to_screen, lines, colour):
    painter.setPen(QPen(colour, 1.4))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for line in lines:
        painter.setPen(QPen(colour, 1.4))  # the arrowhead leaves its own pen and brush
        painter.setBrush(Qt.BrushStyle.NoBrush)
        pixels = [to_screen(p) for p in line]
        path = QPainterPath(pixels[0])
        for pixel in pixels[1:]:
            path.lineTo(pixel)
        painter.drawPath(path)
        _arrowhead(painter, pixels, colour)


def _arrowhead(painter, pixels, colour):
    """A head at the middle of the line, along it."""
    if len(pixels) < 3:
        return
    k = len(pixels) // 2
    _heading(painter, pixels[k - 1], pixels[k], colour)


def _heading(painter, tail, tip, colour):
    """A head at `tip`, pointing along the way from `tail`."""
    dx, dy = tip.x() - tail.x(), tip.y() - tail.y()
    size = math.hypot(dx, dy)
    if size == 0.0:
        return
    ux, uy = dx / size, dy / size
    base = QPointF(tip.x() - ARROWHEAD * ux, tip.y() - ARROWHEAD * uy)
    wing = QPointF(-uy * 0.45 * ARROWHEAD, ux * 0.45 * ARROWHEAD)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(colour))
    painter.drawPolygon(QPolygonF([tip, base + wing, base - wing]))


def _marks(painter, to_screen, marks):
    """B across a flat scene: a dot where it points at the viewer, a cross where away, sized
    by the field's size on a log scale over the marks shown."""
    sizes = [abs(b) for _, _, b in marks if b != 0.0]
    if not sizes:
        return
    top, bottom = math.log(max(sizes)), math.log(min(sizes))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for x, y, b in marks:
        if b == 0.0:
            continue
        share = 1.0 if top == bottom else (math.log(abs(b)) - bottom) / (top - bottom)
        radius = 2.5 + 4.5 * share
        centre = to_screen((x, y))
        painter.setPen(QPen(B_INK, 1.1))
        painter.drawEllipse(centre, radius, radius)
        if b > 0.0:
            painter.setBrush(QBrush(B_INK))
            painter.drawEllipse(centre, 1.3, 1.3)
            painter.setBrush(Qt.BrushStyle.NoBrush)
        else:
            reach = radius * 0.7
            painter.drawLine(centre + QPointF(-reach, -reach), centre + QPointF(reach, reach))
            painter.drawLine(centre + QPointF(-reach, reach), centre + QPointF(reach, -reach))


def _ring(centre, radius, axis, count=48):
    """Points on a circle of `radius` about `centre`, in the plane across `axis`."""
    if len(centre) == 2:
        return [
            [centre[0] + radius * math.cos(2 * math.pi * k / count),
             centre[1] + radius * math.sin(2 * math.pi * k / count)]
            for k in range(count + 1)
        ]  # fmt: skip
    helper = [1.0, 0.0, 0.0] if abs(axis[0]) < 0.9 else [0.0, 1.0, 0.0]
    first = _unit(_cross(axis, helper))
    second = _cross(axis, first)
    return [
        [centre[i] + radius * (math.cos(2 * math.pi * k / count) * first[i]
                               + math.sin(2 * math.pi * k / count) * second[i]) for i in range(3)]
        for k in range(count + 1)
    ]  # fmt: skip


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _unit(v):
    size = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / size for c in v]


def _polyline(painter, to_screen, points):
    pixels = [to_screen(p) for p in points]
    path = QPainterPath(pixels[0])
    for pixel in pixels[1:]:
        path.lineTo(pixel)
    painter.drawPath(path)
    return pixels


def _source(painter, to_screen, row, ink, drawing):
    kind = row["kind"]
    if kind in ("charge", "point charge"):
        _disc(painter, to_screen(row["x"]), row["q"] > 0.0, ink)
    elif kind == "shell":
        painter.setPen(QPen(E_INK if row["q"] > 0.0 else B_INK, 2.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        axes = [[0, 0, 1], [0, 1, 0], [1, 0, 0]] if len(row["x"]) == 3 else [None]
        for axis in axes:
            _polyline(painter, to_screen, _ring(row["x"], row["radius"], axis))
    elif kind == "wire":
        painter.setPen(QPen(WIRE_INK, 3.0))
        start, end = _polyline(painter, to_screen, [row["x"], row["end"]])
        if row["current"] < 0.0:
            start, end = end, start
        _heading(painter, start + (end - start) * 0.45, start + (end - start) * 0.5, WIRE_INK)
    elif kind == "loop":
        painter.setPen(QPen(WIRE_INK, 3.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        _polyline(painter, to_screen, _ring(row["x"], row["radius"], row["axis"]))
    elif kind == "magnet":
        _magnet(painter, to_screen, row, ink, drawing)
    elif kind == "monopole":
        centre = to_screen(row["x"])
        painter.setPen(QPen(ink, 1.5))
        painter.setBrush(QBrush(E_INK if row["strength"] > 0.0 else B_INK))
        painter.drawPolygon(QPolygonF([centre + QPointF(0, -7), centre + QPointF(7, 0),
                                       centre + QPointF(0, 7), centre + QPointF(-7, 0)]))  # fmt: skip


def _disc(painter, centre, positive, ink):
    painter.setPen(QPen(ink, 1.2))
    painter.setBrush(QBrush(E_INK if positive else B_INK))
    painter.drawEllipse(centre, CHARGE_RADIUS, CHARGE_RADIUS)
    painter.setPen(QPen(QColor(255, 255, 255), 1.6))
    painter.drawLine(centre + QPointF(-3, 0), centre + QPointF(3, 0))
    if positive:
        painter.drawLine(centre + QPointF(0, -3), centre + QPointF(0, 3))


def _magnet(painter, to_screen, row, ink, drawing):
    centre = to_screen(row["x"])
    moment = row["moment"]
    if not isinstance(moment, list):  # a flat scene's magnet points across the plane
        painter.setPen(QPen(ink, 1.5))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(centre, 7.0, 7.0)
        if moment > 0.0:
            painter.setBrush(QBrush(ink))
            painter.drawEllipse(centre, 2.0, 2.0)
        else:
            painter.drawLine(centre + QPointF(-5, -5), centre + QPointF(5, 5))
            painter.drawLine(centre + QPointF(-5, 5), centre + QPointF(5, -5))
        return
    reach = 0.06 * drawing["half"]
    axis = _unit(moment)
    north = to_screen([c + reach * a for c, a in zip(row["x"], axis)])
    south = to_screen([c - reach * a for c, a in zip(row["x"], axis)])
    painter.setPen(QPen(E_INK, 5.0))
    painter.drawLine(centre, north)
    painter.setPen(QPen(B_INK, 5.0))
    painter.drawLine(centre, south)


def _legend(painter, drawing, ink, top):
    """What is drawn, at the bottom left, and where the drawing is partial."""
    parts = []
    if drawing["E lines"]:
        parts.append(f"lines of E ({len(drawing['E lines'])})")
    if drawing["levels"] and drawing["equipotentials"]:
        parts.append(f"equipotentials ({len(drawing['levels'])} levels)")
    if drawing["B lines"]:
        parts.append(f"lines of B ({len(drawing['B lines'])})")
    if drawing["B marks"]:
        parts.append("B across the plane: dot toward you, cross away")
    for layer, whole in drawing.get("complete", {}).items():
        if not whole:
            parts.append(f"{layer}: the time budget cut the rest")
    if not parts:
        return
    painter.setPen(ink)
    painter.drawText(QPointF(8.0, top), "; ".join(parts) + ", traced from nominal samples (A11.16)")
