"""What the plane view and the solid view share: the scene as the simulation
reads it out, each body's recorded path, the calculator's path and position
for it, strobe marks and watched places; the arrows' scales; the region a
fitted view shows; and a click selecting a body.

A body's vectors are drawn to scale. Comparing them matters: one body's speed
beside another's, a push beside the net force it makes, the forces on a body
adding tip to tail to their sum, a = F/m pointing with F. An arrow whose length
is its size shows all of that, and an arrow of one length shows none of it, so to
scale is the default. A velocity arrow is the body's velocity drawn as a vector:
its components, read out by the simulation, scaled to pixels. One scale serves
every body, so arrows compare: a reference speed of 1, 2 or 5 times a power of
ten is drawn ARROW pixels long, and the key at the top right says so. It is
chosen from the fastest speed seen since the scene was shown, so that no arrow is
more than OVERSHOOT times ARROW long. Accelerations and forces have scales of
their own, one for every force of every body.

Where sizes span decades (the Sun's velocity beside Mercury's, a millionth of
it) the small arrows are no pixel long, and the key counts them. View > Arrows of
one length then draws every arrow EQUAL pixels long along its vector, its size
given by its shade: pale for the least of its quantity's sizes, deep for the
greatest, on a log scale where they span more than LOG_SPAN; the key gives the
range. An arrow of one length has no tip to drag, so it carries no ring.

Each kind of arrow has a colour of its own, the four validated together for
paper and for colour-blind eyes, and a pen style besides, so the kind is never
told by colour alone: the velocity solid blue, the acceleration dashed aqua, a
named force solid orange, a field's force on the body (its weight m g, dash-dot,
or a pull of gravitation, dashed) violet, and the net force a wide band of ink
beneath them all, so a lone push and the net force it makes lie one inside the
other. Each head is a filled dart sized to its shaft. Each vector's range is
boxed at its tip once the box spans a pixel at the arrow's scale, and a pointer
over an arrow names it on a card: its body, its components and its size, each
with its range. A body with a mass (Tier 2) is labelled with its mass and marked
by a dark core in its disc. The arrows are the simulation's own figures: the
body's named forces, its weight, the pulls on it and its net force as
readings.snapshot reads them out (force_arrows); nothing is summed or worked out
here.

A body is handled by the pointer. Pressing on it selects it, and dragging it
moves it: in the plane view across the plane, in the solid view within the plane
through its own place that the view faces (the axis it looks along held, as
UniverseBuilder reads a drag where the pointer's ray meets a plane), so a body
of a flat scene made space stays in z = 0 unless it is dragged from above or from
the side. The selected body carries a ring at
the tip of each arrow that can be set: its velocity, its acceleration when it
has no mass and acceleration arrows are shown, and each of its named forces;
dragging a ring sets that vector, its tip following the pointer. A short
arrow's ring sits beside the body, where it can be taken. Alt-drag (Option on
a Mac) from a body draws its velocity from the body to the pointer. A right
click offers to add a body at that place, with or without a mass, and on a
body to set it at rest or remove it. The view does no physics for any of it:
it turns a pointer's pixels into the components a person would type, to the
decimal place one pixel spans, and the window passes them to the Scene's own
calls (set_position, set_velocity, set_acceleration, set_force, add_body). A
drag holds the view and the arrows' scales still until it ends, so the body
or the tip stays under the pointer.

Nothing here is physics: every position, velocity, acceleration and force
drawn is one the simulation recorded or read out.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPen, QPolygonF
from PySide6.QtWidgets import QMenu, QWidget

from viz import field_overlay as overlay
from viz.field_overlay import LOG_SPAN, ColourScale, arrow_polygon
from viz.formatting import figure_text, nice_ceiling, number, typed
from viz.projection import bounds_of, padded

BODY = 8  # a body's radius in pixels
AXIS_LETTERS = ("x", "y", "z")
PICK = 14  # how close a click must be to select a body
ARROW = 64  # pixels: the length of an arrow for the reference speed or acceleration
OVERSHOOT = 1.25  # the longest arrow, as a multiple of ARROW
EDGE = 60  # pixels beyond the view's edges within which lines are still drawn
SOLID, DASH, DASH_DOT = Qt.PenStyle.SolidLine, Qt.PenStyle.DashLine, Qt.PenStyle.DashDotLine
# Each kind of arrow in a colour of its own, the four hues validated as a set for paper
# (every pair told apart under protanopia and deuteranopia), and a pen style besides, so
# that the kind is never told by colour alone; the net force a wide band of ink beneath.
KINDS = {  # kind: (colour, pen style, width, what the legend calls it)
    "velocity": ("#2a78d6", SOLID, 2.2, "velocity"),
    "acceleration": ("#1baf7a", DASH, 2.0, "acceleration"),
    "force": ("#eb6834", SOLID, 2.2, "a named force"),
    "weight": ("#4a3aa7", DASH_DOT, 2.0, "its weight m g, a field's force"),
    "pull": ("#4a3aa7", DASH, 2.0, "a pull of gravitation, a field's force"),
    "net": ("#1c1c1c", SOLID, 8.0, "the net force"),
}
NET_ALPHA = 60  # the net force's band of ink, faint, so the forces it sums read over it
FORCE_ORDER = ("net", "weight", "pull", "force")  # drawn in this order: the net force beneath
FORCE_KINDS = set(FORCE_ORDER)
QUANTITIES = {
    "velocity": "velocity",
    "acceleration": "acceleration",
    **dict.fromkeys(FORCE_ORDER, "force"),
}
UNITS = {"velocity": "m/s", "acceleration": "m/s²", "force": "N"}
EQUAL = 46  # pixels: every arrow's length when the arrows are drawn of one length
SHORTEST = 3.0  # pixels: an arrow to scale shorter than this cannot be seen
RANGE_SHOWN = 1.0  # pixels: a vector's range is boxed at its tip once it spans this much
HOVER = 5.0  # pixels: how near an arrow the pointer must be for the arrow to be named
HOVER_NAMES = {"velocity": "velocity v", "acceleration": "acceleration a", "weight": "weight m g",
               "net": "net force"}  # fmt: skip
RING = 5  # pixels: the radius of a ring at an arrow's tip
GRAB = 9  # how close a press must be to a ring to take it
NUDGE = 3  # pixels a press moves before it is a drag
BESIDE = BODY + 16  # pixels from a body's centre to the ring of an arrow too short to take
REFERENCES = {  # the scale each kind of arrow is drawn at
    "velocity": "_speed_reference",
    "acceleration": "_acceleration_reference",
    "force": "_force_reference",
}
HINT_SELECTED = (
    "Drag a body to move it, a ring to set its arrow; Alt-drag draws a velocity; "
    "right-click adds or removes a body"
)
HINT = "Click a body to select it, drag it to move it; right-click adds a body"


class Ring:
    """A ring at an arrow's tip: whose arrow, which vector (velocity,
    acceleration or force, with the force's name), where the ring is drawn,
    where the body is drawn, and the vector's components as read out."""

    __slots__ = ("object_id", "role", "name", "spot", "base", "values")

    def __init__(self, object_id, role, name, spot, base, values):
        self.object_id, self.role, self.name = object_id, role, name
        self.spot, self.base, self.values = spot, base, values


class Grab:
    """A drag under way: what it sets, where it began, the projection and the
    arrow scale it holds, the components it began from, the axis it holds fixed
    (in the solid view, the one the view faces; None in the plane), and the axes
    it has changed so far, which it keeps sending."""

    __slots__ = (
        "object_id", "role", "name", "press", "base", "projection", "per_unit", "values",
        "axis", "moving", "touched", "sent",
    )  # fmt: skip

    def __init__(self, object_id, role, name, press, base, projection, per_unit, values, axis):
        self.object_id, self.role, self.name = object_id, role, name
        self.press, self.base, self.projection = press, base, projection
        self.per_unit, self.values, self.axis = per_unit, values, axis
        self.moving, self.touched, self.sent = False, set(), None


def _spacing(request):
    """The metres between a field request's nodes."""
    (low, high), count = request["bounds"][0], request["count"][0]
    return (high - low) / max(count - 1, 1)


def _level_step(scale):
    """The step of phi between two equipotentials, written down."""
    levels = overlay.contour_levels(scale)
    return number(levels[1] - levels[0], 3) if len(levels) > 1 else "-"


def _node(samples, i, j):
    """The place of the node (i, j) of field samples, a coordinate per axis."""
    first, second = samples["plane"]
    across = samples["across"]
    place = [0.0, 0.0] if across is None else [0.0, 0.0, 0.0]
    place[first], place[second] = samples["xs"][i], samples["ys"][j]
    if across is not None:
        place[({0, 1, 2} - {first, second}).pop()] = across
    return place


def _plane_name(samples):
    """The plane field samples lie on in space: "z = 0 m", "y = 0 m" or "x = 0 m"."""
    held = ({0, 1, 2} - set(samples["plane"])).pop()
    return f"{AXIS_LETTERS[held]} = {number(samples['across'], 4)} m"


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
    arrows += [("pull", f"pull of {name}", f) for name, f in body.get("pulls", {}).items()]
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
    edit_dragged = Signal(
        str, str, str, object
    )  # id, position/velocity/acceleration/force, name, {axis: text}
    drag_started = Signal()
    drag_finished = Signal()
    add_requested = Signal(object, bool)  # [text per axis] in m, with a mass
    rest_requested = Signal(str)
    remove_requested = Signal(str)
    region_changed = Signal()  # zoomed, panned, turned or resized: the field's samples may not do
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
        self._grab = None  # a body or a ring being dragged
        self.has_ground = True
        self.equal_arrows = False  # every arrow one length, its size given by its shade
        self._rings = []  # the rings drawn in the paint under way
        self._names = []  # where names were drawn in the paint under way
        self._arrows = []  # (tail, tip, text): the arrows drawn in the paint under way
        self._too_short = 0  # arrows to scale too short to see, in the paint under way
        self._hovered = None  # (pixel, text): the arrow under the pointer, named there
        self._sizes = {}  # quantity: ColourScale of the sizes of its arrows, for one length
        self.show_potential = False  # the potential field drawn, a setting of the sandbox
        self.show_field = False  # the vector field drawn, a setting of the sandbox
        self._field = None  # readings.field_samples, as last given
        self._field_lattice = None  # the request those samples answer
        self._field_arrows = []  # the field arrows drawn in the paint under way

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
        # A ground is drawn where something falls toward it: a field, or a body without a
        # mass given an upright acceleration. A table or the ice seen from above has none.
        self.has_ground = (
            snapshot.get("gravity") is not None
            or snapshot.get("planet") is not None
            or any(values_of(body["a"])[1] != 0.0 for body in self._bodies if "mass" not in body)
        )
        self._watches = [w for w in watch_rows if w["kind"] == "position"]
        self._paths, self._calculator_paths = paths or {}, calculator_paths or {}
        self._strobe, self._extents = strobe or {}, extents or {}
        self._selected = selected
        self.force_arrows = {body["id"]: force_arrows_of(body) for body in self._bodies}
        self._sizes = self._size_scales()
        if self.dragging():
            self.update()  # the scales hold still under a drag
            return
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
            points.append(values_of(body["x"]))
            if body["calculator_x"] is not None:  # none under gravitation (A5.9)
                points.append(values_of(body["calculator_x"]))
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
        """An arrow from the pixel `start` along the pixel step `offset`, its shaft
        solid, dashed, or in the pen `style` given, ending where its head begins, and
        its head a filled dart, sized to the shaft's width, at most `head` pixels long
        when given and at most half the arrow."""
        dx, dy = offset
        length = math.hypot(dx, dy)
        if length < 2.0 or not math.isfinite(length):
            return
        end = QPointF(start.x() + dx, start.y() + dy)
        if style is None:
            style = DASH if dashed else SOLID
        ux, uy = dx / length, dy / length
        size = min(head or 4.0 + 2.6 * width, 20.0, 0.5 * length)
        across = max(0.82 * size, 2.4 * width)
        neck = QPointF(end.x() - 0.75 * size * ux, end.y() - 0.75 * size * uy)
        pen = QPen(colour, width, style, Qt.PenCapStyle.FlatCap)
        painter.setPen(pen)
        painter.drawLine(start, neck)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(colour))
        painter.drawPolygon(arrow_polygon(start, end, size, across))
        painter.setBrush(Qt.BrushStyle.NoBrush)

    @staticmethod
    def kind_pen(kind):
        """(colour, width, pen style) of an arrow of `kind`: velocity, acceleration, or
        a force's kind (force, weight, pull, net)."""
        colour, style, width, _ = KINDS[kind]
        colour = QColor(colour)
        if kind == "net":
            colour.setAlpha(NET_ALPHA)
        return colour, width, style

    def _size_scales(self):
        """{quantity: ColourScale}: the sizes of the arrows of each quantity shown, the
        velocities, the accelerations and the forces of every body, from the least to
        the greatest, log where they span more than LOG_SPAN, for arrows drawn of one
        length and shaded by their size."""
        found = {"velocity": [], "acceleration": [], "force": []}
        for body in self._bodies:
            found["velocity"].append(body["v"]["magnitude"]["value"])
            found["acceleration"].append(body["a"]["magnitude"]["value"])
            for _, _, figure in self.force_arrows.get(body["id"], []):
                found["force"].append(figure["magnitude"]["value"])
        scales = {}
        for quantity, sizes in found.items():
            sizes = [s for s in sizes if s > 0.0 and math.isfinite(s)]
            if sizes:
                low, high = min(sizes), max(sizes)
                scales[quantity] = ColourScale(low, high, log=high / low > LOG_SPAN)
        return scales

    @staticmethod
    def shade(colour, t):
        """`colour` at the fraction t of its ramp: from a pale tint (t = 0, the least
        size) through the colour itself to a deep shade (t = 1, the greatest)."""
        base = QColor(colour)
        if t <= 0.5:
            f, toward = 0.55 * (1.0 - 2.0 * t), QColor(255, 255, 255)
        else:
            f, toward = 0.5 * (2.0 * t - 1.0), QColor(0, 0, 0)
        return QColor(
            round(base.red() + f * (toward.red() - base.red())),
            round(base.green() + f * (toward.green() - base.green())),
            round(base.blue() + f * (toward.blue() - base.blue())),
            base.alpha(),
        )

    def _vector_arrow(self, painter, projection, point, kind, name, figure, owner):
        """One of a body's vectors as an arrow from the pixel `point`: to scale, its
        components on the screen at its quantity's scale, or, with equal_arrows, EQUAL
        pixels long along it and shaded by its size. Its range is boxed at its tip once
        the box spans RANGE_SHOWN pixels; it is kept for the pointer to name. Returns
        the pixel step drawn, None when nothing is."""
        quantity = QUANTITIES[kind]
        size = figure["magnitude"]["value"]
        reference = {"velocity": self._speed_reference,
                     "acceleration": self._acceleration_reference,
                     "force": self._force_reference}[quantity]  # fmt: skip
        dx, dy = projection.offset(*values_of(figure))
        colour, width, style = self.kind_pen(kind)
        if self.equal_arrows and not self.dragging():  # foreshortened as a vector to scale is
            if not size > 0.0 or not math.isfinite(size):
                return None
            per_unit = EQUAL / size
            scale = self._sizes.get(quantity)
            if scale is not None and kind != "net":
                colour = self.shade(KINDS[kind][0], scale.fraction(size))
        else:
            per_unit = self._arrow_scale(reference)
            if not per_unit:
                return None
            if 0.0 < size * per_unit < SHORTEST:  # by its size: one seen end on is no small one
                self._too_short += 1
        offset = (dx * per_unit, dy * per_unit)
        head = 18.0 if kind == "net" else None
        self._draw_arrow(painter, point, offset, colour, width, style=style, head=head)
        tip = QPointF(point.x() + offset[0], point.y() + offset[1])
        if kind != "net":
            self._draw_range(painter, projection, tip, figure, per_unit, KINDS[kind][0])
        what = name if kind in ("force", "pull") else HOVER_NAMES[kind]
        size_text = figure_text(figure["magnitude"], 6)
        self._arrows.append(
            (QPointF(point), tip, f"{owner}: {what} {figure_text(figure, 6)}; size {size_text}")
        )
        return offset

    def _draw_range(self, painter, projection, tip, figure, per_unit, colour):
        """The vector's range at its tip: the box of its components' ranges as the
        screen shows it, once it spans RANGE_SHOWN pixels at the arrow's scale."""
        half = [0.0, 0.0]
        for axis, part in enumerate(figure["components"]):
            step = [0.0] * len(figure["components"])
            step[axis] = part["radius"] * per_unit
            dx, dy = projection.offset(*step)
            half[0] += abs(dx)
            half[1] += abs(dy)
        if max(half) < RANGE_SHOWN or not all(math.isfinite(h) for h in half):
            return
        rim, fill = QColor(colour), QColor(colour)
        rim.setAlpha(210)
        fill.setAlpha(45)
        painter.setPen(QPen(rim, 1.0))
        painter.setBrush(QBrush(fill))
        painter.drawRect(QRectF(tip.x() - half[0], tip.y() - half[1], 2 * half[0], 2 * half[1]))
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _draw_forces(self, painter, projection, body, point):
        """The body's forces from the pixel `point`, on the one newton scale or of one
        length: the net force a wide band of ink beneath, then its weight and the pulls
        on it, a field's forces, then each named force; each but the net force named at
        its tip."""
        arrows = self.force_arrows.get(body["id"], [])
        for kind in FORCE_ORDER:
            for each, name, figure in arrows:
                if each != kind:
                    continue
                offset = self._vector_arrow(
                    painter, projection, point, kind, name, figure, body["name"]
                )
                if offset is not None and kind != "net":
                    self._draw_tip_label(painter, point, offset, name, KINDS[kind][0])

    def _draw_tip_label(self, painter, start, offset, text, colour):
        """`text` just beyond the tip of the arrow from `start` along `offset`, in ink
        on a translucent patch of the paper (the arrow beside it carries the colour),
        moved down past any label or name already drawn where it would go."""
        dx, dy = offset
        length = math.hypot(dx, dy)
        if length < 2.0 or not math.isfinite(length):
            return
        metrics = painter.fontMetrics()
        wide, ascent = metrics.horizontalAdvance(text), metrics.ascent()
        ux, uy = dx / length, dy / length
        x = start.x() + dx + 6 * ux - wide * (0.5 - 0.5 * max(-1.0, min(1.0, 2.0 * ux)))
        y = start.y() + dy + 6 * uy + ascent * (0.5 + 0.5 * max(-1.0, min(1.0, 2.0 * uy)))
        place = QRectF(x - 2, y - ascent - 1, wide + 4, metrics.height() + 1)
        while any(place.intersects(taken) for taken in self._names):
            place.translate(0.0, metrics.height())
        self._names.append(place)
        backing = QColor(self.palette().base().color())
        backing.setAlpha(205)
        painter.fillRect(place, backing)
        painter.setPen(self.palette().text().color())
        painter.drawText(QPointF(place.left() + 2, place.top() + 1 + ascent), text)

    def _draw_vectors(self, painter, projection, body, point, colour):
        """The body's arrows from the pixel `point`, each as `projection` turns it: its
        forces, when shown and it has a mass, the net force beneath; its acceleration,
        dashed, when chosen; and its velocity over them all. The selected body carries
        its rings."""
        if self.show_forces:
            self._draw_forces(painter, projection, body, point)
        for shown, key, kind in (
            (self.show_acceleration, "a", "acceleration"),
            (self.show_velocity, "v", "velocity"),
        ):
            if shown:
                self._vector_arrow(painter, projection, point, kind, "", body[key], body["name"])
        if body["id"] == self._selected:
            self._draw_rings(painter, projection, body, point, colour)

    def _legend_rows(self, ink):
        """The arrow legend's rows: (colour, width, pen style, head, text), one per
        kind of arrow drawn. To scale, each stands for its scale's reference, ARROW
        pixels long; of one length, each gives the range of sizes its shades span."""
        rows = []  # (colour, width, pen style, head, text)
        kinds = []
        if self.show_velocity and (self._speed_reference > 0.0 or self.equal_arrows):
            kinds.append("velocity")
        if self.show_acceleration and (self._acceleration_reference > 0.0 or self.equal_arrows):
            kinds.append("acceleration")
        if self.show_forces and self._force_reference > 0.0:
            drawn = {kind for arrows in self.force_arrows.values() for kind, _, _ in arrows}
            kinds += [kind for kind in reversed(FORCE_ORDER) if kind in drawn]
        references = {"velocity": self._speed_reference,
                      "acceleration": self._acceleration_reference,
                      "force": self._force_reference}  # fmt: skip
        for kind in kinds:
            quantity = QUANTITIES[kind]
            colour, width, style = self.kind_pen(kind)
            name = KINDS[kind][3]
            head = 18.0 if kind == "net" else None
            if not self.equal_arrows:
                text = f"{number(references[quantity], 4)} {UNITS[quantity]}: {name}"
            else:
                scale = self._sizes.get(quantity)
                if scale is None:
                    continue
                if scale.flat:
                    text = f"{name}: {number(scale.low, 4)} {UNITS[quantity]} each"
                else:
                    how = ", on a log scale" if scale.log else ""
                    text = (
                        f"{name}: pale {number(scale.low, 3)} to deep "
                        f"{number(scale.high, 3)} {UNITS[quantity]}{how}"
                    )
            rows.append((colour, width, style, head, text))
        return rows

    def _draw_arrow_legend(self, painter, ink, right, top):
        """The arrows' key, at the top right on a card of paper: a sample of each kind
        drawn, with what it stands for: to scale, the size an arrow ARROW pixels long
        stands for; of one length, the sizes its shades span, pale to deep. A note
        follows when arrows to scale are too short to see. Returns the pixel row just
        below the key."""
        rows = self._legend_rows(ink)
        notes = []
        if self._too_short and not self.equal_arrows:
            notes.append(
                f"{self._too_short} arrow{'s' if self._too_short > 1 else ''} too short to see "
                "at this scale: View > Arrows of one length"
            )
        if not rows and not notes:
            return top
        metrics = painter.fontMetrics()
        sample = EQUAL if self.equal_arrows else ARROW
        widest = max([metrics.horizontalAdvance(row[-1]) + sample + 18 for row in rows]
                     + [metrics.horizontalAdvance(n) + 8 for n in notes])  # fmt: skip
        height = 18 * len(rows) + 16 * len(notes) + 6
        card = QRectF(right - widest - 6, top, widest + 6, height)
        backing = QColor(self.palette().base().color())
        backing.setAlpha(228)
        painter.setPen(QPen(self._quiet(ink, 60), 0.8))
        painter.setBrush(QBrush(backing))
        painter.drawRoundedRect(card, 4, 4)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for index, (colour, width, style, head, text) in enumerate(rows):
            y = top + 12 + 18 * index
            start = QPointF(card.left() + 6, y)
            if self.equal_arrows and colour.alpha() == 255:
                self._draw_ramp(painter, start, sample, colour, width, style)
            else:
                self._draw_arrow(
                    painter, start, (sample, 0.0), colour, width, style=style, head=head
                )
            painter.setPen(ink)
            painter.drawText(QPointF(start.x() + sample + 10, y + 4), text)
        painter.setPen(self._quiet(ink, 190))
        for index, note in enumerate(notes):
            y = top + 18 * len(rows) + 15 + 16 * index
            painter.drawText(QPointF(card.left() + 5, y), note)
        return top + height

    def _draw_ramp(self, painter, start, length, colour, width, style):
        """A legend's sample of an arrow of one length: its shaft shaded from the pale
        tint of its colour to the deep shade, the sizes it stands for from least to
        greatest, and the head deep."""
        gradient = QLinearGradient(start, QPointF(start.x() + length, start.y()))
        for t in (0.0, 0.5, 1.0):
            gradient.setColorAt(t, self.shade(colour, t))
        pen = QPen(QBrush(gradient), width + 1.0, style, Qt.PenCapStyle.FlatCap)
        painter.setPen(pen)
        painter.drawLine(start, QPointF(start.x() + length - 8, start.y()))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(self.shade(colour, 1.0)))
        tip = QPointF(start.x() + length, start.y())
        painter.drawPolygon(arrow_polygon(start, tip, 10.0, 8.5))
        painter.setBrush(Qt.BrushStyle.NoBrush)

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
        grab, self._grab = self._grab, None
        self.unsetCursor()
        if grab is not None and grab.moving:
            self.drag_finished.emit()

    def mouseDoubleClickEvent(self, event):
        self.fit()

    # --- handling bodies and arrows -----------------------------------------------------

    def dragging(self):
        """Whether a body or a ring is being dragged now."""
        return self._grab is not None and self._grab.moving

    def _hold_view(self, projection):
        """Keep `projection` while a drag goes on: a fitted view would otherwise
        refit as the body moves, and slide away from under the pointer."""
        raise NotImplementedError

    def _held_axis(self, projection):
        """The axis a drag holds fixed: none in the plane, where every drag is in it."""
        return None

    def _world_at(self, projection, position):
        """The point of the scene drawn at the pixel `position`: in the solid view,
        in the plane of the screen through the view's centre."""
        return projection.to_world(position.x(), position.y())

    def _vectors_to_ring(self, body):
        """[(role, name, components)]: the arrows of `body` that carry a ring, as
        shown: its velocity; its acceleration, if it has no mass; each named force.
        Arrows of one length carry none: their tips stand for no size to drag."""
        found = []
        if self.equal_arrows:
            return found
        if self.show_velocity:
            found.append(("velocity", "", values_of(body["v"])))
        if self.show_acceleration and "mass" not in body:
            found.append(("acceleration", "", values_of(body["a"])))
        if self.show_forces and "mass" in body:
            found += [("force", name, values_of(f)) for name, f in body["forces"].items()]
        return found

    def _reference_for(self, role, projection):
        """The arrows' reference for `role`; before any is set, the size an arrow
        ARROW pixels long would span in metres, so that a velocity drawn from
        rest shows where the body would be a second later."""
        reference = getattr(self, REFERENCES[role])
        return reference if reference > 0.0 else nice_ceiling(ARROW / projection.scale)

    def _draw_rings(self, painter, projection, body, point, colour):
        """A ring round the tip of each arrow of the selected body that can be set,
        hollow, so the arrowhead shows within it; or, where the arrow is too short to
        take, a ring beside the body, filled with paper, with the arrow's name."""
        for index, (role, name, values) in enumerate(self._vectors_to_ring(body)):
            per_unit = ARROW / self._reference_for(role, projection)
            dx, dy = projection.offset(*values)
            spot = QPointF(point.x() + dx * per_unit, point.y() + dy * per_unit)
            beside = math.hypot(spot.x() - point.x(), spot.y() - point.y()) < BODY + 8
            if beside:
                angle = math.radians(-30.0 + 55.0 * index)
                spot = QPointF(
                    point.x() + BESIDE * math.cos(angle), point.y() - BESIDE * math.sin(angle)
                )
            ink = QColor(KINDS[role][0])
            halo = QColor(self.palette().base().color())
            halo.setAlpha(200)
            painter.setPen(QPen(halo, 3.4))
            painter.drawEllipse(spot, RING + 1.5, RING + 1.5)
            painter.setPen(QPen(ink, 1.6))
            if beside:
                painter.setBrush(QBrush(self.palette().base().color()))
            painter.drawEllipse(spot, RING + 1.5, RING + 1.5)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            if beside:
                label = name or role[0]
                painter.drawText(QPointF(spot.x() + RING + 2, spot.y() + 4), label)
            self._rings.append(Ring(body["id"], role, name, spot, QPointF(point), values))

    def _ring_at(self, position):
        best, nearest = None, GRAB
        for ring in self._rings:
            distance = math.hypot(ring.spot.x() - position.x(), ring.spot.y() - position.y())
            if distance <= nearest:
                best, nearest = ring, distance
        return best

    def _take(self, event):
        """A press on a ring or a body: the body is selected and a drag begins.
        Returns whether the press was taken."""
        if event.button() != Qt.MouseButton.LeftButton:
            return False
        position = event.position()
        ring = self._ring_at(position)
        if ring is not None:
            self._begin(ring.object_id, ring.role, ring.name, position, ring.base, ring.values)
            return True
        picked = self._picked(position)
        if picked is None:
            return False
        body = next(b for b in self._bodies if b["id"] == picked)
        base = self._screen_points()[picked]
        self.object_clicked.emit(picked)
        if event.modifiers() & Qt.KeyboardModifier.AltModifier:
            self._begin(picked, "velocity", "", position, base, values_of(body["v"]))
        else:
            self._begin(picked, "position", "", position, base, values_of(body["x"]))
        return True

    def _begin(self, object_id, role, name, press, base, values):
        projection = self.projection()
        per_unit = projection.scale
        if role != "position":
            reference = self._reference_for(role, projection)
            setattr(self, REFERENCES[role], reference)  # drawn at the scale the drag uses
            per_unit = ARROW / reference
        self._grab = Grab(object_id, role, name, QPointF(press), QPointF(base), projection,
                          per_unit, tuple(values), self._held_axis(projection))  # fmt: skip
        held = Qt.CursorShape.ClosedHandCursor if role == "position" else Qt.CursorShape.CrossCursor
        self.setCursor(held)

    def _carry(self, event):
        """A drag under way, moved to the pointer: the components it now sets,
        typed to the decimal place one pixel spans, sent once they differ from
        those it began from. Returns whether a drag is under way."""
        grab = self._grab
        if grab is None:
            return False
        position = event.position()
        if not grab.moving:
            if (position - grab.press).manhattanLength() < NUDGE:
                return True
            grab.moving = True
            self._hold_view(grab.projection)
            self.drag_started.emit()
        projection = grab.projection
        axis = grab.axis  # held fixed: the body and the tip move in the plane faced
        if grab.role == "position":  # the body follows the pointer
            dx, dy = position.x() - grab.press.x(), position.y() - grab.press.y()
            step = projection.in_plane(dx, dy, axis, 0.0)
            values = [v + s / grab.per_unit for v, s in zip(grab.values, step)]
        else:  # the tip goes to the pointer, its component along the axis held kept
            kept = 0.0 if axis is None else grab.values[axis] * grab.per_unit
            dx, dy = position.x() - grab.base.x(), position.y() - grab.base.y()
            values = [t / grab.per_unit for t in projection.in_plane(dx, dy, axis, kept)]
        resolution = 1.0 / grab.per_unit
        changes = {}
        for axis, (began, now) in enumerate(zip(grab.values, values)):
            text = typed(now, resolution)
            if axis in grab.touched or text != typed(began, resolution):
                grab.touched.add(axis)
                changes[axis] = text
        if changes and changes != grab.sent:
            grab.sent = changes
            self.edit_dragged.emit(grab.object_id, grab.role, grab.name, changes)
        return True

    def _hover(self, position):
        """The pointer's shape over a ring, a body, or nothing; and the arrow under it,
        named on a card."""
        self._set_hovered(position)
        if self._ring_at(position) is not None:
            self.setCursor(Qt.CursorShape.CrossCursor)
        elif self._picked(position) is not None:
            self.setCursor(Qt.CursorShape.OpenHandCursor)
        else:
            self.unsetCursor()

    def context_actions(self, position):
        """[(text, action)]: what a right click at the pixel `position` offers."""
        projection = self.projection()
        found = []
        picked = self._picked(position)
        if picked is not None:
            name = next(b["name"] for b in self._bodies if b["id"] == picked)
            found.append((f"Set {name} at rest", lambda: self.rest_requested.emit(picked)))
            found.append((f"Remove {name}", lambda: self.remove_requested.emit(picked)))
        place = [typed(v, 1.0 / projection.scale) for v in self._world_at(projection, position)]
        where = ", ".join(place)
        found.append((f"Add a body at ({where}) m", lambda: self.add_requested.emit(place, False)))
        found.append(
            (f"Add a body with a mass of 1 kg at ({where}) m",
             lambda: self.add_requested.emit(place, True))
        )  # fmt: skip
        return found

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        for text, act in self.context_actions(QPointF(event.pos())):
            menu.addAction(text).triggered.connect(act)
        menu.exec(event.globalPos())

    def _begin_paint(self):
        """Forget what the last paint drew: names, rings and arrows are drawn anew."""
        self._names, self._rings, self._arrows, self._too_short = [], [], [], 0
        self._field_arrows = []

    # --- the environment's potential and field (viz.field_overlay) -----------------------

    def overlay_shown(self):
        """Whether the potential field or the vector field is drawn."""
        return self.show_potential or self.show_field

    def _lattice(self, bounds, scale, coarse, plane=(0, 1), across=0.0):
        """A request for readings.field_samples over `bounds`, [(low, high), (low, high)]
        along the two axes of `plane`, at `scale` pixels per metre: nodes at least
        SAMPLE_PIXELS apart on the screen, wider where there would otherwise be more than
        MOST_NODES, twice as wide when `coarse`, anchored at the origin, and SPARE_NODES
        beyond each edge."""
        (a_low, a_high), (b_low, b_high) = bounds
        area = self._drawn_width() * self.height() / overlay.MOST_NODES
        pixels = max(overlay.SAMPLE_PIXELS, math.sqrt(area)) * (2.0 if coarse else 1.0)
        spare = overlay.SPARE_NODES
        while True:
            spacing = pixels / scale
            i0, i1 = math.floor(a_low / spacing) - spare, math.ceil(a_high / spacing) + spare
            j0, j1 = math.floor(b_low / spacing) - spare, math.ceil(b_high / spacing) + spare
            if (i1 - i0 + 1) * (j1 - j0 + 1) <= overlay.MOST_NODES:
                break
            pixels *= 1.1
        return {
            "bounds": [(i0 * spacing, i1 * spacing), (j0 * spacing, j1 * spacing)],
            "count": (i1 - i0 + 1, j1 - j0 + 1),
            "plane": tuple(plane),
            "across": across,
        }

    def field_request(self, coarse=False, projection=None):
        """The nodes the potential and the field are sampled at for the view as it is,
        as readings.field_samples takes them; None for a view that draws no field."""
        return None

    def field_covers(self, request):
        """Whether the samples shown answer `request`: the same plane, the same spacing,
        and reaching over all of it but its spare nodes."""
        have = self._field_lattice
        if have is None or request is None:
            return False
        if (have["plane"], have["across"]) != (request["plane"], request["across"]):
            return False
        spacing = _spacing(request)
        if abs(spacing - _spacing(have)) > 1e-9 * spacing:
            return False
        spare = overlay.SPARE_NODES * spacing
        return all(
            have_low <= low + spare + 1e-9 * spacing and high - spare <= have_high + 1e-9 * spacing
            for (low, high), (have_low, have_high) in zip(request["bounds"], have["bounds"])
        )

    def show_field_samples(self, samples, request=None):
        """Draw `samples`, readings.field_samples answering `request`; None draws none."""
        self._field = samples
        self._field_lattice = request if samples is not None else None
        self.update()

    @property
    def field_samples(self):
        """The samples of the potential and the field drawn now, or None."""
        return self._field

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

    def _draw_potential(self, painter, to_screen, scales):
        """The potential's wash, beneath the grid, when it is drawn."""
        if self.show_potential and scales["phi"] is not None:
            overlay.draw_heat_map(painter, to_screen, self._field, scales["phi"])

    def _draw_equipotentials_and_field(self, painter, to_screen, offset, scales):
        """The equipotentials and the field's arrows, over the grid, when drawn."""
        if self.show_potential and scales["phi"] is not None:
            levels = overlay.contour_levels(scales["phi"])
            overlay.draw_contours(painter, to_screen, self._field, levels)
        if self.show_field and scales["g"] is not None:
            self._field_arrows = overlay.draw_field_arrows(
                painter, to_screen, offset, self._field, scales["g"]
            )

    def _draw_overlay_legend(self, painter, ink, scales, right):
        """The potential's and the field's colour bars, on a card at the foot of the view
        ending at the pixel column `right`: their quantity, unit, range and scale, the
        equipotentials' levels marked on the potential's bar, and the plane they are drawn
        on in space; or, with no field on, a line saying so."""
        if not self.overlay_shown() or self._field is None:
            return
        metrics = painter.fontMetrics()
        line = metrics.height()
        rows = []  # (title, scale, map, marks, wash)
        samples = self._field
        if scales["phi"] is not None:
            unit = overlay.unit_text(samples["phi_unit"])
            step = _level_step(scales["phi"])
            title = f"potential φ ({unit}); equipotentials every {step}"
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
        if samples.get("across") is not None and rows:
            notes.append(f"drawn on the plane {_plane_name(samples)}")
        if not rows and not notes:
            return
        bar_length, bar_height = overlay.BAR
        wide = max([metrics.horizontalAdvance(r[0]) for r in rows] + [bar_length + 16])
        wide = max([wide] + [metrics.horizontalAdvance(n) for n in notes])
        height = len(rows) * (2 * line + bar_height + 12) + len(notes) * line + 8
        card = QRectF(right - wide - 22, self.height() - 22 - height, wide + 14, height)
        backing = QColor(self.palette().base().color())
        backing.setAlpha(228)
        painter.setPen(QPen(self._quiet(ink, 60), 0.8))
        painter.setBrush(QBrush(backing))
        painter.drawRoundedRect(card, 4, 4)
        top = card.top() + 4 + line
        for title, scale, choice, marks, wash in rows:
            bar = QRectF(card.left() + 14, top + 2, bar_length, bar_height)
            overlay.draw_colour_bar(painter, bar, scale, choice, title, ink, marks, wash)
            top += 2 * line + bar_height + 12
        painter.setPen(self._quiet(ink, 190))
        for note in notes:
            painter.drawText(QPointF(card.left() + 7, top - line + metrics.ascent()), note)
            top += line

    def _field_hover_text(self, position):
        """The field's arrow nearest the pointer, within half its length: g there, its
        size and the potential, each with its range; None over no field arrow."""
        if not self._field_arrows or self._field is None:
            return None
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
        where = ", ".join(number(c, 4) for c in _node(samples, i, j))
        parts = ", ".join(number(c, 4) for c in g)
        text = (
            f"field at ({where}) m: g = ({parts}) ± {number(radius, 2)} {unit}, "
            f"|g| = {number(size, 4)} {unit}"
        )
        phi = samples["phi"][j][i]
        if phi is not None:
            text += f"; φ = {number(phi, 5)} ± {number(samples['phi_radius'][j][i], 2)} J/kg"
        return text

    @staticmethod
    def _distance_to_segment(point, start, end):
        """Pixels from `point` to the segment from `start` to `end`."""
        dx, dy = end.x() - start.x(), end.y() - start.y()
        span = dx * dx + dy * dy
        f = (
            0.0
            if span == 0.0
            else ((point.x() - start.x()) * dx + (point.y() - start.y()) * dy) / span
        )
        f = min(max(f, 0.0), 1.0)
        return math.hypot(point.x() - start.x() - f * dx, point.y() - start.y() - f * dy)

    def _hover_text(self, position):
        """What the pointer at the pixel `position` is over: the nearest arrow drawn
        within HOVER pixels, named with its body, its components and its size, each
        with its range; None over no arrow."""
        best, nearest = None, HOVER
        for start, end, text in self._arrows:
            distance = self._distance_to_segment(position, start, end)
            if distance <= nearest:
                best, nearest = text, distance
        return best if best is not None else self._field_hover_text(position)

    def _set_hovered(self, position):
        text = None if position is None else self._hover_text(position)
        hovered = None if text is None else (QPointF(position), text)
        if hovered != self._hovered:
            self._hovered = hovered
            self.update()

    def leaveEvent(self, event):
        self._set_hovered(None)
        super().leaveEvent(event)

    def _draw_hovered(self, painter, ink):
        """The arrow under the pointer named on a card beside it: its body, what it is,
        its components and its size, each with its range."""
        if self._hovered is None or self.dragging():
            return
        position, text = self._hovered
        metrics = painter.fontMetrics()
        wide, high = metrics.horizontalAdvance(text) + 12, metrics.height() + 8
        left = min(position.x() + 14, self._drawn_width() - wide - 4)
        top = (
            position.y() + 16
            if position.y() + 16 + high < self.height()
            else position.y() - 8 - high
        )
        card = QRectF(max(left, 4.0), top, wide, high)
        painter.setPen(QPen(self._quiet(ink, 90), 0.8))
        painter.setBrush(QBrush(QColor("#fffbe6")))
        painter.drawRoundedRect(card, 4, 4)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(ink)
        painter.drawText(QPointF(card.left() + 6, card.top() + 4 + metrics.ascent()), text)

    def _draw_hint(self, painter, ink, left):
        """How to handle the bodies, at the foot of the view."""
        if not self._bodies:
            return
        text = HINT_SELECTED if self._selected_body() is not None else HINT
        room = self._drawn_width() - left - 4
        lines = [text]
        if painter.fontMetrics().horizontalAdvance(text) > room:  # two lines, at its semicolons
            parts = text.split("; ")
            half = (len(parts) + 1) // 2
            lines = ["; ".join(parts[:half]) + ";", "; ".join(parts[half:])]
        for row, line in enumerate(lines):
            rect = QRectF(left, self.height() - 18 * (len(lines) - row), room, 16)
            self._backed_text(painter, rect, line, self._quiet(ink, 170))
