"""The film layout of a point blast in a gas: the box with every disc coloured by its kinetic
energy, the rings' density and temperature about the centre, and the shock's radius against
time on log-log axes beside the strong blast's law (Taylor, Sedov) through the run's own xi.

Every number is read from simulation.film_readings.gas_frame. Drawing only: the colours, the
glow and the log scales illustrate; the readouts are the simulation's readings.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainterPath, QPen

from simulation.observables import film_readings
from viz.film import theme
from viz.chrome.formatting import number

REGIONS = {  # fractions of the frame: x0, y0, x1, y1
    "box": (0.03, 0.14, 0.51, 0.99),
    "rings": (0.58, 0.17, 0.97, 0.47),
    "track": (0.58, 0.55, 0.97, 0.84),
    "readouts": (0.58, 0.865, 0.99, 0.995),
}
OUTLINE = QColor(92, 98, 112)
AMBIENT_SHIFT = 0.1  # a disc at the starting temperature's mean energy sits at 0.1 on the ramp
NOTES = (
    "Discs are coloured by kinetic energy over k T at the start, on a log scale (the energy "
    "ramp, ambient energy drawn as cool blue); the glow is a picture.",
    "The shock's radius is the middle of the densest ring of the readings, smoothed over three "
    "rings; its least count is a ring's width.",
)


def _box(rect, key):
    x0, y0, x1, y1 = REGIONS[key]
    return QRectF(x0 * rect.width(), y0 * rect.height(), (x1 - x0) * rect.width(),
                  (y1 - y0) * rect.height())  # fmt: skip


def _text(painter, rect, text, pixels, colour=theme.DIM, align=Qt.AlignmentFlag.AlignLeft):
    painter.setPen(colour)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setFont(theme.readout_font(pixels))
    painter.drawText(rect, align | Qt.AlignmentFlag.AlignVCenter, text)


def _first_gas(scene):
    gases = scene.gases()
    if not gases:
        raise ValueError("the scene holds no gas to film")
    return gases[0].name


def draw(painter, scene, shot, context):
    """One frame of the blast: the box, the rings, the shock's track and the readouts."""
    width, height = context["size"]
    whole = QRectF(0.0, 0.0, width, height)
    frame = film_readings.gas_frame(scene, shot.get("gas") or _first_gas(scene))
    s = height / 1080.0
    _gas(painter, _box(whole, "box"), frame, s)
    _rings(painter, _box(whole, "rings"), frame, s)
    _track(painter, _box(whole, "track"), frame, context, s)
    _readouts(painter, _box(whole, "readouts"), frame, s)


def _gas(painter, box, frame, s):
    side = min(box.width(), box.height())
    left, top = box.left(), box.top() + 0.5 * (box.height() - side)
    lo, size = frame["low"], frame["size"]
    scale = side / max(size)
    painter.setPen(QPen(OUTLINE, 1.5 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(QRectF(left, top, size[0] * scale, size[1] * scale))
    painter.setPen(Qt.PenStyle.NoPen)
    radius = max(1.2 * s, frame["radius_m"] * scale)
    order = sorted(range(len(frame["places_m"])), key=frame["energy_over_kT"].__getitem__)
    for i in order:
        x, y = frame["places_m"][i]
        painter.setBrush(theme.ramp(AMBIENT_SHIFT * frame["energy_over_kT"][i]))
        painter.drawEllipse(QPointF(left + (x - lo[0]) * scale, top + (size[1] - (y - lo[1])) * scale),
                            radius, radius)  # fmt: skip


def _rings(painter, box, frame, s):
    _text(painter, QRectF(box.left(), box.top() - 34 * s, box.width(), 26 * s),
          "rings about the centre: density / mean (white), T / T₀ (amber, log)",
          18 * s, theme.INK)
    painter.setPen(QPen(OUTLINE, 1.0 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(box)
    rings = frame["rings"]
    if not rings:
        return
    count = len(rings["density"])
    top_density = 4.0

    def x(k):
        return box.left() + box.width() * (k + 0.5) / count

    def line(values, to_y, colour):
        path, started = QPainterPath(), False
        for k, value in enumerate(values):
            if value is None:
                started = False
                continue
            point = QPointF(x(k), to_y(value))
            path.lineTo(point) if started else path.moveTo(point)
            started = True
        painter.setPen(QPen(colour, 2.2 * s))
        painter.drawPath(path)

    line(rings["density"], lambda d: box.bottom() - box.height() * min(d, top_density) / top_density,
         theme.INK)
    start = frame["temperature_K"]
    line([None if t is None else t / start for t in rings["temperature"]],
         lambda r: box.bottom() - box.height() * min(max(math.log10(max(r, 1e-3)) / 3.0, 0.0), 1.0),
         theme.HOT)
    painter.setPen(QPen(theme.DIM, 1.0 * s, Qt.PenStyle.DashLine))
    y1 = box.bottom() - box.height() / top_density
    painter.drawLine(QPointF(box.left(), y1), QPointF(box.right(), y1))
    reach = rings["ring width"] * count
    _text(painter, QRectF(box.left(), box.bottom() + 4 * s, 200 * s, 20 * s), "0", 16 * s)
    _text(painter, QRectF(box.right() - 200 * s, box.bottom() + 4 * s, 200 * s, 20 * s),
          f"{number(reach * 1e9, 3)} nm", 16 * s, theme.DIM, Qt.AlignmentFlag.AlignRight)


def _track(painter, box, frame, context, s):
    _text(painter, QRectF(box.left(), box.top() - 34 * s, box.width(), 26 * s),
          "shock radius against time, log-log; dashed: R = ξ (E t²/ρ)^¼",
          18 * s, theme.INK)
    painter.setPen(QPen(OUTLINE, 1.0 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(box)
    blast = frame["blast"]
    if not blast or frame["rings"] is None:
        return
    reach = frame["rings"]["ring width"] * len(frame["rings"]["density"])
    t_end = max(context["clock_end"] - blast["start"], 1e-30)
    t_lo = t_end / 300.0
    r_lo, r_hi = frame["rings"]["ring width"], reach

    def at(t, r):
        u = (math.log10(t) - math.log10(t_lo)) / (math.log10(t_end) - math.log10(t_lo))
        v = (math.log10(r) - math.log10(r_lo)) / (math.log10(r_hi) - math.log10(r_lo))
        return QPointF(box.left() + box.width() * u, box.bottom() - box.height() * v)

    if "law" in blast:
        path, started = QPainterPath(), False
        for t, r in blast["law"]:
            if t < t_lo or not r_lo <= r <= r_hi:
                continue
            path.lineTo(at(t, r)) if started else path.moveTo(at(t, r))
            started = True
        painter.setPen(QPen(QColor(150, 160, 230), 1.6 * s, Qt.PenStyle.DashLine))
        painter.drawPath(path)
    painter.setPen(Qt.PenStyle.NoPen)
    for t, r in blast["track"]:
        if r is not None and t >= t_lo:
            theme.glow(painter, at(t, r), 3.0 * s, theme.INK, 0.6)
    _text(painter, QRectF(box.left(), box.bottom() + 4 * s, 300 * s, 20 * s),
          f"{number(t_lo * 1e12, 2)} ps", 16 * s)
    _text(painter, QRectF(box.right() - 300 * s, box.bottom() + 4 * s, 300 * s, 20 * s),
          f"{number(t_end * 1e12, 3)} ps after the release", 16 * s, theme.DIM,
          Qt.AlignmentFlag.AlignRight)


def _readouts(painter, box, frame, s):
    blast = frame["blast"] or {}
    since = frame["time_s"] - blast.get("start", 0.0)
    lines = [f"{frame['count']:,} discs; t = {number(since * 1e12, 4)} ps after the release"]
    if "fitted exponent" in blast:
        lines.append(f"exponent fitted over {blast['fit points']} readings: "
                     f"{blast['fitted exponent']:.3f} ± {blast['fit error']:.3f} (estimate)")
        lines.append(f"the strong blast's exponent 2/(d+2) = {blast['law exponent']:.3f}")
        lines.append(f"ξ read from the run: {blast['xi']:.3f} (estimate)")
    if blast.get("walls at") is not None:
        lines.append(f"the shock met the walls {number((blast['walls at'] - blast['start']) * 1e12, 3)} "
                     "ps after the release")  # fmt: skip
    for k, text in enumerate(lines):
        _text(painter, QRectF(box.left(), box.top() + k * 26 * s, box.width(), 24 * s), text,
              18 * s, theme.INK if k == 0 else theme.DIM)
