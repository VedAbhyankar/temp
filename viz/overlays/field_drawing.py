"""The environment's potential and field drawn in a view, beneath the bodies (A5.12).

The potential phi is a heat map with its equipotentials, the field g arrows of one length
coloured by |g|, each with a colour bar at the foot of the view. The samples are the
simulation's, readings.field_samples over a lattice of nodes SAMPLE_PIXELS apart on the screen,
anchored at the origin and reaching SPARE_NODES beyond each edge, so a short pan needs none read
again. A pointer over a field arrow names g and phi there.
"""

import math

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QBrush, QColor, QPen

from viz.overlays import field_overlay as overlay
from viz.chrome.formatting import number

AXIS_LETTERS = ("x", "y", "z")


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


class FieldDrawing:
    """The potential and the field drawn beneath the bodies, with their colour bars."""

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
