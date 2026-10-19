"""The layout "reversed gas": six copies of one gas, each turned round at its own moment, in a
3 by 2 grid. Every disc is a glowing dot coloured by the radius of its place's range in
diameters: cool white where the range is much smaller than a diameter, amber at a tenth of a
diameter, red at one diameter or more, where the proof is gone (simulation/film_readings.
reversed_gas_frame).

Drawing only: every number is read from simulation/. The ramp and the glow illustrate the
ranges; the counts "proven: K of 100" and the turns are the simulation's readings.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPen

from simulation import film_readings
from viz.film import theme

GRID = [(0.035 + 0.32 * column, 0.14 + 0.40 * row) for row in range(2) for column in range(3)]
PANEL_WIDTH, PANEL_HEIGHT = 0.29, 0.36  # fractions of the frame: a panel's width and height
CLOCK = (0.0, 0.0, 1.0, 0.06)  # the clock's band, fractions of the frame
LABEL = 0.15  # the part of a panel above its box, as a fraction of the panel's height
OUTLINE = QColor(92, 98, 112)
# log10 of the range's radius in diameters, and the colour there: cool white, amber, red
_RAMP = (
    (-6.0, (235, 245, 255)),
    (-1.0, (255, 196, 92)),
    (0.0, (255, 40, 30)),
)
RANGE_LOW = 10.0 ** _RAMP[0][0]
NOTES = (
    "Each disc is a dot coloured by the radius of its place's range in diameters, on a log "
    "scale: cool white at 10^-6 diameter or less (the range is much smaller than a disc), amber "
    "at a tenth of a diameter, red at one diameter or more, where the proof is gone; a disc whose "
    "proof has ended has no range and is red. The glow is a picture.",
    "\"proven: K of 100\" counts the discs whose range is smaller than one diameter; the ranges "
    "are the Tier 0 ranges the engine carries while a place is proven (A12.5), read from the run.",
)


def range_colour(diameters):
    """The colour of a range's radius in diameters on the range ramp; inf and the ends hold."""
    if math.isinf(diameters):
        return QColor(*_RAMP[-1][1])
    x = math.log10(min(max(diameters, RANGE_LOW), 10.0 ** _RAMP[-1][0]))
    for (x0, c0), (x1, c1) in zip(_RAMP, _RAMP[1:]):
        if x <= x1:
            s = (x - x0) / (x1 - x0)
            return QColor(*(round(a + s * (b - a)) for a, b in zip(c0, c1)))
    return QColor(*_RAMP[-1][1])


def _rect(whole, fractions):
    x0, y0, x1, y1 = fractions
    return QRectF(x0 * whole.width(), y0 * whole.height(), (x1 - x0) * whole.width(),
                  (y1 - y0) * whole.height())  # fmt: skip


def _text(painter, rect, text, pixels, colour=theme.DIM, align=Qt.AlignmentFlag.AlignLeft):
    painter.setPen(colour)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setFont(theme.readout_font(pixels))
    painter.drawText(rect, align | Qt.AlignmentFlag.AlignVCenter, text)


def draw(painter, scene, shot, context):
    """One frame of the six gases: the clock, then each gas's label and its box of discs."""
    width, height = context["size"]
    whole = QRectF(0.0, 0.0, width, height)
    s = height / 1080.0
    gases = film_readings.reversed_gas_frame(scene)
    _text(painter, _rect(whole, CLOCK), f"t = {scene.time.value * 1e12:.1f} ps", 0.03 * height,
          theme.DIM, Qt.AlignmentFlag.AlignCenter)  # fmt: skip
    for gas, (x0, y0) in zip(gases, GRID):
        panel = _rect(whole, (x0, y0, x0 + PANEL_WIDTH, y0 + PANEL_HEIGHT))
        _panel(painter, panel, gas, s)


def _panel(painter, panel, gas, s):
    label = QRectF(panel.left(), panel.top(), panel.width(), LABEL * panel.height())
    half = 0.5 * label.height()
    _text(painter, QRectF(label.left(), label.top(), label.width(), half),
          f"turned at {gas['turn_s'] * 1e12:.0f} ps", 26 * s, theme.INK)
    _text(painter, QRectF(label.left(), label.top() + half, label.width(), half),
          f"proven: {gas['proven']} of {gas['count']}", 20 * s, theme.DIM)
    box = QRectF(panel.left(), panel.top() + label.height(), panel.width(),
                 panel.height() - label.height())
    side = min(box.width(), box.height())
    left, top = box.left(), box.top() + 0.5 * (box.height() - side)
    lo, size = gas["low"], gas["size"]
    scale = side / max(size)
    painter.setPen(QPen(OUTLINE, 1.5 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(QRectF(left, top, size[0] * scale, size[1] * scale))
    radius = max(2.0 * s, 0.5 * gas["diameter_m"] * scale)
    order = sorted(range(len(gas["places_m"])), key=lambda i: -gas["range_diameters"][i])
    painter.setPen(Qt.PenStyle.NoPen)
    for i in order:
        x, y = gas["places_m"][i]
        colour = range_colour(gas["range_diameters"][i])
        centre = QPointF(left + (x - lo[0]) * scale, top + (size[1] - (y - lo[1])) * scale)
        theme.glow(painter, centre, radius, colour, 0.8)
