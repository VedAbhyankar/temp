"""A body drawn in the plane or the solid view: its disc, its name, its size and its shape.

A body is a lit sphere in its colour: a highlight at the upper left shading through its colour to
a darker rim, a fine rim line, a small specular spot, and a soft contact shadow beneath it, offset
down and to the right (viz.theme's light comes from the upper left). Its name sits on a white chip
with a hairline border. A body with a mass (Tier 2) carries its mass in its name. A body with a
radius (Tier 4) shows its true size as a faint disc, and a rigid body (Tier 6) its shape turned
to its angle. A body outside the view is a small marker at the edge pointing to it.
"""

import math

from PySide6.QtCore import QLineF, QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainterPath, QPainterPathStroker, QPen, QPolygonF, QRadialGradient

from viz.chrome import theme

BODY = 9  # a body's radius in pixels
SHADOW_OFFSET = (0.18, 0.32)  # the contact shadow's offset, in body radii, down and right
CHIP_PAD = (5.0, 2.0)  # a name chip's padding, across and up, in pixels


def sphere(painter, point, colour, radius=BODY, shadow=True, fade=1.0):
    """A lit sphere of `radius` pixels at `point` in `colour`: its contact shadow (when asked),
    the shaded ball, a fine rim and a specular spot; `fade` (0 to 1) lightens it toward the
    paper, for a body seen farther off."""
    colour = QColor(colour)
    if fade < 1.0:
        colour = mix(colour, QColor(theme.PAPER), 1.0 - fade)
    if shadow:
        dx, dy = SHADOW_OFFSET
        centre = QPointF(point.x() + dx * radius, point.y() + dy * radius)
        soft = QRadialGradient(centre, 1.35 * radius)
        soft.setColorAt(0.0, theme.colour(theme.SHADOW, 70 * fade))
        soft.setColorAt(0.65, theme.colour(theme.SHADOW, 32 * fade))
        soft.setColorAt(1.0, theme.colour(theme.SHADOW, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(soft))
        painter.drawEllipse(centre, 1.35 * radius, 1.35 * radius)
    lit = QRadialGradient(point, radius, QPointF(point.x() - 0.4 * radius, point.y() - 0.45 * radius))
    lit.setColorAt(0.0, mix(colour, QColor(255, 255, 255), 0.55))
    lit.setColorAt(0.45, colour)
    lit.setColorAt(1.0, colour.darker(135))
    painter.setPen(QPen(colour.darker(165), 1.0))
    painter.setBrush(QBrush(lit))
    painter.drawEllipse(point, radius, radius)
    spot = QPointF(point.x() - 0.38 * radius, point.y() - 0.42 * radius)
    shine = QRadialGradient(spot, 0.32 * radius)
    shine.setColorAt(0.0, QColor(255, 255, 255, 200))
    shine.setColorAt(1.0, QColor(255, 255, 255, 0))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(shine))
    painter.drawEllipse(spot, 0.32 * radius, 0.32 * radius)
    painter.setBrush(Qt.BrushStyle.NoBrush)


def mix(colour, toward, share):
    """`colour` moved the fraction `share` of the way to `toward`, its alpha kept."""
    return QColor(
        round(colour.red() + share * (toward.red() - colour.red())),
        round(colour.green() + share * (toward.green() - colour.green())),
        round(colour.blue() + share * (toward.blue() - colour.blue())),
        colour.alpha(),
    )


def cased_text(painter, point, text, ink=None):
    """`text` from the baseline point `point` in `ink`, ringed by a thin casing of paper, so it
    reads over lines and tints without a patch behind it."""
    path = QPainterPath()
    path.addText(point, painter.font(), text)
    painter.strokePath(path, QPen(theme.colour(theme.PAPER, 235), 3.0, Qt.PenStyle.SolidLine,
                                  Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))  # fmt: skip
    painter.fillPath(path, QColor(ink or theme.INK))


def chip(painter, place, text, ink=None, edge=None):
    """`text` on a white chip filling `place` (padding included): a rounded patch of paper with a
    hairline border in `edge` (the theme's line when none), the text in `ink`."""
    painter.setPen(QPen(QColor(edge or theme.LINE), 1.0))
    painter.setBrush(QBrush(theme.colour(theme.PAPER, 236)))
    painter.drawRoundedRect(place, 4.0, 4.0)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QColor(ink or theme.INK))
    metrics = painter.fontMetrics()
    painter.drawText(
        QPointF(place.left() + CHIP_PAD[0], place.top() + CHIP_PAD[1] + metrics.ascent()), text
    )


_STROKES = {}  # id(polyline): (polyline, its thin outline), kept while the polyline is the one drawn


def _stroke(line):
    """The polyline's outline one pixel wide, as an area Qt tests a rectangle against in one call: the trace of a
    path is a polygon of thousands of points, and testing its segments one by one in Python took 0.8 s a frame
    for eleven named paths (HUYGENS_THEOREMS_ON_CIRCLES)."""
    kept = _STROKES.get(id(line))
    if kept is None or kept[0] is not line:
        if len(_STROKES) >= 64:
            _STROKES.pop(next(iter(_STROKES)))
        path = QPainterPath()
        path.addPolygon(line)
        stroker = QPainterPathStroker()
        stroker.setWidth(1.0)
        kept = _STROKES[id(line)] = (line, stroker.createStroke(path))
    return kept[1]


def _crosses(rect, polylines):
    """Whether any segment of the screen polylines touches the rectangle."""
    return any(line.count() > 1 and line.boundingRect().intersects(rect) and _stroke(line).intersects(rect)
               for line in polylines)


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

    def _draw_disc(self, painter, point, body, ink, radius=BODY, fade=1.0):
        """A body's disc, a lit sphere in its colour; the selected body wears a ring in the
        accent around it, over a white casing, with a gap between."""
        sphere(painter, point, body["color"], radius, fade=fade)
        if body["id"] == self._selected:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(theme.colour(theme.PAPER, 230), 4.0))
            painter.drawEllipse(point, radius + 4.0, radius + 4.0)
            painter.setPen(QPen(QColor(theme.ACCENT), 2.0))
            painter.drawEllipse(point, radius + 4.0, radius + 4.0)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_name(self, painter, point, text, ink, beside_paths=False):
        """A body's name beside its disc, on a faint patch of paper, at the first of eight
        places around it (right, left, above, below, then the corners) that is inside the
        view and clear of every name, disc and arrow label already drawn; where none is
        clear it moves down past them, so bodies at one place (the dart at the monkey) keep
        both names readable. beside_paths: a path's name, which also keeps clear of the lines of
        every path drawn (`_path_lines`), so it never lies across one."""
        metrics = painter.fontMetrics()
        wide = metrics.horizontalAdvance(text) + 2 * CHIP_PAD[0]
        high = metrics.height() + 2 * CHIP_PAD[1]
        gap, edge = BODY + 5, 0.7 * (BODY + 5)
        spots = (
            (gap, -high / 2), (-gap - wide, -high / 2), (-wide / 2, -gap - high),
            (-wide / 2, gap), (edge, -edge - high), (edge, edge), (-edge - wide, -edge - high),
            (-edge - wide, edge),
        )  # fmt: skip
        left = max(2.0, getattr(self, "_left", 0.0) + 2.0)  # the plane keeps clear of its band of numbers
        field = QRectF(left, 2.0, self._drawn_width() - left - 2.0, self.height() - 24.0)
        place = None
        shafts = [  # points along the arrows from this body (v, a) and to it (r): a name laid on one hides it
            QPointF(tail.x() + k / 8 * (tip.x() - tail.x()), tail.y() + k / 8 * (tip.y() - tail.y()))
            for tail, tip, _ in getattr(self, "_arrows", ())
            if max(abs(tail.x() - point.x()), abs(tail.y() - point.y())) < 3.0
            or max(abs(tip.x() - point.x()), abs(tip.y() - point.y())) < 3.0
            for k in range(0, 9)
        ]
        lines = getattr(self, "_path_lines", ()) if beside_paths else ()
        for dx, dy in spots:
            tried = QRectF(point.x() + dx, point.y() + dy, wide, high)
            if field.contains(tried) and not _crosses(tried.adjusted(-3, -2, 3, 2), lines) and not any(
                tried.adjusted(-2, -1, 2, 1).intersects(taken) for taken in self._names
            ) and not any(tried.contains(dot) for dot in shafts):
                place = tried
                break
        if place is None:
            left = point.x() + gap
            if left + wide > self._drawn_width() - 4:
                left = point.x() - gap - wide
            place = QRectF(left, point.y() - high / 2, wide, high)
            start = QRectF(place)
            while any(place.intersects(taken) for taken in self._names):
                place.translate(0.0, high)
                if place.bottom() > field.bottom():  # past the foot of the view: go up instead
                    place = QRectF(start)
                    while place.top() > field.top() and any(
                        place.intersects(taken) for taken in self._names
                    ):
                        place.translate(0.0, -high)
                    break
        self._names.append(place)
        chip(painter, place, text, ink)

    def _draw_off_screen(self, painter, point, colour, name=None):
        """A small marker at the edge for a body outside the view, pointing to it."""
        low = getattr(self, "_left", 0.0) + 10.0  # clear of the plane's bands of numbers
        foot = 34.0 if hasattr(self, "_left") else 10.0
        x = min(max(point.x(), low), self._drawn_width() - 10.0)
        y = min(max(point.y(), 10.0), self.height() - foot)
        dx, dy = point.x() - x, point.y() - y
        length = math.hypot(dx, dy) or 1.0
        ux, uy = dx / length, dy / length
        tip = QPointF(x + 7 * ux, y + 7 * uy)
        left = QPointF(x - 5 * uy, y + 5 * ux)
        right = QPointF(x + 5 * uy, y - 5 * ux)
        painter.setPen(QPen(theme.colour(theme.PAPER, 230), 2.0))
        painter.setBrush(QBrush(colour))
        painter.drawPolygon(QPolygonF([tip, left, right]))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if name and self.focus_points:  # a body outside a zoomed view is named at the edge, toward where it is
            wide = painter.fontMetrics().horizontalAdvance(name) + 2 * CHIP_PAD[0]
            high = painter.fontMetrics().height() + 2 * CHIP_PAD[1]
            left = min(max(x - wide / 2 - 14 * ux, 4.0), self._drawn_width() - wide - 4.0)
            top = min(max(y - high / 2 - 16 * uy, 24.0), self.height() - high - 24.0)
            chip(painter, QRectF(left, top, wide, high), name, self.palette().text().color())
