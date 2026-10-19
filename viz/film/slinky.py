"""The layout "slinky": a slinky let go at its top, its coils drawn large and to scale, the top's,
the bottom's and a rigid body's heights against time in a small plot, and the moment the
bottom starts to move (simulation/film_readings.slinky_frame).

The coils are coloured by their speed on theme.ramp (the ratio of the speed to one metre per
second, a drawing scale) and joined by thin lines where the springs are. The plot's dashed
line marks the moment the scene's watch notices the bottom has moved its displacement. Drawing
only: every number is read from simulation/.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainterPath, QPen

from simulation import film_readings
from viz.film import theme
from viz.formatting import number

REGIONS = {  # fractions of the frame: x0, y0, x1, y1
    "view": (0.03, 0.14, 0.52, 0.92),
    "plot": (0.60, 0.22, 0.97, 0.70),
    "readouts": (0.60, 0.74, 0.97, 0.90),
    "clock": (0.55, 0.925, 0.985, 0.985),
}
SPEED_UNIT = 1.0  # m/s: the speed whose ratio to it is 1 on the speed ramp (a drawing scale)
COIL_RADIUS = 0.012  # m: a coil's drawn radius, to scale with the view's height
OUTLINE = QColor(92, 98, 112)
RIGID = theme.COLD
NOTES = (
    "The coils are drawn to scale, joined by thin lines where the springs are; each is coloured "
    "by its speed on the energy ramp, the ratio of its speed to one metre per second (a drawing "
    "scale). The rigid body is a single body of the same mass, beside the slinky, falling freely; "
    "the glow is a picture.",
    "The plot is the top's, the bottom's and the rigid body's height at each recorded step. The "
    "dashed line is the moment the scene's watch (A9.22) notices the bottom has moved 1 mm, with "
    "the window proven to hold it, read from the run.",
)


def _rect(whole, key):
    x0, y0, x1, y1 = REGIONS[key]
    return QRectF(x0 * whole.width(), y0 * whole.height(), (x1 - x0) * whole.width(),
                  (y1 - y0) * whole.height())  # fmt: skip


def _text(painter, rect, text, pixels, colour=theme.DIM, align=Qt.AlignmentFlag.AlignLeft):
    painter.setPen(colour)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setFont(theme.readout_font(pixels))
    painter.drawText(rect, align | Qt.AlignmentFlag.AlignVCenter, text)


def draw(painter, scene, shot, context):
    """One frame of the slinky: the coils, the plot of the heights, the readouts and the clock."""
    width, height = context["size"]
    whole = QRectF(0.0, 0.0, width, height)
    s = height / 1080.0
    frame = film_readings.slinky_frame(scene)
    _view(painter, _rect(whole, "view"), frame, s)
    _plot(painter, _rect(whole, "plot"), frame, s, context["clock_end"])
    _readouts(painter, _rect(whole, "readouts"), frame, s)
    _text(painter, _rect(whole, "clock"), f"t = {frame['time_s'] * 1e3:.2f} ms", 32 * s,
          theme.DIM, Qt.AlignmentFlag.AlignRight)  # fmt: skip


def _view(painter, box, frame, s):
    history = frame["history"]
    top_start = max(history["top_m"])
    low = min(min(history["bottom_m"]), min(history.get("rigid_m") or [0.0]), 0.0) - 0.05
    high = 1.05 * top_start
    scale = box.height() / (high - low)
    xs = [c["place_m"][0] for c in frame["coils"]]
    if frame["rigid_place_m"] is not None:
        xs.append(frame["rigid_place_m"][0])
    x_lo, x_hi = min(xs) - 0.1, max(xs) + 0.1
    x_scale = min(scale, box.width() / (x_hi - x_lo))
    left = box.left() + 0.5 * (box.width() - (x_hi - x_lo) * x_scale)
    bottom = box.bottom()

    def centre(x, y):
        return QPointF(left + (x - x_lo) * x_scale, bottom - (y - low) * scale)

    painter.setPen(QPen(OUTLINE, 1.5 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(box)
    floor = centre(x_lo, 0.0).y()
    painter.setPen(QPen(theme.DIM, 2.0 * s))
    painter.drawLine(QPointF(box.left(), floor), QPointF(box.right(), floor))
    radius = max(3.0 * s, COIL_RADIUS * scale)
    points = [centre(c["place_m"][0], c["place_m"][1]) for c in frame["coils"]]
    painter.setPen(QPen(theme.DIM, 1.0 * s))
    for a, b in zip(points, points[1:]):
        painter.drawLine(a, b)
    painter.setPen(Qt.PenStyle.NoPen)
    for c, point in zip(frame["coils"], points):
        theme.glow(painter, point, radius, theme.ramp(c["speed_m_s"] / SPEED_UNIT), 0.8)
    if frame["rigid_place_m"] is not None:
        rigid = centre(*frame["rigid_place_m"][:2])
        theme.glow(painter, rigid, 2.0 * radius, RIGID, 0.8)
    _text(painter, QRectF(box.left(), box.top() - 34 * s, box.width(), 26 * s),
          f"{len(frame['coils'])} coils, drawn to scale; the rigid body beside them",
          18 * s, theme.INK)  # fmt: skip


def _plot(painter, box, frame, s, clock_end):
    """The heights against the clock, its axis running to the film's whole clock span."""
    history = frame["history"]
    _text(painter, QRectF(box.left(), box.top() - 34 * s, box.width(), 26 * s),
          "height against time: top white, bottom amber, rigid blue",
          18 * s, theme.INK)  # fmt: skip
    painter.setPen(QPen(OUTLINE, 1.0 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(box)
    times = history["time"]
    t_end = max(clock_end, 1e-30)
    values = history["top_m"] + history["bottom_m"] + (history.get("rigid_m") or [])
    hi = max(values)
    lo = min(min(values), 0.0)
    span = max(hi - lo, 1e-30)

    def trace(key, colour, style=Qt.PenStyle.SolidLine):
        path, started = QPainterPath(), False
        for t, y in zip(times, history[key]):
            point = QPointF(box.left() + box.width() * t / t_end,
                            box.bottom() - box.height() * (y - lo) / span)
            path.lineTo(point) if started else path.moveTo(point)
            started = True
        painter.setPen(QPen(colour, 2.0 * s, style))
        painter.drawPath(path)

    trace("top_m", theme.INK)
    trace("bottom_m", theme.HOT)
    if history.get("rigid_m"):
        trace("rigid_m", RIGID, Qt.PenStyle.DashLine)
    watch = frame["bottom_watch"]
    if watch is not None:
        x = box.left() + box.width() * watch["noticed_s"] / t_end
        painter.setPen(QPen(theme.DIM, 1.0 * s, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(x, box.top()), QPointF(x, box.bottom()))
    _text(painter, QRectF(box.left(), box.bottom() + 4 * s, 300 * s, 20 * s), "0 s", 16 * s)
    _text(painter, QRectF(box.right() - 300 * s, box.bottom() + 4 * s, 300 * s, 20 * s),
          f"{number(t_end * 1e3, 4)} ms", 16 * s, theme.DIM, Qt.AlignmentFlag.AlignRight)


def _readouts(painter, box, frame, s):
    watch = frame["bottom_watch"]
    if watch is None or watch["window_s"] is None:
        still = "the bottom has not yet been noticed to move"
    else:
        lo, hi = watch["window_s"]
        still = (f"the bottom moves 1 mm at {number(watch['noticed_s'] * 1e3, 4)} ms "
                 f"(proven {number(lo * 1e3, 4)} to {number(hi * 1e3, 4)} ms)")
    lines = [
        still,
        f"top: {number(frame['top_m'], 4)} m high; bottom: {number(frame['bottom_m'], 4)} m high",
    ]
    if frame["rigid_m"] is not None:
        lines.append(f"rigid body: {number(frame['rigid_m'], 4)} m high")
    for k, text in enumerate(lines):
        _text(painter, QRectF(box.left(), box.top() + k * 30 * s, box.width(), 26 * s), text,
              18 * s, theme.INK if k == 0 else theme.DIM)  # fmt: skip
