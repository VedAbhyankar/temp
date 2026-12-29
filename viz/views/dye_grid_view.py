"""The drawing of a dye grid: its concentration c(x) against x, as the grid holds it at its time,
beside the walkers of the same dye.

Every number is read from simulation.system_readings.dye_grid; this module draws and computes
no physics. The profile is drawn as a line in ink dark on white; the axes are the grid's places
in millimetres and its concentration in kg/m^3.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainterPath, QPen

from viz.chrome.formatting import number

MARGIN = 46
TITLE = 22
FOOTER = 34
PROFILE = QColor("#1f5fa8")  # the line of c(x): a blue on white, the eye's distinct from the walkers' ink


def paint_grid(painter, box, row, ink):
    """Draw one dye grid in `box`: its title, its plot of c(x), and its speed and total dye."""
    painter.setPen(ink)
    painter.drawText(QRectF(box.left() + 6, box.top() + 2, box.width() - 12, 20),
                     Qt.TextFlag.TextWordWrap,
                     f"{row['name']}: a dye grid, c(x) at {number(row['time'])} s")  # fmt: skip
    plot = QRectF(box.left() + MARGIN, box.top() + TITLE + 8, box.width() - MARGIN - 12,
                  box.height() - TITLE - FOOTER - 24)  # fmt: skip
    if plot.height() < 30.0 or plot.width() < 30.0 or not row["x"]:
        return
    painter.setPen(QPen(ink, 1))
    painter.drawRect(plot)
    x0, x1 = row["x"][0], row["x"][-1]
    top = max(max(row["c"]), 1e-300)
    path = QPainterPath()
    for k, (x, c) in enumerate(zip(row["x"], row["c"])):
        at = QPointF(plot.left() + (x - x0) / (x1 - x0) * plot.width(),
                     plot.bottom() - max(c, 0.0) / top * plot.height())  # fmt: skip
        path.moveTo(at) if k == 0 else path.lineTo(at)
    painter.setPen(QPen(PROFILE, 1.6))
    painter.drawPath(path)
    painter.setPen(ink)
    painter.drawText(QPointF(plot.left(), plot.bottom() + 12), f"{number(x0 * 1e3, 3)} mm")
    painter.drawText(QPointF(plot.right() - 60, plot.bottom() + 12), f"{number(x1 * 1e3, 3)} mm")
    painter.drawText(QPointF(plot.left() - MARGIN + 2, plot.top() + 10), number(top, 4))
    painter.drawText(QRectF(box.left() + 6, plot.bottom() + 18, box.width() - 12, FOOTER),
                     Qt.TextFlag.TextWordWrap,
                     f"speed {number(row['speed'], 3)} m/s; total dye {number(row['mass'], 6)} kg/m^2")  # fmt: skip
