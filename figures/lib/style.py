"""The one place for the figures' sizes, fonts and colours: dark text on white, colour as magnitude.

Every mark in figures/lib/ reads its size and colour here, so a change of style is one edit.
"""

import math
import re

PAPER = "#ffffff"
INK = "#1b1f24"  # text and outlines
INK_2 = "#4a525c"  # secondary text, notes
INK_3 = "#8a929c"  # reference lines, ground, dashed guides
ROCK = "#e3e7ec"  # a body's fill
ROCK_EDGE = "#6f7883"
EXAGGERATED = "#b3261e"  # the exaggeration mark, on the figure beside what it enlarges

# Categorical colours, one per named thing when colour does not carry magnitude.
SERIES = ("#1d5fc8", "#c2185b", "#17734a", "#b06d00", "#6b33a6", "#0d6577")

FONT = "DejaVu Sans Mono, Menlo, Consolas, monospace"
CHAR_WIDTH = 0.61  # a monospace glyph's advance, in units of the font size
LINE_HEIGHT = 1.25  # in units of the font size
ASCENT = 0.80  # the part of the line above the baseline, in units of the font size

TEXT = 12  # labels
SMALL = 10.5  # notes, tick labels
TITLE = 14

STROKE = 1.4
ARROW_WIDTH = 2.4
HEAD_LENGTH = 11.0
HEAD_HALF_WIDTH = 4.5
ORIGIN_DOT = 3.6  # the dot at an arrow's tail: where the vector acts
LABEL_GAP = 6.0  # the least space between a label and what it names

# Colour as magnitude: a sequential ramp, every stop dark enough to read on white.
# Stops from the magma map's middle (low: orange; high: deep violet); the near-white and
# near-black ends are left out so that the smallest and largest values both show on paper.
RAMP = ("#f28b39", "#e0533f", "#b8336a", "#8a2381", "#5c1a8c", "#2e1170")


_SUPERSCRIPT = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
_EXPONENT = re.compile(r"\^(-?\d+)")


def typeset(words):
    """Text as it is set on the page: an exponent written "^2" is drawn as a superscript, "m/s²"."""
    return _EXPONENT.sub(lambda m: m.group(1).translate(_SUPERSCRIPT), words)


def _rgb(hex_colour):
    return tuple(int(hex_colour[k : k + 2], 16) for k in (1, 3, 5))


def ramp(fraction):
    """The magnitude ramp's colour at a fraction in [0, 1] (clamped), linear between stops."""
    f = min(max(fraction, 0.0), 1.0) * (len(RAMP) - 1)
    k = min(int(f), len(RAMP) - 2)
    low, high, t = _rgb(RAMP[k]), _rgb(RAMP[k + 1]), f - k
    return "#" + "".join(f"{round(a + (b - a) * t):02x}" for a, b in zip(low, high))


class Magnitudes:
    """A map from a magnitude to the ramp: linear, or logarithmic where the values span decades.

    low, high: the magnitudes at the ramp's ends, in `unit`; log: True for decades."""

    def __init__(self, low, high, unit, log=False):
        if log and low <= 0.0:
            raise ValueError("a logarithmic magnitude scale needs a low end above zero")
        self.low, self.high, self.unit, self.log = low, high, unit, log

    def fraction(self, magnitude):
        if self.log:
            return math.log10(magnitude / self.low) / math.log10(self.high / self.low)
        return (magnitude - self.low) / (self.high - self.low)

    def colour(self, magnitude):
        return ramp(self.fraction(magnitude))
