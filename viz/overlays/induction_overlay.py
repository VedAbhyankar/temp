"""Tier 11b's apparatus drawn over the bodies: each ring as a circle in its own plane (in a plane view) or seen edge-on
across the line (in a track view), its current shown by an arrow round it and its size in amperes; each copper pipe as its two walls along its axis, the magnet inside
drawn by the body that carries it; each bar's rails as two lines with the bar across them. Blue is a current one way
round, red the other. Drawing only: every place and current is the simulation's, from induction.drawing.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPen, QPolygonF

from simulation.mixins import induction
from viz.chrome.formatting import number

POSITIVE, NEGATIVE, IDLE = QColor(33, 102, 172), QColor(178, 24, 43), QColor(120, 120, 120)
COPPER = QColor(184, 115, 51)
WALL = QColor(184, 115, 51, 110)
RING_MIN, RING_MAX = 10.0, 90.0  # pixels: a ring's half-height across the line, kept readable
QUIET = 1e-9  # amperes: below this a ring is drawn as carrying no current, for the colour alone
RING_SEGMENTS = 72  # a ring's circle drawn as this many chords
RING_TURN = math.tau  # radians round a full circle
ARC_STEP = 0.25  # radians either side of a ring's arrow, which marks the current's sense on the circle


def _ring_point(ring, angle):
    """The ring's point at `angle` on its circle, in the scene's first two coordinates (the frame e1, e2 of the
    simulation, drawing only)."""
    (e1x, e1y), (e2x, e2y) = ring["frame"][0][:2], ring["frame"][1][:2]
    c, s = math.cos(angle), math.sin(angle)
    radius, (cx, cy) = ring["radius"], ring["centre"][:2]
    return cx + radius * (c * e1x + s * e2x), cy + radius * (c * e1y + s * e2y)


def _base(tube):
    """The point on the pipe's axis at 0 along it: the pipe stands where its magnet started, across the axis."""
    ax, ay = tube["axis"]
    along = tube["start"][0] * ax + tube["start"][1] * ay
    return tube["start"][0] - along * ax, tube["start"][1] - along * ay


def _colour(current):
    if abs(current) < QUIET:
        return IDLE
    return POSITIVE if current > 0.0 else NEGATIVE


def _arrowhead(painter, tip, dx, dy, size=6.0):
    length = (dx * dx + dy * dy) ** 0.5 or 1.0
    ux, uy = dx / length, dy / length
    left = QPointF(tip.x() - size * ux + 0.5 * size * uy, tip.y() - size * uy - 0.5 * size * ux)
    right = QPointF(tip.x() - size * ux - 0.5 * size * uy, tip.y() - size * uy + 0.5 * size * ux)
    painter.drawPolygon(QPolygonF([tip, left, right]))


class InductionOverlay:
    """The rings, pipes and rails of the scene `source()` gives, read with each snapshot."""

    def __init__(self, source):
        self.source = source
        self.drawn = {"rings": [], "tubes": [], "bars": []}

    def show_state(self, snapshot):
        self.drawn = induction.drawing(self.source())

    def points(self):
        """Each pipe's ends and each ring's centre, for fitting the plane view."""
        found = []
        for tube in self.drawn["tubes"]:
            if tube["extent"] is not None and tube["axis"] is not None and len(tube["start"]) == 2:
                base, (ax, ay) = _base(tube), tube["axis"]
                found += [(base[0] + end * ax, base[1] + end * ay) for end in tube["extent"]]
        for ring in self.drawn["rings"]:
            if len(ring["centre"]) > 1:
                found.append(tuple(ring["centre"][:2]))
        return found

    # --- the plane ------------------------------------------------------------------------------------------------

    def paint(self, painter, projection, view):
        if not hasattr(projection, "to_screen") or len(getattr(projection, "centre", ())) == 3:
            return
        for ring in self.drawn["rings"]:
            if ring["frame"] is not None and len(ring["centre"]) > 1:
                self._ring(painter, projection, ring)
        for tube in self.drawn["tubes"]:
            self._tube(painter, projection, tube)
        for bar in self.drawn["bars"]:
            self._rails(painter, projection, bar)

    def _ring(self, painter, projection, ring):
        """The ring as its circle in its own plane, projected on the view's plane: an arc arrow at its near side for
        the current's sense (positive counter-clockwise about the ring's axis, A11.21), and the current in amperes."""
        colour = _colour(ring["current"])
        circle = [QPointF(*projection.to_screen(*_ring_point(ring, RING_TURN * k / RING_SEGMENTS)))
                  for k in range(RING_SEGMENTS + 1)]  # fmt: skip
        painter.setPen(QPen(COPPER, 3.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolyline(QPolygonF(circle))
        if abs(ring["current"]) < QUIET:
            return
        sense = 1.0 if ring["current"] > 0.0 else -1.0
        tail = QPointF(*projection.to_screen(*_ring_point(ring, -sense * ARC_STEP)))
        tip = QPointF(*projection.to_screen(*_ring_point(ring, sense * ARC_STEP)))
        painter.setPen(QPen(colour, 2.0))
        painter.setBrush(QBrush(colour))
        painter.drawLine(tail, tip)
        _arrowhead(painter, tip, tip.x() - tail.x(), tip.y() - tail.y())
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(colour)
        painter.drawText(QPointF(tip.x() + 8, tip.y() - 6), f"{ring['name']}: I = {number(ring['current'], 4)} A")

    def _tube(self, painter, projection, tube):
        if tube["extent"] is None or tube["axis"] is None:
            return
        ax, ay = tube["axis"]
        px, py = -ay, ax  # across the axis
        low, high = tube["extent"]
        base = _base(tube)
        for side in (1.0, -1.0):
            corners = []
            for along, out in ((low, tube["inner"]), (high, tube["inner"]), (high, tube["outer"]),
                               (low, tube["outer"])):  # fmt: skip
                x = base[0] + along * ax + side * out * px
                y = base[1] + along * ay + side * out * py
                corners.append(QPointF(*projection.to_screen(x, y)))
            painter.setPen(QPen(COPPER, 1.0))
            painter.setBrush(QBrush(WALL))
            painter.drawPolygon(QPolygonF(corners))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        top = QPointF(*projection.to_screen(base[0] + high * ax + tube["outer"] * px, base[1] + high * ay))
        painter.setPen(COPPER)
        painter.drawText(QPointF(top.x() + 6, top.y() - 4), tube["name"])

    def _rails(self, painter, projection, bar):
        half = 0.5 * bar["length"]
        x0, y0 = bar["start"][0], bar["start"][1]
        x = bar["place"][0]
        far = x + max(0.2, abs(x - x0) * 0.25)
        painter.setPen(QPen(COPPER, 2.0))
        for side in (half, -half):
            painter.drawLine(QPointF(*projection.to_screen(x0 - 0.05, y0 + side)),
                             QPointF(*projection.to_screen(far, y0 + side)))  # fmt: skip
        painter.setPen(QPen(COPPER, 4.0))
        painter.drawLine(QPointF(*projection.to_screen(x, y0 + half)), QPointF(*projection.to_screen(x, y0 - half)))
        painter.setPen(QPen(IDLE, 1.0))
        painter.drawLine(QPointF(*projection.to_screen(x0 - 0.05, y0 + half)),
                         QPointF(*projection.to_screen(x0 - 0.05, y0 - half)))  # fmt: skip
        painter.drawText(QPointF(*projection.to_screen(x0 - 0.05, y0 + half)) + QPointF(4, -6), bar["name"])

    # --- the line -------------------------------------------------------------------------------------------------

    def paint_track(self, painter, track):
        """Each ring across the track's line at its centre, seen edge-on: an ellipse of the ring's radius on the
        track's scale (kept between RING_MIN and RING_MAX pixels), an arrow on its near side for the current's sense,
        and the current in amperes beside it."""
        for ring in self.drawn["rings"]:
            x = ring["centre"][0]
            along = track.to_screen(x)
            reach = abs(track.to_screen(x + ring["radius"]) - along)
            half = min(RING_MAX, max(RING_MIN, reach))
            colour = _colour(ring["current"])
            centre = track.line_point(along)
            if track.vertical:
                box = QRectF(centre.x() - half, centre.y() - 5.0, 2 * half, 10.0)
                near = QPointF(centre.x(), centre.y() + 5.0)
                direction = (1.0 if ring["current"] > 0 else -1.0, 0.0)
                label = QPointF(centre.x() + half + 6, centre.y() + 4)
            else:
                box = QRectF(centre.x() - 5.0, centre.y() - half, 10.0, 2 * half)
                near = QPointF(centre.x() + 5.0, centre.y())
                direction = (0.0, -1.0 if ring["current"] > 0 else 1.0)
                label = QPointF(centre.x() + 10, centre.y() - half - 6)
            painter.setPen(QPen(COPPER, 3.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(box)
            painter.setPen(QPen(colour, 2.0))
            painter.setBrush(QBrush(colour))
            if abs(ring["current"]) >= QUIET:
                _arrowhead(painter, QPointF(near.x() + 6 * direction[0], near.y() + 6 * direction[1]),
                           direction[0], direction[1])  # fmt: skip
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(colour)
            painter.drawText(label, f"{ring['name']}: I = {number(ring['current'], 4)} A")
