"""The film theme: one module for the colours, faces, scales and glow every film is drawn with.

Two grounds. The layouts of the physical subjects (heat engine, gas, light, slinky) are dark: brightness and colour that carry a quantity use a log scale whose range is
stated where the quantity is drawn; a sign is shown by a tint. Captions are set in Avenir Next
Light, readouts in Menlo. The glow is a two-scale bloom: the frame, shrunk by 4 and by 16 and
enlarged again, added over itself. A glow, a tint or a trail illustrates; the numbers in a
film are the simulation's readings and are the measurement.

The layouts of a scene (plane, clock) and the title and end cards are drawn on white with dark text, the project's
rule for pictures: PAPER, a Palette, holds their colours; NIGHT holds the dark ones. A layout's ground is LIGHT_LAYOUTS.

Drawing only: this module computes no physics.
"""

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QFont, QImage, QPainter

BACKGROUND = QColor(5, 7, 10)
INK = QColor(234, 236, 240)  # text on the dark ground
DIM = QColor(138, 146, 160)  # axes, ticks, what is not the subject
GRID = QColor(255, 255, 255, 26)
HOT = QColor(255, 146, 66)  # the hot bath, a positive heat flow
COLD = QColor(104, 178, 255)  # the cold bath, a negative heat flow
NEUTRAL = QColor(120, 124, 134)  # an insulating wall
CAPTION_FACE = "Avenir Next"
READOUT_FACE = "Menlo"


class Palette:
    """The colours of one ground: its paper, the ink of text, the dim of axes and secondary words, the grid and the
    rule lines, and the series colours that tell bodies apart."""

    def __init__(self, paper, ink, dim, grid, rule, series, light):
        self.paper, self.ink, self.dim, self.grid, self.rule = paper, ink, dim, grid, rule
        self.series, self.light = series, light


PAPER = Palette(
    QColor(255, 255, 255), QColor(22, 28, 38), QColor(104, 112, 126), QColor(228, 232, 238), QColor(176, 184, 196),
    (QColor(37, 99, 201), QColor(217, 108, 26), QColor(32, 148, 92), QColor(176, 54, 140), QColor(112, 84, 214),
     QColor(0, 142, 160)),
    True)  # fmt: skip
NIGHT = Palette(BACKGROUND, INK, DIM, GRID, QColor(255, 255, 255, 70),
                (HOT, COLD, QColor(150, 220, 140), QColor(230, 130, 200), QColor(240, 220, 110),
                 QColor(170, 150, 250)), False)  # fmt: skip
LIGHT_LAYOUTS = ("plane", "clock")  # the layouts drawn on PAPER; every other layout is drawn on NIGHT


def palette_of(layout):
    """The palette a layout is drawn on."""
    return PAPER if layout in LIGHT_LAYOUTS else NIGHT


def sans(pixels, weight=QFont.Weight.Normal):
    """The sans face of titles, captions and labels: Avenir Next at `pixels` high, in `weight`."""
    font = QFont(CAPTION_FACE)
    font.setPixelSize(max(1, round(pixels)))
    font.setWeight(weight)
    return font

# the energy ramp: log10 of a ratio, and the colour there (cold blue, white, hot amber, red)
_RAMP = (
    (-2.0, (20, 48, 110)),
    (-0.5, (70, 150, 240)),
    (0.0, (235, 245, 255)),
    (0.5, (255, 196, 92)),
    (1.0, (255, 96, 40)),
    (1.5, (255, 40, 30)),
)
RAMP_LOW, RAMP_HIGH = 10.0 ** _RAMP[0][0], 10.0 ** _RAMP[-1][0]  # the ramp's range, as ratios


def ramp(ratio):
    """The colour of a positive ratio on the log scale of the energy ramp; the ends hold."""
    x = math.log10(min(max(ratio, RAMP_LOW), 10.0 ** _RAMP[-1][0]))
    for (x0, c0), (x1, c1) in zip(_RAMP, _RAMP[1:]):
        if x <= x1:
            s = (x - x0) / (x1 - x0)
            return QColor(*(round(a + s * (b - a)) for a, b in zip(c0, c1)))
    return QColor(*_RAMP[-1][1])


def caption_font(pixels):
    """The caption face: Avenir Next, Light, at `pixels` high."""
    font = QFont(CAPTION_FACE)
    font.setPixelSize(round(pixels))
    font.setWeight(QFont.Weight.Light)
    return font


def readout_font(pixels):
    """The readout face: Menlo, at `pixels` high."""
    font = QFont(READOUT_FACE)
    font.setPixelSize(round(pixels))
    return font


def draw_text(painter, rect, text, pixels, colour=DIM, align=Qt.AlignmentFlag.AlignLeft):
    """Paint single-line readout text inside `rect` with no active fill brush."""
    painter.setPen(colour)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setFont(readout_font(pixels))
    painter.drawText(rect, align | Qt.AlignmentFlag.AlignVCenter, text)


def bloom(image, scales=((4, 0.55), (16, 0.45))):
    """Add the glow of `image` onto itself, at each (shrink factor, weight): the frame shrunk
    by the factor, enlarged again and added with its weight. Every shrunk copy is taken before
    any is added, so the glow is the frame's own."""
    width, height = image.width(), image.height()
    shrunk = [
        (image.scaled(width // factor, height // factor, Qt.AspectRatioMode.IgnoreAspectRatio,
                      Qt.TransformationMode.SmoothTransformation), weight)
        for factor, weight in scales
    ]  # fmt: skip
    painter = QPainter(image)
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus)
    for small, weight in shrunk:
        big = small.scaled(width, height, Qt.AspectRatioMode.IgnoreAspectRatio,
                           Qt.TransformationMode.SmoothTransformation)  # fmt: skip
        painter.setOpacity(weight)
        painter.drawImage(QPointF(0.0, 0.0), big)
    painter.end()
    return image


def glow(painter, centre, radius, colour, strength=1.0):
    """A disc of `colour` with a soft halo of its own, drawn at `centre`; the halo is what the
    bloom picks up, so the disc glows. The halo's alpha falls off outward."""
    for k in (3, 2, 1):
        halo = QColor(colour)
        halo.setAlpha(round(255 * strength * 0.12 / k))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)
        painter.drawEllipse(centre, radius * (1.0 + 0.6 * k), radius * (1.0 + 0.6 * k))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(colour))
    painter.drawEllipse(centre, radius, radius)


def halo_bar(painter, rect, colour, strength=1.0):
    """A halo around a bar (a wall, a piston): three wider rectangles of `colour`, fainter
    outward, under the bar, which the caller draws."""
    for k in (3, 2, 1):
        halo = QColor(colour)
        halo.setAlpha(round(255 * strength * 0.10 / k))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)
        grow = 2.5 * k
        painter.drawRect(rect.adjusted(-grow, 0.0, grow, 0.0))


def blank(width, height, palette=NIGHT):
    """A frame of the palette's ground."""
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(palette.paper)
    return image
