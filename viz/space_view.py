"""What the plane view and the solid view share: the scene as the simulation
reads it out, each body's recorded path, the calculator's path and position
for it, strobe marks and watched places; the arrows' scales; the region a
fitted view shows; and a click selecting a body.

A velocity arrow is the body's velocity drawn as a vector: its components,
read out by the simulation, scaled to pixels. One scale serves every body,
so arrows compare: a reference speed of 1, 2 or 5 times a power of ten is
drawn ARROW pixels long, and the legend says so. It is chosen from the
fastest speed seen since the scene was shown, so that no arrow is more than
OVERSHOOT times ARROW long. Acceleration arrows have a scale of their own.

A body with a mass (Tier 2) is labelled with its mass and marked by a dark
core in its disc. Its forces are drawn from it, on one newton scale shared by
every force of every body, chosen as the speeds' is: each named force a solid
arrow labelled with its name, its weight m g a dash-dot one, and the net
force a wide pale band beneath them, so a lone push and the net force it
makes lie one inside the other. The arrows are the simulation's own figures:
the body's named forces, its weight and its net force as readings.snapshot
reads them out (force_arrows), never summed or worked out here.

Nothing here is physics: every position, velocity, acceleration and force
drawn is one the simulation recorded or read out.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from viz.formatting import nice_ceiling, number
from viz.projection import bounds_of, padded

BODY = 8  # a body's radius in pixels
PICK = 14  # how close a click must be to select a body
ARROW = 64  # pixels: the length of an arrow for the reference speed or acceleration
OVERSHOOT = 1.25  # the longest arrow, as a multiple of ARROW
EDGE = 60  # pixels beyond the view's edges within which lines are still drawn
FORCE_COLOUR = "#9b1d42"  # every force arrow's: apart from the bodies' own colours
FORCE_STYLES = {  # kind: (pen style, width, alpha, what the legend calls it)
    "net": (Qt.PenStyle.SolidLine, 7.0, 70, "the net force"),
    "weight": (Qt.PenStyle.DashDotLine, 1.8, 255, "its weight, m g"),
    "force": (Qt.PenStyle.SolidLine, 1.8, 255, "a named force"),
}
FORCE_ORDER = ("net", "weight", "force")  # drawn in this order: the net force beneath


def values_of(figure):
    """A vector figure's component values, as a tuple of numbers."""
    return tuple(part["value"] for part in figure["components"])


def force_arrows_of(body):
    """A body's force arrows as the simulation reads them out: [(kind, name,
    figure)], each named force ("force"), then its weight ("weight", when the
    scene has a field), then the net force ("net"); none for a body without
    a mass."""
    if "mass" not in body:
        return []
    arrows = [("force", name, figure) for name, figure in body["forces"].items()]
    if body["weight"] is not None:
        arrows.append(("weight", "weight", body["weight"]))
    return arrows + [("net", "net force", body["net_force"])]


def dynamics_line(body):
    """A body with a mass in one line of text: its mass, the net force on it and
    the acceleration that gives it, each as the simulation reads it out."""
    net, a = body["net_force"], body["a"]
    return (
        f"mass {number(body['mass']['value'], 6)} kg;  "
        f"net force ({', '.join(number(c, 5) for c in values_of(net))}) N, "
        f"|F| = {number(net['magnitude']['value'], 5)} N;  "
        f"a = F/m = ({', '.join(number(c, 5) for c in values_of(a))}) m/s²"
    )


class SpaceView(QWidget):
    """A view of a scene of two or three axes. Subclasses give the projection
    and the drawing; this holds the scene's state as last shown."""

    object_clicked = Signal(str)
    AXES = 2

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 220)
        self.setMouseTracking(True)
        self.show_calculator = True
        self.show_ranges = True
        self.show_velocity = True
        self.show_acceleration = False
        self.show_forces = True
        self.force_arrows = {}  # {id: [(kind, name, figure)]}, as force_arrows_of reads them
        self._force_reference = 0.0
        self._bodies = []
        self._watches = []
        self._paths = {}
        self._calculator_paths = {}
        self._strobe = {}
        self._extents = {}
        self._selected = None
        self._speed_reference = 0.0
        self._acceleration_reference = 0.0
        self._view = None  # the projection once a person zooms or pans; None: fitted
        self._drag = None
        self._names = []  # where names were drawn in the paint under way

    # --- data -------------------------------------------------------------------------

    def show_state(
        self, snapshot, watch_rows, paths, calculator_paths, strobe, selected=None, extents=None
    ):
        """Draw the scene as `snapshot` reads it. paths: {id: [(x, y[, z]), ...]},
        each body's recorded positions; calculator_paths: the calculator's
        positions for it, in the same form; strobe: {id: [(x, y[, z]), ...]};
        extents: {id: [(low, high) per axis]}, where the run previewed to its
        stop goes, so a fitted view shows the whole run from its start."""
        self._bodies = snapshot["objects"]
        self._watches = [w for w in watch_rows if w["kind"] == "position"]
        self._paths, self._calculator_paths = paths or {}, calculator_paths or {}
        self._strobe, self._extents = strobe or {}, extents or {}
        self._selected = selected
        self.force_arrows = {body["id"]: force_arrows_of(body) for body in self._bodies}
        for body in self._bodies:
            self._speed_reference = self._reference(
                self._speed_reference, body["v"]["magnitude"]["value"]
            )
            self._acceleration_reference = self._reference(
                self._acceleration_reference, body["a"]["magnitude"]["value"]
            )
            for _, _, figure in self.force_arrows[body["id"]]:
                self._force_reference = self._reference(
                    self._force_reference, figure["magnitude"]["value"]
                )
        self.update()

    @staticmethod
    def _reference(reference, size):
        """The arrow scale's reference once a size is seen: kept while the size's
        arrow is at most OVERSHOOT times ARROW long, else the size over
        OVERSHOOT rounded up to 1, 2 or 5 times a power of ten."""
        if size > OVERSHOOT * reference:
            return nice_ceiling(size / OVERSHOOT)
        return reference

    def reset_scales(self):
        """Forget the arrows' scales: a new scene sets its own."""
        self._speed_reference = self._acceleration_reference = self._force_reference = 0.0

    def fit(self):
        """Forget any zoom or pan: show everything again."""
        self._view = None
        self.update()

    @property
    def speed_reference(self):
        """The speed an arrow ARROW pixels long stands for, in m/s; 0 before any motion."""
        return self._speed_reference

    @property
    def force_reference(self):
        """The force an arrow ARROW pixels long stands for, in N; 0 before any force."""
        return self._force_reference

    # --- the region worth showing ------------------------------------------------------

    def world_bounds(self):
        """[(low, high) per axis] holding every body, its path, the calculator's
        position and path, strobe marks, the run previewed and every watched
        place, padded as the track pads its line."""
        points = []
        for body in self._bodies:
            points += [values_of(body["x"]), values_of(body["calculator_x"])]
        for collection in (self._paths, self._calculator_paths, self._strobe):
            for found in collection.values():
                points += found
        for extent in self._extents.values():
            points += [tuple(low for low, _ in extent), tuple(high for _, high in extent)]
        bounds = bounds_of(points)
        if bounds is None:
            bounds = [(-1.0, 10.0), (-1.0, 6.0), (-1.0, 6.0)][: self.AXES]
        for watch in self._watches:
            if watch["axis"] is not None and watch["axis"] < self.AXES:
                low, high = bounds[watch["axis"]]
                value = watch["target"]["value"]
                bounds[watch["axis"]] = (min(low, value), max(high, value))
        return padded(bounds)

    # --- drawing helpers ----------------------------------------------------------------

    @staticmethod
    def _quiet(ink, alpha):
        colour = QColor(ink)
        colour.setAlpha(alpha)
        return colour

    def _arrow_scale(self, reference):
        """Pixels per unit of an arrow's quantity: the reference drawn ARROW long."""
        return ARROW / reference if reference > 0.0 else 0.0

    @staticmethod
    def _draw_arrow(painter, start, offset, colour, width=1.8, dashed=False, style=None, head=None):
        """An arrow from the pixel `start` along the pixel step `offset`: solid,
        dashed, or in the pen `style` given. With `head`, a wide arrow: its
        shaft stops where its head, at most `head` pixels long, begins."""
        dx, dy = offset
        length = math.hypot(dx, dy)
        if length < 2.0 or not math.isfinite(length):
            return
        end = QPointF(start.x() + dx, start.y() + dy)
        if style is None:
            style = Qt.PenStyle.DashLine if dashed else Qt.PenStyle.SolidLine
        ux, uy = dx / length, dy / length
        pen = QPen(colour, width, style)
        if head is None:
            painter.setPen(pen)
            painter.drawLine(start, end)
            head = min(9.0, 0.45 * length)
        else:
            head = min(head, 0.6 * length)
            pen.setCapStyle(Qt.PenCapStyle.FlatCap)
            painter.setPen(pen)
            painter.drawLine(start, QPointF(end.x() - head * ux, end.y() - head * uy))
        left = QPointF(end.x() - head * ux + 0.5 * head * uy, end.y() - head * uy - 0.5 * head * ux)
        right = QPointF(
            end.x() - head * ux - 0.5 * head * uy, end.y() - head * uy + 0.5 * head * ux
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(colour))
        painter.drawPolygon(QPolygonF([end, left, right]))
        painter.setBrush(Qt.BrushStyle.NoBrush)

    @staticmethod
    def _force_pen(kind):
        """(colour, width, pen style, head) for a force arrow of `kind`."""
        style, width, alpha, _ = FORCE_STYLES[kind]
        colour = QColor(FORCE_COLOUR)
        colour.setAlpha(alpha)
        return colour, width, style, (16.0 if kind == "net" else None)

    def _draw_forces(self, painter, projection, body, point):
        """The body's forces from the pixel `point`, each its components on the
        screen at the one newton scale: the net force a wide pale band beneath,
        then its weight, dash-dot, then each named force, solid; the weight and
        each named force labelled at its tip."""
        per_unit = self._arrow_scale(self._force_reference)
        arrows = self.force_arrows.get(body["id"], [])
        if not per_unit or not arrows:
            return
        for kind in FORCE_ORDER:
            colour, width, style, head = self._force_pen(kind)
            for each, name, figure in arrows:
                if each != kind:
                    continue
                dx, dy = projection.offset(*values_of(figure))
                offset = (dx * per_unit, dy * per_unit)
                self._draw_arrow(painter, point, offset, colour, width, style=style, head=head)
                if kind != "net":
                    self._draw_tip_label(painter, point, offset, name, colour)

    def _draw_tip_label(self, painter, start, offset, text, colour):
        """`text` just beyond the tip of the arrow from `start` along `offset`, on
        a translucent patch of the background."""
        dx, dy = offset
        length = math.hypot(dx, dy)
        if length < 2.0 or not math.isfinite(length):
            return
        metrics = painter.fontMetrics()
        wide, ascent = metrics.horizontalAdvance(text), metrics.ascent()
        ux, uy = dx / length, dy / length
        x = start.x() + dx + 5 * ux - wide * (0.5 - 0.5 * max(-1.0, min(1.0, 2.0 * ux)))
        y = start.y() + dy + 5 * uy + ascent * (0.5 + 0.5 * max(-1.0, min(1.0, 2.0 * uy)))
        backing = QColor(self.palette().base().color())
        backing.setAlpha(190)
        painter.fillRect(QRectF(x - 1, y - ascent, wide + 2, metrics.height()), backing)
        painter.setPen(colour)
        painter.drawText(QPointF(x, y), text)

    def _draw_vectors(self, painter, projection, body, point, colour):
        """The body's velocity as an arrow from the pixel `point`, and its
        acceleration as a dashed one when chosen; then, over them, its forces,
        when shown and it has a mass: each the vector's components on the
        screen, as `projection` turns them, at its arrows' scale."""
        for shown, key, reference, dashed in (
            (self.show_velocity, "v", self._speed_reference, False),
            (self.show_acceleration, "a", self._acceleration_reference, True),
        ):
            per_unit = self._arrow_scale(reference)
            if shown and per_unit:
                dx, dy = projection.offset(*values_of(body[key]))
                offset = (dx * per_unit, dy * per_unit)
                self._draw_arrow(painter, point, offset, colour.darker(140), 1.8, dashed)
        if self.show_forces:
            self._draw_forces(painter, projection, body, point)

    def _legend_rows(self, ink):
        """The arrow legend's rows: (colour, width, pen style, head, text), one per
        kind of arrow drawn, each standing for its scale's reference."""
        solid, dashed = Qt.PenStyle.SolidLine, Qt.PenStyle.DashLine
        rows = []  # (colour, width, pen style, head, text)
        if self.show_velocity and self._speed_reference > 0.0:
            rows.append((ink, 1.4, solid, None, f"{number(self._speed_reference, 4)} m/s"))
        if self.show_acceleration and self._acceleration_reference > 0.0:
            text = f"{number(self._acceleration_reference, 4)} m/s² (acceleration)"
            rows.append((ink, 1.4, dashed, None, text))
        if self.show_forces and self._force_reference > 0.0:
            drawn = {kind for arrows in self.force_arrows.values() for kind, _, _ in arrows}
            for kind in reversed(FORCE_ORDER):
                if kind in drawn:
                    text = f"{number(self._force_reference, 4)} N: {FORCE_STYLES[kind][3]}"
                    rows.append((*self._force_pen(kind), text))
        return rows

    def _draw_arrow_legend(self, painter, ink, right, top):
        """The arrows' scales, at the top right: what an arrow ARROW long stands
        for, and, for forces, each kind's style. Returns the pixel row just
        below the legend."""
        rows = self._legend_rows(ink)
        if self.show_forces and self._force_reference > 0.0:  # over any label beneath it
            widest = max(painter.fontMetrics().horizontalAdvance(row[-1]) for row in rows)
            backing = QColor(self.palette().base().color())
            backing.setAlpha(215)
            painter.fillRect(
                QRectF(right - widest - ARROW - 18, top, widest + ARROW + 22, 18 * len(rows) + 4),
                backing,
            )
        for index, (colour, width, style, head, text) in enumerate(rows):
            y = top + 10 + 18 * index
            wide = painter.fontMetrics().horizontalAdvance(text)
            start = QPointF(right - wide - ARROW - 14, y)
            self._draw_arrow(painter, start, (ARROW, 0.0), colour, width, style=style, head=head)
            painter.setPen(ink)
            painter.drawText(QPointF(right - wide, y + 4), text)
        return top + 18 * len(rows)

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

    def _backed_text(self, painter, rect, text, colour, align=Qt.AlignmentFlag.AlignLeft):
        """A line of text in `rect` on a translucent patch of the background, so
        it stays readable over the paths and grid beneath it."""
        shown = painter.boundingRect(rect, align, text).adjusted(-2, 0, 2, 0)
        backing = QColor(self.palette().base().color())
        backing.setAlpha(200)
        painter.fillRect(shown, backing)
        painter.setPen(colour)
        painter.drawText(rect, align, text)

    def _drawn_width(self):
        """The width the scene itself is drawn in: the whole view, unless a
        subclass keeps a column beside it for something else."""
        return self.width()

    def _on_screen(self, point, edge=EDGE):
        return (
            -edge <= point.x() <= self.width() + edge and -edge <= point.y() <= self.height() + edge
        )

    def _clip_rect(self):
        return (-EDGE, -EDGE, self.width() + EDGE, self.height() + EDGE)

    def _selected_body(self):
        return next((b for b in self._bodies if b["id"] == self._selected), None)

    # --- mouse --------------------------------------------------------------------------

    def _screen_points(self):
        """{id: QPointF}: where each body is drawn now."""
        raise NotImplementedError

    def _picked(self, position):
        """The body drawn nearest the pixel `position`, within PICK; None if none is."""
        best, nearest = None, PICK
        for object_id, point in self._screen_points().items():
            distance = math.hypot(point.x() - position.x(), point.y() - position.y())
            if distance <= nearest:
                best, nearest = object_id, distance
        return best

    def mouseReleaseEvent(self, event):
        self._drag = None

    def mouseDoubleClickEvent(self, event):
        self.fit()
