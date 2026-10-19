"""The layout "light": driven charges and their field across the whole frame, the field each
charge carries and its light drawn as two layers from Lienard and Wiechert's two terms
(simulation/film_readings.light_frame).

The bound layer is the velocity terms' sum, in a cool blue; the light is c B of the
acceleration terms' sum, amber where it points out of the screen and violet where it points
in. Each layer's brightness is the log of its size between the decades of BOUND_DECADES and
LIGHT_DECADES. The charges glow with their trails. Drawing only: every number is read from
simulation/.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainterPath, QPen

from simulation import film_readings
from viz.film import theme
from viz.formatting import number

VIEW = ((-4.8e-6, -2.7e-6), (9.6e-6, 5.4e-6))  # the plane's rectangle shown: low corner, size, m
CELLS = (240, 135)  # the lattice the field is read on
BOUND_DECADES = (2.0, 5.0)  # log10 of |E| in V/m: black to full blue
LIGHT_DECADES = (2.7, 4.7)  # log10 of |c B| in V/m: black to full amber or violet
BOUND = (60, 120, 255)
LIGHT_OUT = (255, 170, 60)  # c B out of the screen
LIGHT_IN = (190, 80, 255)  # c B into the screen
POSITIVE, NEGATIVE = QColor(255, 236, 210), QColor(200, 230, 255)
NOTES = (
    "Blue is the field each charge carries, Lienard and Wiechert's velocity term (falling as "
    "1/R^2); amber and violet are the light, the acceleration term's c B, out of the screen or "
    "into it (falling as 1/R). The blue's brightness is the log of |E| from 10^2 to 10^5 V/m, "
    "the light's the log of |c B| from 10^2.7 to 10^4.7 V/m to the power 1.5; the glow is a "
    "picture.",
    "The field is read on a lattice of 240 by 135 points from float estimates of each "
    "retarded time; the readouts are the paths' own values.",
)


def _level(value, decades):
    """A field's size as 0 to 1 on the log scale between `decades`."""
    if value <= 0.0:
        return 0.0
    lo, hi = decades
    return min(max((math.log10(value) - lo) / (hi - lo), 0.0), 1.0)


def _field_image(frame):
    columns, rows = frame["cells"]
    image = QImage(columns, rows, QImage.Format.Format_RGB32)
    bound, light = frame["bound_V_m"], frame["light_cB_V_m"]
    for j in range(rows):
        y = rows - 1 - j  # the first row is the lowest
        for i in range(columns):
            index = j * columns + i
            b = 0.9 * _level(bound[index], BOUND_DECADES)
            cB = light[index]
            l = 0.85 * _level(abs(cB), LIGHT_DECADES) ** 1.5
            hue = LIGHT_OUT if cB > 0.0 else LIGHT_IN
            rgb = [min(255, round(b * c0 + l * c1)) for c0, c1 in zip(BOUND, hue)]
            image.setPixel(i, y, QColor(*rgb).rgb())
    return image


def _to_screen(frame, width, height):
    (x0, y0), (w, h) = frame["low"], frame["size"]
    return lambda p: QPointF((p[0] - x0) / w * width, height - (p[1] - y0) / h * height)


def _text(painter, rect, text, pixels, colour, align=Qt.AlignmentFlag.AlignLeft):
    painter.setPen(colour)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setFont(theme.readout_font(pixels))
    painter.drawText(rect, align | Qt.AlignmentFlag.AlignVCenter, text)


def draw(painter, scene, shot, context):
    """One frame: the two layers of the field, the charges with their trails, the readouts."""
    width, height = context["size"]
    s = height / 1080.0
    frame = film_readings.light_frame(scene, *VIEW, CELLS)
    field = _field_image(frame).scaled(width, height, Qt.AspectRatioMode.IgnoreAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)  # fmt: skip
    painter.drawImage(QPointF(0.0, 0.0), field)
    at = _to_screen(frame, width, height)
    for charge in frame["charges"]:
        colour = POSITIVE if charge["charge_C"] > 0.0 else NEGATIVE
        trail = QPainterPath(at(charge["trail_m"][0]))
        for place in charge["trail_m"][1:]:
            trail.lineTo(at(place))
        faded = QColor(colour)
        faded.setAlpha(110)
        painter.setPen(QPen(faded, 2.0 * s))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(trail)
        theme.glow(painter, at(charge["place_m"]), 6.0 * s, colour)
    _legend(painter, width, height, s)
    _readouts(painter, frame, width, height, s)


def _legend(painter, width, height, s):
    left, top = 0.03 * width, height - 104 * s
    for k, (rgb, text) in enumerate((
        (BOUND, "the field each charge carries: velocity term, falls as 1/R²"),
        (LIGHT_OUT, "light, c B out of the screen: acceleration term, falls as 1/R"),
        (LIGHT_IN, "light, c B into the screen"),
    )):  # fmt: skip
        y = top + k * 30 * s
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(*rgb))
        painter.drawRect(QRectF(left, y + 7 * s, 22 * s, 12 * s))
        _text(painter, QRectF(left + 34 * s, y, 900 * s, 26 * s), text, 18 * s, theme.INK)


def _readouts(painter, frame, width, height, s):
    right = width - 0.03 * width
    lines = [f"t = {number(frame['time_s'] * 1e15, 4)} fs"]
    for charge in frame["charges"]:
        sign = "+" if charge["charge_C"] > 0.0 else "−"
        lines.append(f"{charge['name']} ({sign}e): v = {charge['speed_over_c']:.3f} c, "
                     f"γ = {charge['gamma']:.3f}")  # fmt: skip
    top = height - (len(lines) * 30 + 14) * s
    for k, text in enumerate(lines):
        _text(painter, QRectF(right - 900 * s, top + k * 30 * s, 900 * s, 26 * s), text, 18 * s,
              theme.INK if k == 0 else theme.DIM, Qt.AlignmentFlag.AlignRight)
