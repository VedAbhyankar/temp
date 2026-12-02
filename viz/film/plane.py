"""The layout "plane": every body of the scene drawn in the plane of its first two axes (a line scene draws its one axis
upward), each with its trail from the start to the clock, its name and its place, on axes at one scale. The view's
extent is the shot's "extent" ((xmin, xmax), (ymin, ymax)) in metres, which the caller reads from a finished run of the
same scene (tools/world.py render); a shot without one takes the extent of the trails drawn so far.

The trails are the scene's recorded places (simulation/readings.track), the same samples the sandbox draws its path
from. Glow and trail illustrate; the clock is the simulation's reading. Drawing only.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainterPath, QPen

from simulation import readings
from viz.film import theme

REGION = (0.07, 0.14, 0.95, 0.90)  # fractions of the frame: x0, y0, x1, y1
PAD = 0.08  # of the extent, added on each side
NOTES = (
    "The plane layout draws each body as a glowing disc at its recorded place, with its trail from the start. A scene "
    "of one axis draws that axis upward. The axes are drawn to one scale in metres; the view is the extent of the whole "
    "run, padded by 8 per cent, so a body keeps its place in the frame from the first frame to the last.",
)


def _nice_step(span, ticks=5):
    raw = span / ticks
    power = 10.0 ** math.floor(math.log10(raw))
    for factor in (1.0, 2.0, 5.0, 10.0):
        if factor * power >= raw:
            return factor * power
    return 10.0 * power


def _points(track):
    """The trail of a track as (x, y) pairs: a line scene's axis is y, with x at zero."""
    places = track["places"]
    if track["axes"] == 1:
        return [(0.0, v) for v in places[0]]
    return list(zip(places[0], places[1]))


def extent_of(scene, most=1500):
    """The extent ((xmin, xmax), (ymin, ymax)) of every body's trail so far, in metres."""
    xs, ys = [], []
    for obj in scene.objects():
        for x, y in _points(readings.track(scene, obj.id, most)):
            xs.append(x)
            ys.append(y)
    if not xs:
        return (-1.0, 1.0), (-1.0, 1.0)
    return (min(xs), max(xs)), (min(ys), max(ys))


def _view(extent, box):
    """(scale in px per metre, the centre of the extent) with the axes at one scale and the extent padded."""
    (x0, x1), (y0, y1) = extent
    dx, dy = max(x1 - x0, 1e-12), max(y1 - y0, 1e-12)
    if dx < 0.1 * dy:  # a vertical run: give it width to be a line in a frame
        x0, x1, dx = x0 - 0.5 * dy, x1 + 0.5 * dy, dx + dy
    if dy < 0.1 * dx:
        y0, y1, dy = y0 - 0.5 * dx, y1 + 0.5 * dx, dy + dx
    scale = min(box.width() / (dx * (1 + 2 * PAD)), box.height() / (dy * (1 + 2 * PAD)))
    return scale, ((x0 + x1) / 2, (y0 + y1) / 2)


def draw(painter, scene, shot, context):
    """One frame: axes with ticks, each body's trail and disc, the clock."""
    width, height = context["size"]
    s = height / 1080.0
    x0, y0, x1, y1 = REGION
    box = QRectF(x0 * width, y0 * height, (x1 - x0) * width, (y1 - y0) * height)
    extent = shot.get("extent") or extent_of(scene)
    scale, (cx, cy) = _view(extent, box)

    def pixel(x, y):
        return QPointF(box.center().x() + (x - cx) * scale, box.center().y() - (y - cy) * scale)

    _axes(painter, box, pixel, scale, (cx, cy), s)
    for obj in scene.objects():
        points = _points(readings.track(scene, obj.id, 800))
        if not points:
            continue
        colour = QColor(obj.color)
        path = QPainterPath(pixel(*points[0]))
        for point in points[1:]:
            path.lineTo(pixel(*point))
        trail = QColor(colour)
        trail.setAlpha(150)
        painter.setPen(QPen(trail, 2.0 * s))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)
        here = pixel(*points[-1])
        theme.glow(painter, here, 8.0 * s, colour)
        painter.setPen(theme.INK)
        painter.setFont(theme.readout_font(22 * s))
        painter.drawText(QPointF(here.x() + 16 * s, here.y() - 12 * s), obj.name)
    painter.setPen(theme.DIM)
    painter.setFont(theme.readout_font(32 * s))
    painter.drawText(QRectF(0.55 * width, 0.925 * height, 0.43 * width, 0.06 * height),
                     Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, f"t = {scene.time.value:.6g} s")


def _axes(painter, box, pixel, scale, centre, s):
    """The grid lines at round numbers of metres, each labelled, and a line saying what the axes are."""
    painter.setFont(theme.readout_font(20 * s))
    for axis in (0, 1):
        half = (box.width() if axis == 0 else box.height()) / 2 / scale
        low, high = centre[axis] - half, centre[axis] + half
        step = _nice_step(high - low)
        tick = math.ceil(low / step) * step
        while tick <= high:
            here = pixel(tick, 0.0) if axis == 0 else pixel(0.0, tick)
            painter.setPen(QPen(theme.GRID, 1.0))
            if axis == 0:
                painter.drawLine(QPointF(here.x(), box.top()), QPointF(here.x(), box.bottom()))
                painter.setPen(theme.DIM)
                painter.drawText(QPointF(here.x() + 4 * s, box.bottom() - 6 * s), f"{tick:g}")
            else:
                painter.drawLine(QPointF(box.left(), here.y()), QPointF(box.right(), here.y()))
                painter.setPen(theme.DIM)
                painter.drawText(QPointF(box.left() + 6 * s, here.y() - 4 * s), f"{tick:g}")
            tick += step
    painter.setPen(theme.DIM)
    painter.drawText(QPointF(box.left() + 6 * s, box.top() - 8 * s), "x (m) along, y (m) up; one scale on both axes")
