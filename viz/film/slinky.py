"""The layout "slinky": a slinky let go at its top, each coil drawn as a flat ring seen nearly
edge-on, joined to its neighbour by a thin helix, so a stretched slinky reads as a long spring
and the collapsed part as a tight stack; the news of the release, the lowest coil that has
moved more than 1 mm; a rigid bar of the slinky's starting length, falling beside it; and the
heights of the top, the bottom and the rigid body against time in a small plot
(simulation/film_readings.slinky_frame).

Each ring is coloured by its spring's tension in units of one coil's weight, on theme.ramp; the
ring's height is a drawing choice. The view is scaled so the slinky's starting length fills 80
per cent of the box's height. The plot's dashed line marks the moment the scene's watch notices
the bottom has moved its displacement. Drawing only: every number is read from simulation/.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainterPath, QPen

from simulation.observables import film_readings
from viz.film import theme
from viz.chrome.formatting import number

REGIONS = {  # fractions of the frame: x0, y0, x1, y1
    "view": (0.03, 0.14, 0.52, 0.92),
    "plot": (0.60, 0.22, 0.97, 0.70),
    "readouts": (0.60, 0.74, 0.97, 0.90),
    "clock": (0.55, 0.925, 0.985, 0.985),
}
FILL = 0.8  # the slinky's starting length takes this share of the view's height
MARGIN = 0.125  # the view's margin below the bottom and above the top, in starting lengths
RING_WIDTH = 0.25  # a coil's width, as a share of the view's width
RING_FLAT = 0.15  # a coil's height over its width: a ring seen nearly edge-on
OUTLINE = QColor(92, 98, 112)
RIGID = theme.COLD
NOTES = (
    "Each coil is a flat ring seen nearly edge-on, centred on its body's height, joined to its "
    "neighbour by a thin helix; a stretched slinky reads as a long spring, the collapsed part as "
    "a tight stack. Each ring is coloured by its spring's tension in units of one coil's weight, "
    "on the energy ramp: the spring above it, and the top ring its own spring. A slack spring is "
    "cold, so the collapsed part reads cold. The glow is a picture.",
    "The news of the release is drawn at the lowest coil that has moved more than 1 mm from its "
    "starting height: the front that runs down the slinky. The rigid bar is the slinky's starting "
    "length, falling freely beside it. The view is drawn to scale: the slinky's starting length "
    "takes 80 per cent of the box's height.",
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
    """One frame of the slinky: the coils and bar, the heights' plot, the readouts and the clock."""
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
    length = frame["start_length_m"]
    scale = FILL * box.height() / length  # px per metre: the starting length is FILL of the height
    rigid = frame["rigid_place_m"]
    heights = [c["place_m"][1] for c in frame["coils"]] + ([] if rigid is None else [rigid[1]])
    # the view's lower edge follows the lowest body down, at the same scale, with its margin
    low = min(frame["starts_m"][-1], min(heights)) - MARGIN * length
    axis = box.left() + 0.4 * box.width()  # the slinky's line of centres, in px
    bottom = box.bottom()

    def centre(x, y):
        return QPointF(axis + x * scale, bottom - (y - low) * scale)

    painter.setPen(QPen(OUTLINE, 1.5 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(box)
    painter.save()
    painter.setClipRect(box)  # the rigid bar's foot may fall below the view: it is cut at the box
    floor = bottom - (0.0 - low) * scale
    if box.top() <= floor <= box.bottom():
        painter.setPen(QPen(theme.DIM, 2.0 * s))
        painter.drawLine(QPointF(box.left(), floor), QPointF(box.right(), floor))
    rigid = frame["rigid_place_m"]
    if rigid is not None:  # the rigid bar: the starting length, its lower end at the body
        foot = centre(rigid[0], rigid[1])
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(RIGID)
        painter.drawRect(QRectF(foot.x() - 3.0 * s, foot.y() - length * scale, 6.0 * s,
                                length * scale))  # fmt: skip
    _helix_and_rings(painter, box, frame, s, centre, scale)
    front = frame["front"]
    if front is not None:  # the news of the release: the lowest coil moved more than 1 mm
        y = centre(0.0, front["height_m"]).y()
        painter.setPen(QPen(theme.INK, 1.0 * s))
        painter.drawLine(QPointF(box.left(), y), QPointF(box.right(), y))
        _text(painter, QRectF(box.left(), y - 26 * s, box.width() - 10 * s, 24 * s),
              "the news of the release", 18 * s, theme.INK, Qt.AlignmentFlag.AlignRight)
    painter.restore()
    _text(painter, QRectF(box.left(), box.top() - 34 * s, box.width(), 26 * s),
          f"{len(frame['coils'])} coils and a rigid bar of their starting length, to scale; "
          f"the starting length {number(length, 3)} m", 18 * s, theme.INK)  # fmt: skip
    _legend(painter, QRectF(box.left(), box.bottom() + 8 * s, box.width(), 24 * s), s)


def _legend(painter, rect, s):
    """A row of swatches for the ring colour's scale, with the reading's name for it."""
    _text(painter, rect, "ring colour: its spring's tension in coil weights", 18 * s, theme.DIM)
    x = rect.left() + 0.62 * rect.width()
    for ratio in (0.0, 1.0, 5.0, 10.0, 19.0):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(theme.ramp(ratio))
        painter.drawRect(QRectF(x, rect.top() + 4 * s, 18 * s, 16 * s))
        x += 24 * s


def _helix_and_rings(painter, box, frame, s, centre, scale):
    """Each coil a flat ring coloured by its spring's stretch; a thin helix to the next ring."""
    coils, links = frame["coils"], frame["links"]
    ring_x = RING_WIDTH * box.width() / 2.0
    ring_y = RING_FLAT * ring_x
    points = [centre(c["place_m"][0], c["place_m"][1]) for c in coils]
    painter.setPen(QPen(theme.DIM, 1.0 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)  # the helix is drawn as a line, with no fill
    for a, b in zip(points, points[1:]):
        path = QPainterPath()
        for step in range(25):  # one turn of the helix between the two rings
            u = step / 24.0
            point = QPointF(0.5 * (a.x() + b.x()) + 0.6 * ring_x * math.cos(2.0 * math.pi * u),
                            a.y() + (b.y() - a.y()) * u)
            path.lineTo(point) if step else path.moveTo(point)
        painter.drawPath(path)
    for k, point in enumerate(points):
        # ring k takes the spring above it (the link between coil k - 1 and k); the top ring,
        # with none above, takes its own spring, the link below it
        link = links[max(k - 1, 0)] if links else None
        ratio = None if link is None else link["tension_over_coil_weight"]
        colour = theme.DIM if ratio is None else theme.ramp(max(ratio, 0.0))  # slack: cold
        painter.setPen(QPen(colour, 2.5 * s))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(point, ring_x, ring_y)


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
