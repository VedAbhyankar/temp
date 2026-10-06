"""A body drawn in the plane or the solid view: its disc, its name, its size and its shape.

A body is a disc in its colour; a body with a mass (Tier 2) has a dark core. A body with a
radius (Tier 4) shows its true size as a faint disc, and a rigid body (Tier 6) its shape turned
to its angle. A body outside the view is a small marker at the edge pointing to it.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPen, QPolygonF

BODY = 8  # a body's radius in pixels


class BodyDrawing:
    """A body's disc, name, size and shape."""

    def _draw_size(self, painter, point, body, scale):
        """A body with a radius (Tier 4): its true size at the view's scale, a
        faint disc in its colour with a rim, once it is more than a few pixels
        across; the body's own disc, drawn over it, stays the place to grab."""
        if "radius" not in body:
            return
        across = body["radius"]["value"] * scale
        if across < 3.0 or not math.isfinite(across):
            return
        colour = QColor(body["color"])
        rim, fill = colour.darker(130), QColor(colour)
        fill.setAlpha(45)
        painter.setPen(QPen(rim, 1.4))
        painter.setBrush(QBrush(fill))
        painter.drawEllipse(point, across, across)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_shape(self, painter, point, body, scale):
        """A rigid body (Tier 6): its shape at its true size, turned to its angle,
        as the simulation reads them out; a disc with a line from its centre to its
        rim along its own x, so its turning shows; a box, a rod, or a dumbbell's two
        lumps and the rod between them. A shape smaller than a few pixels is drawn
        at a few pixels, so its angle can still be seen. Drawing only: the angle is
        the reading's."""
        turning = body.get("turning")
        if turning is None:
            return
        measures, angle = turning["measures"], turning["orientation"]["value"]
        size = max(measures.get(k, 0.0) for k in ("radius", "width", "length"))
        if not size or not math.isfinite(scale * size):
            return
        scale = max(scale, (BODY + 6) / size)
        c, s = math.cos(angle), math.sin(angle)

        def at(along, across):
            return QPointF(
                point.x() + (along * c - across * s) * scale,
                point.y() - (along * s + across * c) * scale,
            )

        colour = QColor(body["color"])
        rim, fill = colour.darker(140), QColor(colour)
        fill.setAlpha(70)
        painter.setPen(QPen(rim, 1.6))
        painter.setBrush(QBrush(fill))
        kind = measures["kind"]
        if kind == "disc":
            r = measures["radius"]
            painter.drawEllipse(point, r * scale, r * scale)
            painter.drawLine(point, at(r, 0.0))
        elif kind == "box" and measures["height"] > 0.0:
            w, h = 0.5 * measures["width"], 0.5 * measures["height"]
            painter.drawPolygon(QPolygonF([at(w, h), at(-w, h), at(-w, -h), at(w, -h)]))
            painter.drawLine(point, at(w, 0.0))
        elif kind == "box":  # a rod
            w = 0.5 * measures["width"]
            painter.setPen(QPen(rim, 4.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(at(-w, 0.0), at(w, 0.0))
        elif kind == "dumbbell":
            half = 0.5 * measures["length"]
            painter.setPen(QPen(rim, 2.0))
            painter.drawLine(at(-half, 0.0), at(half, 0.0))
            lump = max(4.0, 0.12 * measures["length"] * scale)
            for end in (at(half, 0.0), at(-half, 0.0)):
                painter.drawEllipse(end, lump, lump)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_disc(self, painter, point, body, ink, radius=BODY):
        """A body's disc in its colour; a body with a mass has a dark core."""
        painter.setPen(QPen(ink, 2.5 if body["id"] == self._selected else 0.8))
        painter.setBrush(QBrush(QColor(body["color"])))
        painter.drawEllipse(point, radius, radius)
        if "mass" in body:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(self._quiet(ink, 210)))
            painter.drawEllipse(point, 0.36 * radius, 0.36 * radius)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_name(self, painter, point, text, ink):
        """A body's name beside its disc, turned to the left near the right edge,
        and moved down below any name already drawn where it would go, so bodies
        at one place (the dart at the monkey) keep both names readable."""
        painter.setPen(ink)
        metrics = painter.fontMetrics()
        wide, high = metrics.horizontalAdvance(text), metrics.height()
        left = point.x() + BODY + 5
        if left + wide > self._drawn_width() - 4:
            left = point.x() - BODY - 5 - wide
        place = QRectF(left, point.y() - BODY + 2 - metrics.ascent(), wide, high)
        while any(place.intersects(taken) for taken in self._names):
            place.translate(0.0, high)
        self._names.append(place)
        painter.drawText(QPointF(place.left(), place.top() + metrics.ascent()), text)

    def _draw_off_screen(self, painter, point, colour):
        """A small marker at the edge for a body outside the view, pointing to it."""
        x = min(max(point.x(), 10.0), self.width() - 10.0)
        y = min(max(point.y(), 10.0), self.height() - 10.0)
        dx, dy = point.x() - x, point.y() - y
        length = math.hypot(dx, dy) or 1.0
        ux, uy = dx / length, dy / length
        tip = QPointF(x + 7 * ux, y + 7 * uy)
        left = QPointF(x - 5 * uy, y + 5 * ux)
        right = QPointF(x + 5 * uy, y - 5 * ux)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(colour))
        painter.drawPolygon(QPolygonF([tip, left, right]))
        painter.setBrush(Qt.BrushStyle.NoBrush)
