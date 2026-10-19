"""The layout "slinky weight": the falling slinky of viz/film/slinky.py with a weight at its end,
hung from a ceiling over a floor, and the twin beside it, a rigid body of the same total mass
released at once (A5 relaxed; A9.30).

The coils, their rings and helices, the news of the release and the heights' plot are the
slinky layout's own drawing. Added here: the ceiling and the floor as lines, the weight as a
block at the bottom coil, the twin as a block at its place, and the readouts of the formulas
(engine/tier9_oscillation/falling_slinky.py) beside the run's own watches. Drawing only: every
number is read from simulation/film_readings.py, which reads the scene.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QPen

from simulation import film_readings
from viz.film import slinky, theme
from viz.formatting import number

BLOCK = 0.09  # a block's width, as a share of the view's width
WEIGHT = theme.HOT  # the weight: amber, as the bottom is in the slinky's plot
NOTES = (
    "The ceiling is the top spring's fixed point, 3.5 m up, and the floor lies 1.0 m below the "
    "weight's start. The weight is a block at the bottom coil; the twin is a block of the same "
    "total mass as the slinky and its weight, released at once beside it.",
    "The formulas are the closed forms of falling_slinky with the model slinky's record: the "
    "collapse time sqrt(m (m + 3 M) / (3 k (m + M))), the weight's landing sqrt(t_c^2 + 2 h / g), "
    "the twin's sqrt(2 h / g), with g the Earth's pull from the planet record. The run's times "
    "are the scene's own watches, with the window the scene proves for each.",
)


def _rect(whole, key):
    x0, y0, x1, y1 = slinky.REGIONS[key]
    return QRectF(x0 * whole.width(), y0 * whole.height(), (x1 - x0) * whole.width(),
                  (y1 - y0) * whole.height())  # fmt: skip


def draw(painter, scene, shot, context):
    """One frame: the coils, weight, twin, ceiling and floor; the heights' plot; the readouts."""
    width, height = context["size"]
    whole = QRectF(0.0, 0.0, width, height)
    s = height / 1080.0
    frame = film_readings.slinky_frame(scene)
    weights = film_readings.hanging_weight_frame(scene)
    _view(painter, _rect(whole, "view"), frame, weights, s)
    slinky._plot(painter, _rect(whole, "plot"), frame, s, context["clock_end"])
    _readouts(painter, _rect(whole, "readouts"), weights, s)
    slinky._text(painter, _rect(whole, "clock"), f"t = {frame['time_s'] * 1e3:.2f} ms", 32 * s,
                 theme.DIM, Qt.AlignmentFlag.AlignRight)  # fmt: skip


def _view(painter, box, frame, weights, s):
    ceiling, floor = weights["ceiling_m"], weights["floor_m"]
    low, high = floor - 0.05, ceiling + 0.1  # metres: the view's lower and upper edges
    scale = box.height() / (high - low)  # px per metre, the whole height from floor to ceiling
    axis = box.left() + 0.4 * box.width()

    def centre(x, y):
        return QPointF(axis + x * scale, box.bottom() - (y - low) * scale)

    painter.setPen(QPen(slinky.OUTLINE, 1.5 * s))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(box)
    painter.save()
    painter.setClipRect(box)
    y = centre(0.0, ceiling).y()
    painter.setPen(QPen(theme.DIM, 3.0 * s))
    painter.drawLine(QPointF(box.left(), y), QPointF(box.right(), y))
    slinky._text(painter, QRectF(box.left() + 8 * s, y + 4 * s, 300 * s, 24 * s),
                 "ceiling, 3.5 m up", 18 * s, theme.DIM)
    y = centre(0.0, floor).y()
    painter.setPen(QPen(theme.INK, 3.0 * s))
    painter.drawLine(QPointF(box.left(), y), QPointF(box.right(), y))
    slinky._text(painter, QRectF(box.right() - 420 * s, y - 28 * s, 412 * s, 24 * s),
                 "floor, 1.0 m below the weight's start", 18 * s, theme.INK,
                 Qt.AlignmentFlag.AlignRight)
    slinky._helix_and_rings(painter, box, frame, s, centre, scale)
    block = BLOCK * box.width()
    rigid = frame["rigid_place_m"]
    if rigid is not None:  # the twin: a block of the same total mass, from its centre
        p = centre(rigid[0], rigid[1])
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(slinky.RIGID)
        painter.drawRect(QRectF(p.x() - block / 2, p.y() - block / 2, block, block))
    bottom = frame["coils"][-1]["place_m"]  # the weight: a block below the bottom coil's ring
    p = centre(bottom[0], bottom[1])
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(WEIGHT)
    painter.drawRect(QRectF(p.x() - block / 2, p.y() - 0.5 * block, block, block))
    front = frame["front"]
    if front is not None:  # the news of the release: the lowest coil moved more than 1 mm
        y = centre(0.0, front["height_m"]).y()
        painter.setPen(QPen(theme.INK, 1.0 * s, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(box.left(), y), QPointF(box.right(), y))
    painter.restore()
    slinky._text(painter, QRectF(box.left(), box.top() - 34 * s, box.width(), 26 * s),
                 f"{len(frame['coils'])} coils, a weight of {number(weights['weight_kg'], 3)} kg "
                 f"at the bottom, a rigid twin of the total mass beside", 18 * s, theme.INK)
    slinky._legend(painter, QRectF(box.left(), box.bottom() + 8 * s, box.width(), 24 * s), s)


def _readouts(painter, box, weights, s):
    run, formula = weights["run"], weights["formula"]
    moves, lands, twin = run["weight_moves"], run["weight_lands"], run["twin_lands"]

    def run_text(found):
        if found is None:
            return "not yet"
        return f"{number(found['noticed_s'], 4)} s"

    err = weights["model_error"]

    def error_text(key):
        if err is None:
            return "chain error: no record at this count"
        value, radius = err[key]
        sign = "-" if value < 0 else "+"
        return (f"  chain's error at {weights['coils']} coils: {sign}{number(abs(value), 4)} "
                f"+- {number(radius, 2)} s (est.)")

    lines = [
        f"weight starts to fall: run {run_text(moves)}, formula {number(formula['t_c_s'], 4)} s",
        error_text("collapse_error_s"),
        f"weight lands: run {run_text(lands)}, formula {number(formula['landing_s'], 4)} s",
        error_text("landing_error_s"),
        f"rigid twin lands: run {run_text(twin)}, formula {number(formula['twin_landing_s'], 4)} s",
        "  (the twin is one body: no chain error)",
    ]
    if err is not None:
        lines.append(f"  O(1/N) from {weights['coils']} and {err['from_coils']} coils: estimate, "
                     "not a bound")
    for k, text in enumerate(lines):
        slinky._text(painter, QRectF(box.left(), box.top() + k * 26 * s, box.width(), 24 * s),
                     text, 17 * s, theme.INK if k == 0 else theme.DIM)  # fmt: skip
