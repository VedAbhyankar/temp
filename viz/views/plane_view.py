"""The plane: a scene of two axes, x along and y up, drawn at one scale on
both axes, so a circle stays a circle and an angle is the angle it is.

A grid in metres lies behind the scene. The ground, y = 0, is a solid line
with a faint tint below it; nothing stops a body there until collisions come
(Tier 7), so a body falling past it is drawn below it. Each body is a disc
in its colour, named, with its recorded path behind it, an arrow for its
velocity (and, when chosen, a dashed one for its acceleration), and a box
for its error ranges on x and y once the view is zoomed in far enough for
the box to show. The calculator's position for it is a dotted ring, and its
path is dashed. Faint dots are strobe marks; a watched place is a dashed
line, upright for a watch on x and level for a watch on y. A body with a
mass (Tier 2) carries a dark core (its mass is in the Body tab); where bodies crowd, only the selected body
and the one under the pointer are named, and, with View >
Force arrows, its forces: each named force, its weight and the net force.

With View > Show the potential field and Show the vector field, the plane draws
the environment beneath the bodies (viz.field_overlay): the potential phi as a heat
map with its equipotentials, and the field g as arrows of one length coloured by
|g|, a colour bar for each at the foot of the view. The samples are the
simulation's, readings.field_samples over a lattice of nodes SAMPLE_PIXELS apart
on the screen, anchored at the origin and reaching SPARE_NODES beyond each edge,
so a short pan needs none read again; the window reads them again when the field
or the region shown changes. A pointer over a field arrow names g and phi there.

Wheel to zoom, drag empty ground to pan, double-click to fit. A body, its
arrows' rings and a right click are handled as the space view says: drag a
body to move it, a ring to set its velocity, acceleration or a named force.

With a frame chosen in the Frame tab (A2.20, A6.13), the plane is drawn from it, as
readings.drawn_in_frame reads the scene there: every body's place, arrows and path in the
frame's coordinates, the frame's own forces dotted, and no ground, watched place, field or
contact, which are the scene's. A drag there is typed on the drawing and read back into
the scene (simulation.frames.in_scene); the frame's rider stays at its origin, so a drag of it
only selects it.

A static body (Tier 7), a floor or a wall, is its shape at its true size, filled
with its colour (a grey unless chosen) and hatched. With Show > Contacts, each contact's points, normals and pushes
are drawn over the bodies (viz.contact_overlay).
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtWidgets import QToolTip
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPen, QPolygonF

from viz.chrome import theme
from viz.focus import draw_links
from viz.overlays.body_drawing import chip
from viz.overlays.general_overlay import draw_general_solvers_2d
from viz.chrome.formatting import figure_text, number, value_with_range
from viz.overlays import watch_labels
from viz.views.graph_view import GraphView
from viz.overlays.plane_axes import BOTTOM_BAND, PlaneAxes
from viz.overlays.projection import PAD, bounds_of, PlaneProjection, fitted_plane, visible_runs
from viz.views.space_view import BODY, SpaceView, dynamics_line, values_of
from viz.overlays.trail_cache import TrailCache

MARGIN = 40  # pixels between the widget's edge and a fitted view's content
GROUND_ROOM = 90  # pixels below the ground of a fitted view standing on it: its tag, names and the scale bar
SOIL_DEPTH = 260  # pixels below the ground over which the soil's tint fades
HATCH = (12.0, 6.0)  # pixels: the ground's hatch strokes, their spacing and their length
STATIC_ALPHA = 90  # a static body's fill, its colour faded (Tier 7)


FADE_CHUNKS = 24  # a trail is drawn in this many pieces, each fainter than the next
FADE_LEAST = 0.10  # the opacity of the oldest piece of a trail
CASING_FROM = 0.4  # a trail's pieces older than this (as a share of its length) have no paper casing


class PlaneView(PlaneAxes, SpaceView):
    AXES = 2

    def __init__(self, parent=None):
        super().__init__(parent)
        self._watch_lines = {}  # {(upright, pixel): [full labels]}, as last painted
        self._y_stretch = 1.0  # the header's `scale y K`: y drawn K times taller than x
        self._ground_tag = None  # (text, pixel row of the ground) while a paint places it
        self.setToolTip(
            "Wheel to zoom, drag empty ground to pan, double-click to fit; drag a body to "
            "move it, a ring to set its arrow; right-click to add a body"
        )
        self.ground_marks = []  # [(x in metres, label)]: measured places drawn on the ground
        self.graph = GraphView()  # y(t) and v_y(t) of a motion along one axis, in a column beside it (never shown itself)
        self.graph.show_slopes = False
        self._trails = TrailCache()  # each body's path, projected and clipped once and extended (viz.trail_cache)

    # --- the environment's potential and field ---------------------------------------

    def field_request(self, coarse=False, projection=None):
        """The nodes the potential and the field are sampled at for the view as it is,
        as readings.field_samples takes them: the region shown, on a lattice at least
        SAMPLE_PIXELS apart on the screen (twice as wide when `coarse`, while the scene
        plays), anchored at the origin so that panning keeps it, SPARE_NODES beyond
        each edge."""
        projection = projection or self.projection()
        return self._lattice(projection.visible(), projection.scale, coarse)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.region_changed.emit()

    COLUMN_FROM = 760  # the least width of a view that keeps a column for the graphs

    def _straight(self):
        """Whether every body moves along one upright line (x never changes): a fall, a throw straight up."""
        if self.AXES != 2 or not self._bodies or self.drawn_in is not None or not self.graph._traces:
            return False
        key = (self._bodies, self._paths, self._calculator_paths, self._strobe, self._extents)  # what _points reads
        kept = getattr(self, "_straight_kept", None)  # cached once per displayed state across _drawn_width calls
        if kept is not None and len(kept[0]) == len(key) and all(a is b for a, b in zip(kept[0], key)):
            return kept[1]
        found = bounds_of(self._points())
        straight = False
        if found is not None:
            (x_low, x_high), (y_low, y_high) = found[:2]
            straight = y_high - y_low > 0.0 and x_high - x_low <= 1e-9 * (y_high - y_low)
        self._straight_kept = (key, straight)
        return straight

    def _column(self):
        """The width of the column at the right that holds the run's y(t) and v_y(t), for a motion along one
        upright line, where the scene's own width would be bare; none otherwise."""
        if self.width() < self.COLUMN_FROM or not self._straight():
            return 0
        return int(min(480, 0.42 * self.width()))

    def _drawn_width(self):
        return self.width() - self._column()

    def _draw_column(self, painter, ink):
        """The graphs' column: paper over the grid, the plots in the bodies' colours with the watches' moments."""
        column = self._column()
        if not column:
            return
        left = float(self.width() - column)
        painter.fillRect(QRectF(left, 0.0, column, self.height()), self.palette().base())
        painter.setPen(QPen(self._quiet(ink, 90), 1.0))
        painter.drawLine(QPointF(left, 0.0), QPointF(left, self.height()))
        names = ("x", "v") if self.graph.speed_changes() else ("x",)
        area = QRectF(left + 64, 112.0, column - 64 - 16, self.height() - 112.0 - BOTTOM_BAND - 40)
        painter.save()
        painter.setFont(theme.font(painter.font(), "label"))
        self.graph.paint_plots(painter, area, names, ink)
        painter.restore()

    def projection(self):
        """Where the view draws the scene now: fitted to it, or as zoomed and panned."""
        if self._view is None:
            bounds = self.world_bounds()
            fitted = fitted_plane(bounds, self._drawn_width(), self.height(), MARGIN, self._y_stretch)
            (_, _), (low, high) = bounds
            low += PAD * (high - low) / (1.0 + 2.0 * PAD)  # what the scene occupies, without the fit's padding
            if self.has_ground and abs(low) <= 0.02 * (high - low) and self.AXES == 2:
                # everything stands on the ground (y = 0): the ground sits GROUND_ROOM pixels above the bottom edge and the
                # room that is left lies above the path, none of it below the ground
                fitted = PlaneProjection(fitted.centre_x, low + (0.5 * self.height() - GROUND_ROOM) / (fitted.scale * self._y_stretch),
                                         fitted.scale, self._drawn_width(), self.height(), self._y_stretch)  # fmt: skip
            return fitted
        view = self._view
        return PlaneProjection(
            view.centre_x, view.centre_y, view.scale, self._drawn_width(), self.height(), self._y_stretch
        )

    def set_y_stretch(self, stretch):
        """Draw y `stretch` times taller than x (the header's `scale y K`; 1 draws both axes alike), refitted."""
        self._y_stretch = float(stretch) if stretch else 1.0
        self._view = None
        self.update()

    def _point(self, projection, values):
        return QPointF(*projection.to_screen(values[0], values[1]))

    def _screen_points(self):
        projection = self.projection()
        return {body["id"]: self._point(projection, values_of(body["x"])) for body in self._bodies}

    # --- drawing ----------------------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        painter.fillRect(self.rect(), palette.base())
        ink = palette.text().color()
        projection = self.projection()
        painter.setFont(theme.font(painter.font(), "label"))
        self._begin_paint()
        self._reserve_legend(painter, ink, self._drawn_width() - 8, 4)
        scales = self._overlay_scales()
        self._draw_potential(painter, projection.to_screen, scales)
        step = self._tick_step(projection)
        self._fit_left_band(painter, projection, step)
        self._draw_grid(painter, projection, ink, step)
        self._draw_equipotentials_and_field(
            painter, projection.to_screen, projection.offset, scales
        )
        self._draw_watches(painter, projection, ink)
        for body in self._bodies:
            self._draw_paths(painter, projection, body)
        draw_links(painter, self.links, self._bodies, lambda place: self._point(projection, place))
        self._reserve_discs(projection)
        for body in self._bodies:
            self._draw_body(painter, projection, body, ink)
        self._draw_overlays(painter, projection)
        self._draw_ground_marks(painter, projection, ink)
        self._draw_ground_tag(painter)  # after the bodies: clear of their names, discs and arrows
        self._draw_frame(painter, projection, ink, step)
        self._draw_titles(painter, ink)
        self._draw_column(painter, ink)
        self._draw_arrow_legend(painter, ink, self._drawn_width() - 8, 4)
        self._draw_overlay_legend(painter, ink, scales, self.width())
        self._draw_hint(painter, ink, self._left + 12)
        self._draw_hovered(painter, ink)
        if not self._bodies and self._general_solvers:
            draw_general_solvers_2d(painter, self.rect(), self._general_solvers, ink)
        elif not self._bodies and not any(hasattr(o, "points") and o.points() for o in self.overlays):
            painter.setPen(self._quiet(ink, 110))
            painter.drawText(
                self.rect(), Qt.AlignmentFlag.AlignCenter, "No bodies: add one, or load a preset."
            )
        painter.end()

    def _draw_grid(self, painter, projection, ink, step):
        """Grid lines a 1-2-5 step apart, the same on both axes, with fainter minor lines
        between; where something falls toward it, the ground, y = 0: the edge of a solid,
        a firm line with short hatch strokes beneath it (the drawing's mark of a fixed
        support) over soil whose tint fades with depth. The numbers are the frame's
        (viz.plane_axes)."""
        ground = projection.to_screen(0.0, 0.0)[1]
        if self.has_ground and ground < self.height():
            top = max(ground, 0.0)
            soil = QLinearGradient(QPointF(0.0, ground), QPointF(0.0, ground + SOIL_DEPTH))
            soil.setColorAt(0.0, theme.colour(theme.GROUND_FILL, 60))
            soil.setColorAt(1.0, theme.colour(theme.GROUND_FILL, 14))
            painter.fillRect(QRectF(0.0, top, self.width(), self.height() - top), QBrush(soil))
        self._draw_grid_lines(painter, projection, ink, step)
        if self.has_ground and 0.0 <= ground <= self.height() - BOTTOM_BAND:
            spacing, length = HATCH
            painter.setPen(QPen(theme.colour(theme.GROUND_LINE, 70), 1.0))
            x = 0.0
            while x < self.width() + length:
                painter.drawLine(QPointF(x, ground + 1.0), QPointF(x - length, ground + 1.0 + length))
                x += spacing
            painter.setPen(QPen(QColor(theme.GROUND_LINE), 1.75))
            painter.drawLine(QPointF(0.0, ground), QPointF(self.width(), ground))
            text = "ground, y = 0 (no contact before Tier 7)"
            if any("static" in body for body in self._bodies):
                text = "ground, y = 0: only a static body stops a body"
            self._ground_tag = (text, ground)  # placed once the discs are known (_draw_ground_tag)

    def _draw_ground_marks(self, painter, projection, ink):
        """Measured places on the ground (a record's landing distances): a diamond on the ground's line and a leader up
        to its label, the labels in rows above the ground, each in the first row clear of the labels drawn."""
        ground = self._ground_band_top()
        if not self.ground_marks or ground is None or self._straight():
            return
        metrics = painter.fontMetrics()
        high = metrics.height() + 4
        edge = QColor(theme.INK_2)
        rows, leaders = [], []
        for x_metres, text in sorted(self.ground_marks):
            x = projection.to_screen(x_metres, 0.0)[0]
            wide = metrics.horizontalAdvance(text) + 10
            left = min(x - 2.0, self._drawn_width() - wide - 4.0)
            for row in range(len(self.ground_marks) + 6):
                top = ground - 40 - row * (high + 2)
                place = QRectF(left, top, wide, high)
                if not any(place.adjusted(-2, -1, 2, 1).intersects(taken) for taken in rows + self._names):
                    break
            rows.append(place)
            self._names.append(place)
            leaders.append((x, ground, place))
        painter.setPen(QPen(edge, 1.0, Qt.PenStyle.DotLine))
        for x, row, place in leaders:
            painter.drawLine(QPointF(x, row), QPointF(x, place.bottom()))
        for (x, row, place), (_, text) in zip(leaders, sorted(self.ground_marks)):
            painter.setPen(QPen(edge, 1.2))
            painter.setBrush(QBrush(QColor("#ffffff")))
            painter.drawPolygon(QPolygonF([QPointF(x, row - 5), QPointF(x + 5, row),
                                           QPointF(x, row + 5), QPointF(x - 5, row)]))  # fmt: skip
            painter.setBrush(Qt.BrushStyle.NoBrush)
            chip(painter, place, text, theme.INK_2)

    def _ground_band_top(self):
        """The pixel row of the ground's line where a ground is drawn and on screen, else None: a label stays above it."""
        if not self.has_ground:
            return None
        row = self.projection().to_screen(0.0, 0.0)[1]
        return row if 0.0 < row < self.height() else None

    def _draw_ground_tag(self, painter):
        """The ground's tag, below its line at the first place along it clear of every label, disc and
        arrow drawn so far, then a row lower."""
        tag, self._ground_tag = self._ground_tag, None
        if tag is None:
            return
        text, ground = tag
        metrics = painter.fontMetrics()
        wide, high = metrics.horizontalAdvance(text) + 10, metrics.height() + 4
        left = self._left + 8
        shafts = [QRectF(tail, tip).normalized().adjusted(-3, -3, 3, 3) for tail, tip, *_ in self._arrows]
        for row in range(4):
            top = ground + 12 + row * (high + 4)
            x = float(left)
            while x + wide < self._drawn_width() - 8:
                place = QRectF(x, top, wide, high)
                if top + high < self.height() - BOTTOM_BAND and not any(
                    place.adjusted(-2, -2, 2, 2).intersects(taken) for taken in self._names + shafts
                ):
                    chip(painter, place, text, theme.INK_2)
                    self._names.append(place)  # a name drawn later moves off it
                    return
                x += 40.0

    _crowded = False
    CROWD = 70.0  # pixels: bodies closer than this on the screen crowd, and only the selected or pointed one is named

    def _named(self, body):
        """Whether a body's name is drawn: always where the bodies stand apart; where they crowd, only the
        selected body's and the one under the pointer."""
        return not self._crowded or body["id"] in (self._selected, getattr(self, "_hover_body", None))

    def _reserve_discs(self, projection):
        """Each body's disc is a place no name is drawn over: a name drawn for one body
        keeps off the discs of the others. Whether the bodies crowd is read here, once a paint."""
        points = [self._point(projection, values_of(body["x"])) for body in self._bodies if "static" not in body]
        points = [p for p in points if self._on_screen(p, 0)]
        self._crowded = len(points) > 6 or any(
            abs(a.x() - b.x()) < self.CROWD and abs(a.y() - b.y()) < 0.5 * self.CROWD
            for i, a in enumerate(points) for b in points[i + 1:]
        )
        for body in self._bodies:
            if "static" in body:
                continue
            point = self._point(projection, values_of(body["x"]))
            if self._on_screen(point, 0):
                self._names.append(QRectF(point.x() - BODY - 2, point.y() - BODY - 2,
                                          2 * BODY + 4, 2 * BODY + 4))  # fmt: skip
            if self.show_calculator and body.get("calculator_x") is not None:  # the calculator's ring is as much a disc
                ring = self._point(projection, values_of(body["calculator_x"]))
                if self._on_screen(ring, 0):
                    self._names.append(QRectF(ring.x() - BODY - 4, ring.y() - BODY - 4,
                                              2 * BODY + 8, 2 * BODY + 8))  # fmt: skip

    def _draw_watches(self, painter, projection, ink):
        """A dashed line at each watched place: upright at x = c, level at y = c. Their labels
        (viz.watch_labels): watches on one line that read alike share a chip, a label too long for
        its place is shortened to what is watched with the body's colour as its key, none is drawn
        over another label, a name or a disc, and the pointer over a line names every watch on it."""
        pen = QPen(QColor(theme.INK_3), 1.0, Qt.PenStyle.DashLine)
        first = max(40, 30 + 20 * len(self._legend_rows(ink)))  # labels start below the legend
        colours = {body["id"]: body["color"] for body in self._bodies}

        def line_of(watch):
            value = watch["target"]["value"]
            upright = watch["axis"] == 0
            return (upright, round(projection.to_screen(value, value)[0 if upright else 1]))

        grouped = watch_labels.groups(
            self._watches, line_of, lambda w: colours.get(w["object_ids"][0])
        )
        self._watch_lines = {}
        painter.setPen(pen)
        for (upright, at), _, fulls, _ in grouped:
            if (upright, at) not in self._watch_lines:
                if upright:
                    painter.drawLine(QPointF(at, 0.0), QPointF(at, self.height()))
                else:
                    painter.drawLine(QPointF(0.0, at), QPointF(self.width(), at))
            self._watch_lines.setdefault((upright, at), []).extend(fulls)
        left = self._left + 4
        field = QRectF(left, 2.0, self._drawn_width() - left - 4.0, self.height() - BOTTOM_BAND - 6.0)

        def slots(line, wide, high):
            upright, at = line
            for k in range(60):
                if upright:  # right of the line below the legend, then left of it
                    yield QRectF(at + 5, first + (high + 2) * k, wide, high)
                    yield QRectF(at - 5 - wide, first + (high + 2) * k, wide, high)
                else:  # above the line at the left, then at the right, then below it
                    yield QRectF(left + 4, at - high - 4 - (high + 2) * k, wide, high)
                    yield QRectF(field.right() - wide, at - high - 4 - (high + 2) * k, wide, high)
                    yield QRectF(left + 4, at + 4 + (high + 2) * k, wide, high)

        for found in watch_labels.place_groups(painter, grouped, slots, self._names, field):
            watch_labels.draw_chip(painter, found, QColor(theme.INK_2))

    def watch_tip(self, position):
        """The full labels of the watches on the line under the pixel `position`, or None."""
        for (upright, at), fulls in self._watch_lines.items():
            if abs((position.x() if upright else position.y()) - at) <= 4:
                return watch_labels.hover_text(fulls)
        return None

    def _polyline(self, painter, projection, points, pen):
        screen = [projection.to_screen(p[0], p[1]) for p in points]
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for run in visible_runs(screen, self._clip_rect()):
            painter.drawPolyline(QPolygonF([QPointF(x, y) for x, y in run]))

    def _draw_trail(self, painter, projection, path, colour, width, name=None):
        """A body's recorded path, fading with age: pieces of the path, the newest at full
        opacity and the oldest at FADE_LEAST of it, so a long path does not bury the
        present. Drawing only; the path is the record's. The projected, clipped pieces are kept
        between frames and extended (viz.trail_cache), so a frame costs the points it adds."""
        found = self._trails.pieces(
            name, path, lambda p: projection.to_screen(p[0], p[1]), self._clip_rect(), projection, FADE_CHUNKS
        )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        round_ = (Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.BevelJoin)  # a bevel on points this close is as smooth, and cheaper
        for age, polygons in found:  # age is 1 for the newest
            tint = QColor(colour)
            tint.setAlphaF(FADE_LEAST + (1.0 - FADE_LEAST) * age * age)
            if age >= CASING_FROM:  # the paper under the oldest pieces is too faint to see: not drawn
                painter.setPen(QPen(theme.colour(theme.PAPER, 150 * age), width + theme.CASING, *round_))
                for polygon in polygons:
                    painter.drawPolyline(polygon)
            painter.setPen(QPen(tint, width, *round_))
            for polygon in polygons:
                painter.drawPolyline(polygon)

    def _draw_paths(self, painter, projection, body):
        colour = QColor(body["color"])
        selected = body["id"] == self._selected
        path = self._paths.get(body["id"], [])
        if len(path) > 1:
            width = theme.TRAIL_WIDTH + (0.8 if selected else 0.0)
            self._draw_trail(painter, projection, path, colour, width, body["id"])
        if self.show_calculator and len(self._calculator_paths.get(body["id"], [])) > 1:
            pen = QPen(colour.darker(170), 1.1, Qt.PenStyle.DashLine)
            pen.setDashPattern([4.0, 4.0])
            self._polyline(painter, projection, self._calculator_paths[body["id"]], pen)
        rim = QColor(colour)
        rim.setAlpha(190)
        painter.setPen(QPen(rim, 1.2))
        painter.setBrush(QBrush(theme.colour(theme.PAPER, 235)))
        for mark in self._strobe.get(body["id"], []):
            point = self._point(projection, mark)
            if self._on_screen(point):
                painter.drawEllipse(point, 3.2, 3.2)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_static(self, painter, projection, body, ink):
        """A static body at its true size, turned to its angle: its colour (a grey unless
        chosen) faded and hatched, named."""
        measures = body["static"]["measures"]
        angle = body["static"]["orientation"]["value"]
        cx, cy = values_of(body["x"])
        c, s = math.cos(angle), math.sin(angle)

        def at(along, across):
            return self._point(
                projection, (cx + along * c - across * s, cy + along * s + across * c)
            )

        fill = QColor(body["color"])
        fill.setAlpha(STATIC_ALPHA)
        painter.setPen(QPen(ink, 2.5 if body["id"] == self._selected else 1.2))
        for brush in (
            QBrush(fill),
            QBrush(self._quiet(ink, 60), Qt.BrushStyle.BDiagPattern),
        ):
            painter.setBrush(brush)
            if measures["kind"] == "disc":
                r = measures["radius"] * projection.scale
                painter.drawEllipse(at(0.0, 0.0), r, r)
            else:
                w, h = 0.5 * measures["width"], 0.5 * measures["height"]
                painter.drawPolygon(QPolygonF([at(w, h), at(-w, h), at(-w, -h), at(w, -h)]))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        corner = at(0.0, 0.0)
        if measures["kind"] != "disc":
            corner = at(-0.5 * measures["width"], 0.5 * measures["height"])
        self._draw_name(painter, QPointF(corner.x() + 4, corner.y() + 18), body["name"], ink)

    def _draw_body(self, painter, projection, body, ink):
        if "static" in body:
            self._draw_static(painter, projection, body, ink)
            return
        colour = QColor(body["color"])
        x = body["x"]
        point = self._point(projection, values_of(x))
        if not self._on_screen(point, 0):
            self._draw_off_screen(painter, point, colour, body["name"])
            return
        if self.show_ranges:
            half_x = x["components"][0]["radius"] * projection.scale
            half_y = x["components"][1]["radius"] * projection.scale
            if max(half_x, half_y) >= 0.5:  # the box shows once it spans a pixel
                half_x, half_y = max(half_x, 0.5), max(half_y, 0.5)
                painter.setPen(QPen(colour.darker(130), 1.2))
                painter.drawRect(
                    QRectF(point.x() - half_x, point.y() - half_y, 2 * half_x, 2 * half_y)
                )
        if self.show_calculator and body["calculator_x"] is not None:
            ring = self._point(projection, values_of(body["calculator_x"]))
            if self._on_screen(ring):
                painter.setPen(QPen(ink, 1.2, Qt.PenStyle.DotLine))
                painter.drawEllipse(ring, BODY + 3, BODY + 3)
        self._draw_size(painter, point, body, projection.scale)
        self._draw_shape(painter, point, body, projection.scale)
        self._draw_vectors(painter, projection, body, point, colour)
        self._draw_disc(painter, point, body, ink)
        if self._named(body):
            self._draw_name(painter, point, body["name"], ink)

    def _draw_titles(self, painter, ink):
        """The axes' names, and the selected body's position, velocity and speed;
        for a body with a mass, its mass, the net force on it and the
        acceleration it gives."""
        title = None if self.has_ground else "x and y, one scale on both axes"
        prime = ""
        if self.drawn_in is not None:  # A2.20, A6.13: the frame the scene is drawn from
            prime = "'"
            turning = ", turning with it" if self.drawn_in["turning"] else ""
            counted = "counted" if self.drawn_in["counted"] else "not counted"
            title = (
                f"from the frame riding {self.drawn_in['rider']}{turning}: x' and y', one "
                f"scale on both axes; its forces {counted}, dotted"
            )
        if self.projected is not None:  # A1.14: the plane of four axes, a projection of it
            title = (
                "A projection on the x-y plane of a space of four axes: x and y, one scale "
                "on both axes; z and w are not drawn"
            )
        top = 4
        if title is not None:  # the plain plane's axes are titled by its frame
            # past the y axis's own title, "y (Mm)", which is wider than the numbers' band
            left = max(self._left + 4, 3 + painter.fontMetrics().horizontalAdvance("y (Mm)") + 14)
            self._backed_text(painter, QRectF(left, 4, 640, 16), title, ink)
            top = 20
        body = self._selected_body()
        if body is None or not self.show_values:
            return
        if self.projected is not None:  # the two axes left out, as numbers
            z, w = self.projected["bodies"][body["id"]]["x"]
            self._backed_text(
                painter, QRectF(self._left + 4, top + 48, 640, 16),
                f"{body['name']}: z = {number(z['value'], 6)} m, w = {number(w['value'], 6)} m "
                f"(not drawn)", ink,
            )  # fmt: skip
        xp, vp = body["x"]["components"], body["v"]["components"]
        self._backed_text(
            painter,
            QRectF(self._left + 4, top, 640, 16),
            f"{body['name']}: x{prime} = {value_with_range(xp[0], 6)} m, "
            f"y{prime} = {value_with_range(xp[1], 6)} m;  "
            f"v_x{prime} = {value_with_range(vp[0], 5)} m/s, "
            f"v_y{prime} = {value_with_range(vp[1], 5)} m/s, "
            f"speed {figure_text(body['v']['magnitude'], 5, terse=True)}",
            ink,
        )
        if "mass" in body:
            self._backed_text(
                painter, QRectF(self._left + 4, top + 16, 640, 16), dynamics_line(body), ink
            )

    # --- mouse ------------------------------------------------------------------------

    def wheelEvent(self, event):
        factor = 1 / 0.85 if event.angleDelta().y() > 0 else 0.85
        position = event.position()
        self._view = self.projection().zoomed(factor, position.x(), position.y())
        self.update()
        self.region_changed.emit()

    def mousePressEvent(self, event):
        if self._take(event):
            return
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag = (event.position(), self.projection())

    def _hold_view(self, projection):
        self._view = projection

    def mouseMoveEvent(self, event):
        if self._carry(event):
            return
        if self._drag is None:
            self._hover(event.position())
            tip = self.watch_tip(event.position())
            if tip is not None:
                QToolTip.showText(event.globalPosition().toPoint(), tip, self)
            return
        start, projection = self._drag
        moved = event.position() - start
        self._view = projection.panned(moved.x(), moved.y())
        self.update()
        self.region_changed.emit()

    def fit(self):
        super().fit()
        self.region_changed.emit()
