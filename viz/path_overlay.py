"""Prescribed paths drawn over the plane: the curve, the moving body, and its moving frame.

Drawing only. Every number is the simulation's, from the snapshot's "paths" (simulation.
prescribed.rows, A1.25): the trace, the place, T and N, the tangential and normal parts of
the acceleration, and the centre and radius of curvature. Each part is an overlay of its own,
with its switch in the Show menu: the path and its body, the unit tangent T, the unit normal N,
the tangential part (dv/dt) T, the normal part (v²/ρ) N, and the osculating circle.
"""

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPen, QPolygonF

UNIT = 30.0  # pixels: the length of a unit vector T or N
LONGEST = 110.0  # pixels: the longer of the two parts of the acceleration
SHORTEST = 6.0  # pixels: a part drawn shorter than this is left as a dot
BODY = 6.0  # pixels: the radius of the body's disc
# Each part in a hue and pen of its own, told apart without colour (viz.vector_arrows's rule).
PARTS = {  # part: (colour, pen style, label)
    "tangent": ("#2a78d6", Qt.PenStyle.SolidLine, "T"),
    "normal": ("#eb6834", Qt.PenStyle.SolidLine, "N"),
    "along": ("#1baf7a", Qt.PenStyle.DashLine, "(dv/dt) T"),
    "across": ("#4a3aa7", Qt.PenStyle.DashLine, "(v²/ρ) N"),
}
TIPS = {
    "path": "Each prescribed path, traced over the run, and the body moving on it (Tier 1)",
    "tangent": "The unit tangent T = v/|v| at the body on each prescribed path",
    "normal": "The unit normal N, toward the centre of curvature, where the path surely turns",
    "along": "The tangential part of the acceleration, (dv/dt) T, which changes the speed",
    "across": "The normal part of the acceleration, (v²/ρ) N, which turns the velocity",
    "circle": "The osculating circle: radius ρ about the centre of curvature",
}
TITLES = {
    "path": "Paths: the prescribed curve and its body",
    "tangent": "Paths: the unit tangent T",
    "normal": "Paths: the unit normal N",
    "along": "Paths: the tangential part (dv/dt) T",
    "across": "Paths: the normal part (v²/ρ) N",
    "circle": "Paths: the osculating circle",
}


def values(figure):
    return [part["value"] for part in figure["components"]]


def _screen_direction(view, projection, at, vector):
    """The unit screen direction of a world vector at a world point, or None."""
    start = view._point(projection, at)
    tip = view._point(projection, [a + v for a, v in zip(at, vector)])
    dx, dy = tip.x() - start.x(), tip.y() - start.y()
    length = math.hypot(dx, dy)
    return None if length == 0.0 else QPointF(dx / length, dy / length)


def arrow(painter, start, unit, length, colour, style, label):
    """An arrow of `length` pixels from `start` along the screen unit vector `unit`."""
    end = QPointF(start.x() + unit.x() * length, start.y() + unit.y() * length)
    painter.setPen(QPen(QColor(colour), 2.2, style))
    painter.drawLine(start, end)
    back, side = QPointF(-unit.x() * 8.0, -unit.y() * 8.0), QPointF(-unit.y() * 4.0, unit.x() * 4.0)
    painter.setPen(QPen(QColor(colour), 1.0))
    painter.setBrush(QBrush(QColor(colour)))
    painter.drawPolygon(QPolygonF([end, end + back + side, end + back - side]))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawText(end + QPointF(4.0, -4.0), label)


class PathOverlay:
    """One part of the prescribed paths' drawing, kept from each snapshot."""

    def __init__(self, part):
        self.part, self.rows = part, []

    def show_state(self, snapshot):
        self.rows = snapshot.get("paths", [])

    def points(self):
        """The traces' places, so a fitted view holds the whole path."""
        if self.part != "path":
            return []
        return [tuple(p) for row in self.rows for p in row["trace"]]

    def paint(self, painter, projection, view):
        ink = view.palette().text().color()
        for row in self.rows:
            if len(values(row["r"])) != 2:
                continue  # the plane draws two axes; a solid scene's paths are read, not drawn
            getattr(self, f"_draw_{self.part}")(painter, projection, view, row, ink)

    def _draw_path(self, painter, projection, view, row, ink):
        colour = QColor(row["color"])
        painter.setPen(QPen(colour, 1.6))
        trace = [view._point(projection, p) for p in row["trace"]]
        painter.drawPolyline(QPolygonF(trace))
        at = view._point(projection, values(row["r"]))
        painter.setPen(QPen(ink, 1.0))
        painter.setBrush(QBrush(colour))
        painter.drawEllipse(at, BODY, BODY)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        speed = "v = 0: no T, N or ρ" if row["refused"] else f"v = {row['speed']['value']:.4g} m/s"
        painter.drawText(at + QPointF(BODY + 3.0, BODY + 12.0), f"{row['name']}, {speed}")

    def _unit_arrow(self, painter, projection, view, row, key, part):
        if row[key] is None:
            return
        at = values(row["r"])
        unit = _screen_direction(view, projection, at, values(row[key]))
        if unit is not None:
            colour, style, label = PARTS[part]
            arrow(painter, view._point(projection, at), unit, UNIT, colour, style, label)

    def _draw_tangent(self, painter, projection, view, row, ink):
        self._unit_arrow(painter, projection, view, row, "tangent", "tangent")

    def _draw_normal(self, painter, projection, view, row, ink):
        self._unit_arrow(painter, projection, view, row, "unit_normal", "normal")

    def _part_arrow(self, painter, projection, view, row, part, size_key):
        if row[part] is None:
            return
        largest = max(abs(row["tangential"]["value"]), row["normal"]["value"])
        size = abs(row[size_key]["value"])
        length = LONGEST * size / largest if largest > 0.0 else 0.0
        at = values(row["r"])
        unit = _screen_direction(view, projection, at, values(row[part]))
        if unit is None or length < SHORTEST:
            return
        colour, style, label = PARTS[part]
        text = f"{label} = {row[size_key]['value']:.4g} m/s²"
        arrow(painter, view._point(projection, at), unit, length, colour, style, text)

    def _draw_along(self, painter, projection, view, row, ink):
        self._part_arrow(painter, projection, view, row, "along", "tangential")

    def _draw_across(self, painter, projection, view, row, ink):
        self._part_arrow(painter, projection, view, row, "across", "normal")

    def _draw_circle(self, painter, projection, view, row, ink):
        if row["radius"] is None:
            return
        centre = view._point(projection, values(row["centre"]))
        pixels = row["radius"]["value"] * projection.scale
        if pixels > 1e5:
            return  # a circle this large reads as the path itself
        painter.setPen(QPen(QColor(row["color"]), 1.2, Qt.PenStyle.DotLine))
        painter.drawEllipse(centre, pixels, pixels)
        painter.drawLine(view._point(projection, values(row["r"])), centre)
        painter.drawText(centre + QPointF(4.0, -4.0), f"ρ = {row['radius']['value']:.4g} m")


def install(window):
    """Each part's overlay on the plane, its switch in the Show menu; the path shown, the rest off."""
    window.path_overlays, window.path_actions = {}, {}
    for part in ("path", "tangent", "normal", "along", "across", "circle"):
        overlay = PathOverlay(part)
        window.path_overlays[part] = overlay
        window.path_actions[part] = window.add_overlay(
            overlay, TITLES[part], TIPS[part], ("plane",), shown=part == "path"
        )
