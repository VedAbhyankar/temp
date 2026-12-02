"""A body drawn in the plane or the solid view: its disc, its name, its size and its shape.

A body is a clean disc in its colour with a thin darker rim, a small highlight and a soft halo of
its colour fading to nothing; a body with a mass (Tier 2) carries its mass in its name. A body with a
radius (Tier 4) shows its true size as a faint disc, and a rigid body (Tier 6) its shape turned
to its angle. A body outside the view is a small marker at the edge pointing to it.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPen, QPolygonF, QRadialGradient

BODY = 8  # a body's radius in pixels
HALO = 2.6  # the soft halo's radius, in body radii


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
        """A body's disc: a soft halo of its colour, the disc, its rim and a highlight; the
        selected body wears a ring of ink around it."""
        colour = QColor(body["color"])
        halo = QRadialGradient(point, HALO * radius)
        near, far = QColor(colour), QColor(colour)
        near.setAlpha(95)
        far.setAlpha(0)
        halo.setColorAt(1.0 / HALO, near)
        halo.setColorAt(1.0, far)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(halo))
        painter.drawEllipse(point, HALO * radius, HALO * radius)
        painter.setPen(QPen(colour.darker(135), 1.2))
        painter.setBrush(QBrush(colour))
        painter.drawEllipse(point, radius, radius)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(255, 255, 255, 120)))
        painter.drawEllipse(
            QPointF(point.x() - 0.3 * radius, point.y() - 0.3 * radius), 0.3 * radius, 0.3 * radius
        )
        if body["id"] == self._selected:
            painter.setPen(QPen(self._quiet(ink, 230), 1.6))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(point, radius + 3.5, radius + 3.5)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_name(self, painter, point, text, ink):
        """A body's name beside its disc, on a faint patch of paper, at the first of eight
        places around it (right, left, above, below, then the corners) that is inside the
        view and clear of every name, disc and arrow label already drawn; where none is
        clear it moves down past them, so bodies at one place (the dart at the monkey) keep
        both names readable."""
        metrics = painter.fontMetrics()
        wide, high = metrics.horizontalAdvance(text), metrics.height()
        gap, edge = BODY + 4, 0.7 * (BODY + 4)
        spots = (
            (gap, -high / 2), (-gap - wide, -high / 2), (-wide / 2, -gap - high),
            (-wide / 2, gap), (edge, -edge - high), (edge, edge), (-edge - wide, -edge - high),
            (-edge - wide, edge),
        )  # fmt: skip
        field = QRectF(2.0, 2.0, self._drawn_width() - 4.0, self.height() - 24.0)
        place = None
        for dx, dy in spots:
            tried = QRectF(point.x() + dx, point.y() + dy, wide, high)
            if field.contains(tried) and not any(
                tried.adjusted(-2, -1, 2, 1).intersects(taken) for taken in self._names
            ):
                place = tried
                break
        if place is None:
            left = point.x() + gap
            if left + wide > self._drawn_width() - 4:
                left = point.x() - gap - wide
            place = QRectF(left, point.y() - high / 2, wide, high)
            while any(place.intersects(taken) for taken in self._names):
                place.translate(0.0, high)
        self._names.append(place)
        backing = QColor(self.palette().base().color())
        backing.setAlpha(190)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(backing))
        painter.drawRoundedRect(place.adjusted(-2, 0, 2, 0), 3.0, 3.0)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(ink)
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
