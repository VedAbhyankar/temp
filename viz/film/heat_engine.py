"""The heat engine's film layout: the cylinder with its molecules and piston, the P-V loop from
the engine's records beside its quasi-static cycle, the temperature strip, and the readouts of
work, heat and each turn's efficiency against the quasi-static cycle and Carnot's bound.

Every number is read from simulation.film_readings.heat_engine_frame, which reads the engine's
own system at the scene's time. Drawing only: the molecules' heights across the cylinder are
spread for the picture (one axis, A12.74), the glow and the tints illustrate, and the readouts
are the engine's books.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainterPath, QPen, QPolygonF

from simulation.observables import film_readings
from viz.film import theme
from viz.chrome.formatting import number

REGIONS = {  # fractions of the frame: x0, y0, x1, y1
    "cylinder": (0.04, 0.17, 0.62, 0.50),
    "loop": (0.68, 0.17, 0.96, 0.56),
    "strip": (0.04, 0.63, 0.96, 0.74),
    "readouts": (0.04, 0.78, 0.96, 0.97),
}
GOLDEN = 0.6180339887498949  # spreads the molecules' heights evenly across the picture
MOLECULE_PIXELS = 3.4
ETA_SCALE = 0.6  # the efficiency bars run from 0 to this
OUTLINE = QColor(92, 98, 112)  # the walls and frames, dim on the dark ground
TRAIL = QColor(120, 176, 255)  # the run's path in the P-V loop


def _box(rect, key):
    """A region's rectangle in pixels of the frame."""
    x0, y0, x1, y1 = REGIONS[key]
    return QRectF(x0 * rect.width(), y0 * rect.height(), (x1 - x0) * rect.width(),
                  (y1 - y0) * rect.height())  # fmt: skip


def _scale(height):
    """The factor from a 1080-pixel frame's sizes to this frame's."""
    return height / 1080.0


def _first_engine(scene):
    for system in scene.systems():
        if system.kind == "heat engine":
            return system.name
    raise ValueError("the scene holds no heat engine to film")


def _bath_colour(bath):
    return {"hot": theme.HOT, "cold": theme.COLD}.get(bath, theme.NEUTRAL)


def _plain(painter, pen=None, brush=None):
    """The painter's pen and brush set to what the next shape needs, nothing carried over."""
    painter.setPen(pen if pen is not None else Qt.PenStyle.NoPen)
    painter.setBrush(brush if brush is not None else Qt.BrushStyle.NoBrush)


def _text(painter, rect, text, pixels, colour=theme.DIM, align=Qt.AlignmentFlag.AlignLeft):
    painter.setPen(colour)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setFont(theme.readout_font(pixels))
    painter.drawText(rect, align | Qt.AlignmentFlag.AlignVCenter, text)


def draw(painter, scene, shot, context):
    """One frame of the heat engine: the four views of the engine at the scene's time."""
    width, height = context["size"]
    whole = QRectF(0.0, 0.0, width, height)
    name = shot.get("system") or _first_engine(scene)
    frame = film_readings.heat_engine_frame(scene, name)
    s = _scale(height)
    _cylinder(painter, _box(whole, "cylinder"), frame, s)
    _loop(painter, _box(whole, "loop"), frame, context, s)
    _strip(painter, _box(whole, "strip"), frame, context, s)
    _readouts(painter, _box(whole, "readouts"), frame, s)


def _cylinder(painter, box, frame, s):
    """The cylinder: the end wall glowing by the leg's bath, the piston tinted by the force's
    sign, and every molecule at its place, coloured by its energy over k T_c."""
    size_to = frame["size_to_m"]
    left = box.left() + 26 * s
    length = box.width() - 40 * s
    top, bottom = box.top() + 64 * s, box.bottom() - 40 * s
    middle, span = 0.5 * (top + bottom), bottom - top
    _text(painter, QRectF(box.left(), box.top(), box.width(), 36 * s),
          f"{frame['name']}: {frame['count']} molecules, {frame['axes']} axis, baths "
          f"{number(frame['hot_K'], 4)} K and {number(frame['cold_K'], 4)} K", 21 * s, theme.INK)
    _plain(painter, pen=QPen(OUTLINE, 1.5 * s))
    painter.drawRect(QRectF(left, top, length, span))
    wall = _bath_colour(frame["leg"]["bath"])
    theme.halo_bar(painter, QRectF(left - 4 * s, top, 8 * s, span), wall, strength=2.0)
    _plain(painter, brush=wall)
    painter.drawRect(QRectF(left - 4 * s, top, 8 * s, span))
    for i, (place, ratio) in enumerate(zip(frame["molecules"]["places_m"],
                                           frame["molecules"]["energy_over_kT_cold"])):
        x = left + length * place / size_to
        y = top + span * (0.06 + 0.88 * ((GOLDEN * i) % 1.0))
        _plain(painter, brush=theme.ramp(ratio))
        painter.drawEllipse(QPointF(x, y), MOLECULE_PIXELS * s, MOLECULE_PIXELS * s)
    force = frame["force_N"]
    tint = theme.INK if force is None else (theme.HOT if force >= 0.0 else theme.COLD)
    x_piston = left + length * frame["length_m"] / size_to
    theme.halo_bar(painter, QRectF(x_piston - 3 * s, top - 6 * s, 6 * s, span + 12 * s), tint,
                   strength=1.0)  # the piston
    _plain(painter, brush=tint)
    painter.drawRect(QRectF(x_piston - 3 * s, top - 6 * s, 6 * s, span + 12 * s))
    for k in range(3):  # the length scale from the end wall: 0, half of size_to, size_to
        at = left + length * k / 2.0
        if k == 0:
            label, align = "0, the end wall", Qt.AlignmentFlag.AlignLeft
            where = QRectF(left, bottom + 6 * s, 240 * s, 22 * s)
        else:
            label, align = f"{number(size_to * 1e6 * k / 2.0, 3)} µm", Qt.AlignmentFlag.AlignHCenter
            where = QRectF(at - 80 * s, bottom + 6 * s, 160 * s, 22 * s)
        _text(painter, where, label, 19 * s, theme.DIM, align)
    leg = frame["leg"]
    bath = "insulating wall" if leg["bath"] is None else f"{leg['bath']} bath"
    _text(painter, QRectF(left, bottom + 30 * s, length, 22 * s),
          f"leg {leg['kind']}, {bath}. Molecules' heights spread for the picture only.",
          19 * s, theme.DIM)


def _loop(painter, box, frame, context, s):
    """The P-V loop from the records, L against F, with the quasi-static cycle dashed."""
    plot = box.adjusted(74 * s, 50 * s, -12 * s, -40 * s)
    history = frame["history"]
    run = list(zip(history["length"], history["force"]))
    ideal = [tuple(point) for point in frame["ideal_path"]]
    lengths = [length for length, _ in run + ideal] or [frame["length_m"]]
    low, high = min(lengths), max(lengths)
    pad = 0.05 * (high - low) if high > low else 0.5 * high
    low, high = low - pad, high + pad
    top = 1.1 * max([force for _, force in run + ideal] + [1e-30])

    def at(length, force):
        x = plot.left() + plot.width() * (length - low) / (high - low)
        return QPointF(x, plot.bottom() - plot.height() * force / top)

    _text(painter, QRectF(box.left(), box.top(), box.width(), 36 * s),
          "P-V loop: L against F", 21 * s, theme.INK)
    _plain(painter, pen=QPen(OUTLINE, 1.0 * s))
    painter.drawRect(plot)
    _text(painter, QRectF(plot.left(), plot.bottom() + 6 * s, plot.width(), 22 * s),
          f"L (µm), volume: {number(low * 1e6, 3)} to {number(high * 1e6, 3)}", 19 * s)
    painter.save()
    painter.translate(box.left() + 14 * s, plot.center().y())
    painter.rotate(-90)
    _text(painter, QRectF(-0.5 * plot.height(), -22 * s, plot.height(), 22 * s),
          f"F (pN), pressure: 0 to {number(top * 1e12 / 1.1, 3)}", 19 * s,
          align=Qt.AlignmentFlag.AlignHCenter)
    painter.restore()
    if len(run) >= 2:
        _plain(painter, pen=QPen(TRAIL, 2.0 * s))
        painter.drawPolyline(QPolygonF([at(*point) for point in run]))
    if len(ideal) >= 2:
        path = QPainterPath(at(*ideal[0]))
        for point in ideal[1:]:
            path.lineTo(at(*point))
        _plain(painter, pen=QPen(QColor(234, 236, 240, 170), 1.6 * s, Qt.PenStyle.DashLine))
        painter.drawPath(path)
    if run:
        theme.glow(painter, at(*run[-1]), 4.0 * s, theme.INK, strength=1.0)


def _strip(painter, box, frame, context, s):
    """The temperature against the clock, with each leg's bath shaded and the baths' lines."""
    plot = box.adjusted(74 * s, 28 * s, -12 * s, -28 * s)
    clock_end = context["clock_end"] or 1.0
    low, high = 0.95 * frame["cold_K"], 1.05 * frame["hot_K"]

    def x_of(t):
        return plot.left() + plot.width() * min(max(t / clock_end, 0.0), 1.0)

    def y_of(temperature):
        return plot.bottom() - plot.height() * (temperature - low) / (high - low)

    _text(painter, QRectF(box.left(), box.top(), box.width(), 24 * s),
          "temperature T (K) against the clock t (s); shading: the bath of each leg",
          19 * s, theme.INK)
    _plain(painter, pen=QPen(OUTLINE, 1.0 * s))
    painter.drawRect(plot)
    history = frame["history"]
    times, temps, names = history["time"], history["temperature"], history["bath"]
    for k in range(len(times) - 1):
        if names[k] is None:
            continue
        shade = QColor(_bath_colour(names[k]))
        shade.setAlpha(40)
        _plain(painter, brush=shade)
        painter.drawRect(QRectF(QPointF(x_of(times[k]), plot.top()),
                                QPointF(x_of(times[k + 1]), plot.bottom())))
    for bath_K, colour in ((frame["hot_K"], theme.HOT), (frame["cold_K"], theme.COLD)):
        _plain(painter, pen=QPen(colour, 1.2 * s, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(plot.left(), y_of(bath_K)), QPointF(plot.right(), y_of(bath_K)))
        _text(painter, QRectF(plot.right() - 120 * s, y_of(bath_K) - 20 * s, 116 * s, 18 * s),
              f"{number(bath_K, 4)} K", 17 * s, colour, Qt.AlignmentFlag.AlignRight)
    if len(times) >= 2:
        line = QPolygonF([QPointF(x_of(t), y_of(T)) for t, T in zip(times, temps)])
        _plain(painter, pen=QPen(theme.INK, 2.0 * s))
        painter.drawPolyline(line)
    now = x_of(frame["time_s"])
    _plain(painter, pen=QPen(theme.DIM, 1.0 * s))
    painter.drawLine(QPointF(now, plot.top()), QPointF(now, plot.bottom()))
    _text(painter, QRectF(plot.left(), plot.bottom() + 2 * s, plot.width(), 20 * s),
          f"0 s to {number(clock_end, 4)} s", 17 * s, theme.DIM, Qt.AlignmentFlag.AlignRight)


def _readouts(painter, box, frame, s):
    """The engine's books in the readout face: the state now, work and heat, the first law's
    verdict, and each turn's efficiency as a bar against the quasi-static cycle and Carnot."""
    line_height = 26 * s
    left = QRectF(box.left(), box.top(), 0.53 * box.width(), box.height())
    right = QRectF(box.left() + 0.56 * box.width(), box.top(), 0.44 * box.width(), box.height())
    leg = frame["leg"]
    progress = "" if leg["progress"] is None else f", {100 * leg['progress']:.0f}% through"
    bath = "insulating" if leg["bath"] is None else f"{leg['bath']} bath {number(leg['bath_K'], 4)} K"
    force = "none yet" if frame["force_N"] is None else f"{number(frame['force_N'] * 1e12, 4)} pN"
    law = frame["first_law"]
    lines = [
        (f"t = {number(frame['time_s'], 4)} s; leg {leg['kind']}, {bath}{progress}", theme.INK),
        (f"piston {number(frame['length_m'] * 1e6, 4)} µm; F = {force}; "
         f"T = {number(frame['temperature_K'], 5)} K", theme.INK),
        (f"work by the gas W = {number(frame['work_J'], 4)} J", theme.INK),
        (f"heat from the hot bath {number(frame['heat_hot_J'], 4)} J", theme.INK),
        (f"heat from the cold bath {number(frame['heat_cold_J'], 4)} J", theme.INK),
        (f"first law: dU = {number(law['energy change'], 4)} J; Q - W = "
         f"{number(law['heat less work'], 4)} J; bound {number(law['bound'], 2)} J", theme.DIM),
    ]
    if frame["average_efficiency"] is not None:
        mean, error = frame["average_efficiency"]
        lines.append((f"mean efficiency, {frame['turns']} turns: {number(mean, 4)} ± "
                      f"{number(error, 2)} (standard error)", theme.INK))  # fmt: skip
    for prediction in frame["predictions"]:
        if "bound" in prediction["theory"].lower() and frame["average_efficiency"] is not None:
            # a bound is no prediction of the value: say on which side of it the run lies
            side = "below" if frame["average_efficiency"][0] < prediction["prediction"] else "above"
            lines.append((f"{prediction['theory']}, {number(prediction['prediction'], 4)}: "
                          f"the run lies {side} it", theme.DIM))  # fmt: skip
            continue
        lines.append((f"{prediction['theory']}, {number(prediction['prediction'], 4)}: "
                      f"{prediction['separation']:.2f} sigma, {prediction['verdict']}", theme.DIM))  # fmt: skip
    for index, (text, colour) in enumerate(lines):
        _text(painter, QRectF(left.left(), left.top() + index * line_height, left.width(),
                              line_height), text, 19 * s, colour)  # fmt: skip
    _turn_bars(painter, right, frame, line_height, s)


def _turn_bars(painter, box, frame, line_height, s):
    """Each finished turn's efficiency as a bar on 0 to ETA_SCALE, the quasi-static cycle's
    value dashed and Carnot's bound solid, both marked on every bar's axis."""
    quasi_static = frame["quasi_static_efficiency"][0]
    _text(painter, QRectF(box.left(), box.top(), box.width(), line_height),
          f"efficiency per turn; dashed: quasi-static {number(quasi_static, 4)}; solid: Carnot "
          f"{number(frame['carnot'], 4)}", 17 * s, theme.DIM)  # fmt: skip
    bar_left, bar_width = box.left() + 150 * s, box.width() - 160 * s

    def x_of(eta):
        return bar_left + bar_width * min(max(eta, 0.0), ETA_SCALE) / ETA_SCALE

    turns = frame["finished"][-6:]
    first = len(frame["finished"]) - len(turns) + 1
    rows = max(len(turns), 1)
    top = box.top() + 1.5 * line_height
    for k, turn in enumerate(turns):
        y = top + k * line_height
        eta = turn["efficiency"]
        _text(painter, QRectF(box.left(), y, 150 * s, line_height),
              f"turn {first + k}: " + ("none" if eta is None else number(eta, 4)), 19 * s,
              theme.INK)  # fmt: skip
        if eta is None:
            continue
        _plain(painter, brush=theme.HOT if eta >= quasi_static else theme.COLD)
        painter.drawRect(QRectF(QPointF(bar_left, y + 5 * s),
                                QPointF(x_of(eta), y + line_height - 5 * s)))
    bottom = top + rows * line_height
    _plain(painter, pen=QPen(theme.DIM, 2.0 * s, Qt.PenStyle.DashLine))
    painter.drawLine(QPointF(x_of(quasi_static), top - 4 * s), QPointF(x_of(quasi_static), bottom))
    _plain(painter, pen=QPen(theme.INK, 1.6 * s))
    painter.drawLine(QPointF(x_of(frame["carnot"]), top - 4 * s),
                     QPointF(x_of(frame["carnot"]), bottom))  # fmt: skip


NOTES = (
    "One axis (A12.74): the molecules move along the cylinder's axis only. Each is drawn at its "
    "place on the axis; its height across the cylinder is spread for the picture and carries no "
    "physics.",
    "Colour: each molecule's kinetic energy over k T_c on a log scale from 0.01 to 30 (the "
    "energy ramp of viz/film/theme.py).",
    "The end wall glows hot or cold by the bath of the leg now, grey when it is insulating. The "
    "piston is tinted by the sign of the force on it: amber pushing out, blue pulled in.",
    "The P-V loop is drawn from the engine's records, L against F (volume and pressure, the "
    "cross-section fixed); the dashed path is the quasi-static cycle of the engine's own ideal "
    "cycle.",
    "The readouts are the engine's books: work, heat, the first law's verdict, each turn's "
    "efficiency against the quasi-static cycle and Carnot's bound, with the simulation's "
    "sigma verdicts.",
)
