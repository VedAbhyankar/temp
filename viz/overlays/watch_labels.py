"""Labels for watched places, laid out so that none is drawn over another.

Drawing only. A watch carries a label ("Ball, plank lifted 1 cubit reaches x = 6.8063 m"); a
scene of many watches (Galileo's folios) has dozens. The labels are merged and placed here:

* watches on one line that read alike ("... reaches y = 0 m" for ten balls) share one chip, the
  bodies told apart by a small square of each one's colour, or, past MOST_KEYS bodies, by their
  number;
* a chip is tried at each of the places its view offers (the `slots`), with the whole label
  first and, where that meets another chip or leaves the view, with the label shortened to what
  is watched ("x = 6.8063 m") and the body's colour as its key;
* a chip that finds no free place is not drawn; the pointer over its line names every watch there
  (`hover_text`).

The places taken are the view's own list of rectangles (`taken`), which the names, arrow labels
and discs drawn later keep off.
"""

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QBrush, QColor, QPen

from viz.overlays.body_drawing import CHIP_PAD, chip

KEY = 7.0  # pixels: a body's colour key, a square
KEY_GAP = 3.0  # pixels between keys, and between the last key and the text
MOST_KEYS = 4  # bodies a chip keys by colour; more are counted
CROWD = 6  # groups of watches in one view beyond which every label is shortened
APART = (-1, -1, 1, 1)  # a chip keeps this much clear of the others, as a margin around it


def short_text(label):
    """What a watch watches, without the body: "x = 6.8063 m" from "Ball reaches x = 6.8063 m";
    a label of another shape (a meeting, a clock) stays whole."""
    head, found, tail = label.partition(" reaches ")
    return tail if found else label


class Chip:
    """One placed label: its rectangle, its text, the colours keying it, and the pixel row or
    column of its line."""

    def __init__(self, place, text, colours):
        self.place, self.text, self.colours = place, text, colours


def groups(watches, line_of, colour_of):
    """The watches merged by (their line, what they read): [(line, short text, [full labels],
    [colours])], in the order each line first appears. `line_of(watch)` is a hashable naming the
    line a watch is on; `colour_of(watch)` its body's colour."""
    found = {}
    for watch in watches:
        short = short_text(watch["label"])
        entry = found.setdefault((line_of(watch), short), ([], []))
        entry[0].append(watch["label"])
        colour = colour_of(watch)
        if colour is not None and colour not in entry[1]:
            entry[1].append(colour)
    return [(line, short, fulls, colours) for (line, short), (fulls, colours) in found.items()]


def width_of(metrics, text, keys):
    """A chip's width: its text, the padding, and `keys` colour squares before the text."""
    row = keys * (KEY + KEY_GAP)
    return metrics.horizontalAdvance(text) + 2 * CHIP_PAD[0] + row


def variants(group, crowded=False):
    """The forms a group of watches is tried in, the fullest first: (text, colours keyed). In a
    crowd (more than CROWD groups in the view) the label is short from the start."""
    line, short, fulls, colours = group
    if len(fulls) == 1:
        found = [] if crowded else [(fulls[0], [])]
        found.append((short, colours[:1]))
        return found
    if len(colours) <= MOST_KEYS:
        return [(short, colours)]
    return [(f"{short}: {len(fulls)} bodies", [])]


def place_groups(painter, grouped, slots, taken, field):
    """Place each group at the first of `slots(line, wide, high)` (rectangles, in the order they
    are preferred) that lies inside `field` and keeps clear of every rectangle in `taken`, trying
    its variants fullest first. Each placed chip's rectangle is added to `taken`. Returns
    [Chip] for the groups that found a place."""
    metrics = painter.fontMetrics()
    high = metrics.height() + 2 * CHIP_PAD[1]
    placed = []
    for group in grouped:
        found = None
        for text, colours in variants(group, len(grouped) > CROWD):
            wide = width_of(metrics, text, len(colours))
            for place in slots(group[0], wide, high):
                if field.contains(place) and not any(
                    place.adjusted(*APART).intersects(other) for other in taken
                ):
                    found = Chip(place, text, colours)
                    break
            if found is not None:
                break
        if found is not None:
            taken.append(found.place)
            placed.append(found)
    return placed


def draw_chip(painter, found, ink, edge=None):
    """A placed chip: its colour keys, then its text, on a patch of paper."""
    place = found.place
    keys = len(found.colours)
    pad = CHIP_PAD[0] + keys * (KEY + KEY_GAP)
    chip(painter, QRectF(place), "", ink, edge)
    for number, colour in enumerate(found.colours):
        left = place.left() + CHIP_PAD[0] + number * (KEY + KEY_GAP)
        painter.setBrush(QBrush(QColor(colour)))
        painter.setPen(QPen(QColor(colour).darker(150), 1.0))
        painter.drawRect(QRectF(left, place.center().y() - KEY / 2, KEY, KEY))
    painter.setBrush(QBrush())
    painter.setPen(QColor(ink))
    metrics = painter.fontMetrics()
    painter.drawText(
        QPointF(place.left() + pad, place.top() + CHIP_PAD[1] + metrics.ascent()), found.text
    )


def hover_text(fulls):
    """The tip over a watched line: every watch on it, one to a line."""
    return "\n".join(fulls)
