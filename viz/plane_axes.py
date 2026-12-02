"""The plane's frame: light grid lines, ticks and numbers in SI units on the bottom and left
edges, the axes' titles, and a scale bar.

The grid is a 1-2-5 step apart, the same on both axes, drawn in a faint grey on white. The
numbers of the ticks are in the SI prefix the step calls for (a step of 2000 m is written in
km), the prefix named once in the axis's title, "x (km)", and again on the scale bar, a bar of
one step with its length written beside it. Drawing only: every number is the projection's
(the view's own scale) and the SI prefixes' powers of ten; nothing here is a reading.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPen

from viz.formatting import nice_step, number
from viz.projection import grid_values

LEFT_BAND = 40  # pixels of the left edge the y numbers stand in
BOTTOM_BAND = 20  # pixels of the bottom edge the x numbers stand in
SI_PREFIXES = (
    (1e12, "T"), (1e9, "G"), (1e6, "M"), (1e3, "k"), (1.0, ""), (1e-3, "m"), (1e-6, "µ"),
    (1e-9, "n"), (1e-12, "p"), (1e-15, "f"),
)  # fmt: skip
MINOR = 5  # minor ticks to a major one


def si_prefix(step):
    """(factor, prefix) for a tick step: the largest SI prefix whose factor `step` reaches, so
    the step is written as 1 to 999 of it. A step beyond the table's ends takes the end's."""
    for factor, prefix in SI_PREFIXES:
        if step >= factor * (1.0 - 1e-9):
            return factor, prefix
    return SI_PREFIXES[-1]


def length_text(value, factor, prefix):
    """`value` metres in the unit `prefix` + "m", to six digits."""
    return f"{number(value / factor, 6)} {prefix}m"


class PlaneAxes:
    """The frame of the plane view: grid, ticks, axis titles and scale bar."""

    def _tick_step(self, projection):
        (x_low, x_high), (y_low, y_high) = projection.visible()
        return nice_step(max(x_high - x_low, y_high - y_low), 10)

    def _draw_grid_lines(self, painter, projection, ink, step):
        """The lines of the grid and, at x = 0 and y = 0, the axes a little darker; the
        ground, where there is one, is drawn by the caller in place of y = 0."""
        (x_low, x_high), (y_low, y_high) = projection.visible()
        faint, axis = self._quiet(ink, 16), self._quiet(ink, 80)
        for x in grid_values(x_low, x_high, step):
            px = projection.to_screen(x, 0.0)[0]
            painter.setPen(QPen(axis if x == 0.0 else faint, 1.0))
            painter.drawLine(QPointF(px, 0.0), QPointF(px, self.height()))
        for y in grid_values(y_low, y_high, step):
            py = projection.to_screen(0.0, y)[1]
            if y == 0.0 and self.has_ground:
                continue
            painter.setPen(QPen(axis if y == 0.0 else faint, 1.0))
            painter.drawLine(QPointF(0.0, py), QPointF(self.width(), py))

    def _draw_frame(self, painter, projection, ink, step):
        """The two bands along the bottom and left edges with the ticks and their numbers in
        SI units, and each axis's title; the scale bar over the view's bottom right."""
        (x_low, x_high), (y_low, y_high) = projection.visible()
        factor, prefix = si_prefix(step)
        width, height = self.width(), self.height()
        paper = QColor(self.palette().base().color())
        paper.setAlpha(225)
        hairline = self._quiet(ink, 40)
        painter.fillRect(QRectF(0.0, height - BOTTOM_BAND, width, BOTTOM_BAND), paper)
        painter.fillRect(QRectF(0.0, 0.0, LEFT_BAND, height - BOTTOM_BAND), paper)
        painter.setPen(QPen(hairline, 1.0))
        painter.drawLine(QPointF(0.0, height - BOTTOM_BAND), QPointF(width, height - BOTTOM_BAND))
        painter.drawLine(QPointF(LEFT_BAND, 0.0), QPointF(LEFT_BAND, height - BOTTOM_BAND))
        text, tick = self._quiet(ink, 190), self._quiet(ink, 130)
        metrics = painter.fontMetrics()
        minor = step / MINOR
        for x in grid_values(x_low, x_high, minor):
            px = projection.to_screen(x, 0.0)[0]
            if px < LEFT_BAND:
                continue
            major = abs(x / step - round(x / step)) < 1e-6
            painter.setPen(QPen(tick, 1.0))
            painter.drawLine(
                QPointF(px, height - BOTTOM_BAND), QPointF(px, height - BOTTOM_BAND + (6 if major else 3))
            )
            if major:
                label = number(x / factor, 6)
                wide = metrics.horizontalAdvance(label)
                if px - wide / 2 < LEFT_BAND + 2 or px + wide / 2 > width - 4:
                    continue
                painter.setPen(text)
                painter.drawText(QRectF(px - 40, height - BOTTOM_BAND + 5, 80, 15),
                                 Qt.AlignmentFlag.AlignCenter, label)  # fmt: skip
        for y in grid_values(y_low, y_high, minor):
            py = projection.to_screen(0.0, y)[1]
            if py > height - BOTTOM_BAND or py < 18:
                continue
            major = abs(y / step - round(y / step)) < 1e-6
            painter.setPen(QPen(tick, 1.0))
            painter.drawLine(QPointF(LEFT_BAND, py), QPointF(LEFT_BAND - (6 if major else 3), py))
            if major and py > 30:
                painter.setPen(text)
                painter.drawText(QRectF(2, py - 8, LEFT_BAND - 9, 16),
                                 Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                                 number(y / factor, 6))  # fmt: skip
        painter.setPen(text)
        unit = f"({prefix}m)"
        painter.drawText(QRectF(2, 3, LEFT_BAND - 4, 15),
                         Qt.AlignmentFlag.AlignCenter, f"y {unit}")  # fmt: skip
        painter.drawText(QRectF(width - 74, height - BOTTOM_BAND + 5, 70, 15),
                         Qt.AlignmentFlag.AlignRight, f"x {unit}")  # fmt: skip
        self._draw_scale_bar(painter, projection, ink, step)

    def _draw_scale_bar(self, painter, projection, ink, step):
        """A bar one grid step long over the bottom right of the view, its length beside it."""
        length = step * projection.scale
        if not (4.0 < length < 0.6 * self.width()) or not math.isfinite(length):
            return
        factor, prefix = si_prefix(step)
        label = length_text(step, factor, prefix)
        right, base = self.width() - 16.0, self.height() - BOTTOM_BAND - 14.0
        left = right - length
        pen = QPen(self._quiet(ink, 210), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap)
        painter.setPen(pen)
        painter.drawLine(QPointF(left, base), QPointF(right, base))
        painter.drawLine(QPointF(left, base - 4), QPointF(left, base + 4))
        painter.drawLine(QPointF(right, base - 4), QPointF(right, base + 4))
        wide = painter.fontMetrics().horizontalAdvance(label)
        self._backed_text(
            painter, QRectF(right - length / 2 - wide / 2 - 1, base - 20, wide + 4, 15), label,
            self._quiet(ink, 210),
        )  # fmt: skip
