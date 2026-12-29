"""A body's vectors drawn as arrows, to scale or of one length, with their key.

To scale, one scale serves every arrow of a quantity, so arrows compare: a reference size of 1,
2 or 5 times a power of ten is drawn ARROW pixels long, and the key says which. Where sizes span
decades the small arrows are no pixel long; drawn of one length, every arrow is EQUAL pixels
long and its shade gives its size, pale for the least and deep for the greatest. Each kind of
arrow has a colour and a pen style of its own, so a kind is told apart without its colour.
Every arrow is a figure the simulation read out; nothing is summed here.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPen

from viz.chrome import theme
from viz.overlays.body_drawing import CHIP_PAD, chip
from viz.overlays.field_overlay import LOG_SPAN, ColourScale, arrow_polygon
from viz.chrome.formatting import figure_text, number, unit_symbol, value_with_range, values_of
from viz.overlays.plane_axes import LEFT_BAND

ARROW = 64  # pixels: the length of an arrow for the reference speed or acceleration
SOLID, DASH, DASH_DOT = Qt.PenStyle.SolidLine, Qt.PenStyle.DashLine, Qt.PenStyle.DashDotLine
DOT = Qt.PenStyle.DotLine
DASH_DOT_DOT = Qt.PenStyle.DashDotDotLine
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
    # A frame's own force (A2.20, A6.13) takes a named force's hue and is told from it by
    # its dotted pen, so the four validated hues stay four.
    "frame": ("#eb6834", DOT, 2.2, "a force of the frame, counted there"),
    # Lengths, drawn at the view's own scale: the place r from the origin (it needs one) and the
    # displacement from a chosen start (it needs none); each told apart by hue and pen.
    "position": ("#8a5a2b", DASH_DOT_DOT, 2.0, "position r, from the origin"),
    "displacement": ("#c2338f", SOLID, 2.0, "displacement from the start"),
    # Two bodies' difference: the gap B - A, a length from A to B at the view's scale, and the
    # relative velocity v_B - v_A, drawn from B at the velocity scale.
    "gap": ("#0f8b8d", DASH_DOT, 2.4, "gap B - A, from A to B"),
    "relative velocity": ("#b3541e", SOLID, 2.4, "relative velocity v_B - v_A, from B"),
    # The orbit's eccentricity vector, drawn as e p from the primary (p = h.h / mu, a length),
    # in the position's hue with a dotted pen, so the two lengths in brown are told apart.
    "eccentricity": ("#8a5a2b", DOT, 2.4, "eccentricity vector e, drawn as e p from the primary"),
}
PLACE_KINDS = ("position", "displacement", "gap", "eccentricity")
AXIS_SYMBOLS = ("x", "y", "z")
SYMBOLS = {"velocity": "v", "acceleration": "a", "force": "F", "weight": "W", "pull": "F",
           "net": "F_net", "frame": "F", "position": "r", "displacement": "Δr", "gap": "B - A",
           "relative velocity": "v_B - v_A",
           "eccentricity": "e"}  # fmt: skip
NET_ALPHA = 60  # the net force's band of ink, faint, so the forces it sums read over it
# drawn in this order: the net force beneath
FORCE_ORDER = ("net", "weight", "pull", "force", "frame")
FORCE_KINDS = set(FORCE_ORDER)
QUANTITIES = {
    "velocity": "velocity",
    "acceleration": "acceleration",
    "relative velocity": "velocity",
    **dict.fromkeys(FORCE_ORDER, "force"),
}
UNITS = {"velocity": "m/s", "acceleration": "m/s²", "force": "N"}
EQUAL = 46  # pixels: every arrow's length when the arrows are drawn of one length
SHORTEST = 3.0  # pixels: an arrow to scale shorter than this cannot be seen
RANGE_SHOWN = 1.0  # pixels: a vector's range is boxed at its tip once it spans this much
HOVER_NAMES = {"velocity": "velocity v", "acceleration": "acceleration a", "weight": "weight m g",
               "net": "net force", "position": "position r", "displacement": "displacement Δr", "gap": "gap B - A",
               "relative velocity": "relative velocity v_B - v_A",
               "eccentricity": "eccentricity vector e"}  # fmt: skip
COMPONENT_ALPHA = 170  # the components' arrows, a little fainter than the vector they resolve
LABEL_FROM = 16.0  # pixels: a component shorter than this is drawn but not named


class VectorArrows:
    """A body's velocity, acceleration and forces as arrows, and their key."""

    def _arrow_scale(self, reference):
        """Pixels per unit of an arrow's quantity: the reference drawn ARROW long."""
        return ARROW / reference if reference > 0.0 else 0.0

    @staticmethod
    def _draw_arrow(painter, start, offset, colour, width=1.8, dashed=False, style=None, head=None):
        """An arrow from the pixel `start` along the pixel step `offset`, its shaft
        solid, dashed, or in the pen `style` given, ending where its head begins, and
        its head a filled dart, sized to the shaft's width, at most `head` pixels long
        when given and at most half the arrow. An opaque arrow lies on a white casing a
        little wider than itself, so it reads over the grid, the ground and the paths."""
        dx, dy = offset
        length = math.hypot(dx, dy)
        if length < 2.0 or not math.isfinite(length):
            return
        colour = QColor(colour)
        end = QPointF(start.x() + dx, start.y() + dy)
        if style is None:
            style = DASH if dashed else SOLID
        ux, uy = dx / length, dy / length
        size = min(head or 5.0 + 3.0 * width, 20.0, 0.5 * length)
        across = max(0.78 * size, 2.4 * width)
        neck = QPointF(end.x() - 0.72 * size * ux, end.y() - 0.72 * size * uy)
        dart = arrow_polygon(start, end, size, across)
        if colour.alpha() == 255:
            casing = theme.colour(theme.PAPER, theme.CASING_ALPHA)
            painter.setPen(QPen(casing, width + theme.CASING, SOLID, Qt.PenCapStyle.RoundCap))
            painter.drawLine(start, neck)
            painter.setPen(QPen(casing, theme.CASING, SOLID, Qt.PenCapStyle.RoundCap,
                                Qt.PenJoinStyle.RoundJoin))  # fmt: skip
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPolygon(dart)
        pen = QPen(colour, width, style, Qt.PenCapStyle.FlatCap)
        painter.setPen(pen)
        painter.drawLine(start, neck)
        painter.setPen(QPen(colour, 0.8, SOLID, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.setBrush(QBrush(colour))
        painter.drawPolygon(dart)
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
        if self.show_components:
            self._draw_components(painter, projection, point, kind, figure, per_unit,
                                  owner == self._selected_name())  # fmt: skip
        if kind != "net":
            self._draw_range(painter, projection, tip, figure, per_unit, KINDS[kind][0])
        what = name if kind in ("force", "pull", "frame") else HOVER_NAMES[kind]
        size_text = figure_text(figure["magnitude"], 6)
        self._arrows.append(
            (QPointF(point), tip, f"{owner}: {what} {figure_text(figure, 6)}; size {size_text}")
        )
        return offset

    def _reserve_velocity(self, projection, point, body):
        """The velocity arrow's place is kept clear of the labels drawn before it (a place's or a gap's tag),
        which would lie under it: its shaft's box joins the places names avoid."""
        if not self.show_velocity:
            return
        figure, size = body["v"], body["v"]["magnitude"]["value"]
        if self.equal_arrows and not self.dragging():
            per_unit = EQUAL / size if size > 0.0 and math.isfinite(size) else 0.0
        else:
            per_unit = self._arrow_scale(self._speed_reference)
        if not per_unit:
            return
        dx, dy = projection.offset(*values_of(figure))
        tip = QPointF(point.x() + dx * per_unit, point.y() + dy * per_unit)
        self._names.append(QRectF(point, tip).normalized().adjusted(-5, -5, 5, 5))

    def _selected_name(self):
        body = self._selected_body()
        return None if body is None else body["name"]

    def _draw_components(self, painter, projection, tail, kind, figure, per_unit, named):
        """The components of a vector drawn as arrows along the axes, each from the vector's
        tail, at the scale `per_unit` the vector is drawn at, with dotted lines from their tips
        to the vector's in a plane; named at their tips (v_x = 14.142) when `named`. Every
        component is one the simulation read out."""
        colour = QColor(KINDS[kind][0])
        colour.setAlpha(COMPONENT_ALPHA)
        parts = figure["components"]
        whole = projection.offset(*values_of(figure))
        tip = QPointF(tail.x() + whole[0] * per_unit, tail.y() + whole[1] * per_unit)
        for axis, part in enumerate(parts):
            step = [0.0] * len(parts)
            step[axis] = part["value"]
            dx, dy = projection.offset(*step)
            offset = (dx * per_unit, dy * per_unit)
            end = QPointF(tail.x() + offset[0], tail.y() + offset[1])
            if len(parts) == 2 and math.hypot(*offset) >= 2.0:
                painter.setPen(QPen(colour, 1.0, DOT))
                painter.drawLine(end, tip)
            self._draw_arrow(painter, tail, offset, colour, 1.6, style=SOLID, head=7.0)
            if named and math.hypot(*offset) >= LABEL_FROM:
                unit = unit_symbol(figure["unit"]).replace("^2", "²")  # v_y = −31.346 m/s: a reading has its unit
                name = f"{SYMBOLS[kind]}_{AXIS_SYMBOLS[axis]} = {value_with_range(part, 5)} {unit}"
                self._draw_tip_label(painter, tail, offset, name, colour)

    def _draw_places(self, painter, projection, body):
        """The body's place r as an arrow from the origin, and its displacement Δr as one
        from the chosen start, each at the view's own scale: lengths in the scene."""
        zero = projection.to_screen(*([0.0] * len(body["x"]["components"])))
        found = {}
        if self.show_position:
            found["position"] = (QPointF(zero[0], zero[1]), body["x"])
        shown = self.displacements.get(body["id"])
        if self.show_displacement and shown is not None and self.drawn_in is None:
            start = projection.to_screen(*values_of(shown["start"]))
            found["displacement"] = (QPointF(start[0], start[1]), shown["vector"])
        orbit = self.orbits.get(body["id"])
        if self.show_orbit and orbit is not None and self.drawn_in is None:
            centre = projection.to_screen(*values_of(orbit["centre"]))
            found["eccentricity"] = (QPointF(centre[0], centre[1]), orbit["drawn"])
        for kind, (tail, figure) in found.items():
            if kind == "eccentricity":
                self._draw_eccentricity(painter, projection, tail, figure, body, orbit)
                continue
            dx, dy = projection.offset(*values_of(figure))
            offset = (dx * projection.scale, dy * projection.scale)
            colour, width, style = self.kind_pen(kind)
            self._draw_arrow(painter, tail, offset, colour, width, style=style)
            tip = QPointF(tail.x() + offset[0], tail.y() + offset[1])
            if self.show_components:
                self._draw_components(painter, projection, tail, kind, figure, projection.scale,
                                      body["id"] == self._selected)  # fmt: skip
            symbol = SYMBOLS[kind]
            label = f"{symbol} of {body['name']}"
            if kind == "position":  # its length as the scene reads it: 42.4264 m for the corner of YBC 7289's square
                label += f", |r| = {number(figure['magnitude']['value'], 6)} m"
            self._draw_tip_label(painter, tail, offset, label, colour)
            size = figure_text(figure["magnitude"], 6)
            self._arrows.append(
                (tail, tip, f"{body['name']}: {HOVER_NAMES[kind]} {figure_text(figure, 6)}; "
                            f"size {size}")  # fmt: skip
            )

    def _draw_relative(self, painter, projection, body):
        """The gap B - A as an arrow from A to B at the view's scale, and the relative velocity
        v_B - v_A from B at the velocity scale, once, with A (the first body)."""
        found = self.relative
        if found is None or found["from"] != body["id"] or self.drawn_in is not None:
            return
        if self.show_gap:
            tail = projection.to_screen(*values_of(found["start"]))
            tail = QPointF(tail[0], tail[1])
            dx, dy = projection.offset(*values_of(found["gap"]))
            offset = (dx * projection.scale, dy * projection.scale)
            colour, width, style = self.kind_pen("gap")
            self._draw_arrow(painter, tail, offset, colour, width, style=style)
            a, b = (n.split(",")[0] for n in found["names"])
            size = number(found["gap"]["magnitude"]["value"], 6)
            self._draw_tip_label(painter, tail, offset, f"{b} - {a} = {size} m", colour)
            self._arrows.append(
                (tail, QPointF(tail.x() + offset[0], tail.y() + offset[1]),
                 f"gap {b} - {a} {figure_text(found['gap'], 6)}; size {figure_text(found['gap']['magnitude'], 6)}")
            )  # fmt: skip
        if self.show_relative_velocity:
            place = [s + g for s, g in zip(values_of(found["start"]), values_of(found["gap"]))]
            tail = projection.to_screen(*place)
            tail = QPointF(tail[0], tail[1])
            a, b = (n.split(",")[0] for n in found["names"])
            offset = self._vector_arrow(painter, projection, tail, "relative velocity", "", found["velocity"],
                                        f"v_{b} - v_{a}")  # fmt: skip
            if offset is not None:
                size = number(found["velocity"]["magnitude"]["value"], 6)
                text = f"v_{b} - v_{a} = {size} m/s"
                if found["plain"] is not None:  # the law bent: the plain subtraction beside it
                    text += f" (plain subtraction: {number(found['plain']['magnitude']['value'], 6)} m/s)"
                self._draw_tip_label(painter, tail, offset, text, KINDS["relative velocity"][0])

    def _draw_eccentricity(self, painter, projection, tail, drawn, body, orbit):
        """The eccentricity vector e of the body's orbit, from its primary, drawn as the length
        e p at the view's scale (p = h.h / mu); named with |e| and the energy's verdict; and
        the angular momentum per unit mass h at the body: a dot in a ring along +z (out of the
        page), a cross along -z, with its size (A5.51)."""
        dx, dy = projection.offset(*values_of(drawn))
        offset = (dx * projection.scale, dy * projection.scale)
        colour, width, style = self.kind_pen("eccentricity")
        self._draw_arrow(painter, tail, offset, colour, width, style=style)
        size = number(orbit["e"]["value"], 6)
        text = f"e of {body['name']} = {size}, {orbit['verdict']}"
        self._draw_tip_label(painter, tail, offset, text, colour)
        tip = QPointF(tail.x() + offset[0], tail.y() + offset[1])
        self._arrows.append(
            (tail, tip, f"{body['name']}: eccentricity vector {figure_text(orbit['e_vector'], 6)};"
                        f" |e| {figure_text(orbit['e'], 6)}; energy per kilogram "
                        f"{figure_text(orbit['energy'], 6)}, {orbit['verdict']}")  # fmt: skip
        )
        if "value" not in orbit["h"]:
            return  # in space h is not drawn yet: the plane view draws it along z
        place = projection.to_screen(*values_of(body["x"]))
        ring = 7.0
        painter.setPen(QPen(QColor(colour), 1.6))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QPointF(place[0], place[1]), ring, ring)
        if orbit["h"]["value"] >= 0.0:
            painter.setBrush(QBrush(QColor(colour)))
            painter.drawEllipse(QPointF(place[0], place[1]), 2.0, 2.0)
            painter.setBrush(Qt.BrushStyle.NoBrush)
        else:
            k = ring * 0.7
            painter.drawLine(QPointF(place[0] - k, place[1] - k), QPointF(place[0] + k, place[1] + k))
            painter.drawLine(QPointF(place[0] - k, place[1] + k), QPointF(place[0] + k, place[1] - k))
        self._draw_tip_label(painter, QPointF(place[0], place[1]), (0.0, 14.0),
                             f"h = {figure_text(orbit['h'], 4, terse=True)}", colour)  # fmt: skip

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

    def _shown_forces(self, body_id):
        """A body's force arrows but those the view hides by name (hidden_forces)."""
        return [arrow for arrow in self.force_arrows.get(body_id, [])
                if arrow[1] not in self.hidden_forces]  # fmt: skip

    def _draw_forces(self, painter, projection, body, point):
        """The body's forces from the pixel `point`, on the one newton scale or of one
        length: the net force a wide band of ink beneath, then its weight and the pulls
        on it, a field's forces, then each named force; each but the net force named at
        its tip."""
        arrows = self._shown_forces(body["id"])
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
        """`text` beside the tip of the arrow from `start` along `offset`, to its right (above a
        level arrow), in ink on a translucent patch of the paper (the arrow beside it carries the
        colour), moved down past any label or name already drawn where it would go. Beside the
        tip, no arrow drawn from the same point along the same line (the velocity, the net force)
        runs through it."""
        dx, dy = offset
        length = math.hypot(dx, dy)
        if length < 2.0 or not math.isfinite(length):
            return
        metrics = painter.fontMetrics()
        wide = metrics.horizontalAdvance(text) + 2 * CHIP_PAD[0]
        high = metrics.height() + 2 * CHIP_PAD[1]
        ux, uy = dx / length, dy / length
        px, py = -uy, ux  # the side of the tip: to the right, or above a level arrow
        if px < -1e-9 or (abs(px) <= 1e-9 and py > 0.0):
            px, py = -px, -py
        x = start.x() + dx + 9 * px - wide * (0.5 - 0.5 * px)
        y = start.y() + dy + 9 * py - high * (0.5 - 0.5 * py)
        device = painter.device()  # inside the view, clear of the y numbers at its left edge
        x = max(LEFT_BAND + 4.0, min(x, device.width() - wide - 2.0))
        y = max(2.0, min(y, device.height() - high - 22.0))
        place = QRectF(x, y, wide, high)
        ground = getattr(self, "_ground_band_top", lambda: None)()
        if ground is not None and place.bottom() > ground - 2.0:  # the ground's band is no place for a tag: above its line
            y = ground - 2.0 - high
            place.moveTop(y)
        for shift in (1, -1, 2, -2, 3, -3):  # the nearest free row above or below, kept beside its tip
            if not any(place.intersects(taken) for taken in self._names):
                break
            place.moveTop(y + shift * high)
            if ground is not None and place.bottom() > ground - 2.0:
                place.moveTop(y - abs(shift) * high)
        step = high if ground is None else -high  # a tag over the ground climbs, else it goes down
        while any(place.intersects(taken) for taken in self._names) and place.top() > 0.0 and place.top() < device.height():
            place.translate(0.0, step)
        self._names.append(place)
        edge = QColor(colour)
        edge.setAlpha(150)
        chip(painter, place, text, self.palette().text().color(), edge)

    def _draw_vectors(self, painter, projection, body, point, colour):
        """The body's arrows from the pixel `point`, each as `projection` turns it: its
        forces, when shown and it has a mass, the net force beneath; its acceleration,
        dashed, when chosen; and its velocity over them all. The selected body carries
        its rings. Its place and displacement, when chosen, are drawn beneath them all."""
        self._reserve_velocity(projection, point, body)
        self._draw_places(painter, projection, body)
        self._draw_relative(painter, projection, body)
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
        """The arrow legend's rows: (colour, width, pen style, head, kind, text), one per
        kind of arrow drawn. To scale, each stands for its scale's reference, ARROW
        pixels long; of one length, each gives the range of sizes its shades span."""
        rows = []  # (colour, width, pen style, head, kind, text)
        kinds = []
        if self.show_velocity and (self._speed_reference > 0.0 or self.equal_arrows):
            kinds.append("velocity")
        if self.show_acceleration and (self._acceleration_reference > 0.0 or self.equal_arrows):
            kinds.append("acceleration")
        if self.show_forces and self._force_reference > 0.0:
            drawn = {kind for each in self.force_arrows for kind, _, _ in self._shown_forces(each)}
            kinds += [kind for kind in reversed(FORCE_ORDER) if kind in drawn]
        if self.show_position and self._bodies:
            kinds.append("position")
        if self.show_displacement and self.displacements and self.drawn_in is None:
            kinds.append("displacement")
        if self.show_gap and self.relative and self.drawn_in is None:
            kinds.append("gap")
        if self.show_relative_velocity and self.relative and self.drawn_in is None:
            kinds.append("relative velocity")
        if self.show_orbit and self.orbits and self.drawn_in is None:
            kinds.append("eccentricity")
        references = {"velocity": self._speed_reference,
                      "acceleration": self._acceleration_reference,
                      "force": self._force_reference}  # fmt: skip
        for kind in kinds:
            quantity = QUANTITIES.get(kind)
            colour, width, style = self.kind_pen(kind)
            name = KINDS[kind][3]
            head = 18.0 if kind == "net" else None
            if kind in PLACE_KINDS:
                text = f"{name}: to the scale of the view"
            elif not self.equal_arrows:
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
            rows.append((colour, width, style, head, kind, text))
        return rows

    def _legend_card(self, painter, rows, notes, right, top):
        """The rectangle of the arrows' key: its rows and notes, its right edge at `right`."""
        metrics = painter.fontMetrics()
        sample = EQUAL if self.equal_arrows else ARROW
        line, pad = 20, 10
        widest = max([metrics.horizontalAdvance(row[-1]) + sample + 14 for row in rows]
                     + [metrics.horizontalAdvance(n) for n in notes])  # fmt: skip
        height = line * len(rows) + 17 * len(notes) + 2 * pad - 4
        return QRectF(right - widest - 2 * pad, top + 4, widest + 2 * pad, height)

    def _reserve_legend(self, painter, ink, right, top):
        """Keep the names and labels drawn before the key off the place it will cover."""
        rows = self._legend_rows(ink)
        if rows:
            self._names.append(self._legend_card(painter, rows, [], right, top).adjusted(0, 0, 0, 17))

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
        line, pad = 20, 10
        card = self._legend_card(painter, rows, notes, right, top)
        card_shadow(painter, card)
        painter.setPen(QPen(QColor(theme.LINE), 1.0))
        painter.setBrush(QBrush(theme.colour(theme.PAPER, 245)))
        painter.drawRoundedRect(card, 8, 8)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for index, (colour, width, style, head, kind, text) in enumerate(rows):
            y = card.top() + pad + 6 + line * index
            start = QPointF(card.left() + pad, y)
            if self.equal_arrows and colour.alpha() == 255 and kind not in PLACE_KINDS:
                self._draw_ramp(painter, start, sample, colour, width, style)
            else:
                self._draw_arrow(
                    painter, start, (sample, 0.0), colour, width, style=style, head=min(head or 12.0, 12.0)
                )
            value, _, name = text.partition(": ")
            x = start.x() + sample + 12
            baseline = y + 0.5 * metrics.capHeight()
            if name:
                painter.setPen(QColor(theme.INK))
                painter.drawText(QPointF(x, baseline), value + ":")
                x += metrics.horizontalAdvance(value + ": ")
                painter.setPen(QColor(theme.INK_2))
                painter.drawText(QPointF(x, baseline), name)
            else:
                painter.setPen(QColor(theme.INK))
                painter.drawText(QPointF(x, baseline), text)
        painter.setPen(QColor(theme.INK_2))
        for index, note in enumerate(notes):
            y = card.top() + pad + line * len(rows) + 12 + 17 * index
            painter.drawText(QPointF(card.left() + pad, y), note)
        return card.bottom()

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


def card_shadow(painter, card, radius=8.0):
    """A soft shadow under a card: three widening rounded rectangles of the theme's shadow, faint,
    offset down, so the card lifts off the view."""
    painter.setPen(Qt.PenStyle.NoPen)
    for grow, alpha in ((6.0, 6), (3.5, 10), (1.5, 16)):
        painter.setBrush(QBrush(theme.colour(theme.SHADOW, alpha)))
        painter.drawRoundedRect(card.adjusted(-grow, -grow + 2.5, grow, grow + 2.5),
                                radius + grow, radius + grow)  # fmt: skip
    painter.setBrush(Qt.BrushStyle.NoBrush)
