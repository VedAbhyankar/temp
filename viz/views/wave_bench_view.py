"""The drawing of a wave bench: each experiment's curves on a screen, its marks, its probe and
the figures read from it, one experiment above another.

Every number is read from simulation.wave_bench_readings; this module draws and computes no
physics. A click or a drag on a plot places the experiment's probe. A wavelength's colour comes
from viz.optics_view's table: drawing alone.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainterPath, QPen

from viz.chrome.formatting import number
from viz.views.optics_view import wavelength_colour

MARGIN = 46
TITLE = 22
FACT_LINE = 15
FACTS_SHOWN = 7
RAY_GREY = "#7d8796"


def experiment_areas(row, box):
    """Each experiment's share of the panel and its plot: [(experiment, area, plot)]."""
    count = max(1, len(row["experiments"]))
    height = (box.height() - 8) / count
    found = []
    for k, experiment in enumerate(row["experiments"]):
        area = QRectF(box.left(), box.top() + 4 + k * height, box.width(), height)
        plot_height = min(max(70.0, 0.5 * area.height() - TITLE), area.height() - TITLE - 26)
        plot = QRectF(area.left() + MARGIN, area.top() + TITLE, area.width() - MARGIN - 12,
                      max(plot_height, 30.0))  # fmt: skip
        found.append((experiment, area, plot))
    return found


def frame_of(experiment):
    """The region of an experiment's plot: its span across, zero to the highest curve up; an
    equal-scale drawing keeps one scale on both axes."""
    xs = [x for c in experiment["curves"] for x in c["x"]]
    ys = [y for c in experiment["curves"] for y in c["y"]]
    if experiment["equal"] and xs:
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        half = 0.5 * max(x1 - x0, y1 - y0, 1e-12) * 1.05
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        return (cx - half, cx + half, cy - half, cy + half)
    low, high = experiment["span"]
    if high <= low:
        low, high = (min(xs), max(xs)) if xs else (0.0, 1.0)
    return (low, high, 0.0, max(max(ys, default=1.0), 1e-12) * 1.08)


def place(plot, frame, x, y):
    x0, x1, y0, y1 = frame
    u = plot.left() + (x - x0) / ((x1 - x0) or 1.0) * plot.width()
    v = plot.bottom() - (y - y0) / ((y1 - y0) or 1.0) * plot.height()
    return QPointF(u, v)


def x_at(experiment, plot, screen_x):
    """A screen abscissa as a place on the experiment's screen, metres from its axis."""
    x0, x1, _, _ = frame_of(experiment)
    return x0 + (screen_x - plot.left()) / (plot.width() or 1.0) * (x1 - x0)


def probe_hit(row, box, point):
    """(experiment name, x in metres) where `point` lies on a plot that takes a probe."""
    for experiment, _, plot in experiment_areas(row, box):
        if not experiment["equal"] and plot.contains(point):
            low, high = experiment["span"]
            x = min(max(x_at(experiment, plot, point.x()), low), high)
            return experiment["name"], x
    return None


def paint_bench(painter, box, row, ink):
    """Draw one bench in `box`."""
    painter.setPen(ink)
    flags = f"; what if: {', '.join(row['what ifs'])}" if row["what ifs"] else ""
    painter.drawText(QRectF(box.left() + 6, box.top() + 2, box.width() - 12, 20),
                     Qt.TextFlag.TextWordWrap, f"{row['name']}: a wave bench{flags}")  # fmt: skip
    for experiment, area, plot in experiment_areas(row, box):
        _experiment(painter, area, plot, experiment, ink)


def _experiment(painter, area, plot, experiment, ink):
    painter.setPen(ink)
    painter.drawText(QPointF(area.left() + 6, area.top() + TITLE - 6),
                     f"{experiment['name']} ({experiment['kind']})")  # fmt: skip
    frame = frame_of(experiment)
    painter.setPen(QPen(ink, 1))
    painter.drawRect(plot)
    scale, unit = experiment["x scale"], experiment["x unit"]
    painter.drawText(QPointF(plot.left(), plot.bottom() + 12), number(frame[0] * scale, 3))
    painter.drawText(QPointF(plot.right() - 44, plot.bottom() + 12), number(frame[1] * scale, 3))
    painter.drawText(QPointF(plot.center().x() - 30, plot.bottom() + 12),
                     f"{experiment['x label']} ({unit})")  # fmt: skip
    painter.drawText(QPointF(plot.left() - MARGIN + 2, plot.top() + 10), number(frame[3], 3))
    painter.drawText(QPointF(plot.left() - MARGIN + 2, plot.bottom()), number(frame[2], 3))
    painter.drawText(QPointF(plot.left() + 4, plot.top() + 12), experiment["y label"])
    painter.save()
    painter.setClipRect(plot)
    for mark in experiment["marks"]:
        quiet = QColor(ink)
        quiet.setAlpha(60)
        painter.setPen(QPen(quiet, 1, Qt.PenStyle.DotLine))
        top, bottom = place(plot, frame, mark["x"], frame[3]), place(plot, frame, mark["x"], 0.0)
        painter.drawLine(top, bottom)
    for curve in experiment["curves"]:
        _curve(painter, plot, frame, curve, ink)
    probe = experiment["probe"]
    if probe is not None:
        painter.setPen(QPen(QColor(30, 60, 160), 1))
        painter.drawLine(place(plot, frame, probe["x"], frame[3]),
                         place(plot, frame, probe["x"], 0.0))  # fmt: skip
    painter.restore()
    _facts(painter, area, plot, experiment, ink)


def _curve(painter, plot, frame, curve, ink):
    if len(curve["x"]) < 2:
        return
    if curve["step"]:
        pen = QPen(QColor(RAY_GREY), 1.5, Qt.PenStyle.DashLine)
    elif curve["wavelength"] is not None:
        pen = QPen(wavelength_colour(curve["wavelength"]), 1.6)
    else:
        pen = QPen(ink, 1.4)
    path = QPainterPath(place(plot, frame, curve["x"][0], curve["y"][0]))
    for x, y in zip(curve["x"][1:], curve["y"][1:]):
        path.lineTo(place(plot, frame, x, y))
    painter.setPen(pen)
    painter.drawPath(path)


def _facts(painter, area, plot, experiment, ink):
    painter.setPen(ink)
    y = plot.bottom() + 28
    lines = []
    probe = experiment["probe"]
    if probe is not None:
        values = "; ".join(f"{v['label']} {number(v['value'], 4)}" for v in probe["values"])
        lines.append(f"probe at {number(probe['x'] * experiment['x scale'], 4)} "
                     f"{experiment['x unit']}: {values}")  # fmt: skip
    for f in experiment["facts"]:
        unit = f["unit"] if f["unit"] == "°" else f" {f['unit']}" if f["unit"] else ""
        lines.append(f"{f['label']} = {number(f['value'])}{unit}")
    room = max(0, int((area.bottom() - y) // FACT_LINE))
    for text in lines[: min(FACTS_SHOWN, room)]:
        painter.drawText(QPointF(area.left() + 8, y), text)
        y += FACT_LINE
