"""The layout "rings": a cloud of spheres seen edge-on, large, with its thickness drawn as a band
about the mid-plane, and the thickness against time in a small plot beside it
(simulation/film_readings.rings_frame).

Each sphere is drawn at its place with its own radius, coloured by its speed on theme.ramp
(the ratio of the speed to one centimetre per second, a drawing scale). The band is the rms
height above the mid-plane, drawn both ways from it. Drawing only: every number is read from
simulation/.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainterPath, QPen

from simulation import film_readings
from viz.film import theme
from viz.formatting import number

REGIONS = {  # fractions of the frame: x0, y0, x1, y1
    "view": (0.03, 0.14, 0.60, 0.92),
    "plot": (0.66, 0.22, 0.97, 0.70),
    "readouts": (0.66, 0.74, 0.97, 0.90),
    "clock": (0.55, 0.925, 0.985, 0.985),
}
SPEED_UNIT = 0.01  # m/s: the speed whose ratio to it is 1 on the speed ramp (a drawing scale)
VIEW_RADII = 8.0  # the view's width, in the largest sphere's radii
OUTLINE = QColor(92, 98, 112)
BAND = QColor(150, 160, 230, 70)
NOTES = (
    "The cloud is seen edge-on: the horizontal axis is the spheres' x, the vertical their height "
    "above the floor; the view is eight sphere radii across, drawn to scale. Each sphere is "
    "coloured by its speed on the energy ramp, the ratio of its speed to one centimetre per second "
    "(a drawing scale); the glow is a picture.",
    "The band is the rms height above the mid-plane (the mean height of the spheres), drawn both "
    "ways from it: a reading of the spheres' heights, with zero where there is one sphere. The "
    "plot is the same reading at each recorded step.",
    "Energy lost is the kinetic energy of the bodies in a contact before less after it (A7.18), "
    "from the engine's contact records; the impacts' e is read from the law (A7.23).",
)


def _rect(whole, key):
    x0, y0, x1, y1 = REGIONS[key]
    return QRectF(x0 * whole.width(), y0 * whole.height(), (x1 - x0) * whole.width(),
                  (y1 - y0) * whole.height())  # fmt: skip


def _text(painter, rect, text, pixels, colour=theme.DIM, align=Qt.AlignmentFlag.AlignLeft):
    painter.setPen(colour)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setFont(theme.readout_font(pixels))
    painter.drawText(rect, align | Qt.AlignmentFlag.AlignVCenter, text)


def draw(painter, scene, shot, context):
    """One frame of the cloud: the edge-on view with its band, the thickness plot, the readouts."""
    width, height = context["size"]
    whole = QRectF(0.0, 0.0, width, height)
    s = height / 1080.0
    frame = film_readings.rings_frame(scene)
    _view(painter, _rect(whole, "view"), frame, s)
    _plot(painter, _rect(whole, "plot"), frame, s)
    _readouts(painter, _rect(whole, "readouts"), frame, s)
    _text(painter, _rect(whole, "clock"), f"t = {frame['time_s'] * 1e6:.3f} µs", 32 * s,
          theme.DIM, Qt.AlignmentFlag.AlignRight)  # fmt: skip


def _view(painter, box, frame, s):
    bodies = frame["bodies"]
    radius = max(b["radius_m"] for b in bodies)
    side = min(box.width(), box.height())
    span = VIEW_RADII * radius
    x_mid = math.fsum(b["place_m"][0] for b in bodies) / len(bodies)
    x_lo = x_mid - 0.5 * span
    y_lo = -0.5 * radius  # the floor's top lies at zero height, the view starts below it
    scale = side / span
    left, bottom = box.left(), box.bottom()

    def centre(x, y):
        return QPointF(left + (x - x_lo) * scale, bottom - (y - y_lo) * scale)

    painter.setPen(QPen(OUTLINE, 1.5 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(QRectF(left, bottom - side, side, side))
    floor = centre(x_lo, 0.0).y()
    painter.setPen(QPen(theme.DIM, 2.0 * s))
    painter.drawLine(QPointF(left, floor), QPointF(left + side, floor))
    middle = math.fsum(b["place_m"][1] for b in bodies) / len(bodies)
    thick = frame["thickness_m"]
    top, low = centre(x_lo, middle + thick).y(), centre(x_lo, middle - thick).y()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(BAND)
    painter.drawRect(QRectF(left, top, side, max(low - top, 1.0 * s)))
    painter.setPen(QPen(theme.DIM, 1.0 * s, Qt.PenStyle.DashLine))
    painter.drawLine(QPointF(left, centre(x_lo, middle).y()),
                     QPointF(left + side, centre(x_lo, middle).y()))  # fmt: skip
    for b in bodies:
        x, y = b["place_m"][0], b["place_m"][1]
        colour = theme.ramp(b["speed_m_s"] / SPEED_UNIT)
        painter.setPen(Qt.PenStyle.NoPen)
        theme.glow(painter, centre(x, y), b["radius_m"] * scale, colour, 0.8)
    _text(painter, QRectF(left, box.top() - 34 * s, box.width(), 26 * s),
          f"edge-on: {frame['count']} sphere{'s' if frame['count'] != 1 else ''}, "
          f"each {number(radius * 1e3, 3)} mm in radius", 18 * s, theme.INK)  # fmt: skip


def _plot(painter, box, frame, s):
    hist = frame["history"]
    _text(painter, QRectF(box.left(), box.top() - 34 * s, box.width(), 26 * s),
          "thickness against time, linear, from zero", 18 * s, theme.INK)
    painter.setPen(QPen(OUTLINE, 1.0 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(box)
    times, values = hist["time"], hist["thickness_m"]
    if not times:
        return
    t_end = max(times[-1], 1e-30)
    top = max(max(values), 1e-3 * max(b["radius_m"] for b in frame["bodies"]), 1e-30)
    path, started = QPainterPath(), False
    for t, value in zip(times, values):
        point = QPointF(box.left() + box.width() * t / t_end,
                        box.bottom() - box.height() * value / top)
        path.lineTo(point) if started else path.moveTo(point)
        started = True
    painter.setPen(QPen(theme.INK, 2.0 * s))
    painter.drawPath(path)
    _text(painter, QRectF(box.left(), box.bottom() + 4 * s, 300 * s, 20 * s),
          "0 s", 16 * s)
    _text(painter, QRectF(box.right() - 300 * s, box.bottom() + 4 * s, 300 * s, 20 * s),
          f"{number(t_end * 1e6, 4)} µs", 16 * s, theme.DIM, Qt.AlignmentFlag.AlignRight)
    _text(painter, QRectF(box.left(), box.bottom() + 24 * s, 300 * s, 20 * s),
          f"top {number(top * 1e6, 3)} µm", 16 * s, theme.DIM)


def _readouts(painter, box, frame, s):
    lines = [
        f"thickness now: {number(frame['thickness_m'] * 1e6, 3)} µm (rms height above the mid-plane)",
        f"energy lost to {len(frame['impacts'])} contacts so far: {number(frame['lost_J'] * 1e6, 3)} µJ",
    ]
    for k, text in enumerate(lines):
        _text(painter, QRectF(box.left(), box.top() + k * 30 * s, box.width(), 26 * s), text,
              18 * s, theme.INK if k == 0 else theme.DIM)  # fmt: skip
