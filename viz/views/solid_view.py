"""The solid view: a scene of three axes, x along, y up and z across, drawn
orthographically and turned by dragging.

The view is lit from above: a pale sky over a ground, y = 0, whose tint and grid fade
with distance from the scene's centre, and the axes through the origin: x, y (up)
and z, each in a colour of its own and labelled. Each body is a lit sphere in its
colour, named, with its recorded path behind it fading with age, the path's shadow
on the ground, its own soft shadow beneath it and a line dropped to that shadow, so
a height reads as a height; a body farther from the eye is drawn a little paler
(aerial perspective); an arrow for its velocity (and, when chosen, a dashed one for its
acceleration); the calculator's position for it as a dotted ring and its
path dashed; strobe marks as faint dots. A watched place is a plane, x, y
or z = c, drawn dashed. Nearer bodies are drawn over farther ones. A triad
in the corner shows which way the axes point. A body with a mass (Tier 2)
carries its mass in its label and a dark core, and, with View > Force
arrows, its forces, foreshortened as the view turns them.

Beside the view, three small fixed views: from above (x and z), from the
front (x and y) and from the side (z and y). The buttons above them turn
the main view to the same angles, or back to the turned view.

Drag empty space to turn, Shift+drag (or the middle button) to pan, wheel to
zoom, double-click to fit. A body, its arrows' rings and a right click are
handled as the space view says, in the plane the view faces, as UniverseBuilder's
flat views have it: the coordinate plane the view looks at most squarely, x-y from
the front and in the turned view first shown, x-z from above, z-y from the side,
drawn as a faint pane through the origin and named above. A right click makes a
body on that pane (z = 0 from the front, the plane a flat scene lies in, y = 0 from
above, x = 0 from the side); a dragged body moves within the plane through its own
place parallel to it, and a ring sets its arrow within it, the component along the
line of sight kept, so a flat scene made space stays flat until a body is moved
from another side.

With View > Show the potential field and Show the vector field, the potential and
the field are drawn on that plane faced, as the plane view draws them over the
plane: the heat map mapped onto the pane, the equipotentials on it, and arrows of
one length in the scene, so an arrow along the line of sight is foreshortened. A
turn to face another plane reads the field on it anew.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPen, QPolygonF, QRadialGradient
from PySide6.QtWidgets import QHBoxLayout, QToolButton, QWidget

from viz.chrome import theme
from viz.focus import draw_links
from viz.overlays.body_drawing import cased_text
from viz.chrome.formatting import nice_step, number
from viz.overlays.projection import SolidProjection, fitted_solid, grid_values, visible_runs
from viz.views.space_view import BODY, SpaceView, dynamics_line, values_of
from viz.overlays.trail_cache import TrailCache
from viz.overlays.body_drawing import sphere
from viz.overlays.vector_arrows import card_shadow

MARGIN = 36  # pixels between a fitted view's content and its edges
TURNED = (30.0, 20.0)  # the view first shown: azimuth and elevation, degrees
VIEWS = (
    ("Turned", TURNED),
    ("Front x–y", (0.0, 0.0)),
    ("Top x–z", (0.0, 90.0)),
    ("Side z–y", (-90.0, 0.0)),
)  # the views the buttons turn to
SIDE_VIEWS = (("from above: x, z", (0.0, 90.0)), ("from the front: x, y", (0.0, 0.0)),
              ("from the side: z, y", (-90.0, 0.0)))  # fmt: skip
AXIS_COLOURS = ("#b03a2e", "#2e7d32", "#1f5fa8")  # x, y, z
AXIS_LABELS = ("x", "y (up)", "z")
PLANE_NAMES = ("z–y", "x–z", "x–y")  # the coordinate plane faced, by the axis looked along
FACED_COLOUR = "#4b6584"  # the plane faced: a quiet slate, apart from the axes' colours
DEGREES_PER_PIXEL = 0.5  # how far a drag turns the view
FAR_FADE = 0.38  # how much paler the farthest body is drawn than the nearest
TRAIL_PIECES = 20  # a path is drawn in this many pieces, each fainter than the next
TRAIL_LEAST = 0.12  # the opacity of a path's oldest piece
CASING_FROM = 0.4  # a trail's pieces older than this (as a share of its length) have no paper casing


class SolidView(SpaceView):
    AXES = 3

    def __init__(self, parent=None):
        super().__init__(parent)
        self._trails = TrailCache()  # each body's path, projected and clipped once and extended (viz.trail_cache)
        self.azimuth, self.elevation = TURNED
        self.show_side_views = True
        self.buttons = QWidget(self)
        self.buttons.setObjectName("Group")  # one control, drawn by viz.theme
        self.buttons.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        row = QHBoxLayout(self.buttons)
        row.setContentsMargins(2, 2, 2, 2)
        row.setSpacing(2)
        for text, (azimuth, elevation) in VIEWS:
            button = QToolButton()
            button.setText(text)
            button.setToolTip(f"Azimuth {number(azimuth)}°, elevation {number(elevation)}°")
            button.clicked.connect(lambda _=False, a=azimuth, e=elevation: self.turn_to(a, e))
            row.addWidget(button)
        self.side_button = QToolButton()
        self.side_button.setText("Side views")
        self.side_button.setCheckable(True)
        self.side_button.setChecked(True)
        self.side_button.toggled.connect(self.set_side_views)
        row.addWidget(self.side_button)
        self.buttons.adjustSize()
        self.setToolTip(
            "Drag empty space to turn, Shift+drag (or the middle button) to pan, wheel to "
            "zoom, double-click to fit; drag a body to move it across the screen, a ring to "
            "set its arrow; right-click to add a body"
        )

    # --- the view's angles --------------------------------------------------------------

    def turn_to(self, azimuth, elevation):
        """Turn the main view to `azimuth` and `elevation`, in degrees."""
        self.azimuth = azimuth
        self.elevation = min(max(elevation, -90.0), 90.0)
        self.update()
        self.region_changed.emit()

    def set_side_views(self, on):
        """Show or hide the three small side views beside the main one."""
        self.show_side_views = on
        self.side_button.blockSignals(True)
        self.side_button.setChecked(on)
        self.side_button.blockSignals(False)
        self.update()

    def _drawn_width(self):
        return self.width() - self._side_width()

    def _side_width(self):
        """The width of the column of side views; none when they are off or the view is narrow."""
        if not self.show_side_views or self.width() < 560:
            return 0
        return int(min(250, 0.26 * self.width()))

    def projection(self):
        """The main view's projection: fitted to the scene, or as zoomed and panned."""
        width, height = self._drawn_width(), self.height()
        if self._view is None:
            return fitted_solid(
                self.world_bounds(), self.azimuth, self.elevation, width, height, MARGIN
            )
        centre, scale = self._view
        return SolidProjection(self.azimuth, self.elevation, scale, centre, width, height)

    def _point(self, projection, values):
        px, py, _ = projection.to_screen(*values)
        return QPointF(px, py)

    def _screen_points(self):
        projection = self.projection()
        return {body["id"]: self._point(projection, values_of(body["x"])) for body in self._bodies}

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.buttons.adjustSize()  # the style sheet's padding is known once the view is shown
        self.buttons.move(self.width() - self.buttons.width() - 6, 4)
        self.region_changed.emit()

    def fit(self):
        super().fit()
        self.region_changed.emit()

    # --- drawing ----------------------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        painter.fillRect(self.rect(), palette.base())
        ink = palette.text().color()
        painter.setFont(theme.font(painter.font(), "label"))
        self._begin_paint()
        projection = self.projection()
        bounds = self.world_bounds()
        main = QRectF(0, 0, projection.width, projection.height)
        sky = QLinearGradient(main.topLeft(), main.bottomLeft())
        sky.setColorAt(0.0, QColor(theme.SKY_TOP))
        sky.setColorAt(1.0, QColor(theme.SKY_HORIZON))
        painter.fillRect(main, QBrush(sky))
        scales = self._overlay_scales()
        painter.save()
        painter.setClipRect(main)
        self._draw_scene(painter, projection, bounds, ink, detailed=True, scales=scales)
        self._draw_overlays(painter, projection)
        painter.restore()
        self._draw_triad(painter, projection)
        below = self._draw_arrow_legend(
            painter, ink, main.right() - 8, self.buttons.geometry().bottom() + 2
        )
        self._draw_titles(painter, ink, main, below)
        self._draw_overlay_legend(painter, ink, scales, main.right())
        self._draw_hint(painter, ink, 72)
        if self._side_width():
            self._draw_side_views(painter, bounds, ink)
        self._draw_hovered(painter, ink)
        if not self._bodies and self._general_solvers:
            from viz.overlays.general_overlay import draw_general_solvers_2d

            draw_general_solvers_2d(painter, main, self._general_solvers, ink)
        elif not self._bodies and not any(hasattr(o, "points") and o.points() for o in self.overlays):
            painter.setPen(self._quiet(ink, 110))
            painter.drawText(
                main, Qt.AlignmentFlag.AlignCenter, "No bodies: add one, or load a preset."
            )
        painter.end()

    def _draw_scene(self, painter, projection, bounds, ink, detailed, scales=None):
        """The ground, the axes, the watched planes, the paths and the bodies, as
        `projection` sees them; `detailed` adds the plane faced, the potential and the
        field drawn on it, and the labels, arrows, rings and dropped lines the small
        side views leave out."""
        depths = [projection.to_screen(x, y, z)[2] for x in bounds[0] for y in bounds[1]
                  for z in bounds[2]]  # fmt: skip
        self._depths = (min(depths), max(depths))
        self._draw_ground(painter, projection, bounds, ink, detailed)
        if detailed:
            self._draw_fields(painter, projection, scales or self._overlay_scales())
            self._draw_faced_plane(painter, projection, bounds, ink)
        self._draw_watches(painter, projection, bounds, ink)
        for body in self._bodies:
            self._draw_paths(painter, projection, body, detailed)
        draw_links(painter, self.links, self._bodies, lambda place: self._point(projection, place))
        order = sorted(
            self._bodies, key=lambda body: projection.to_screen(*values_of(body["x"]))[2]
        )  # far to near
        for body in order:
            self._draw_body(painter, projection, body, ink, detailed)

    def _line(self, painter, projection, start, end):
        a, b = projection.to_screen(*start), projection.to_screen(*end)
        painter.drawLine(QPointF(a[0], a[1]), QPointF(b[0], b[1]))

    def _draw_ground(self, painter, projection, bounds, ink, detailed):
        """A grid on y = 0 over the scene's x and z, with the three axes through the origin."""
        (x_low, x_high), (_, y_high), (z_low, z_high) = bounds
        x_low, x_high = min(x_low, 0.0), max(x_high, 0.0)
        z_low, z_high = min(z_low, 0.0), max(z_high, 0.0)
        step = nice_step(max(x_high - x_low, z_high - z_low), 8)
        x_low, x_high = math.floor(x_low / step) * step, math.ceil(x_high / step) * step
        z_low, z_high = math.floor(z_low / step) * step, math.ceil(z_high / step) * step
        corners = [(x_low, 0.0, z_low), (x_high, 0.0, z_low), (x_high, 0.0, z_high),
                   (x_low, 0.0, z_high)]  # fmt: skip
        outline = QPolygonF([QPointF(*projection.to_screen(*corner)[:2]) for corner in corners])
        centre = QPointF(*projection.to_screen(0.5 * (x_low + x_high), 0.0, 0.5 * (z_low + z_high))[:2])
        reach = max(math.hypot(c.x() - centre.x(), c.y() - centre.y()) for c in outline)
        soil = QRadialGradient(centre, max(reach, 1.0))
        soil.setColorAt(0.0, theme.colour(theme.GROUND_FILL, 46))
        soil.setColorAt(0.7, theme.colour(theme.GROUND_FILL, 26))
        soil.setColorAt(1.0, theme.colour(theme.GROUND_FILL, 10))
        painter.setPen(QPen(theme.colour(theme.GROUND_LINE, 55 if detailed else 35), 1.0))
        painter.setBrush(QBrush(soil))
        painter.drawPolygon(outline)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        middle_x, middle_z = 0.5 * (x_low + x_high), 0.5 * (z_low + z_high)
        half = 0.5 * max(x_high - x_low, z_high - z_low) or 1.0

        def grid_pen(off_centre):  # a line fades with its distance from the ground's middle
            share = min(1.0, abs(off_centre) / half)
            return QPen(theme.colour(theme.GROUND_LINE, (46 - 30 * share) if detailed else 26), 1.0)

        for x in grid_values(x_low, x_high, step):
            painter.setPen(grid_pen(x - middle_x))
            self._line(painter, projection, (x, 0.0, z_low), (x, 0.0, z_high))
        for z in grid_values(z_low, z_high, step):
            painter.setPen(grid_pen(z - middle_z))
            self._line(painter, projection, (x_low, 0.0, z), (x_high, 0.0, z))
        for axis, colour in enumerate(AXIS_COLOURS):  # within the fitted box, so labels show
            start, end = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
            start[axis] = 0.0 if axis == 1 else min(bounds[axis][0], 0.0)
            end[axis] = max(bounds[axis][1], step if axis == 1 else 0.0)
            if detailed:
                painter.setPen(QPen(theme.colour(theme.PAPER, 200), 1.6 + theme.CASING))
                self._line(painter, projection, start, end)
            painter.setPen(QPen(QColor(colour), 1.6 if detailed else 1.2))
            self._line(painter, projection, start, end)
            if detailed:
                tip = projection.to_screen(*end)
                cased_text(painter, QPointF(tip[0] + 5, tip[1] - 5), AXIS_LABELS[axis], colour)
        if not detailed:
            return
        painter.setFont(theme.font(painter.font(), "tick"))
        for x in grid_values(x_low, x_high, 2 * step):
            spot = projection.to_screen(x, 0.0, z_high)
            cased_text(painter, QPointF(spot[0] - 8, spot[1] + 14), number(x, 5), theme.INK_2)
        for z in grid_values(z_low, z_high, 2 * step):
            if z != 0.0:
                spot = projection.to_screen(x_high, 0.0, z)
                cased_text(painter, QPointF(spot[0] + 6, spot[1] + 4), number(z, 5), theme.INK_2)
        painter.setPen(QPen(QColor(AXIS_COLOURS[1]), 1.2))
        for y in grid_values(0.0, max(y_high, step), step)[1:]:
            spot = projection.to_screen(0.0, y, 0.0)
            painter.setPen(QPen(QColor(AXIS_COLOURS[1]), 1.2))
            painter.drawLine(QPointF(spot[0] - 3, spot[1]), QPointF(spot[0] + 3, spot[1]))
            text = number(y, 5)
            cased_text(painter, QPointF(spot[0] - 7 - painter.fontMetrics().horizontalAdvance(text),
                                        spot[1] + 4), text, AXIS_COLOURS[1])  # fmt: skip
        painter.setFont(theme.font(painter.font(), "label"))

    def _draw_faced_plane(self, painter, projection, bounds, ink):
        """The coordinate plane through the origin the view faces, where a new body is
        made and within which a drag moves: a faint pane over the scene's other two
        axes, its rim dashed, named at a corner. From the front and in the turned view
        first shown it is z = 0, the plane a flat scene lies in."""
        axis = projection.facing_axis()
        others = [k for k in range(3) if k != axis]
        span = {k: (min(bounds[k][0], 0.0), max(bounds[k][1], 0.0)) for k in others}
        corners = []
        for first, second in ((0, 0), (1, 0), (1, 1), (0, 1)):
            point = [0.0, 0.0, 0.0]
            point[others[0]] = span[others[0]][first]
            point[others[1]] = span[others[1]][second]
            corners.append(QPointF(*projection.to_screen(*point)[:2]))
        pen = QPen(theme.colour(FACED_COLOUR, 120), 1.0, Qt.PenStyle.DashLine)
        pen.setDashPattern([5.0, 4.0])
        painter.setPen(pen)
        painter.setBrush(QBrush(theme.colour(FACED_COLOUR, 10)))
        painter.drawPolygon(QPolygonF(corners))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        label = f"{AXIS_LABELS[axis][0]} = 0: new bodies are made here"
        top_left = min(corners, key=lambda c: (c.y(), c.x()))
        cased_text(painter, QPointF(top_left.x() + 6, top_left.y() + 15), label, FACED_COLOUR)

    def _draw_watches(self, painter, projection, bounds, ink):
        """A dashed plane at each watched place: x, y or z = c, as wide as the scene;
        watches at one place share their plane. Their labels are listed under the
        titles, where a plane seen edge on cannot hide them."""
        pen = QPen(QColor(theme.INK_3), 1.0, Qt.PenStyle.DashLine)
        pen.setDashPattern([5.0, 4.0])
        fill = theme.colour(theme.INK_3, 12)
        drawn = set()
        for watch in self._watches:
            axis, value = watch["axis"], watch["target"]["value"]
            if axis is None or (axis, value) in drawn:
                continue
            drawn.add((axis, value))
            others = [k for k in range(3) if k != axis]
            corners = []
            for first, second in ((0, 0), (1, 0), (1, 1), (0, 1)):
                point = [0.0, 0.0, 0.0]
                point[axis] = value
                point[others[0]] = bounds[others[0]][first]
                point[others[1]] = bounds[others[1]][second]
                corners.append(QPointF(*projection.to_screen(*point)[:2]))
            painter.setPen(pen)
            painter.setBrush(QBrush(fill))
            painter.drawPolygon(QPolygonF(corners))
            painter.setBrush(Qt.BrushStyle.NoBrush)

    def _polyline(self, painter, projection, points, pen):
        screen = [projection.to_screen(*p)[:2] for p in points]
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for run in visible_runs(screen, self._clip_rect()):
            painter.drawPolyline(QPolygonF([QPointF(x, y) for x, y in run]))

    def _fade(self, projection, place):
        """How strongly a thing at `place` is drawn: 1 at the nearest corner of the scene,
        1 - FAR_FADE at the farthest (aerial perspective)."""
        near_low, near_high = getattr(self, "_depths", (0.0, 0.0))
        if near_high <= near_low:
            return 1.0
        depth = projection.to_screen(*place)[2]
        return 1.0 - FAR_FADE * min(1.0, max(0.0, (near_high - depth) / (near_high - near_low)))

    def _draw_paths(self, painter, projection, body, detailed):
        colour = QColor(body["color"])
        selected = body["id"] == self._selected
        path = self._paths.get(body["id"], [])
        if len(path) > 1:
            shadow = QPen(theme.colour(theme.SHADOW, 34 if detailed else 24), 2.2 if detailed else 1.2,
                          Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)  # fmt: skip
            self._cached_line(painter, projection, (body["id"], "shadow"), path,
                              lambda p: projection.to_screen(p[0], 0.0, p[2])[:2], shadow)  # fmt: skip
        if (
            detailed
            and self.show_calculator
            and len(self._calculator_paths.get(body["id"], [])) > 1
        ):
            pen = QPen(colour.darker(170), 1.1, Qt.PenStyle.DashLine)
            pen.setDashPattern([4.0, 4.0])
            self._polyline(painter, projection, self._calculator_paths[body["id"]], pen)
        if len(path) > 1:
            width = (theme.TRAIL_WIDTH + (0.8 if selected else 0.0)) if detailed else 1.3
            if not detailed:
                self._cached_line(painter, projection, (body["id"], "line"), path,
                                  lambda p: projection.to_screen(*p)[:2], QPen(colour, width))  # fmt: skip
            else:
                self._draw_trail(painter, projection, path, colour, width, body["id"])
        if detailed:
            rim = QColor(colour)
            rim.setAlpha(190)
            painter.setPen(QPen(rim, 1.2))
            painter.setBrush(QBrush(theme.colour(theme.PAPER, 235)))
            for mark in self._strobe.get(body["id"], []):
                point = self._point(projection, mark)
                if self._on_screen(point):
                    painter.drawEllipse(point, 3.2, 3.2)
            painter.setBrush(Qt.BrushStyle.NoBrush)

    def _cached_line(self, painter, projection, name, path, project, pen):
        """A path as one polyline in `pen`, from the cache of projected, clipped pieces (viz.trail_cache)."""
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for _, polygons in self._trails.pieces(name, path, project, self._clip_rect(), projection, TRAIL_PIECES):
            for polygon in polygons:
                painter.drawPolyline(polygon)

    def _draw_trail(self, painter, projection, path, colour, width, name=None):
        """A body's recorded path in space, fading with age: TRAIL_PIECES pieces on a casing of
        paper, the newest at full strength and the oldest at TRAIL_LEAST of it. Drawing only.
        The projected, clipped pieces are kept between frames and extended (viz.trail_cache)."""
        found = self._trails.pieces(
            (name, "trail"), path, lambda p: projection.to_screen(*p)[:2], self._clip_rect(), projection, TRAIL_PIECES
        )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        round_ = (Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.BevelJoin)  # a bevel on points this close is as smooth, and cheaper
        for age, polygons in found:
            tint = QColor(colour)
            tint.setAlphaF(TRAIL_LEAST + (1.0 - TRAIL_LEAST) * age * age)
            if age >= CASING_FROM:  # the paper under the oldest pieces is too faint to see: not drawn
                painter.setPen(QPen(theme.colour(theme.PAPER, 140 * age), width + theme.CASING, *round_))
                for polygon in polygons:
                    painter.drawPolyline(polygon)
            painter.setPen(QPen(tint, width, *round_))
            for polygon in polygons:
                painter.drawPolyline(polygon)

    def _draw_body(self, painter, projection, body, ink, detailed):
        colour = QColor(body["color"])
        x = values_of(body["x"])
        point = self._point(projection, x)
        if not detailed:
            sphere(painter, point, colour, 4.0, shadow=False)
            return
        if not self._on_screen(point, 0):
            self._draw_off_screen(painter, point, colour, body["name"])
            return
        shadow = self._point(projection, (x[0], 0.0, x[2]))
        flat = max(0.25, abs(math.sin(math.radians(self.elevation))))  # the ground seen at a slant
        if math.hypot(point.x() - shadow.x(), point.y() - shadow.y()) > BODY:
            painter.setPen(QPen(theme.colour(theme.INK_3, 150), 1.0))
            painter.drawLine(point, shadow)
        soft = QRadialGradient(shadow, 1.6 * BODY)
        soft.setColorAt(0.0, theme.colour(theme.SHADOW, 60))
        soft.setColorAt(1.0, theme.colour(theme.SHADOW, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(soft))
        painter.save()
        painter.translate(shadow)
        painter.scale(1.0, flat)
        painter.drawEllipse(QPointF(0.0, 0.0), 1.6 * BODY, 1.6 * BODY)
        painter.restore()
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if self.show_calculator and body["calculator_x"] is not None:
            ring = self._point(projection, values_of(body["calculator_x"]))
            if self._on_screen(ring):
                painter.setPen(QPen(ink, 1.2, Qt.PenStyle.DotLine))
                painter.drawEllipse(ring, BODY + 3, BODY + 3)
        self._draw_size(painter, point, body, projection.scale)
        self._draw_vectors(painter, projection, body, point, colour)
        self._draw_disc(painter, point, body, ink, fade=self._fade(projection, x))
        self._draw_name(painter, point, body["name"], ink)

    def _draw_triad(self, painter, projection):
        """Which way x, y and z point, in the corner, whatever the zoom."""
        origin = QPointF(34, projection.height - 34)
        for axis, colour in enumerate(AXIS_COLOURS):
            unit = [0.0, 0.0, 0.0]
            unit[axis] = 1.0
            dx, dy = projection.offset(*unit)
            tip = QPointF(origin.x() + 24 * dx, origin.y() + 24 * dy)
            painter.setPen(QPen(QColor(colour), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(origin, tip)
            cased_text(painter, tip + QPointF(3 * dx - 3, 3 * dy + 4), AXIS_LABELS[axis][0], colour)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(theme.INK_2)))
        painter.drawEllipse(origin, 2.0, 2.0)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_titles(self, painter, ink, main, below):
        """The axes' names, the selected body's position and speed and the watched
        planes, at the top left, or, where the buttons would cover them, from the
        pixel row `below` (the arrow legend's foot) down; and the angles the view
        is turned to."""
        quiet = QColor(theme.INK_2)
        lines = [("x (m) along, y (m) up, z (m) across: drawn orthographically", ink)]
        body = self._selected_body()
        if body is not None and self.show_values:
            x = values_of(body["x"])
            lines.append(
                (
                    f"{body['name']}: x = {number(x[0], 6)} m, y = {number(x[1], 6)} m, "
                    f"z = {number(x[2], 6)} m;  "
                    f"speed {number(body['v']['magnitude']['value'], 5)} m/s",
                    ink,
                )
            )
            if "mass" in body:
                lines.append((dynamics_line(body), ink))
        axis = self.projection().facing_axis()
        held = AXIS_LABELS[axis][0]
        lines.append(
            (
                f"facing the {PLANE_NAMES[axis]} plane: a new body is made at {held} = 0, "
                f"a drag keeps {held}",
                QColor(FACED_COLOUR),
            )
        )
        lines += [(f"dashed plane: {watch['label']}", quiet) for watch in self._watches]
        widest = max(painter.fontMetrics().horizontalAdvance(text) for text, _ in lines)
        top = 4.0 if widest + 12 < self.buttons.x() else below + 4.0
        for text, colour in lines:
            self._backed_text(painter, QRectF(4, top, main.width() - 8, 16), text, colour)
            top += 16
        self._backed_text(
            painter,
            QRectF(70, main.height() - 18, main.width() - 76, 16),
            f"azimuth {number(self.azimuth, 4)}°, elevation {number(self.elevation, 4)}°",
            quiet,
            Qt.AlignmentFlag.AlignRight,
        )

    def _draw_side_views(self, painter, bounds, ink):
        """The scene from above, from the front and from the side, each fitted to it."""
        width = self._side_width()
        left, top = self.width() - width, 34.0
        height = (self.height() - top - 6) / len(SIDE_VIEWS)
        for index, (title, (azimuth, elevation)) in enumerate(SIDE_VIEWS):
            frame = QRectF(left + 4, top + index * height, width - 10, height - 6)
            card_shadow(painter, frame, 8.0)
            painter.setPen(QPen(QColor(theme.LINE), 1.0))
            painter.setBrush(QBrush(QColor(theme.PAPER)))
            painter.drawRoundedRect(frame, 8.0, 8.0)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            projection = fitted_solid(
                bounds, azimuth, elevation, frame.width(), frame.height() - 14, 12
            )
            painter.save()
            painter.setClipRect(frame.adjusted(1, 1, -1, -1))
            painter.translate(frame.left(), frame.top() + 14)
            self._draw_scene(painter, projection, bounds, ink, detailed=False)
            for overlay in self.overlays:  # the prescribed paths' riders and traces
                if hasattr(overlay, "paint_side"):
                    overlay.paint_side(painter, projection, self)
            painter.restore()
            painter.setFont(theme.font(painter.font(), "tick", bold=True))
            painter.setPen(QColor(theme.INK_2))
            painter.drawText(frame.adjusted(9, 5, -6, 0), Qt.AlignmentFlag.AlignLeft, title)
            painter.setFont(theme.font(painter.font(), "label"))

    # --- mouse ------------------------------------------------------------------------

    def wheelEvent(self, event):
        factor = 1 / 0.85 if event.angleDelta().y() > 0 else 0.85
        position = event.position()
        zoomed = self.projection().zoomed(factor, position.x(), position.y())
        self._view = (zoomed.centre, zoomed.scale)
        self.update()
        self.region_changed.emit()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            return  # the right button is the context menu's
        if not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) and self._take(event):
            return
        panning = (
            event.button() != Qt.MouseButton.LeftButton
            or event.modifiers() & Qt.KeyboardModifier.ShiftModifier
        )
        self._drag = (event.position(), self.projection(), bool(panning))

    def _hold_view(self, projection):
        self._view = (projection.centre, projection.scale)

    def field_request(self, coarse=False, projection=None):
        """The nodes the potential and the field are sampled at: on the coordinate plane
        through the origin that the view faces, over the scene's reach along its two
        axes and the origin, SAMPLE_PIXELS or more apart at the view's scale."""
        projection = projection or self.projection()
        axis = projection.facing_axis()
        plane = tuple(k for k in range(3) if k != axis)
        bounds = self.world_bounds()
        reach = [(min(bounds[k][0], 0.0), max(bounds[k][1], 0.0)) for k in plane]
        return self._lattice(reach, projection.scale, coarse, plane=plane, across=0.0)

    def _plane_to_screen(self, projection, samples):
        """(a, b) on the samples' plane to the pixel (px, py) it is drawn at."""
        first, second = samples["plane"]
        held = ({0, 1, 2} - {first, second}).pop()

        def to_screen(a, b):
            point = [0.0, 0.0, 0.0]
            point[first], point[second], point[held] = a, b, samples["across"]
            return projection.to_screen(*point)[:2]

        return to_screen

    def _draw_fields(self, painter, projection, scales):
        """The potential and the field on the plane faced, when drawn and when the
        samples are for it (a turn to face another plane reads it anew)."""
        samples = self._field
        if samples is None or not self.overlay_shown():
            return
        axis = projection.facing_axis()
        if tuple(samples["plane"]) != tuple(k for k in range(3) if k != axis):
            return
        to_screen = self._plane_to_screen(projection, samples)
        self._draw_potential(painter, to_screen, scales)
        self._draw_equipotentials_and_field(painter, to_screen, projection.offset, scales)

    def _held_axis(self, projection):
        """The axis the view looks along most squarely: a drag holds it fixed, so a
        body dragged in the turned view first shown, or from the front, keeps its z,
        from above its height, from the side its x (UniverseBuilder: a dragged body
        moves within the plane through its own place that the view shows)."""
        return projection.facing_axis()

    def _world_at(self, projection, position):
        """Where a body made at the pixel `position` goes: on the coordinate plane
        through the origin that the view faces, z = 0 from the front and in the turned
        view first shown (the plane a flat scene lies in), y = 0 from above, x = 0
        from the side, as UniverseBuilder makes a body on the plane its view shows."""
        return projection.on_plane(position.x(), position.y(), projection.facing_axis(), 0.0)

    def mouseMoveEvent(self, event):
        if self._carry(event):
            return
        if self._drag is None:
            self._hover(event.position())
            return
        start, projection, panning = self._drag
        moved = event.position() - start
        if panning:
            panned = projection.panned(moved.x(), moved.y())
            self._view = (panned.centre, panned.scale)
            self.region_changed.emit()
        else:
            self.turn_to(
                projection.azimuth - DEGREES_PER_PIXEL * moved.x(),
                projection.elevation + DEGREES_PER_PIXEL * moved.y(),
            )
        self.update()
