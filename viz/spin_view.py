"""The drawings of the spin systems (Tier 14c): a beam's two spots, and a Bell run's four
correlations with S set against its bounds.

Every number is read from simulation.system_readings (spin_beam_row, spin_pair_row); this module
draws and computes no physics. The beam's spots are bars filling as atoms arrive, each with its
binomial sigma as an error bar; a pair run's correlations are bars from zero on the scale -1 to 1,
each with its sigma, and S is a bar on a scale from 0 to 3 with the local bound 2 and the quantum
bound 2 root 2 drawn across it. Ink is dark on white; the up spot and the singlet are blue, the
down spot and the local model orange.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPen

from viz.formatting import number

MARGIN = 58
TITLE = 34
VALUES = 170  # the right-hand column of a pair run's numbers
FOOTER = 34
BLUE = QColor("#1f5fa8")
ORANGE = QColor("#c8642b")
RULE = QColor("#7a7a7a")  # the zero line and the bounds' guides: grey on white
S_SCALE = 3.0  # S is drawn on the scale 0 to 3


def _plot(box):
    return QRectF(box.left() + MARGIN, box.top() + TITLE + 8, box.width() - MARGIN - 12,
                  box.height() - TITLE - FOOTER - 24)  # fmt: skip


def _title(painter, box, text, ink):
    painter.setPen(ink)
    painter.drawText(QRectF(box.left() + 6, box.top() + 2, box.width() - 12, TITLE + 14),
                     Qt.TextFlag.TextWordWrap, text)


def _footer(painter, box, text, ink):
    painter.setPen(ink)
    painter.drawText(QRectF(box.left() + 6, box.bottom() - FOOTER, box.width() - 12, FOOTER),
                     Qt.TextFlag.TextWordWrap, text)


def _error_bar(painter, x, y_centre, y_sigma, colour):
    """A vertical bar of half-length `y_sigma` at x, centred on y_centre, both in pixels."""
    painter.setPen(QPen(colour, 1.2))
    painter.drawLine(QPointF(x, y_centre - y_sigma), QPointF(x, y_centre + y_sigma))
    for y in (y_centre - y_sigma, y_centre + y_sigma):
        painter.drawLine(QPointF(x - 4, y), QPointF(x + 4, y))


def paint_beam(painter, box, row, ink):
    """A beam's two spots: each bar the count of its spot against the beam's whole number of atoms,
    its binomial sigma as an error bar, and the counts written beneath."""
    atoms, total = row["atoms"], row["n_atoms"]
    _title(painter, box,
           f"{row['name']}: a beam of {total} atoms, the magnet {number(row['axis degrees'], 4)}"
           f" degrees from z, at t = {number(row['time'], 4)} s", ink)  # fmt: skip
    plot = _plot(box)
    if plot.height() < 30.0 or plot.width() < 60.0:
        return
    painter.setPen(QPen(ink, 1))
    painter.drawRect(plot)
    painter.drawText(QPointF(plot.left() - MARGIN + 4, plot.top() + 10), str(total))
    painter.drawText(QPointF(plot.left() - MARGIN + 4, plot.bottom()), "0")
    if atoms == 0:
        painter.setPen(ink)
        painter.drawText(plot, Qt.AlignmentFlag.AlignCenter, "No atoms yet")
    spot_width = plot.width() / 4.0
    for k, (spot, colour) in enumerate(zip(row["spots"], (BLUE, ORANGE))):
        x = plot.left() + spot_width * (1.0 + 2.0 * k)
        height = spot["count"] / total * plot.height()
        bar = QRectF(x - spot_width / 2.0, plot.bottom() - height, spot_width, height)
        painter.fillRect(bar, colour)
        sigma = spot["sigma"] / total * plot.height() if atoms else 0.0
        if atoms:
            _error_bar(painter, x, plot.bottom() - height, sigma, ink)
        painter.setPen(ink)
        label = (f"{spot['label']}: {spot['count']} ± {number(spot['sigma'], 3)}"
                 if atoms else f"{spot['label']}: 0")  # fmt: skip
        painter.drawText(QRectF(x - spot_width, plot.bottom() + 4, 2 * spot_width, 16),
                         Qt.AlignmentFlag.AlignHCenter, label)  # fmt: skip
    fraction = "no atoms yet" if atoms == 0 else f"fraction up {number(row['fraction up'], 4)}"
    _footer(painter, box, f"{atoms} of {total} atoms drawn; {fraction}; seed {row['seed']}; statistical estimates", ink)


def _x_of(value, low, high, plot):
    return plot.left() + (value - low) / (high - low) * plot.width()


def paint_pairs(painter, box, row, ink):
    """A pair run's four correlations E(a, b) to E(a', b'), each a bar from zero on -1 to 1 with
    its sigma and its value written in a column at the right; S on its own scale, from 0 to 3,
    with the local bound 2 and the quantum bound 2 root 2 as dashed guides."""
    colour = BLUE if row["model"] == "singlet" else ORANGE
    _title(painter, box,
           f"{row['name']}: the {row['model']} model, {row['pairs']} of {row['n_pairs']} pairs,"
           f" seed {row['seed']}", ink)  # fmt: skip
    plot = _plot(box)
    if plot.height() < 60.0 or plot.width() < 60.0:
        return
    lanes_plot = QRectF(plot.left(), plot.top(), plot.width() - VALUES, plot.height() * 0.6)
    lane = lanes_plot.height() / len(row["correlations"])
    painter.setPen(QPen(ink, 1))
    painter.drawRect(lanes_plot)
    zero = _x_of(0.0, -1.0, 1.0, lanes_plot)
    for k, c in enumerate(row["correlations"]):
        y = lanes_plot.top() + lane * (k + 0.5)
        painter.setPen(RULE)
        painter.drawLine(QPointF(zero, lanes_plot.top() + lane * k),
                         QPointF(zero, lanes_plot.top() + lane * (k + 1)))  # fmt: skip
        painter.setPen(ink)
        painter.drawText(QRectF(box.left() + 4, y - 9, MARGIN - 6, 18),
                         Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, c["label"])
        values = QRectF(lanes_plot.right() + 6, y - 9, VALUES - 6, 18)
        if math.isnan(c["E"]):
            painter.drawText(values, Qt.AlignmentFlag.AlignVCenter, "no pairs yet (0)")
            continue
        x = _x_of(c["E"], -1.0, 1.0, lanes_plot)
        painter.fillRect(QRectF(min(zero, x), y - lane * 0.25, abs(x - zero), lane * 0.5), colour)
        _error_bar(painter, x, y, c["sigma"] / 2.0 * lanes_plot.width(), ink)
        painter.setPen(ink)
        painter.drawText(values, Qt.AlignmentFlag.AlignVCenter,
                         f"{number(c['E'], 4)} ± {number(c['sigma'], 3)} (n {c['count']})")
    # S on its own scale, across the full width
    s_plot = QRectF(plot.left(), lanes_plot.bottom() + 26, plot.width(), 22)
    painter.setPen(ink)
    painter.drawText(QRectF(box.left() + 4, s_plot.top(), MARGIN - 6, 22),
                     Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, "S")
    painter.setPen(QPen(ink, 1))
    painter.drawRect(s_plot)
    if not math.isnan(row["S"]):
        end = _x_of(row["S"], 0.0, S_SCALE, s_plot)
        painter.fillRect(QRectF(s_plot.left(), s_plot.top() + 4, end - s_plot.left(), 14), colour)
        _error_bar(painter, end, s_plot.top() + 11, row["sigma S"] / S_SCALE * s_plot.width(), ink)
    for bound, dash in ((row["bounds"]["local"], Qt.PenStyle.DashLine),
                        (row["bounds"]["quantum"], Qt.PenStyle.DotLine)):
        x = _x_of(bound, 0.0, S_SCALE, s_plot)
        painter.setPen(QPen(RULE, 1, dash))
        painter.drawLine(QPointF(x, s_plot.top() - 4), QPointF(x, s_plot.bottom() + 4))
    painter.setPen(ink)
    painter.drawText(QRectF(s_plot.left(), s_plot.bottom() + 6, s_plot.width(), 16),
                     f"dashed 2 (local); dotted 2√2 = {number(row['bounds']['quantum'], 4)}")
    if math.isnan(row["S"]):
        _footer(painter, box, "no pairs yet", ink)
        return
    local_gap = (row["S"] - row["bounds"]["local"]) / row["sigma S"]
    quantum_gap = (row["S"] - row["bounds"]["quantum"]) / row["sigma S"]
    _footer(painter, box,
            f"S = {number(row['S'], 4)} ± {number(row['sigma S'], 3)}: "
            f"{number(local_gap, 3)} σ above 2, {number(quantum_gap, 3)} σ from 2√2; statistical estimates",
            ink)  # fmt: skip
