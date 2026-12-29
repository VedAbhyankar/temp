"""The layout "reversed gas": six copies of one gas, each turned round at its own moment, in a
3 by 2 grid. Every disc is a glowing dot coloured by the radius of its place's range in
diameters: cool white where the range is much smaller than a diameter, amber at a tenth of a
diameter, red at one diameter or more, where the proof is gone. A thin dim ring marks each
disc's place at the start, the place it is due back at 2T (simulation/film_readings.
reversed_gas_frame).

Drawing only: every number is read from simulation/. The ramp, the rings and the glow
illustrate; the counts, the turns, the return and the misses are the simulation's readings.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFontMetrics, QPen

from simulation.observables import film_readings
from viz.film import theme

GRID = [(0.035 + 0.32 * column, 0.14 + 0.40 * row) for row in range(2) for column in range(3)]
PANEL_WIDTH, PANEL_HEIGHT = 0.29, 0.36  # fractions of the frame: a panel's width and height
LABEL = 0.22  # the part of a panel above its box, as a fraction of the panel's height
LABEL_SPAN = 1.07  # the labels may run this far past the panel's width, short of the next panel
CLOCK = (0.55, 0.925, 0.985, 0.985)  # the clock's band at the bottom right, fractions of the frame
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
    "A thin ring marks each disc's place at the start. A copy turned at T is due back at 2T: the "
    "line under its label reads \"home at 2T ps\" until then, and the return's figures after it: "
    "the discs proven back, the largest miss from the start in diameters (A12.3).",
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


def _fitted(painter, rect, text, pixels, colour):
    """The text at `pixels`, made smaller until it fits the rectangle's width."""
    width = rect.width()
    while pixels > 10 and QFontMetrics(theme.readout_font(pixels)).horizontalAdvance(text) > width:
        pixels -= 1
    _text(painter, rect, text, pixels, colour)


def _turn_line(gas):
    return f"turned at {gas['turn_s'] * 1e12:.0f} ps"


def _home_line(gas):
    """Where the copy is due back, or what its return gave, once the clock has passed 2T."""
    back = gas["return"]
    if back is None:
        return f"home at {2.0 * gas['turn_s'] * 1e12:.0f} ps"
    return (f"back at {back['return_s'] * 1e12:.0f} ps: {back['held']} proven home; "
            f"largest miss {back['largest_diameters']:.2f} diameters")


def draw(painter, scene, shot, context):
    """One frame of the six gases: each panel's labels and its box of discs, the clock below."""
    width, height = context["size"]
    whole = QRectF(0.0, 0.0, width, height)
    s = height / 1080.0
    gases = film_readings.reversed_gas_frame(scene)
    _text(painter, _rect(whole, CLOCK), f"t = {scene.time.value * 1e12:.1f} ps", 32 * s,
          theme.DIM, Qt.AlignmentFlag.AlignRight)
    for gas, (x0, y0) in zip(gases, GRID):
        panel = _rect(whole, (x0, y0, x0 + PANEL_WIDTH, y0 + PANEL_HEIGHT))
        _panel(painter, panel, gas, s)


def _panel(painter, panel, gas, s):
    band = LABEL * panel.height()
    label = QRectF(panel.left(), panel.top(), LABEL_SPAN * panel.width(), band)
    third = band / 3.0
    _fitted(painter, QRectF(label.left(), label.top(), label.width(), third),
            _turn_line(gas), 26 * s, theme.INK)
    _fitted(painter, QRectF(label.left(), label.top() + third, label.width(), third),
            f"proven: {gas['proven']} of {gas['count']}", 20 * s, theme.DIM)
    _fitted(painter, QRectF(label.left(), label.top() + 2 * third, label.width(), third),
            _home_line(gas), 20 * s, theme.DIM)
    box = QRectF(panel.left(), panel.top() + band, panel.width(), panel.height() - band)
    side = min(box.width(), box.height())
    left, top = box.left(), box.top() + 0.5 * (box.height() - side)
    lo, size = gas["low"], gas["size"]
    scale = side / max(size)
    painter.setPen(QPen(OUTLINE, 1.5 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(QRectF(left, top, size[0] * scale, size[1] * scale))

    def centre(x, y):
        return QPointF(left + (x - lo[0]) * scale, top + (size[1] - (y - lo[1])) * scale)

    radius = max(2.0 * s, 0.5 * gas["diameter_m"] * scale)
    ring = QColor(theme.DIM)
    ring.setAlpha(110)
    painter.setPen(QPen(ring, 1.0 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for x, y in gas["start_places_m"]:
        painter.drawEllipse(centre(x, y), radius, radius)
    painter.setPen(Qt.PenStyle.NoPen)
    order = sorted(range(len(gas["places_m"])), key=lambda i: -gas["range_diameters"][i])
    for i in order:
        x, y = gas["places_m"][i]
        theme.glow(painter, centre(x, y), radius, range_colour(gas["range_diameters"][i]), 0.8)
