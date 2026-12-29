"""Prescribed paths drawn over the plane: the curve, the moving body, and its moving frame.

Drawing only. Every number is the simulation's, from the snapshot's "paths" (simulation.
prescribed.rows, A1.25): the trace, the place, T and N, the tangential and normal parts of
the acceleration, and the centre and radius of curvature, in a scene of two axes or three. Each part is an overlay of its own,
with its switch in the Show menu: the path and its body, the unit tangent T, the unit normal N,
the tangential part (dv/dt) T, the normal part (v²/ρ) N, and the osculating circle.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPen, QPolygonF

from viz.chrome import theme
from viz.chrome.formatting import number
from viz.overlays.plane_axes import BOTTOM_BAND, LEFT_BAND, si_prefix
from viz.overlays.body_drawing import CHIP_PAD, cased_text, chip, sphere
from viz.overlays.trail_cache import signature

UNIT = 30.0  # pixels: the length of a unit vector T or N
LONGEST = 110.0  # pixels: the longer of the two parts of the acceleration
SHORTEST = 6.0  # pixels: a part drawn shorter than this is left as a dot
BODY = 7.0  # pixels: the radius of the body's disc
CROWD = 3  # riders in a scene beyond which the acceleration's parts and names of speed are left out
# Each part in a hue and pen of its own, told apart without colour (viz.vector_arrows's rule).
PARTS = {  # part: (colour, pen style, label)
    "tangent": ("#2a78d6", Qt.PenStyle.SolidLine, "T"),
    "normal": ("#eb6834", Qt.PenStyle.SolidLine, "N"),
    "along": ("#1baf7a", Qt.PenStyle.DotLine, "(dv/dt) T"),
    "across": ("#4a3aa7", Qt.PenStyle.DotLine, "(v²/ρ) N"),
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


def arrow(painter, start, unit, length, colour, style, label, taken=None):
    """An arrow of `length` pixels from `start` along the screen unit vector `unit`; its label at the first corner
    of its tip clear of the rectangles in `taken` (the view's names and labels), which it joins."""
    end = QPointF(start.x() + unit.x() * length, start.y() + unit.y() * length)
    back, side = QPointF(-unit.x() * 10.0, -unit.y() * 10.0), QPointF(-unit.y() * 4.2, unit.x() * 4.2)
    head = QPolygonF([end, end + back + side, end + back * 0.75, end + back - side])
    neck = end + back * 0.8
    casing = theme.colour(theme.PAPER, theme.CASING_ALPHA)
    painter.setPen(QPen(casing, 2.2 + theme.CASING, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(start, neck)
    painter.setPen(QPen(casing, theme.CASING))
    painter.drawPolygon(head)
    painter.setPen(QPen(QColor(colour), 2.2, style, Qt.PenCapStyle.FlatCap))
    painter.drawLine(start, neck)
    painter.setPen(QPen(QColor(colour), 0.8))
    painter.setBrush(QBrush(QColor(colour)))
    painter.drawPolygon(head)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    metrics = painter.fontMetrics()
    wide, high = metrics.horizontalAdvance(label) + 2 * CHIP_PAD[0], metrics.height() + 2 * CHIP_PAD[1]
    device = painter.device()
    ahead_x = 5.0 if unit.x() >= 0.0 else -wide - 5.0  # first the corner the arrow points to: T and N at right
    ahead_y = -high - 4.0 if unit.y() <= 0.0 else 4.0  # angles then put their chips in different quarters
    behind_x, behind_y = (-wide - 5.0 if ahead_x > 0.0 else 5.0), (4.0 if ahead_y < 0.0 else -high - 4.0)
    spots = [(ahead_x, ahead_y), (ahead_x, behind_y), (behind_x, ahead_y), (behind_x, behind_y)]
    spots += [(dx, dy + n * (high + 2.0)) for n in (1, -1, 2, -2) for dx, dy in spots[:4]]
    places = []
    for dx, dy in spots:  # keep the chip inside the view, clear of the y numbers: a tip near the edge is not cut off
        place = QRectF(end.x() + dx, end.y() + dy, wide, high)
        place.moveLeft(max(LEFT_BAND + 4.0, min(place.left(), device.width() - wide - 2.0)))
        place.moveTop(max(2.0, min(place.top(), device.height() - high - 22.0)))
        places.append(place)
    def covered(rect):  # the area of the names and labels it would lie on
        return sum(max(0.0, (c := rect.adjusted(-2, -1, 2, 1).intersected(t)).width()) * max(0.0, c.height())
                   for t in (taken or ()))

    place = min(places, key=covered)  # the first clear corner of the tip, else the least covered
    if taken is not None:
        taken.append(place)
    edge = QColor(colour)
    edge.setAlpha(150)
    chip(painter, place, label, theme.INK, edge)


class PathOverlay:
    """One part of the prescribed paths' drawing, kept from each snapshot."""

    def __init__(self, part):
        self.part, self.rows = part, []
        self._polygons = {}  # (view, path name, projection) -> (the trace it was made from, its screen polygon)

    def show_state(self, snapshot):
        self.rows = snapshot.get("paths", [])

    def points(self):
        """The traces' places, so a fitted view holds the whole path."""
        if self.part != "path":
            return []
        return [tuple(p) for row in self.rows for p in row["trace"]]

    def paint(self, painter, projection, view):
        ink = view.palette().text().color()
        axes = getattr(view, "AXES", 2)
        rows = [row for row in self.rows if len(values(row["r"])) == axes]
        if self.part == "path":
            self._fold_references(view, [row for row in rows if not row.get("still")])
            view._path_lines = [self._trace_polygon(projection, view, row) for row in rows]  # names keep clear of them
        for row in rows:
            if row.get("still") and self.part != "path":
                continue  # a still guide curve (`curve`) is the line alone: no rider, no T, N or ρ
            if axes == 3 and self.part == "circle":
                continue  # each view draws the paths of its own axes; in space the circle is not drawn
            getattr(self, f"_draw_{self.part}")(painter, projection, view, row, ink, len(rows))

    def paint_side(self, painter, projection, view):
        """The path and its body in one of the small side views of space: the trace and a small
        disc, no name, arrow or ring."""
        if self.part != "path":
            return
        for row in self.rows:
            if len(values(row["r"])) != 3:
                continue
            colour = QColor(row["color"])
            trace = QPolygonF([view._point(projection, p) for p in row["trace"]])
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(colour, 1.3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                                Qt.PenJoinStyle.RoundJoin))  # fmt: skip
            painter.drawPolyline(trace)
            sphere(painter, view._point(projection, values(row["r"])), colour, 4.0, shadow=False)

    @staticmethod
    def _fold_references(view, rows):
        """The view's arrow scales take in the riders' speeds and accelerations, which no body of
        the scene has given it, so their arrows and the legend's key have a scale."""
        if view.dragging():
            return
        for row in rows:
            if row["v"] is not None:
                view._speed_reference = view._reference(
                    view._speed_reference, row["v"]["magnitude"]["value"]
                )
            if row["a"] is not None:
                view._acceleration_reference = view._reference(
                    view._acceleration_reference, row["a"]["magnitude"]["value"]
                )

    def _trace_polygon(self, projection, view, row):
        """The trace of a path as a screen polygon, kept while the trace and the projection are the ones it was made
        from: a path's trace is fixed over a run, and a frame needs only to draw it again."""
        key = (id(view), row["name"], signature(projection))
        kept = self._polygons.get(key)
        if kept is None or kept[0] is not row["trace"]:
            if len(self._polygons) >= 48:  # a zoomed or turned view moves on to new keys: the oldest go
                del self._polygons[next(iter(self._polygons))]
            kept = self._polygons[key] = (row["trace"], QPolygonF([view._point(projection, p) for p in row["trace"]]))
        return kept[1]

    def _draw_path(self, painter, projection, view, row, ink, count=1):
        colour = QColor(row["color"])
        trace = self._trace_polygon(projection, view, row)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(theme.colour(theme.PAPER, 160), theme.TRAIL_WIDTH + theme.CASING,
                            Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))  # fmt: skip
        painter.drawPolyline(trace)
        painter.setPen(QPen(colour, theme.TRAIL_WIDTH - 0.5, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))  # fmt: skip
        painter.drawPolyline(trace)
        if row.get("still"):
            return
        marks = getattr(view, "_strobe", {}).get(row["name"], [])  # the strobe's flashes along the path, as a body's
        if marks:
            rim = QColor(colour)
            rim.setAlpha(190)
            painter.setPen(QPen(rim, 1.2))
            painter.setBrush(QBrush(theme.colour(theme.PAPER, 235)))
            for mark in marks:
                point = view._point(projection, mark)
                if view._on_screen(point):
                    painter.drawEllipse(point, 3.2, 3.2)
            painter.setBrush(Qt.BrushStyle.NoBrush)
        at = view._point(projection, values(row["r"]))
        if row["v"] is not None and hasattr(view, "_reserve_velocity"):
            view._reserve_velocity(projection, at, {"v": row["v"]})  # the place's tag keeps clear of the velocity arrow
        if getattr(view, "show_position", False) and count <= CROWD:  # r from the origin, as a body's is; a crowd
            # of riders (the sides of a square) keeps its names and leaves r to the bodies
            place = values(row["r"])
            zero = view._point(projection, tuple(0.0 for _ in place))
            dx, dy = projection.offset(*place)
            offset = (dx * projection.scale, dy * projection.scale)
            pen_colour, width, style = view.kind_pen("position")
            view._draw_arrow(painter, zero, offset, pen_colour, width, style=style)
            view._draw_tip_label(painter, zero, offset, f"r of {row['name']}", pen_colour)
            if hasattr(view, "_arrows"):  # kept for the pointer to name, and for the name to keep clear of
                view._arrows.append((zero, QPointF(zero.x() + offset[0], zero.y() + offset[1]),
                                     f"{row['name']}: position r"))  # fmt: skip
        for shown, key, kind in ((view.show_acceleration, "a", "acceleration"),
                                 (view.show_velocity, "v", "velocity")):  # fmt: skip
            if shown and row[key] is not None:  # the readings' own vectors, drawn as a body's are
                view._vector_arrow(painter, projection, at, kind, "", row[key], row["name"])
        sphere(painter, at, colour, BODY)
        speed = "v = 0: no T, N or ρ" if row["refused"] else f"v = {row['speed']['value']:.4g} m/s"
        text = row["name"] if count > CROWD else f"{row['name']}, {speed}"  # a crowd keeps the names
        if hasattr(view, "_draw_name"):
            view._draw_name(painter, at, text, ink, beside_paths=True)  # clear of every name and disc drawn, inside the view
            return
        metrics = painter.fontMetrics()
        place = QRectF(at.x() + BODY + 5.0, at.y() + 4.0,
                       metrics.horizontalAdvance(text) + 2 * CHIP_PAD[0],
                       metrics.height() + 2 * CHIP_PAD[1])  # fmt: skip
        chip(painter, place, text, ink)

    def _unit_arrow(self, painter, projection, view, row, key, part):
        if row[key] is None:
            return
        at = values(row["r"])
        unit = _screen_direction(view, projection, at, values(row[key]))
        if unit is not None:
            colour, style, label = PARTS[part]
            arrow(painter, view._point(projection, at), unit, UNIT, colour, style, label, getattr(view, "_names", None))

    def _draw_tangent(self, painter, projection, view, row, ink, count=1):
        self._unit_arrow(painter, projection, view, row, "tangent", "tangent")

    def _draw_normal(self, painter, projection, view, row, ink, count=1):
        self._unit_arrow(painter, projection, view, row, "unit_normal", "normal")

    def _part_arrow(self, painter, projection, view, row, part, size_key, count=1):
        """One part of the acceleration as an arrow, drawn for a scene of up to CROWD riders. Where the view draws
        the whole acceleration, the parts are drawn at its scale, so the two are the sides of the rectangle whose
        diagonal it is; otherwise the larger part is LONGEST pixels."""
        if row[part] is None or count > CROWD:
            return
        largest = max(abs(row["tangential"]["value"]), row["normal"]["value"])
        size = abs(row[size_key]["value"])
        length = LONGEST * size / largest if largest > 0.0 else 0.0
        if view.show_acceleration and hasattr(view, "_arrow_scale"):
            length = size * view._arrow_scale(view._acceleration_reference)
        at = values(row["r"])
        unit = _screen_direction(view, projection, at, values(row[part]))
        if unit is None or length < SHORTEST:
            return
        colour, style, label = PARTS[part]
        text = f"{label} = {row[size_key]['value']:.4g} m/s²"
        start = view._point(projection, at)
        if part == "along" and view.show_velocity:  # (dv/dt) T lies on the line of v: set it 5 px to one side, both seen
            start = QPointF(start.x() - 5.0 * unit.y(), start.y() + 5.0 * unit.x())
        arrow(painter, start, unit, length, colour, style, text, getattr(view, "_names", None))

    def _draw_along(self, painter, projection, view, row, ink, count=1):
        self._part_arrow(painter, projection, view, row, "along", "tangential", count)

    def _draw_across(self, painter, projection, view, row, ink, count=1):
        self._part_arrow(painter, projection, view, row, "across", "normal", count)

    def _draw_circle(self, painter, projection, view, row, ink, count=1):
        """The osculating circle from the readings' centre and radius, with the radius to the
        body; none where the radius is beyond any view (a straight stretch), and none for a path that
        is a circle among more than two riders (it is the path itself, and a crowd of radii hides it)."""
        if row["radius"] is None or row["centre"] is None or (row["kind"] == "circle" and count > 2):
            return
        centre = view._point(projection, values(row["centre"]))
        pixels = row["radius"]["value"] * projection.scale
        if not 1.0 < pixels < 1e5:
            return
        colour = QColor(row["color"])
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if row["kind"] != "circle":  # on a circle the osculating circle is the path, drawn already
            painter.setPen(QPen(theme.colour(theme.PAPER, 200), 3.2, Qt.PenStyle.SolidLine))
            painter.drawEllipse(centre, pixels, pixels)
            painter.setPen(QPen(colour, 1.3, Qt.PenStyle.DashLine))
            painter.drawEllipse(centre, pixels, pixels)
        body = view._point(projection, values(row["r"]))
        painter.setPen(QPen(theme.colour(theme.INK_3, 160), 1.0, Qt.PenStyle.DashLine))  # faint: N lies along it
        painter.drawLine(body, centre)
        span = math.hypot(centre.x() - body.x(), centre.y() - body.y())
        radius = row["radius"]["value"]
        factor, prefix = si_prefix(radius)  # 384.4 Mm: the prefix the axes use for a length of that size
        text = f"ρ = {number(radius / factor, 4)} {prefix}m"
        metrics, device = painter.fontMetrics(), painter.device()
        wide, high = metrics.horizontalAdvance(text), metrics.height()
        taken = getattr(view, "_names", None)
        # beside the radius line, past the normal part's arrow where it can be, under the line or over it: the first
        # place clear of the chips and names already drawn, inside the view and clear of the axes' numbers
        first = max(0.5, min(0.75, (LONGEST + 90.0) / span)) if span > 0.0 else 0.5
        places = []
        for along in (first, 0.85, 0.5, 0.35, 1.0, 1.3):  # then at the centre and past it, off the N arrow's chip
            on = QPointF(body.x() + along * (centre.x() - body.x()), body.y() + along * (centre.y() - body.y()))
            for drop in (metrics.ascent() + 4.0, -metrics.descent() - 4.0):
                x = max(LEFT_BAND + 4.0, min(on.x() + 4.0, device.width() - wide - 4.0))
                y = max(metrics.ascent() + 4.0, min(on.y() + drop, device.height() - BOTTOM_BAND - 6.0))
                places.append(QRectF(x, y - metrics.ascent(), wide, high))
        for over in (1.0, -1.0):  # under the osculating circle, then over it: clear of a small circle's crowded inside
            y = centre.y() + over * (pixels + 4.0) + (0.0 if over > 0.0 else -high)
            x = max(LEFT_BAND + 4.0, min(centre.x() - wide / 2.0, device.width() - wide - 4.0))
            places.append(QRectF(x, max(2.0, min(y, device.height() - BOTTOM_BAND - 6.0 - high)), wide, high))

        def covered(rect):  # the area of the names and labels it would lie on
            return sum(max(0.0, (c := rect.adjusted(-2, -1, 2, 1).intersected(t)).width()) * max(0.0, c.height())
                       for t in (taken or ()))

        place = min(places, key=covered)  # the first clear place, else the least covered
        if taken is not None:
            taken.append(place)
        cased_text(painter, QPointF(place.left(), place.top() + metrics.ascent()), text, ink)


def install(window):
    """Each part's overlay on the plane and in space, its switch in the Show menu; the path and
    the osculating circle and the acceleration's two parts shown, the rest off."""
    window.path_overlays, window.path_actions = {}, {}
    for part in ("path", "tangent", "normal", "along", "across", "circle"):
        overlay = PathOverlay(part)
        window.path_overlays[part] = overlay
        window.path_actions[part] = window.add_overlay(
            overlay, TITLES[part], TIPS[part], ("plane", "solid"), shown=part in ("path", "circle", "along", "across")
        )
