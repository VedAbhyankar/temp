"""The drawing of a two-dimensional flow (Tier 13a.2): its velocity at each place as an arrow on the grid.

Every number is read from simulation.system_readings.flow; this module draws and computes no physics. An arrow
starts at a place's cell centre and points along the velocity; the longest arrow on the grid fills 0.9 of a cell,
so the arrows are compared by their length within one drawing. The walls of the cavity are the square's edges, the
lid the thick edge at the top. Ink is dark on white.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPen

from viz.chrome.formatting import number

MARGIN = 14
TITLE = 22
FOOTER = 40
ARROW = QColor("#1f5fa8")  # the arrows: a blue on white, as the dye grid's profile
HEAD = 4.5  # pixels: an arrowhead's sides
LONGEST = 0.9  # the longest arrow's length as a fraction of a cell


def _arrow(painter, start, end):
    painter.drawLine(start, end)
    dx, dy = end.x() - start.x(), end.y() - start.y()
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return
    ux, uy = dx / length, dy / length
    wing = QPointF(-uy * 0.45 * HEAD, ux * 0.45 * HEAD)
    base = QPointF(end.x() - ux * HEAD, end.y() - uy * HEAD)
    painter.drawLine(end, QPointF(base.x() + wing.x(), base.y() + wing.y()))
    painter.drawLine(end, QPointF(base.x() - wing.x(), base.y() - wing.y()))


def paint_flow(painter, box, row, ink):
    """Draw one flow in `box`: its title, the grid of arrows, and its divergence."""
    painter.setPen(ink)
    if row["flow"] == "taylor_green":
        label = "Taylor-Green vortex, periodic"
    elif row.get("re") is None:  # a channel driven by a pressure gradient has no lid, and no lid's Reynolds number
        label = f"{str(row['flow']).replace('_', ' ')} flow"
    else:
        label = f"lid-driven cavity, Re = {number(row['re'], 4)}"
    painter.drawText(QRectF(box.left() + 6, box.top() + 2, box.width() - 12, TITLE),
                     Qt.TextFlag.TextWordWrap,
                     f"{row['name']}: {label}, t = {number(row['time'], 4)} s")  # fmt: skip
    side = min(box.width() - 2 * MARGIN, box.height() - TITLE - FOOTER - 16)
    if side < 40.0 or not row["x"]:
        return
    cols = row["nx"]  # the places along the flow: n for a square grid, 2 n for a channel (A13a.3.1)
    cell = min(side / row["n"], (box.width() - 2 * MARGIN) / cols)
    plot = QRectF(box.left() + (box.width() - cell * cols) / 2, box.top() + TITLE + 8, cell * cols, cell * row["n"])
    painter.setPen(QPen(ink, 1))
    painter.drawRect(plot)
    if row["flow"] == "cavity":
        painter.setPen(QPen(ink, 3))
        painter.drawLine(plot.topLeft(), plot.topRight())  # the lid
    n = row["n"]
    peak = max(math.hypot(u, v) for u, v in zip(row["u"], row["v"]))
    scale = LONGEST * cell / peak if peak > 0.0 else 0.0
    painter.setPen(QPen(ARROW, 1.2))
    for k, (u, v) in enumerate(zip(row["u"], row["v"])):
        i, j = divmod(k, n)  # the places are row by row, i then j, as the readings give them
        centre = QPointF(plot.left() + (i + 0.5) * cell, plot.bottom() - (j + 0.5) * cell)
        tip = QPointF(centre.x() + u * scale, centre.y() - v * scale)
        _arrow(painter, centre, tip)
    painter.setPen(ink)
    before = row["predicted_divergence"]
    text = f"largest arrow {number(peak, 3)} m/s; max divergence {number(row['max_divergence'], 3)} 1/s"
    if before is not None:
        text += f"; before projection {number(before, 3)} 1/s"
    if row["flow"] == "cavity":
        text += "; steady" if row["steady"] else "; not yet steady"
    text += f" ({row['estimate']})"
    painter.drawText(QRectF(box.left() + 6, plot.bottom() + 6, box.width() - 12, FOOTER),
                     Qt.TextFlag.TextWordWrap, text)  # fmt: skip
