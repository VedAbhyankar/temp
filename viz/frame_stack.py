"""The frame stack: a scene of two axes drawn in three, x' and y' across and time up, from the
frame the scene is read in (A2.20, A6.13).

A body's place in the plane at each recorded moment, stacked, is its world line. Read from the
ground, a ball sliding across a merry-go-round runs a straight line and a Foucault pendulum
swings in a plane that stays fixed; read from the ride or from the turning floor, the ball's line
bends into a spiral and the pendulum's plane twists about the time axis as the floor turns
under it. A change of frame is a change of how the stack is cut: at constant velocity a shear,
at constant spin a twist.

What is drawn is what the simulation read: each body's places from the chosen frame
(readings.frame_path, as the plane view draws them), the moments of those samples
(readings.sample_times), where the other frame's axes stood at each (readings.frame_axes), and
the snapshot of the scene as drawn from the frame (readings.drawn_in_frame), whose velocities,
accelerations and frame forces are the arrows. The view computes no motion. The time axis is
drawn at a scale of its own, so many metres of the plane to one second; the ticks name seconds.

Drag to turn, Shift+drag (or the middle button) to pan, wheel to zoom, double-click to fit.
"""

import math

from PySide6.QtCore import QPointF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QHBoxLayout, QToolButton, QWidget

from viz.formatting import nice_step, number
from viz.projection import SolidProjection, fitted_solid, grid_values
from viz.space_view import force_arrows_of
from viz.vector_arrows import VectorArrows

MARGIN = 44  # pixels between a fitted view's content and its edges
TURNED = (28.0, 24.0)  # the view first shown: azimuth and elevation, degrees
VIEWS = (
    ("Turned", TURNED),
    ("Front x–t", (0.0, 0.0)),
    ("Top: the plane", (0.0, 90.0)),
    ("Side y–t", (-90.0, 0.0)),
)
INK, FAINT, GROUND = QColor("#222222"), QColor("#c8c8c8"), QColor("#7a7a7a")
THIS_FRAME, OTHER_FRAME = QColor("#1f5fa8"), QColor("#b03a2e")  # the axes drawn from, the other's
DEGREES_PER_PIXEL = 0.5
RIBBONS = 18  # the other frame's x axis is drawn at about this many moments
ARROW_SHARE = 0.18  # the longest arrow, as a share of the stack's width
LEAST_SPAN = 1e-3  # m: the plane drawn spans at least this much on each axis
ZERO_STEP = 1e-12
AXIS_REACH = 0.3  # the other frame's axes are drawn this share of the stack's width long


class FrameStackView(QWidget):
    """The scene's plane stacked through time. Read-only: it draws what show_state is given."""

    region_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 220)
        self.azimuth, self.elevation = TURNED
        self.show_velocity, self.show_acceleration, self.show_forces = True, False, True
        self._bodies, self._paths, self._axes = [], {}, []
        self._from_frame, self._rider, self._now, self._horizon = False, None, 0.0, 0.0
        self._turning, self._forces = False, {}
        self._grown = None  # [(low, high)] of x, y: only widens while the run goes on
        self._view = None  # the projection once a person zooms or pans; None: fitted
        self._drag = None
        self._time_scale = 1.0  # metres of drawing to one second
        self.buttons = QWidget(self)
        row = QHBoxLayout(self.buttons)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2)
        for text, (azimuth, elevation) in VIEWS:
            button = QToolButton()
            button.setText(text)
            button.setToolTip(f"Azimuth {number(azimuth)}°, elevation {number(elevation)}°")
            button.clicked.connect(lambda _=False, a=azimuth, e=elevation: self.turn_to(a, e))
            row.addWidget(button)
        self.vectors = {}
        for text, name, tip in (
            ("v", "show_velocity", "Velocity arrows, as the frame reads them"),
            ("a", "show_acceleration", "Acceleration arrows, as the frame reads them"),
            ("F", "show_forces", "The frame's forces and the net force the frame counts"),
        ):
            button = QToolButton()
            button.setText(text)
            button.setToolTip(tip)
            button.setCheckable(True)
            button.setChecked(getattr(self, name))
            button.toggled.connect(lambda on, n=name: self._set(n, on))
            row.addWidget(button)
            self.vectors[name] = button
        self.buttons.adjustSize()
        self.buttons.move(8, 8)
        self.setToolTip(
            "Drag to turn, Shift+drag (or the middle button) to pan, wheel to zoom, "
            "double-click to fit"
        )

    # --- what the view is given -----------------------------------------------------------

    def show_state(self, snapshot, stack):
        """Draw the scene as `snapshot` reads it (drawn from the chosen frame while one is),
        with `stack`: {"paths": {id: [(x, y, t)]}, "axes": [(t, (x, y), angle)], "from_frame":
        bool, "horizon": s}, each from the simulation's readings."""
        self._bodies = snapshot["objects"]
        drawn_in = snapshot.get("drawn_in")
        self._rider = None if drawn_in is None else drawn_in["rider"]
        self._turning = bool(drawn_in and drawn_in["turning"])
        self._now = snapshot["time"]["value"]
        self._paths, self._axes = stack["paths"], stack["axes"]
        self._from_frame, self._horizon = stack["from_frame"], stack["horizon"]
        self._forces = {body["id"]: force_arrows_of(body) for body in self._bodies}
        self._grow()
        self.update()

    def reset(self):
        """Forget the extent grown over a run: a new scene sets its own."""
        self._grown, self._view = None, None

    def fit(self):
        """Forget any zoom or pan: show the whole stack again."""
        self._view = None
        self.update()

    def turn_to(self, azimuth, elevation):
        """Turn the view to `azimuth` and `elevation`, in degrees."""
        self.azimuth, self.elevation = azimuth, min(max(elevation, -90.0), 90.0)
        self._view = None if self._view is None else self._moved(self._view)
        self.update()
        self.region_changed.emit()

    def _set(self, name, on):
        setattr(self, name, bool(on))
        self.update()

    def _moved(self, view):
        return SolidProjection(
            self.azimuth, self.elevation, view.scale, view.centre, self.width(), self.height()
        )

    # --- the extent and the projection ----------------------------------------------------

    def _grow(self):
        """The plane's extent, x' and y', over every place drawn so far; it only widens."""
        points = [(x, y) for found in self._paths.values() for x, y, _ in found]
        points += [(0.0, 0.0)] + [tuple(origin) for _, origin, _ in self._axes]
        found = [(min(p[axis] for p in points), max(p[axis] for p in points)) for axis in (0, 1)]
        found = [(low, max(high, low + LEAST_SPAN)) for low, high in found]
        if self._grown is None or self._now <= 0.0:
            self._grown = found
        else:
            self._grown = [(min(a, c), max(b, d)) for (a, b), (c, d) in zip(self._grown, found)]

    def _span(self):
        (x_low, x_high), (y_low, y_high) = self._grown or [(-1.0, 1.0), (-1.0, 1.0)]
        return max(x_high - x_low, y_high - y_low, LEAST_SPAN)

    def _height(self):
        """The time axis's length in metres of drawing: the run, to its stop if one is set."""
        return max(self._horizon, self._now, ZERO_STEP)

    def _world(self, x, y, t):
        """The drawing's point for x', y' and t: x across, time up, y' away from the viewer."""
        return x, t * self._time_scale, -y

    def _projection(self):
        self._time_scale = self._span() / self._height()
        if self._view is not None:
            return self._moved(self._view)
        (x_low, x_high), (y_low, y_high) = self._grown or [(-1.0, 1.0), (-1.0, 1.0)]
        bounds = [(x_low, x_high), (0.0, self._span()), (-y_high, -y_low)]
        return fitted_solid(
            bounds, self.azimuth, self.elevation, self.width(), self.height(), MARGIN
        )

    # --- painting -------------------------------------------------------------------------

    def paintEvent(self, event):  # noqa: N802 (Qt's name)
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("white"))
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self._grown is None:
            painter.setPen(INK)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Nothing to draw yet.")
            return
        view = self._projection()
        self._draw_floor(painter, view)
        self._draw_ribbons(painter, view)
        self._draw_paths(painter, view)
        self._draw_slice(painter, view)
        self._draw_bodies(painter, view)
        self._draw_key(painter)

    def _screen(self, view, x, y, t):
        px, py, _ = view.to_screen(*self._world(x, y, t))
        return QPointF(px, py)

    def _line(self, painter, view, start, end, pen):
        painter.setPen(pen)
        painter.drawLine(self._screen(view, *start), self._screen(view, *end))

    def _text(self, painter, point, text, colour=INK, shift=(4, -4)):
        """`text` beside `point`, kept within the view's edges."""
        wide = painter.fontMetrics().horizontalAdvance(text)
        x = min(max(point.x() + shift[0], 2.0), self.width() - wide - 2.0)
        y = min(max(point.y() + shift[1], 14.0), self.height() - 4.0)
        painter.setPen(colour)
        painter.drawText(QPointF(x, y), text)

    def _draw_floor(self, painter, view):
        """The plane at t = 0 with the axes of the frame drawn from, and the time axis."""
        (x_low, x_high), (y_low, y_high) = self._grown
        step = nice_step(max(x_high - x_low, y_high - y_low), 6)
        painter.setFont(QFont(painter.font().family(), 8))
        grid = QPen(FAINT, 1)
        for x in grid_values(x_low, x_high, step):
            self._line(painter, view, (x, y_low, 0.0), (x, y_high, 0.0), grid)
        for y in grid_values(y_low, y_high, step):
            self._line(painter, view, (x_low, y, 0.0), (x_high, y, 0.0), grid)
        axis = QPen(THIS_FRAME, 1.8)
        names = ("x'", "y'") if self._rider is not None else ("x", "y")
        reach_x, reach_y = max(x_high, step), max(y_high, step)
        self._line(painter, view, (min(x_low, -step), 0.0, 0.0), (reach_x, 0.0, 0.0), axis)
        self._line(painter, view, (0.0, min(y_low, -step), 0.0), (0.0, reach_y, 0.0), axis)
        painter.setFont(QFont(painter.font().family(), 9))
        self._text(painter, self._screen(view, reach_x, 0.0, 0.0), f"{names[0]} (m)", THIS_FRAME)
        self._text(painter, self._screen(view, 0.0, reach_y, 0.0), f"{names[1]} (m)", THIS_FRAME)
        painter.setFont(QFont(painter.font().family(), 8))
        for x in grid_values(x_low, x_high, step):
            if x != 0.0:
                self._text(
                    painter, self._screen(view, x, y_low, 0.0), number(x, 3), GROUND, (-8, 12)
                )
        top = self._height()
        self._line(painter, view, (0.0, 0.0, 0.0), (0.0, 0.0, top), QPen(INK, 1.4))
        tick = nice_step(top, 5)
        for t in grid_values(0.0, top, tick):
            at = self._screen(view, 0.0, 0.0, t)
            painter.setPen(INK)
            painter.drawLine(at, QPointF(at.x() - 4, at.y()))
            self._text(painter, at, number(t, 3), INK, (-34, 4))
        painter.setFont(QFont(painter.font().family(), 9))
        self._text(painter, self._screen(view, 0.0, 0.0, top), "t (s)", INK, (6, -2))

    def _draw_ribbons(self, painter, view):
        """The other frame: its origin's world line, and its x axis at about RIBBONS moments, so
        that the ribbon they sweep shows it sliding or turning against the frame drawn from."""
        if not self._axes:
            return
        reach = AXIS_REACH * self._span()
        pen = QPen(QColor(OTHER_FRAME.red(), OTHER_FRAME.green(), OTHER_FRAME.blue(), 120), 1.0)
        stride = max(1, len(self._axes) // RIBBONS)
        origins = [self._screen(view, o[0], o[1], t) for t, o, _ in self._axes]
        painter.setPen(QPen(OTHER_FRAME, 1.2, Qt.PenStyle.DotLine))
        painter.drawPolyline(QPolygonF(origins))
        for t, origin, angle in self._axes[::stride]:
            tip = (origin[0] + reach * math.cos(angle), origin[1] + reach * math.sin(angle))
            self._line(painter, view, (*origin, t), (*tip, t), pen)

    def _draw_paths(self, painter, view):
        """Each body's world line, and its shadow on the floor: the path the plane view draws."""
        for body in self._bodies:
            found = self._paths.get(body["id"], [])
            if len(found) < 2:
                continue
            colour = QColor(body["color"])
            shadow = QColor(colour)
            shadow.setAlpha(110)
            painter.setPen(QPen(shadow, 1.2, Qt.PenStyle.DotLine))
            painter.drawPolyline(QPolygonF([self._screen(view, x, y, 0.0) for x, y, _ in found]))
            painter.setPen(QPen(colour, 2.0))
            painter.drawPolyline(QPolygonF([self._screen(view, x, y, t) for x, y, t in found]))

    def _draw_slice(self, painter, view):
        """The plane as it stands now: its frame of axes, and the other frame's axes in it."""
        (x_low, x_high), (y_low, y_high) = self._grown
        t = self._now
        corners = [(x_low, y_low), (x_high, y_low), (x_high, y_high), (x_low, y_high)]
        pane = QPolygonF([self._screen(view, x, y, t) for x, y in corners])
        painter.setPen(QPen(GROUND, 1.0))
        painter.setBrush(QColor(60, 90, 140, 16))
        painter.drawPolygon(pane)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if not self._axes:
            return
        _, origin, angle = min(self._axes, key=lambda row: abs(row[0] - t))
        reach = AXIS_REACH * self._span()
        painter.setFont(QFont(painter.font().family(), 9))
        for turn, name in ((0.0, "x"), (0.5 * math.pi, "y")):
            tip = (
                origin[0] + reach * math.cos(angle + turn),
                origin[1] + reach * math.sin(angle + turn),
            )
            self._line(painter, view, (*origin, t), (*tip, t), QPen(OTHER_FRAME, 2.0))
            label = self._other_name(name)
            self._text(painter, self._screen(view, *tip, t), label, OTHER_FRAME)

    def _other_name(self, axis):
        """The name of an axis of the frame not drawn from: the ground's, or the rider's."""
        if self._from_frame:
            return f"{axis} of the scene"
        return f"{axis}' of {self._rider_name()}"

    def _rider_name(self):
        return "the frame" if self._rider is None else self._rider

    def _draw_bodies(self, painter, view):
        """Each body now: its disc in the slice, its name, and its arrows as the frame reads them."""
        painter.setFont(QFont(painter.font().family(), 9))
        arrows = self._arrow_scales()
        for body in self._bodies:
            x, y = (c["value"] for c in body["x"]["components"][:2])
            at = self._screen(view, x, y, self._now)
            colour = QColor(body["color"])
            self._draw_arrows(painter, view, body, (x, y), arrows)
            painter.setPen(QPen(INK, 1.0))
            painter.setBrush(colour)
            painter.drawEllipse(at, 5.0, 5.0)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            self._text(painter, at, body["name"], INK, (8, -6))

    def _arrow_scales(self):
        """Metres of drawing per unit, for velocity, acceleration and force: the greatest of each
        over the bodies drawn as ARROW_SHARE of the stack's width."""
        longest = {"velocity": 0.0, "acceleration": 0.0, "force": 0.0}
        for body in self._bodies:
            longest["velocity"] = max(longest["velocity"], body["v"]["magnitude"]["value"])
            longest["acceleration"] = max(longest["acceleration"], body["a"]["magnitude"]["value"])
            for _, _, figure in self._forces.get(body["id"], []):
                longest["force"] = max(longest["force"], figure["magnitude"]["value"])
        room = ARROW_SHARE * self._span()
        return {k: (room / v if v > 0.0 else 0.0) for k, v in longest.items()}

    def _draw_arrows(self, painter, view, body, at, scales):
        """A body's arrows in the slice of now, from its place: shafts of the metres the scale
        gives, turned and foreshortened as the view turns the slice."""
        wanted = []
        if self.show_velocity:
            wanted.append(("velocity", "v", body["v"]))
        if self.show_acceleration:
            wanted.append(("acceleration", "a", body["a"]))
        if self.show_forces:
            wanted += [(kind, name, figure) for kind, name, figure in self._forces[body["id"]]
                       if kind in ("frame", "net")]  # fmt: skip
        start = self._screen(view, *at, self._now)
        for kind, name, figure in wanted:
            quantity = "force" if kind in ("frame", "net") else kind
            colour, width, style = VectorArrows.kind_pen(kind)
            step = [c["value"] * scales[quantity] for c in figure["components"][:2]]
            end = self._screen(view, at[0] + step[0], at[1] + step[1], self._now)
            offset = (end.x() - start.x(), end.y() - start.y())
            VectorArrows._draw_arrow(painter, start, offset, colour, width, style=style)
            if kind == "frame" and math.hypot(*offset) > 6.0:
                self._text(painter, end, name, colour, (4, 10))

    def _draw_key(self, painter):
        """Which frame is drawn from, and what the arrows stand for."""
        painter.setFont(QFont(painter.font().family(), 9))
        if self._rider is None:
            lines = ["Drawn from the scene's own frame: x, y across, time up."]
        else:
            turn = ", turning with it" if self._turning else ""
            lines = [f"Drawn from the frame riding {self._rider}{turn}: x', y' across, time up."]
        if self._axes:
            lines.append(
                f"Red: the axes of {'the scene' if self._from_frame else self._rider_name()}, "
                "its origin dotted, its x axis swept through time."
            )
        scales = self._arrow_scales()
        if self.show_velocity and scales["velocity"] > 0.0:
            longest = ARROW_SHARE * self._span() / scales["velocity"]
            lines.append(f"The longest velocity arrow stands for {number(longest, 3)} m/s.")
        for index, text in enumerate(lines):
            painter.setPen(INK)
            painter.drawText(QPointF(10, self.height() - 10 - 15 * (len(lines) - 1 - index)), text)

    # --- turning, panning and zooming ------------------------------------------------------

    def mousePressEvent(self, event):  # noqa: N802 (Qt's name)
        pan = (
            event.button() == Qt.MouseButton.MiddleButton
            or event.modifiers() & Qt.KeyboardModifier.ShiftModifier
        )
        self._drag = (event.position(), "pan" if pan else "turn")

    def mouseMoveEvent(self, event):  # noqa: N802
        if self._drag is None:
            return
        last, mode = self._drag
        here = event.position()
        dx, dy = here.x() - last.x(), here.y() - last.y()
        self._drag = (here, mode)
        if mode == "pan":
            self._view = self._projection().panned(dx, dy)
        else:
            self.azimuth += DEGREES_PER_PIXEL * dx
            self.elevation = min(max(self.elevation + DEGREES_PER_PIXEL * dy, -90.0), 90.0)
            if self._view is not None:
                self._view = self._moved(self._view)
        self.update()
        self.region_changed.emit()

    def mouseReleaseEvent(self, event):  # noqa: N802
        self._drag = None

    def mouseDoubleClickEvent(self, event):  # noqa: N802
        self.fit()

    def wheelEvent(self, event):  # noqa: N802
        factor = 1.0015 ** event.angleDelta().y()
        at = event.position()
        self._view = self._projection().zoomed(factor, at.x(), at.y())
        self.update()
        self.region_changed.emit()

    def sizeHint(self):  # noqa: N802
        return QSize(640, 420)

    # --- what the window asks of every view of the scene -------------------------------------

    field_samples = None  # no field is drawn over a stack

    def overlay_shown(self):
        return False

    def dragging(self):
        return self._drag is not None

    def reset_scales(self):
        """Forget the extent grown over a run: a new scene sets its own."""
        self.reset()
