"""The sandbox's icons, painted as shapes so they stay sharp at any scale.

Each icon is drawn on a 20 by 20 grid in one colour: play, pause, step, run (to the stop),
reset, presets, fit, add, chevrons for a section that folds, and a coloured dot for a body (or
a row of dots, one for each body a row names).
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF

from viz.chrome.paper import INK

SIZE = 20  # the grid each icon is drawn on
SCALE = 3  # pixels per unit of the grid: sharp on a display of twice the density


def _triangle(path, left, top, bottom, tip):
    path.addPolygon(QPolygonF([QPointF(left, top), QPointF(tip, 10.0), QPointF(left, bottom)]))
    path.closeSubpath()


def _shape(name):
    """The filled path of an icon, and the stroked path drawn over it."""
    filled, stroked = QPainterPath(), QPainterPath()
    if name == "play":
        _triangle(filled, 5.5, 3.5, 16.5, 16.0)
    elif name == "pause":
        filled.addRoundedRect(QRectF(5.0, 4.0, 3.6, 12.0), 1.0, 1.0)
        filled.addRoundedRect(QRectF(11.4, 4.0, 3.6, 12.0), 1.0, 1.0)
    elif name == "step":
        _triangle(filled, 4.5, 4.5, 15.5, 12.5)
        filled.addRect(QRectF(13.0, 4.5, 2.6, 11.0))
    elif name == "run":
        _triangle(filled, 2.5, 4.5, 15.5, 9.5)
        _triangle(filled, 9.0, 4.5, 15.5, 16.0)
        filled.addRect(QRectF(15.5, 4.5, 2.2, 11.0))
    elif name == "reset":
        stroked.arcMoveTo(QRectF(4.0, 4.0, 12.0, 12.0), 110.0)
        stroked.arcTo(QRectF(4.0, 4.0, 12.0, 12.0), 110.0, 290.0)
        _triangle(filled, 3.0, 2.0, 8.6, 8.6)
    elif name == "presets":
        for x in (3.5, 11.0):
            for y in (3.5, 11.0):
                filled.addRoundedRect(QRectF(x, y, 5.5, 5.5), 1.2, 1.2)
    elif name == "fit":
        for (x, y), (dx, dy) in (((3, 3), (1, 1)), ((17, 3), (-1, 1)), ((3, 17), (1, -1)),
                                 ((17, 17), (-1, -1))):  # fmt: skip
            stroked.moveTo(x + 5 * dx, y)
            stroked.lineTo(x, y)
            stroked.lineTo(x, y + 5 * dy)
    elif name == "add":
        filled.addRoundedRect(QRectF(9.0, 3.5, 2.2, 13.0), 1.0, 1.0)
        filled.addRoundedRect(QRectF(3.5, 9.0, 13.0, 2.2), 1.0, 1.0)
    elif name == "remove":
        filled.addRoundedRect(QRectF(3.5, 9.0, 13.0, 2.2), 1.0, 1.0)
    elif name == "right":
        stroked.moveTo(7.5, 5.0)
        stroked.lineTo(12.5, 10.0)
        stroked.lineTo(7.5, 15.0)
    elif name == "down":
        stroked.moveTo(5.0, 7.5)
        stroked.lineTo(10.0, 12.5)
        stroked.lineTo(15.0, 7.5)
    else:
        raise KeyError(f"no icon named {name!r}")
    return filled, stroked


def icon(name, colour=INK):
    """The icon `name` in `colour`."""
    pixmap = QPixmap(SIZE * SCALE, SIZE * SCALE)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(SCALE, SCALE)
    filled, stroked = _shape(name)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(QColor(colour)))
    painter.drawPath(filled)
    pen = QPen(QColor(colour), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(stroked)
    painter.end()
    return QIcon(pixmap)


def dot(colour, size=12):
    """A body's colour as a round dot with a thin dark rim."""
    return dots([colour], size)


def dots(colours, size=12):
    """Each body's colour as a round dot with a thin dark rim, side by side, overlapping a
    little; an icon as wide as it is tall, so a row of one dot and a row of two line up. A
    disabled control shows the dots in their colours too."""
    colours = list(colours)[:3] or ["#ffffff"]
    pixmap = QPixmap(size * SCALE, size * SCALE)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor(INK), SCALE * 0.8))
    margin = SCALE * 1.5
    across = size * SCALE - 2 * margin  # one dot alone fills the icon
    diameter = across if len(colours) == 1 else across / (1 + 0.6 * (len(colours) - 1))
    top = margin + (across - diameter) / 2
    for index, colour in enumerate(colours):
        painter.setBrush(QBrush(QColor(colour)))
        left = margin + index * 0.6 * diameter
        painter.drawEllipse(QRectF(left, top, diameter, diameter))
    painter.end()
    found = QIcon(pixmap)
    found.addPixmap(pixmap, QIcon.Mode.Disabled)  # a body keeps its colour in a control at rest
    return found
