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
mass (Tier 2) carries its mass in its label and a dark core, and, with View >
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
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPolygonF

from viz import field_overlay as overlay
from viz.formatting import body_label, nice_step, number
from viz.projection import PlaneProjection, fitted_plane, grid_values, visible_runs
from viz.space_view import BODY, SpaceView, dynamics_line, values_of

MARGIN = 40  # pixels between the widget's edge and a fitted view's content
LABELS = 48  # pixels from the left edge at which labels along level lines begin
GROUND_TINT = QColor(150, 110, 60, 22)
MOST_NODES = 2600  # the most nodes one sampling of the field asks for
SPARE_NODES = 3  # nodes sampled beyond each edge, so a short pan needs no new samples
BAR = (150, 9)  # a colour bar's length and thickness, in pixels


class PlaneView(SpaceView):
    AXES = 2
    region_changed = (
        Signal()
    )  # the view zoomed, panned or was resized: the field's samples may not cover it

    def __init__(self, parent=None):
        super().__init__(parent)
        self.show_potential = False
        self.show_field = False
        self._field = None  # readings.field_samples, as last given
        self._field_lattice = None  # (spacing, bounds) those samples cover
        self._field_arrows = []  # the field arrows drawn in the paint under way
        self.setToolTip(
            "Wheel to zoom, drag empty ground to pan, double-click to fit; drag a body to "
            "move it, a ring to set its arrow; right-click to add a body"
        )

    # --- the environment's potential and field ---------------------------------------

    def overlay_shown(self):
        """Whether the potential or the field is drawn over the plane."""
        return self.show_potential or self.show_field

    def field_request(self, coarse=False, projection=None):
        """(bounds, (nx, ny)): the nodes the potential and the field are sampled at for
        the view as it is: a lattice at least SAMPLE_PIXELS apart on the screen, wider
        where it would otherwise hold more than MOST_NODES, twice as wide when `coarse`
        (while the scene plays), anchored at the origin so that panning keeps it, and
        SPARE_NODES beyond each edge."""
        projection = projection or self.projection()
        (x_low, x_high), (y_low, y_high) = projection.visible()
        pixels = max(overlay.SAMPLE_PIXELS, math.sqrt(self.width() * self.height() / MOST_NODES))
        pixels *= 2.0 if coarse else 1.0
        while True:
            spacing = pixels / projection.scale
            i0 = math.floor(x_low / spacing) - SPARE_NODES
            i1 = math.ceil(x_high / spacing) + SPARE_NODES
            j0 = math.floor(y_low / spacing) - SPARE_NODES
            j1 = math.ceil(y_high / spacing) + SPARE_NODES
            if (i1 - i0 + 1) * (j1 - j0 + 1) <= MOST_NODES:
                break
            pixels *= 1.1
        bounds = [(i0 * spacing, i1 * spacing), (j0 * spacing, j1 * spacing)]
        return bounds, (i1 - i0 + 1, j1 - j0 + 1)

    def field_covers(self, request):
        """Whether the samples shown are on the lattice `request` asks for and reach
        over the whole of it."""
        if self._field_lattice is None or request is None:
            return False
        (bounds, count), (have_bounds, have_count) = request, self._field_lattice
        spacing = (bounds[0][1] - bounds[0][0]) / max(count[0] - 1, 1)
        have = (have_bounds[0][1] - have_bounds[0][0]) / max(have_count[0] - 1, 1)
        if abs(spacing - have) > 1e-9 * have:
            return False
        inner = [(low + SPARE_NODES * spacing, high - SPARE_NODES * spacing)
                 for low, high in bounds]  # fmt: skip
        return all(
            have_low <= low + 1e-9 * spacing and high <= have_high + 1e-9 * spacing
            for (low, high), (have_low, have_high) in zip(inner, have_bounds)
        )

    def show_field_samples(self, samples, request=None):
        """Draw `samples`, readings.field_samples over the lattice `request`; None draws none."""
        self._field = samples
        self._field_lattice = request if samples is not None else None
        self.update()

    @property
    def field_samples(self):
        return self._field

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.region_changed.emit()

    def _hover_text(self, position):
        """A body's arrow under the pointer, as the space view names it; else the field's
        arrow nearest it, within half the space between arrows: g there, its size and the
        potential, each with its range."""
        found = super()._hover_text(position)
        if found is not None or not self._field_arrows or self._field is None:
            return found
        centre, tail, tip, (i, j) = min(
            self._field_arrows,
            key=lambda a: math.hypot(a[0].x() - position.x(), a[0].y() - position.y()),
        )
        reach = 0.5 * math.hypot(tip.x() - tail.x(), tip.y() - tail.y()) + 3.0
        if math.hypot(centre.x() - position.x(), centre.y() - position.y()) > reach:
            return None
        samples = self._field
        g, radius, size = samples["g"][j][i], samples["g_radius"][j][i], samples["g_size"][j][i]
        unit = overlay.unit_text(samples["g_unit"])
        text = (
            f"field at ({number(samples['xs'][i], 4)}, {number(samples['ys'][j], 4)}) m: "
            f"g = ({number(g[0], 4)}, {number(g[1], 4)}) ± {number(radius, 2)} {unit}, "
            f"|g| = {number(size, 4)} {unit}"
        )
        phi = samples["phi"][j][i]
        if phi is not None:
            text += f"; φ = {number(phi, 5)} ± {number(samples['phi_radius'][j][i], 2)} J/kg"
        return text

    def projection(self):
        """Where the view draws the scene now: fitted to it, or as zoomed and panned."""
        if self._view is None:
            return fitted_plane(self.world_bounds(), self.width(), self.height(), MARGIN)
        view = self._view
        return PlaneProjection(
            view.centre_x, view.centre_y, view.scale, self.width(), self.height()
        )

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
        font = QFont(painter.font())
        font.setPointSizeF(max(7.0, font.pointSizeF() - 1))
        painter.setFont(font)
        self._begin_paint()
        self._field_arrows = []
        scales = self._overlay_scales()
        if self.show_potential and scales["phi"] is not None:
            overlay.draw_heat_map(painter, projection.to_screen, self._field, scales["phi"])
        self._draw_grid(painter, projection, ink)
        if self.show_potential and scales["phi"] is not None:
            levels = overlay.contour_levels(scales["phi"])
            overlay.draw_contours(painter, projection.to_screen, self._field, levels)
        if self.show_field and scales["g"] is not None:
            self._field_arrows = overlay.draw_field_arrows(
                painter, projection.to_screen, projection.offset, self._field, scales["g"]
            )
        self._draw_watches(painter, projection, ink)
        for body in self._bodies:
            self._draw_paths(painter, projection, body)
        for body in self._bodies:
            self._draw_body(painter, projection, body, ink)
        self._draw_titles(painter, ink)
        self._draw_arrow_legend(painter, ink, self.width() - 8, 4)
        self._draw_overlay_legend(painter, ink, scales)
        self._draw_hint(painter, ink, LABELS + 4)
        self._draw_hovered(painter, ink)
        if not self._bodies:
            painter.setPen(self._quiet(ink, 110))
            painter.drawText(
                self.rect(), Qt.AlignmentFlag.AlignCenter, "No bodies: add one, or load a preset."
            )
        painter.end()

    def _overlay_scales(self):
        """{"phi", "g"}: the colour scales of the potential and the field drawn now, each
        None when it is not drawn or no field is on."""
        found = {"phi": None, "g": None}
        samples = self._field
        if samples is None or not self.overlay_shown() or not samples["acting"]:
            return found
        if self.show_potential:
            found["phi"] = overlay.potential_scale(samples)
        if self.show_field:
            found["g"] = overlay.field_scale(samples)
        return found

    def _draw_overlay_legend(self, painter, ink, scales):
        """The potential's and the field's colour bars, on a card at the foot of the view
        above the x labels: their quantity, unit, range and scale, the equipotentials'
        levels marked on the potential's bar; or, with no field on, a line saying so."""
        if not self.overlay_shown() or self._field is None:
            return
        metrics = painter.fontMetrics()
        line = metrics.height()
        rows = []  # (title, scale, map, marks, wash)
        samples = self._field
        if scales["phi"] is not None:
            unit = overlay.unit_text(samples["phi_unit"])
            title = f"potential φ ({unit}); equipotentials every {self._level_step(scales['phi'])}"
            marks = overlay.contour_levels(scales["phi"])
            rows.append((title, scales["phi"], overlay.POTENTIAL_MAP, marks, overlay.WASH))
        if scales["g"] is not None:
            unit = overlay.unit_text(samples["g_unit"])
            how = "log scale" if scales["g"].log else "linear scale"
            if scales["g"].flat:
                how = f"{number(scales['g'].low, 4)} {unit} everywhere shown"
            title = f"field |g| ({unit}), arrows of one length; {how}"
            rows.append((title, scales["g"], overlay.FIELD_MAP, (), 1.0))
        notes = []
        if not samples["acting"]:
            notes.append("No field is on: add one in the Environment panel.")
        elif samples["undefined"] and self.show_field:
            notes.append("× no field here: the law has no slope (A5.17)")
        if not rows and not notes:
            return
        wide = max([metrics.horizontalAdvance(r[0]) for r in rows] + [BAR[0] + 16])
        wide = max([wide] + [metrics.horizontalAdvance(n) for n in notes])
        height = len(rows) * (2 * line + BAR[1] + 12) + len(notes) * line + 8
        card = QRectF(self.width() - wide - 22, self.height() - 22 - height, wide + 14, height)
        backing = QColor(self.palette().base().color())
        backing.setAlpha(228)
        painter.setPen(QPen(self._quiet(ink, 60), 0.8))
        painter.setBrush(QBrush(backing))
        painter.drawRoundedRect(card, 4, 4)
        top = card.top() + 4 + line
        for title, scale, choice, marks, wash in rows:
            bar = QRectF(card.left() + 14, top + 2, BAR[0], BAR[1])
            overlay.draw_colour_bar(painter, bar, scale, choice, title, ink, marks, wash)
            top += 2 * line + BAR[1] + 12
        painter.setPen(self._quiet(ink, 190))
        for note in notes:
            painter.drawText(QPointF(card.left() + 7, top - line + metrics.ascent()), note)
            top += line

    @staticmethod
    def _level_step(scale):
        levels = overlay.contour_levels(scale)
        if len(levels) < 2:
            return "-"
        return number(levels[1] - levels[0], 3)

    def _draw_grid(self, painter, projection, ink):
        """Grid lines a 1-2-5 step apart, the same on both axes, labelled in metres;
        where something falls toward it, the ground, y = 0, solid, with a tint below
        it; a scene seen from above has its y = 0 axis drawn as the x = 0 one is."""
        (x_low, x_high), (y_low, y_high) = projection.visible()
        ground = projection.to_screen(0.0, 0.0)[1]
        if self.has_ground and ground < self.height():
            top = max(ground, 0.0)
            painter.fillRect(QRectF(0.0, top, self.width(), self.height() - top), GROUND_TINT)
        step = nice_step(max(x_high - x_low, y_high - y_low), 10)
        faint, axis = self._quiet(ink, 32), self._quiet(ink, 110)
        for x in grid_values(x_low, x_high, step):
            px = projection.to_screen(x, 0.0)[0]
            painter.setPen(QPen(axis if x == 0.0 else faint, 1.0))
            painter.drawLine(QPointF(px, 0.0), QPointF(px, self.height()))
            painter.setPen(axis)
            painter.drawText(
                QRectF(px - 40, self.height() - 17, 80, 15),
                Qt.AlignmentFlag.AlignCenter,
                number(x, 6),
            )
        for y in grid_values(y_low, y_high, step):
            py = projection.to_screen(0.0, y)[1]
            if y != 0.0 or not self.has_ground:
                painter.setPen(QPen(axis if y == 0.0 else faint, 1.0))
                painter.drawLine(QPointF(0.0, py), QPointF(self.width(), py))
            painter.setPen(axis)
            painter.drawText(QRectF(4, py - 15, 60, 14), Qt.AlignmentFlag.AlignLeft, number(y, 6))
        if self.has_ground and 0.0 <= ground <= self.height():
            painter.setPen(QPen(ink, 1.6))
            painter.drawLine(QPointF(0.0, ground), QPointF(self.width(), ground))
            painter.drawText(
                QRectF(LABELS, ground + 2, self.width() - LABELS - 6, 15),
                Qt.AlignmentFlag.AlignLeft,
                "ground, y = 0: nothing stops a body here",
            )

    def _draw_watches(self, painter, projection, ink):
        """A dashed line at each watched place: upright at x = c, level at y = c.
        Watches on one line share it and stack their labels."""
        pen = QPen(self._quiet(ink, 150), 1.0, Qt.PenStyle.DashLine)
        first = max(40, 8 + 18 * len(self._legend_rows(ink)))  # labels start below the legend
        stacked = {}
        for watch in self._watches:
            value = watch["target"]["value"]
            upright = watch["axis"] == 0
            at = projection.to_screen(value, value)[0 if upright else 1]
            row = stacked.setdefault((upright, round(at)), 0)
            stacked[upright, round(at)] += 1
            painter.setPen(pen)
            if upright:
                if row == 0:
                    painter.drawLine(QPointF(at, 0.0), QPointF(at, self.height()))
                painter.drawText(
                    QRectF(at + 4, first + 15 * row, 260, 15),
                    Qt.AlignmentFlag.AlignLeft,
                    watch["label"],
                )
            else:
                if row == 0:
                    painter.drawLine(QPointF(0.0, at), QPointF(self.width(), at))
                painter.drawText(
                    QRectF(LABELS, at - 17 - 15 * row, self.width() - LABELS - 6, 15),
                    Qt.AlignmentFlag.AlignLeft,
                    watch["label"],
                )

    def _polyline(self, painter, projection, points, pen):
        screen = [projection.to_screen(p[0], p[1]) for p in points]
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for run in visible_runs(screen, self._clip_rect()):
            painter.drawPolyline(QPolygonF([QPointF(x, y) for x, y in run]))

    def _draw_paths(self, painter, projection, body):
        colour = QColor(body["color"])
        selected = body["id"] == self._selected
        if self.show_calculator and len(self._calculator_paths.get(body["id"], [])) > 1:
            pen = QPen(colour.darker(150), 1.2, Qt.PenStyle.DashLine)
            self._polyline(painter, projection, self._calculator_paths[body["id"]], pen)
        path = self._paths.get(body["id"], [])
        if len(path) > 1:
            self._polyline(painter, projection, path, QPen(colour, 2.6 if selected else 1.7))
        faded = QColor(colour)
        faded.setAlpha(110)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(faded))
        for mark in self._strobe.get(body["id"], []):
            point = self._point(projection, mark)
            if self._on_screen(point):
                painter.drawEllipse(point, 3.0, 3.0)
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_body(self, painter, projection, body, ink):
        colour = QColor(body["color"])
        x = body["x"]
        point = self._point(projection, values_of(x))
        if not self._on_screen(point, 0):
            self._draw_off_screen(painter, point, colour)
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
        self._draw_name(painter, point, body_label(body), ink)

    def _draw_titles(self, painter, ink):
        """The axes' names, and the selected body's position, velocity and speed;
        for a body with a mass, its mass, the net force on it and the
        acceleration it gives."""
        self._backed_text(
            painter,
            QRectF(4, 4, 520, 16),
            (
                "x (m) along, y (m) up: one scale on both axes"
                if self.has_ground
                else "seen from above, x (m) and y (m): one scale on both axes"
            ),
            ink,
        )
        body = self._selected_body()
        if body is None:
            return
        x, v = values_of(body["x"]), values_of(body["v"])
        self._backed_text(
            painter,
            QRectF(4, 20, 640, 16),
            f"{body['name']}: x = {number(x[0], 6)} m, y = {number(x[1], 6)} m;  "
            f"v_x = {number(v[0], 5)} m/s, v_y = {number(v[1], 5)} m/s, "
            f"speed {number(body['v']['magnitude']['value'], 5)} m/s",
            ink,
        )
        if "mass" in body:
            self._backed_text(painter, QRectF(4, 36, 640, 16), dynamics_line(body), ink)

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
            return
        start, projection = self._drag
        moved = event.position() - start
        self._view = projection.panned(moved.x(), moved.y())
        self.update()
        self.region_changed.emit()

    def fit(self):
        super().fit()
        self.region_changed.emit()
