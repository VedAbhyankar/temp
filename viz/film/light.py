"""The layout "light": driven charges and their field across the whole frame, the field the
charges carry and their light told apart by Lienard and Wiechert's two terms
(simulation/film_readings.light_frame).

Brightness is the size of the field, on an eased log scale; colour is the share of it that is
light: blue where the velocity terms' sum is the larger, peach where the acceleration terms'
c B points out of the screen and violet where it points in. The charges glow with their
trails. Drawing only: every number is read from simulation/.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainterPath, QPen, QRadialGradient

from simulation.observables import film_readings
from viz.film import theme
from viz.chrome.formatting import number

VIEW = ((-4.8e-6, -2.7e-6), (9.6e-6, 5.4e-6))  # the plane's rectangle shown: low corner, size, m
CELLS = (480, 270)  # the lattice the field is read on
DECADES = (2.5, 5.5)  # log10 of the field's size in V/m, from the ground to near full brightness
BOUND = (90, 160, 235)  # where the field the charges carry is the larger part
LIGHT_OUT = (240, 160, 110)  # where light is, its c B out of the screen
LIGHT_IN = (185, 125, 235)  # where light is, its c B into the screen
POSITIVE, NEGATIVE = QColor(255, 236, 210), QColor(200, 230, 255)
NOTES = (
    "Brightness is the size of the field, sqrt(E_v^2 + (c B_a)^2), on a log scale from 10^2.5 to "
    "10^5.5 V/m eased so that it never clips; colour is the light's share of it: blue where the "
    "field the charges carry (Lienard and Wiechert's velocity term, falling as 1/R^2) is the "
    "larger, peach or violet where the light (the acceleration term's c B, falling as 1/R, out "
    "of the screen or into it) is. The glow and the darkened edges are a picture.",
    "The field is read on a lattice of 480 by 270 points from float estimates of each "
    "retarded time; the readouts are the paths' own values.",
)


def _field_image(frame):
    columns, rows = frame["cells"]
    image = QImage(columns, rows, QImage.Format.Format_RGB32)
    bound, light = frame["bound_V_m"], frame["light_cB_V_m"]
    lo, hi = DECADES
    for j in range(rows):
        y = rows - 1 - j  # the first row is the lowest
        for i in range(columns):
            index = j * columns + i
            b, cB = bound[index], light[index]
            size2 = b * b + cB * cB
            if size2 <= 0.0:
                image.setPixel(i, y, 0xFF000000)
                continue
            level = min(max((0.5 * math.log10(size2) - lo) / (hi - lo), 0.0), 1.2)
            bright = 0.9 * (1.0 - math.exp(-1.8 * level))  # eased: below 0.9, no clip
            share = cB * cB / size2
            hue = LIGHT_OUT if cB > 0.0 else LIGHT_IN
            rgb = [round(bright * ((1.0 - share) * c0 + share * c1)) for c0, c1 in zip(BOUND, hue)]
            image.setPixel(i, y, QColor(*rgb).rgb())
    return image


def _vignette(painter, width, height):
    """The frame's edges darkened toward its corners."""
    shade = QRadialGradient(QPointF(0.5 * width, 0.5 * height), 0.62 * math.hypot(width, height))
    shade.setColorAt(0.55, QColor(0, 0, 0, 0))
    shade.setColorAt(1.0, QColor(0, 0, 0, 170))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(shade)
    painter.drawRect(QRectF(0.0, 0.0, width, height))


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
    _vignette(painter, width, height)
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
        (BOUND, "mostly the field the charges carry: velocity term, falls as 1/R²"),
        (LIGHT_OUT, "mostly light, c B out of the screen: acceleration term, falls as 1/R"),
        (LIGHT_IN, "mostly light, c B into the screen; brightness: the field's size, log"),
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
