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
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPen

from viz.chrome import theme
from viz.overlays.body_drawing import cased_text
from viz.chrome.formatting import nice_step, number
from viz.overlays.projection import grid_values

LEFT_BAND = 40  # pixels of the left edge the y numbers stand in
BOTTOM_BAND = 20  # pixels of the bottom edge the x numbers stand in
MINOR_FROM = 14.0  # pixels: minor grid lines are drawn once they are this far apart
SI_PREFIXES = (
    (1e12, "T"), (1e9, "G"), (1e6, "M"), (1e3, "k"), (1.0, ""), (1e-3, "m"), (1e-6, "µ"),
    (1e-9, "n"), (1e-12, "p"), (1e-15, "f"),
)  # fmt: skip
MINOR = 5  # minor ticks to a major one


def si_prefix(step):
    """(factor, prefix) for a tick step: the largest SI prefix whose factor `step` reaches, so
    the step is written as 1 to 999 of it. A step beyond the table's ends takes the end's. A step
    from 1 cm to 1 m stays in metres (0.5, 0.05: labels of 3 or 4 digits, not 500 mm and 50 mm)."""
    if 1e-2 * (1.0 - 1e-9) <= step < 1.0 * (1.0 - 1e-9):
        return 1.0, ""
    for factor, prefix in SI_PREFIXES:
        if step >= factor * (1.0 - 1e-9):
            return factor, prefix
    return SI_PREFIXES[-1]


def length_text(value, factor, prefix):
    """`value` metres in the unit `prefix` + "m", to six digits."""
    return f"{number(value / factor, 6)} {prefix}m"


class PlaneAxes:
    """The frame of the plane view: grid, ticks, axis titles and scale bar."""

    _left = LEFT_BAND  # pixels of the left edge the y numbers stand in: LEFT_BAND or what the widest needs

    def _fit_left_band(self, painter, projection, step):
        """Size the left band to its widest y number (LEFT_BAND at least), so a long label
        ("30400") is whole; set before anything is drawn that keeps clear of the band."""
        (_, _), (y_low, y_high) = projection.visible()
        step = self._y_step(projection, step)
        factor, _ = si_prefix(step)
        painter.setFont(theme.font(painter.font(), "tick"))
        metrics = painter.fontMetrics()
        widest = max(
            (metrics.horizontalAdvance(number(y / factor, 6)) for y in grid_values(y_low, y_high, step)),
            default=0,
        )
        painter.setFont(theme.font(painter.font(), "label"))
        self._left = max(LEFT_BAND, widest + 14)

    def _tick_step(self, projection):
        (x_low, x_high), (y_low, y_high) = projection.visible()
        return nice_step(max(x_high - x_low, y_high - y_low), 10)

    @staticmethod
    def _y_step(projection, step):
        """The step of the y axis: the view's own, except where y is drawn taller than x (`scale y K`), when the
        y axis is read on a step of its own, since its span is a K-th of what the x axis shows."""
        if projection.stretch == 1.0:
            return step
        (_, _), (y_low, y_high) = projection.visible()
        return nice_step(y_high - y_low, 10)

    def _draw_grid_lines(self, painter, projection, ink, step):
        """The lines of the grid, major at each step and minor at a fifth of it once those
        are MINOR_FROM pixels apart, and, at x = 0 and y = 0, the axes a little firmer; the
        ground, where there is one, is drawn by the caller in place of y = 0."""
        (x_low, x_high), (y_low, y_high) = projection.visible()
        width, height = self.width(), self.height()
        minor = step / MINOR
        y_step = self._y_step(projection, step)
        y_minor = y_step / MINOR
        if minor * projection.scale >= MINOR_FROM:
            painter.setPen(QPen(QColor(theme.GRID_MINOR), theme.HAIRLINE))
            for x in grid_values(x_low, x_high, minor):
                px = projection.to_screen(x, 0.0)[0]
                painter.drawLine(QPointF(px, 0.0), QPointF(px, height))
        if y_minor * projection.scale * projection.stretch >= MINOR_FROM:
            painter.setPen(QPen(QColor(theme.GRID_MINOR), theme.HAIRLINE))
            for y in grid_values(y_low, y_high, y_minor):
                py = projection.to_screen(0.0, y)[1]
                painter.drawLine(QPointF(0.0, py), QPointF(width, py))
        major = QPen(QColor(theme.GRID_MAJOR), theme.HAIRLINE)
        axis = QPen(QColor(theme.AXIS), theme.AXIS_WIDTH)
        for x in grid_values(x_low, x_high, step):
            px = projection.to_screen(x, 0.0)[0]
            painter.setPen(axis if x == 0.0 else major)
            painter.drawLine(QPointF(px, 0.0), QPointF(px, height))
        for y in grid_values(y_low, y_high, y_step):
            py = projection.to_screen(0.0, y)[1]
            if y == 0.0 and self.has_ground:
                continue
            painter.setPen(axis if y == 0.0 else major)
            painter.drawLine(QPointF(0.0, py), QPointF(width, py))

    def _draw_frame(self, painter, projection, ink, step):
        """The two bands along the bottom and left edges with the ticks and their numbers in
        SI units, and each axis's title; the scale bar over the view's bottom right."""
        (x_low, x_high), (y_low, y_high) = projection.visible()
        factor, prefix = si_prefix(step)
        width, height = self.width(), self.height()
        # The bands fade into the view, so what lies under them shows through, dimmed.
        bottom = QLinearGradient(QPointF(0.0, height), QPointF(0.0, height - BOTTOM_BAND))
        bottom.setColorAt(0.0, theme.colour(theme.PAPER, 245))
        bottom.setColorAt(0.6, theme.colour(theme.PAPER, 215))
        bottom.setColorAt(1.0, theme.colour(theme.PAPER, 150))
        left = QLinearGradient(QPointF(0.0, 0.0), QPointF(self._left, 0.0))
        left.setColorAt(0.0, theme.colour(theme.PAPER, 245))
        left.setColorAt(0.7, theme.colour(theme.PAPER, 215))
        left.setColorAt(1.0, theme.colour(theme.PAPER, 150))
        painter.fillRect(QRectF(0.0, height - BOTTOM_BAND, width, BOTTOM_BAND), QBrush(bottom))
        painter.fillRect(QRectF(0.0, 0.0, self._left, height - BOTTOM_BAND), QBrush(left))
        painter.setPen(QPen(QColor(theme.LINE), 1.0))
        painter.drawLine(QPointF(0.0, height - BOTTOM_BAND), QPointF(width, height - BOTTOM_BAND))
        painter.drawLine(QPointF(self._left, 0.0), QPointF(self._left, height - BOTTOM_BAND))
        text, tick = QColor(theme.INK_2), QColor(theme.INK_3)
        painter.setFont(theme.font(painter.font(), "tick"))
        metrics = painter.fontMetrics()
        minor = step / MINOR
        for x in grid_values(x_low, x_high, minor):
            px = projection.to_screen(x, 0.0)[0]
            if px < self._left:
                continue
            major = abs(x / step - round(x / step)) < 1e-6
            painter.setPen(QPen(tick, 1.0))
            painter.drawLine(
                QPointF(px, height - BOTTOM_BAND), QPointF(px, height - BOTTOM_BAND + (6 if major else 3))
            )
            if major:
                label = number(x / factor, 6)
                wide = metrics.horizontalAdvance(label)
                if px - wide / 2 < self._left + 2 or px + wide / 2 > width - 4:
                    continue
                painter.setPen(text)
                painter.drawText(QRectF(px - 40, height - BOTTOM_BAND + 5, 80, 15),
                                 Qt.AlignmentFlag.AlignCenter, label)  # fmt: skip
        y_step = self._y_step(projection, step)
        y_factor, y_prefix = si_prefix(y_step)
        for y in grid_values(y_low, y_high, y_step / MINOR):
            py = projection.to_screen(0.0, y)[1]
            if py > height - BOTTOM_BAND or py < 18:
                continue
            major = abs(y / y_step - round(y / y_step)) < 1e-6
            painter.setPen(QPen(tick, 1.0))
            painter.drawLine(QPointF(self._left, py), QPointF(self._left - (6 if major else 3), py))
            if major and py > 30:
                painter.setPen(text)
                painter.drawText(QRectF(2, py - 8, self._left - 9, 16),
                                 Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                                 number(y / y_factor, 6))  # fmt: skip
        unit = f"({prefix}m)"
        painter.setPen(QColor(theme.INK))
        if projection.stretch == 1.0:
            painter.drawText(QRectF(3, 3, self._left + 10, 15),
                             Qt.AlignmentFlag.AlignLeft, f"y ({y_prefix}m)")  # fmt: skip
        else:  # the y axis has its own unit and is drawn taller than the x axis: label the stretch
            painter.drawText(QRectF(3, 3, 330, 15), Qt.AlignmentFlag.AlignLeft,
                             f"y ({y_prefix}m), drawn {projection.stretch:g} times taller than x")  # fmt: skip
        painter.fillRect(QRectF(width - 58, height - BOTTOM_BAND + 1, 58, BOTTOM_BAND - 1),
                         theme.colour(theme.PAPER, 245))  # fmt: skip
        painter.drawText(QRectF(width - 74, height - BOTTOM_BAND + 5, 70, 15),
                         Qt.AlignmentFlag.AlignRight, f"x {unit}")  # fmt: skip
        painter.setFont(theme.font(painter.font(), "label"))
        self._draw_scale_bar(painter, projection, ink, step)

    def _draw_scale_bar(self, painter, projection, ink, step):
        """A bar one grid step long over the bottom right of the view, its length beside it."""
        length = step * projection.scale
        if not (4.0 < length < 0.6 * self.width()) or not math.isfinite(length):
            return
        factor, prefix = si_prefix(step)
        label = length_text(step, factor, prefix)
        right, base = self.width() - 18.0, self.height() - BOTTOM_BAND - 16.0
        left = right - length
        painter.setFont(theme.font(painter.font(), "tick"))
        metrics = painter.fontMetrics()
        wide = metrics.horizontalAdvance(label)
        casing = QPen(theme.colour(theme.PAPER, 220), 4.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        pen = QPen(QColor(theme.INK_2), 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap)
        for each in (casing, pen):
            painter.setPen(each)
            painter.drawLine(QPointF(left, base), QPointF(right, base))
            painter.drawLine(QPointF(left, base - 4), QPointF(left, base + 3))
            painter.drawLine(QPointF(right, base - 4), QPointF(right, base + 3))
        cased_text(painter, QPointF(right - length / 2 - wide / 2, base - 6), label, theme.INK)
        painter.setFont(theme.font(painter.font(), "label"))
