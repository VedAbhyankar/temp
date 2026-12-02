"""The layout "plane": a scene's bodies drawn on its axes, with their trails, and their readings beside.

The generic layout of the language's films (a program with no `shot` is shown by one plane shot over the whole run).
On two or more axes the first axis runs across and the second up; on one axis the axis runs up. Each body is a glow at
its place, behind it the trail it has made since the start, beside it its name. The view is the rectangle that holds
every body's whole path (the shot's "bounds", set by the renderer from the run; the paths so far where it is absent),
drawn to one scale on both axes, with ticks in metres. Below the view: the scene's clock and, a line a body, its place
and its speed.

Drawing only: every number is the simulation's reading (scene.reading, scene.trace), in SI units.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPen, QPolygonF

from viz.film import theme

NOTES = (
    "The plane layout draws each body as a glow at its place on the scene's axes, drawn to one scale on both axes "
    "(a scene of one axis has its axis upward), with the trail the body has made behind it. The view holds every "
    "body's whole path; its ticks are in metres.",
    "Below the view stand the scene's clock and, for each body, its place and its speed, as the simulation reads "
    "them at that moment.",
)
COLOURS = (theme.HOT, theme.COLD, QColor(150, 220, 140), QColor(230, 130, 200), QColor(240, 220, 110),
           QColor(170, 150, 250))
TRAIL_POINTS = 500  # the trail's points drawn at most, the last always among them
VIEW = (0.08, 0.17, 0.92, 0.80)  # the view's rectangle as shares of the frame: left, top, right, bottom


def _place(reading):
    """A body's place as plain floats, one per axis."""
    x = reading.x
    return [c.value for c in x.components] if hasattr(x, "components") else [x.value]


def _speed(reading):
    v = reading.v
    parts = [c.value for c in v.components] if hasattr(v, "components") else [v.value]
    return math.sqrt(sum(p * p for p in parts))


def paths(scene):
    """Each body's trail so far: (name, [[axis 0 values], [axis 1 values], ...])."""
    out = []
    for obj in scene.objects():
        trace = scene.trace(obj.id)
        out.append((obj.name, [list(trace.column("x", axis)) for axis in range(scene.axes)]))
    return out


def bounds_of(scene):
    """The whole of every path so far: [(low, high)] per axis, from the traces; None before any sample."""
    box = None
    for _, columns in paths(scene):
        for axis, column in enumerate(columns):
            if not column:
                continue
            if box is None:
                box = [None] * len(columns)
            low, high = min(column), max(column)
            box[axis] = (low, high) if box[axis] is None else (min(box[axis][0], low), max(box[axis][1], high))
    return box


def _nice_step(span, count=6):
    """A step of 1, 2 or 5 times a power of ten giving about `count` ticks over `span`."""
    raw = span / count
    power = 10.0 ** math.floor(math.log10(raw))
    for factor in (1.0, 2.0, 5.0, 10.0):
        if raw <= factor * power:
            return factor * power
    return 10.0 * power


def _ticks(low, high):
    step = _nice_step(high - low)
    first = math.ceil(low / step) * step
    return [first + k * step for k in range(int((high - first) / step) + 1)]


def _label(value):
    return f"{value:.6g}"


def _kept(count):
    stride = max(1, -(-count // TRAIL_POINTS))
    kept = list(range(0, count, stride))
    if kept and kept[-1] != count - 1:
        kept.append(count - 1)
    return kept


def draw(painter, scene, shot, context):
    """One frame: the view with the trails and the bodies, the clock, and each body's place and speed."""
    width, height = context["size"]
    s = height / 1080.0
    box = QRectF(VIEW[0] * width, VIEW[1] * height, (VIEW[2] - VIEW[0]) * width, (VIEW[3] - VIEW[1]) * height)
    axes = scene.axes
    given = shot.get("bounds")
    limits = [tuple(b) for b in given] if given else bounds_of(scene)
    if limits is None:
        limits = [(0.0, 1.0)] * axes
    limits = [(lo, hi) if hi > lo else (lo - 0.5, lo + 0.5) for lo, hi in limits] + [(-0.5, 0.5)] * (2 - len(limits))
    across, up = (0, 1) if axes > 1 else (None, 0)
    (u0, u1) = limits[up]
    pad_u = 0.06 * (u1 - u0)
    u0, u1 = u0 - pad_u, u1 + pad_u
    if across is None:  # one axis: a column in the middle of the view, the axis upward
        scale = box.height() / (u1 - u0)
        left_edge = None
    else:
        (a0, a1) = limits[across]
        pad_a = 0.06 * (a1 - a0)
        a0, a1 = a0 - pad_a, a1 + pad_a
        scale = min(box.width() / (a1 - a0), box.height() / (u1 - u0))  # one scale on both axes
        left_edge = box.left() + 0.5 * (box.width() - scale * (a1 - a0))

    def point(values):
        y = box.bottom() - 0.5 * (box.height() - scale * (u1 - u0)) - (values[up] - u0) * scale
        if across is None:
            return QPointF(box.center().x(), y)
        return QPointF(left_edge + (values[across] - a0) * scale, y)

    painter.setPen(QPen(theme.DIM, 1.5 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(box)
    painter.setFont(theme.readout_font(18 * s))
    for value in _ticks(u0, u1):  # the upward axis
        values = [0.0] * axes
        values[up] = value
        y = point(values).y()
        if box.top() <= y <= box.bottom():
            painter.setPen(QPen(theme.GRID, 1.0 * s))
            painter.drawLine(QPointF(box.left(), y), QPointF(box.right(), y))
            painter.setPen(theme.DIM)
            painter.drawText(QRectF(box.left() - 130 * s, y - 12 * s, 120 * s, 24 * s),
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, _label(value))
    if across is not None:
        for value in _ticks(a0, a1):
            values = [0.0] * axes
            values[across] = value
            x = point(values).x()
            if box.left() <= x <= box.right():
                painter.setPen(QPen(theme.GRID, 1.0 * s))
                painter.drawLine(QPointF(x, box.top()), QPointF(x, box.bottom()))
                painter.setPen(theme.DIM)
                painter.drawText(QRectF(x - 60 * s, box.bottom() + 6 * s, 120 * s, 24 * s),
                                 Qt.AlignmentFlag.AlignCenter, _label(value))
    painter.setPen(theme.DIM)
    painter.drawText(QRectF(box.left(), box.top() - 30 * s, 400 * s, 24 * s), "metres")

    painter.save()
    painter.setClipRect(box)
    lines = []
    for index, (obj, (name, columns)) in enumerate(zip(scene.objects(), paths(scene))):
        colour = COLOURS[index % len(COLOURS)]
        count = len(columns[0]) if columns else 0
        trail = QPolygonF([point([column[i] for column in columns]) for i in _kept(count)])
        painter.setPen(QPen(QColor(colour.red(), colour.green(), colour.blue(), 150), 2.0 * s))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolyline(trail)
        reading = scene.reading(obj.id)
        place = _place(reading)
        centre = point(place)
        theme.glow(painter, centre, 9 * s, colour)
        painter.setPen(colour)
        painter.setFont(theme.readout_font(20 * s))
        painter.drawText(QPointF(centre.x() + 16 * s, centre.y() - 12 * s), name)
        lines.append((colour, f"{name}: x = ({', '.join(f'{p:.6g}' for p in place)}) m, "
                              f"speed {_speed(reading):.6g} m/s" if axes > 1 else
                      f"{name}: x = {place[0]:.6g} m, speed {_speed(reading):.6g} m/s"))
    painter.restore()

    painter.setPen(theme.INK)
    painter.setFont(theme.readout_font(26 * s))
    painter.drawText(QRectF(box.left(), box.bottom() + 40 * s, box.width(), 34 * s),
                     Qt.AlignmentFlag.AlignLeft, f"t = {scene.time.value:.6g} s")
    for k, (colour, text) in enumerate(lines[:6]):
        painter.setPen(colour)
        painter.setFont(theme.readout_font(20 * s))
        painter.drawText(QRectF(box.left(), box.bottom() + 80 * s + k * 28 * s, box.width(), 26 * s),
                         Qt.AlignmentFlag.AlignLeft, text)


def fit(make_scene, film):
    """Set the "bounds" of each plane shot of `film` that has none: one run of a fresh scene to the furthest clock
    the film reaches, and the whole of every path then, so the view holds every body's whole path in every frame."""
    shots = [shot for shot in film["shots"] if shot["layout"] == "plane" and "bounds" not in shot]
    if not shots:
        return
    end = max(shot["clock"][1] for shot in film["shots"])
    scene = make_scene()
    while scene.time.value < end - 1e-15 * max(end, 1e-300) and not scene.stopped:
        scene.step()
    box = bounds_of(scene)
    for shot in shots:
        if box is not None:
            shot["bounds"] = box
