"""The graphs: position, velocity and acceleration against time, one plot above
the next on a shared time axis. Each body's recorded run is a solid line in its
colour, with a faint band for its error range; the calculator's curve for it
is dashed. An event's proven window is shaded, its moment noticed is marked,
and the calculator's moment is a diamond. With slopes shown, the selected body
gets a tangent at the present moment: on x(t) its slope is the velocity, on
v(t) the acceleration, the derivative read off the graph. Runs from the
Compare panel are drawn over the position plot, dashed and labelled. In a
scene of two or three axes the plots show one component at a time, the one
chosen above them: y(t), v_y(t) and a_y(t), say, each with its own range.

Every value drawn is one the simulation recorded or computed; this file only
chooses which samples to draw and where."""

import math
from bisect import bisect_left

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from viz.chrome.formatting import nice_ceiling, number, ticks

LEFT, RIGHT, TOP, BOTTOM, GAP = 64, 16, 8, 26, 14  # pixels
LEGEND = 18  # pixels: the row above the plots that names each body by its colour
MOST_POINTS = 1500  # the most samples drawn per curve; longer runs are thinned evenly
PLOTS = (("x", "x (m)"), ("v", "v (m/s)"), ("a", "a (m/s²)"))
COMPARISON_DASHES = (Qt.PenStyle.DashLine, Qt.PenStyle.DashDotLine, Qt.PenStyle.DotLine)


def thinned(count):
    """Indices to draw from a curve of `count` samples: every one, or an even
    selection, always keeping the last."""
    if count <= MOST_POINTS:
        return range(count)
    stride = math.ceil(count / MOST_POINTS)
    found = list(range(0, count, stride))
    if found[-1] != count - 1:
        found.append(count - 1)
    return found


class GraphView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 300)
        self.setMouseTracking(True)
        self.show_calculator = True
        self.show_ranges = True
        self.show_slopes = True
        self._traces = {}
        self._calculator = {}
        self._events = []
        self._comparisons = []
        self._now = 0.0
        self._horizon = 1.0
        self._selected = None
        self._hover = None
        self._foot = 0.0
        self._symbols = ("x", "v", "a")
        self._titles = [title for _, title in PLOTS]

    def set_component(self, name=None):
        """Which component the plots show: None on a line, x, v and a; in two or
        three axes an axis's name, "y" giving y(t), v_y(t) and a_y(t)."""
        if name is None:
            self._symbols = ("x", "v", "a")
            self._titles = [title for _, title in PLOTS]
        else:
            self._symbols = (name, f"v_{name}", f"a_{name}")
            self._titles = [f"{name} (m)", f"v_{name} (m/s)", f"a_{name} (m/s²)"]
        self.update()

    def show_state(self, traces, calculator, events, now, horizon, selected=None, comparisons=()):
        """traces: {id: {"name", "color", "time", "x", "x_radius", "v",
        "v_radius", "a"}}; calculator: {id: [(t, x, v), ...]}; events: the
        simulation's event rows; now and horizon in seconds; comparisons:
        [{"label", "curves": {id: (times, xs)}}]."""
        self._traces, self._calculator, self._events = traces, calculator, events
        self._now, self._selected, self._comparisons = now, selected, list(comparisons)
        # The run's expected length with a margin; past it, the axis grows in 1-2-5 steps.
        self._horizon = 1.04 * horizon if now <= horizon else nice_ceiling(1.25 * now)
        self.update()

    # --- geometry ---------------------------------------------------------------------

    def _plot_rects(self):
        height = (self.height() - TOP - LEGEND - BOTTOM - GAP * 2) / 3.0
        width = self.width() - LEFT - RIGHT
        top = TOP + LEGEND
        return [QRectF(LEFT, top + k * (height + GAP), width, height) for k in range(3)]

    def _value_range(self, name):
        values = []
        for trace in self._traces.values():
            series, radii = trace[name], trace.get(f"{name}_radius")
            for i in thinned(len(series)):
                if radii is not None and self.show_ranges:
                    values += [series[i] - radii[i], series[i] + radii[i]]
                else:
                    values.append(series[i])
        if name != "a" and self.show_calculator:
            column = 1 if name == "x" else 2
            for samples in self._calculator.values():
                values += [sample[column] for sample in samples]
        if name == "x":
            for comparison in self._comparisons:
                for _, xs in comparison["curves"].values():
                    values += [xs[i] for i in thinned(len(xs))]
        if not values:
            return -1.0, 1.0
        low, high = min(values), max(values)
        if high - low < 1e-9:
            low, high = low - 1.0, high + 1.0
        pad = 0.06 * (high - low)
        return low - pad, high + pad

    @staticmethod
    def _mapper(rect, horizon, low, high):
        def point(t, value):
            return QPointF(
                rect.left() + rect.width() * t / (horizon or 1.0),  # a run not begun has no horizon yet
                rect.bottom() - rect.height() * (value - low) / (high - low),
            )

        return point

    # --- drawing ----------------------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = self.palette()
        painter.fillRect(self.rect(), palette.base())
        ink = palette.text().color()
        top = TOP + LEGEND
        area = QRectF(LEFT, top, self.width() - LEFT - RIGHT, self.height() - top - BOTTOM)
        self.paint_plots(painter, area, ("x", "v", "a"), ink)
        self._draw_legend(painter, ink)
        self._draw_hover(painter, ink)
        painter.end()

    def paint_plots(self, painter, area, names, ink):
        """The plots named in `names` ("x", "v", "a"), one above the next in `area`, on the shared
        time axis; the time numbers stand under the lowest. The track draws its own x(t) and v(t)
        above its line this way."""
        quiet = QColor(ink)
        quiet.setAlpha(70)
        count = len(names)
        height = (area.height() - GAP * (count - 1)) / count
        self._foot = area.bottom()
        titles = dict(zip(("x", "v", "a"), self._titles))
        for k, name in enumerate(names):
            rect = QRectF(area.left(), area.top() + k * (height + GAP), area.width(), height)
            low, high = self._value_range(name)
            point = self._mapper(rect, self._horizon, low, high)
            self._draw_frame(painter, rect, titles[name], low, high, ink, quiet)
            painter.save()
            painter.setClipRect(rect.adjusted(-1, -1, 1, 1))
            self._draw_events(painter, rect, point, name)
            if name == "x":
                self._draw_comparisons(painter, point, ink)
            for object_id, trace in self._traces.items():
                self._draw_trace(painter, point, trace, name, object_id == self._selected)
                if name != "a" and self.show_calculator:
                    self._draw_calculator(painter, point, object_id, name, trace["color"])
            self._draw_slope(painter, rect, point, name)
            painter.setPen(QPen(ink, 1.0, Qt.PenStyle.DotLine))
            painter.drawLine(point(self._now, low), point(self._now, high))
            painter.restore()

    def speed_changes(self):
        """Whether any body's velocity differs along the run: the track draws v(t) only then."""
        for trace in self._traces.values():
            v = trace["v"]
            if len(v) and max(v) - min(v) > 1e-9 * (1.0 + max(abs(max(v)), abs(min(v)))):
                return True
        return False

    def _draw_frame(self, painter, rect, title, low, high, ink, quiet):
        painter.setPen(QPen(quiet, 1.0))
        point = self._mapper(rect, self._horizon, low, high)
        for value in ticks(low, high, 4):
            y = point(0.0, value).y()
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            painter.setPen(ink)
            painter.drawText(
                QRectF(rect.left() - LEFT, y - 8, LEFT - 6, 16), Qt.AlignmentFlag.AlignRight, number(value, 5)
            )
            painter.setPen(QPen(quiet, 1.0))
        for t in ticks(0.0, self._horizon, 8):
            x = point(t, low).x()
            painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.bottom()))
            if rect.bottom() > self._foot - 2:
                painter.setPen(ink)
                painter.drawText(
                    QRectF(x - 30, rect.bottom() + 4, 60, 16),
                    Qt.AlignmentFlag.AlignCenter,
                    f"{number(t, 5)} s",
                )
                painter.setPen(QPen(quiet, 1.0))
        painter.setPen(QPen(ink, 1.0))
        painter.drawRect(rect)
        painter.drawText(
            QRectF(rect.left() + 6, rect.top() + 2, 200, 16), Qt.AlignmentFlag.AlignLeft, title
        )

    def _draw_trace(self, painter, point, trace, name, selected):
        series, times = trace[name], trace["time"]
        if not len(series):
            return
        indices = thinned(len(series))
        color = QColor(trace["color"])
        radii = trace.get(f"{name}_radius")
        if radii is not None and self.show_ranges:
            upper = [point(times[i], series[i] + radii[i]) for i in indices]
            lower = [point(times[i], series[i] - radii[i]) for i in reversed(indices)]
            if any(abs(u.y() - l.y()) >= 1.0 for u, l in zip(upper, reversed(lower))):
                band = QColor(color)
                band.setAlpha(55)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QBrush(band))
                painter.drawPolygon(QPolygonF(upper + lower))
        path = QPainterPath(point(times[indices[0]], series[indices[0]]))
        for i in indices[1:]:
            path.lineTo(point(times[i], series[i]))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(color, 2.6 if selected else 1.6))
        painter.drawPath(path)

    def _draw_calculator(self, painter, point, object_id, name, color):
        samples = self._calculator.get(object_id, [])
        if len(samples) < 2:
            return
        column = 1 if name == "x" else 2
        path = QPainterPath(point(samples[0][0], samples[0][column]))
        for sample in samples[1:]:
            path.lineTo(point(sample[0], sample[column]))
        pen = QPen(QColor(color).darker(150), 1.2, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

    def _draw_events(self, painter, rect, point, name):
        for event in self._events:
            color = QColor(self._traces.get(event["bodies"][0]["id"], {}).get("color", "#888888"))
            window = event["window"]
            if window is not None:
                shade = QColor(color)
                shade.setAlpha(45)
                left = point(window["value"] - window["radius"], 0.0).x()
                right = point(window["value"] + window["radius"], 0.0).x()
                painter.fillRect(
                    QRectF(left, rect.top(), max(right - left, 2.0), rect.height()), shade
                )
            noticed = point(event["noticed"]["value"], 0.0).x()
            painter.setPen(QPen(color, 1.0, Qt.PenStyle.DashLine))
            painter.drawLine(QPointF(noticed, rect.top()), QPointF(noticed, rect.bottom()))
            calculator = event["calculator"]
            if calculator is not None and name == "x":
                at = point(calculator["value"], 0.0).x()
                diamond = QPolygonF(
                    [QPointF(at, rect.top() + 2), QPointF(at + 5, rect.top() + 7),
                     QPointF(at, rect.top() + 12), QPointF(at - 5, rect.top() + 7)]
                )  # fmt: skip
                painter.setPen(QPen(color.darker(160), 1.0))
                painter.setBrush(QBrush(color))
                painter.drawPolygon(diamond)

    def _draw_comparisons(self, painter, point, ink):
        for index, comparison in enumerate(self._comparisons):
            dash = COMPARISON_DASHES[index % len(COMPARISON_DASHES)]
            for object_id, (times, xs) in comparison["curves"].items():
                color = QColor(self._traces.get(object_id, {}).get("color", ink.name())).darker(130)
                indices = thinned(len(xs))
                if not indices:
                    continue
                path = QPainterPath(point(times[indices[0]], xs[indices[0]]))
                for i in indices[1:]:
                    path.lineTo(point(times[i], xs[i]))
                painter.setPen(QPen(color, 1.2, dash))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawPath(path)
                end = point(times[indices[-1]], xs[indices[-1]])
                painter.setPen(color)
                painter.drawText(end + QPointF(4, -4), comparison["label"])

    def _draw_slope(self, painter, rect, point, name):
        if not (self.show_slopes and self._selected in self._traces and name in ("x", "v")):
            return
        trace = self._traces[self._selected]
        if not len(trace["time"]):
            return
        t, value = trace["time"][-1], trace[name][-1]
        slope = trace["v" if name == "x" else "a"][-1]
        half = 0.08 * self._horizon
        painter.setPen(QPen(QColor(trace["color"]).darker(170), 1.4))
        painter.drawLine(
            point(t - half, value - slope * half), point(t + half, value + slope * half)
        )
        label = "slope = v" if name == "x" else "slope = a"
        painter.drawText(point(t + half, value + slope * half) + QPointF(4, 0), label)

    def _draw_legend(self, painter, ink):
        """Each body's colour and name, and the calculator's dash, in the row above the plots,
        at its right."""
        metrics = painter.fontMetrics()
        names = [trace["name"] for trace in self._traces.values()]
        if self.show_calculator and self._traces:
            names.append("calculator")
        width = sum(30 + metrics.horizontalAdvance(name) for name in names) - 8
        x = max(LEFT, self.width() - RIGHT - width)
        middle, base = TOP + 5, TOP + 9
        for trace in self._traces.values():
            painter.setPen(QPen(QColor(trace["color"]), 3.0))
            painter.drawLine(QPointF(x, middle), QPointF(x + 18, middle))
            painter.setPen(ink)
            painter.drawText(QPointF(x + 22, base), trace["name"])
            x += 30 + metrics.horizontalAdvance(trace["name"])
        if self.show_calculator and self._traces:
            painter.setPen(QPen(ink, 1.2, Qt.PenStyle.DashLine))
            painter.drawLine(QPointF(x, middle), QPointF(x + 18, middle))
            painter.drawText(QPointF(x + 22, base), "calculator")

    # --- hover readout ----------------------------------------------------------------

    def mouseMoveEvent(self, event):
        self._hover = event.position()
        self.update()

    def leaveEvent(self, event):
        self._hover = None
        self.update()

    def hover_text(self, position):
        """What the graph reads at a point: the time, and the selected body's
        recorded values at the nearest sample."""
        rect = self._plot_rects()[0]
        if not (rect.left() <= position.x() <= rect.right()) or self._selected not in self._traces:
            return ""
        t = (position.x() - rect.left()) / rect.width() * self._horizon
        trace = self._traces[self._selected]
        times = trace["time"]
        if not len(times):
            return ""
        i = min(bisect_left(times, t), len(times) - 1)
        x, v, a = self._symbols
        return (
            f"{trace['name']} at t = {number(times[i], 6)} s: {x} = {number(trace['x'][i], 6)} m, "
            f"{v} = {number(trace['v'][i], 6)} m/s, {a} = {number(trace['a'][i], 6)} m/s²"
        )

    def _draw_hover(self, painter, ink):
        if self._hover is None:
            return
        text = self.hover_text(self._hover)
        if text:
            painter.setPen(ink)
            painter.drawText(
                QRectF(LEFT, self.height() - 18, self.width() - LEFT, 16),
                Qt.AlignmentFlag.AlignLeft,
                text,
            )
