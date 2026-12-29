"""The plane and the solid view handled by the pointer.

Pressing on a body selects it and dragging it moves it. The selected body carries a ring at
the tip of each arrow that can be set (its velocity, its acceleration when it has no mass, each
named force); dragging a ring sets that vector. Alt-drag from a body draws its velocity. A
right click adds a body there, or sets a body at rest or removes it. The view turns pixels into
the components a person would type, to the decimal place one pixel spans; the window makes the
Scene's own call. A pointer over an arrow names it on a card.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPen
from PySide6.QtWidgets import QMenu

from viz.overlays.body_drawing import BODY
from viz.chrome.formatting import nice_ceiling, typed, values_of
from viz.overlays.vector_arrows import ARROW, KINDS

PICK = 14  # how close a click must be to select a body
HOVER = 5.0  # pixels: how near an arrow the pointer must be for the arrow to be named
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
HINT_FRAMED = (
    "Drawn from a frame: drag a body or a ring as usual, and the scene takes it as the frame "
    "reads it; the frame's rider stays at its origin"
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


class PointerHandling:
    """Selecting, dragging and naming under the pointer; the right-click menu."""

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
        if self.show_velocity and not self._at_origin(body["id"], "velocity"):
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
            if self._at_origin(ring.object_id, ring.role):
                self.object_clicked.emit(ring.object_id)
                return True
            self._begin(ring.object_id, ring.role, ring.name, position, ring.base, ring.values)
            return True
        picked = self._picked(position)
        if picked is None:
            return False
        body = next(b for b in self._bodies if b["id"] == picked)
        base = self._screen_points()[picked]
        self.object_clicked.emit(picked)
        if self._at_origin(picked, "position"):
            return True
        if event.modifiers() & Qt.KeyboardModifier.AltModifier:
            self._begin(picked, "velocity", "", position, base, values_of(body["v"]))
        else:
            self._begin(picked, "position", "", position, base, values_of(body["x"]))
        return True

    def _at_origin(self, object_id, role):
        """Whether `role` of this body is fixed by the frame drawn: its rider stands at the
        origin with no velocity there, whatever the scene does with it (A2.20)."""
        return (
            self.drawn_in is not None
            and object_id == self.drawn_in["origin"]
            and role in ("position", "velocity")
        )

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
        body = self._picked(position)
        if body != getattr(self, "_hover_body", None):  # a crowd's names: the one under the pointer is named
            self._hover_body = body
            self.update()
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
            if self.drawn_in is None:
                found.append((f"Set {name} at rest", lambda: self.rest_requested.emit(picked)))
            elif not self._at_origin(picked, "velocity"):  # A2.20: at rest as the frame reads it
                found.append(
                    (f"Set {name} at rest in this frame", lambda: self.rest_requested.emit(picked))
                )
            found.append((f"Remove {name}", lambda: self.remove_requested.emit(picked)))
        place = [typed(v, 1.0 / projection.scale) for v in self._world_at(projection, position)]
        where = ", ".join(place)
        in_frame = "" if self.drawn_in is None else " of the frame, at rest in the scene"
        found.append(
            (f"Add a body at ({where}) m{in_frame}", lambda: self.add_requested.emit(place, False))
        )
        found.append(
            (f"Add a body with a mass of 1 kg at ({where}) m{in_frame}",
             lambda: self.add_requested.emit(place, True))
        )  # fmt: skip
        return found

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        for text, act in self.context_actions(QPointF(event.pos())):
            menu.addAction(text).triggered.connect(act)
        menu.exec(event.globalPos())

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

    def enterEvent(self, event):
        self._pointer_inside = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._pointer_inside = False
        self._set_hovered(None)
        self._hover_body = None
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
        """How to handle the bodies, at the foot of the view, while the pointer is over it."""
        if not self._bodies or not self._pointer_inside:
            return
        text = HINT_SELECTED if self._selected_body() is not None else HINT
        if self.drawn_in is not None:
            text = HINT_FRAMED
        room = self._drawn_width() - left - 4
        lines = [text]
        if painter.fontMetrics().horizontalAdvance(text) > room:  # two lines, at its semicolons
            parts = text.split("; ")
            half = (len(parts) + 1) // 2
            lines = ["; ".join(parts[:half]) + ";", "; ".join(parts[half:])]
        for row, line in enumerate(lines):
            rect = QRectF(left, self.height() - 18 * (len(lines) - row), room, 16)
            self._backed_text(painter, rect, line, self._quiet(ink, 170))
