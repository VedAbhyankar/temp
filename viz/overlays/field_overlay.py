"""The environment's potential and field drawn over a plane: the plane view's, or the
coordinate plane the solid view faces, which it draws by an affine map. Drawing only,
of the samples readings.field_samples reads from the scene (A5.12).

The potential phi is a scalar field, one number at each place. It is drawn as a heat
map, a wash of viridis laid thinly on the paper, dark where phi is low (the bottom of a
well) and light where it is high, with equipotentials, the curves of one phi, as dark
grey lines at evenly spaced values. Evenly spaced equipotentials crowd where the field
is strong, since g = -grad phi: their spacing shows the field's size. Near a point mass
phi falls without end: where the few lowest values reach far below the rest, the
colours start CLIP_FRACTION of the way up the sorted values, and the colour bar's
pointed end says that lower values take its darkest colour.

The field g is a vector field. Its size falls as 1/r^2 near a point mass and spans
orders of magnitude across one view, so an arrow drawn to scale would be invisible in
one place and enormous in another. Each node's arrow is drawn the same length, showing
the field's direction, and coloured by |g| on the inferno colour map (near-black for a
weak field, through crimson, to orange for a strong one), each arrow on a thin white
halo so it reads on the wash beneath it. Where |g| spans more than a factor of
LOG_SPAN the colours follow log |g|, and the colour bar labels the log scale; the few greatest sizes
beside a point mass are clipped as phi's lowest are. A node where the law has no
slope, on a body or on a kink of the taxicab metric (A5.17), has no arrow: a small grey
cross marks it.

Nothing here computes physics: every value drawn is a sample the simulation read out.
The scale, the contour levels and the curves between nodes are drawing: a colour for
a value, and a line where the samples say a level is crossed (marching squares, with
the crossing placed along each cell edge in proportion to the two values there, the
pieces joined into curves and their corners rounded within their cells).
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QBrush,
    QColor,
    QImage,
    QLinearGradient,
    QPainterPath,
    QPen,
    QPolygonF,
    QTransform,
)

from viz.chrome.formatting import number, ticks

# Matplotlib's perceptually uniform maps, sampled at 17 even stops (0, 1/16, ..., 1).
COLOUR_MAPS = {
    "viridis": (
        "#440154", "#48186a", "#472d7b", "#424086", "#3b528b", "#33638d", "#2c728e", "#26828e",
        "#21918c", "#1fa088", "#28ae80", "#3fbc73", "#5ec962", "#84d44b", "#addc30", "#d8e219",
        "#fde725",
    ),
    "inferno": (
        "#000004", "#0b0724", "#210c4a", "#3d0965", "#57106e", "#71196e", "#8a226a", "#a32c61",
        "#bc3754", "#d24644", "#e45a31", "#f1731d", "#f98e09", "#fcac11", "#f9cb35", "#f2ea69",
        "#fcffa4",
    ),
}  # fmt: skip
POTENTIAL_MAP = ("viridis", 0.0, 1.0)  # the map, and the stretch of it used
FIELD_MAP = ("inferno", 0.06, 0.8)  # its pale-yellow end would vanish on paper
WASH = 0.42  # the heat map's opacity: a tint on the paper beneath the scene
CONTOUR = QColor(40, 40, 40, 150)  # the equipotentials' ink
LOG_SPAN = 20.0  # |g| spanning more than this factor is coloured on a log scale
CLIP_FRACTION = 0.04  # the deepest fraction of the nodes' phi drawn in the darkest colour
SAMPLE_PIXELS = 22  # pixels between the nodes sampled for the heat map and the curves, at least
ARROW_PIXELS = 46  # pixels between the field's arrows, about: a whole number of nodes
FIELD_ARROW = 0.7  # an arrow's length, as a fraction of the space between arrows
UNITS = {"m^2/s^2": "J/kg", "m/s^2": "m/s²"}  # the units the legend writes by name
MOST_NODES = 2600  # the most nodes one sampling of the field asks for
SPARE_NODES = 3  # nodes sampled beyond each edge, so a short pan needs no new samples
BAR = (150, 9)  # a colour bar's length and thickness, in pixels


def unit_text(unit):
    """A sample's unit as the legend writes it: J/kg for a potential, m/s² for a field."""
    return UNITS.get(unit, unit or "")


def colour_at(name, t, alpha=255):
    """The colour of the map `name` at the fraction t in [0, 1], between its stops."""
    stops = COLOUR_MAPS[name]
    t = min(max(t, 0.0), 1.0) * (len(stops) - 1)
    k = min(int(t), len(stops) - 2)
    low, high = QColor(stops[k]), QColor(stops[k + 1])
    f = t - k
    return QColor(
        round(low.red() + f * (high.red() - low.red())),
        round(low.green() + f * (high.green() - low.green())),
        round(low.blue() + f * (high.blue() - low.blue())),
        alpha,
    )


def mapped(choice, t, alpha=255):
    """The colour for the fraction t along a (map, start, end) choice."""
    name, start, end = choice
    return colour_at(name, start + (end - start) * min(max(t, 0.0), 1.0), alpha)


class ColourScale:
    """Values from `low` to `high` laid along a colour map: linearly, or by their
    logarithm when `log`. `clipped` is (below, above): whether values exist beyond
    each end, drawn in that end's colour."""

    __slots__ = ("low", "high", "log", "clipped")

    def __init__(self, low, high, log=False, clipped=(False, False)):
        self.low, self.high, self.log, self.clipped = low, high, log, clipped

    @classmethod
    def for_sizes(cls, values):
        """A scale for the sizes |g| at the nodes, from the least to the greatest; where
        the few greatest reach far beyond the rest, as beside a point mass where |g|
        grows without end, up to the size CLIP_FRACTION from the top, so those few do
        not take every colour. Log when it spans more than LOG_SPAN, else linear."""
        ordered = sorted(values)
        low, high = ordered[0], ordered[-1]
        kept = ordered[int((1.0 - CLIP_FRACTION) * (len(ordered) - 1))]
        clipped = high - kept > kept - low
        if clipped:
            high = kept
        log = low > 0.0 and high / low > LOG_SPAN
        return cls(low, high, log=log, clipped=(False, clipped))

    @classmethod
    def for_potential(cls, values):
        """A scale for phi at the nodes, from the least to the greatest; where the few
        least reach far below the rest, as in the well of a point mass, from the value
        CLIP_FRACTION of the way up, so the bottom of a well does not take every
        colour."""
        ordered = sorted(values)
        low, high = ordered[0], ordered[-1]
        kept = ordered[int(CLIP_FRACTION * (len(ordered) - 1))]
        clipped = kept - low > high - kept
        return cls(kept if clipped else low, high, clipped=(clipped, False))

    @property
    def flat(self):
        """Whether the scale holds one value: its ends apart by no more than rounding."""
        return not self.high - self.low > 1e-9 * max(abs(self.high), abs(self.low))

    def fraction(self, value):
        """Where `value` lies along the scale, 0 at the low end and 1 at the high."""
        if self.flat:
            return 0.5
        if self.log:
            value = max(value, self.low)
            t = math.log(value / self.low) / math.log(self.high / self.low)
        else:
            t = (value - self.low) / (self.high - self.low)
        return min(max(t, 0.0), 1.0)

    def ticks(self, target=4):
        """[(value, fraction)] to label the bar: powers of ten on a log scale (with 2
        and 5 between them when it spans little), 1-2-5 steps on a linear one."""
        if self.flat:
            return [(self.low, 0.5)]
        if not self.log:
            return [(v, self.fraction(v)) for v in ticks(self.low, self.high, target)]
        first, last = math.floor(math.log10(self.low)), math.ceil(math.log10(self.high))
        found = []
        multiples = (1.0,) if last - first > 2 else (1.0, 2.0, 5.0)
        for power in range(first, last + 1):
            for m in multiples:
                value = m * 10.0**power
                if self.low * (1 - 1e-9) <= value <= self.high * (1 + 1e-9):
                    found.append((value, self.fraction(value)))
        return found or [(self.low, 0.0), (self.high, 1.0)]


def potential_scale(samples):
    values = [v for row in samples["phi"] for v in row if v is not None]
    return ColourScale.for_potential(values) if values else None


def field_scale(samples):
    values = [v for row in samples["g_size"] for v in row if v is not None]
    return ColourScale.for_sizes(values) if values else None


def contour_levels(scale, target=10):
    """The values of phi the equipotentials are drawn at: 1-2-5 steps inside the scale."""
    if scale is None or scale.flat:
        return []
    return [v for v in ticks(scale.low, scale.high, target) if scale.low < v < scale.high]


CORNERS = ((0, 0), (1, 0), (1, 1), (0, 1))  # a cell's corners, counterclockwise from (i, j)
EDGES = (("h", 0, 0), ("v", 1, 0), ("h", 0, 1), ("v", 0, 0))  # edge k joins corners k, k + 1


def _crossing(xs, ys, values, edge, level):
    """Where the level is crossed along a grid edge: ("h", i, j) from node (i, j) to
    (i + 1, j), ("v", i, j) from (i, j) to (i, j + 1), in proportion to the values at
    its ends. Worked out from the edge's lower node in both cells beside it, so that
    the two cells' curves meet exactly."""
    kind, i, j = edge
    i2, j2 = (i + 1, j) if kind == "h" else (i, j + 1)
    va, vb = values[j][i], values[j2][i2]
    f = 0.5 if vb == va else (level - va) / (vb - va)
    return xs[i] + f * (xs[i2] - xs[i]), ys[j] + f * (ys[j2] - ys[j])


def contour_pieces(xs, ys, values, level):
    """The equipotential at `level` through the grid as pairs of the grid edges it
    crosses, one pair per cell it passes: marching squares, a cell with a corner of no
    value left out, and a saddle (two opposite corners above, two below) resolved by
    the mean of its four corners."""
    found = []
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            corners = [values[j + dj][i + di] for di, dj in CORNERS]
            if any(v is None for v in corners):
                continue
            above = [v >= level for v in corners]
            if all(above) or not any(above):
                continue
            edges = [
                (kind, i + di, j + dj)
                for k, (kind, di, dj) in enumerate(EDGES)
                if above[k] != above[(k + 1) % 4]
            ]
            if len(edges) == 2:
                found.append((edges[0], edges[1]))
            elif (sum(corners) / 4.0 >= level) == above[0]:  # the centre joins corners 0, 2
                found += [(edges[0], edges[1]), (edges[2], edges[3])]
            else:
                found += [(edges[3], edges[0]), (edges[1], edges[2])]
    return found


def contour_lines(xs, ys, values, level):
    """The equipotential at `level` as polylines in metres, [[(x, y), ...]]: the cells'
    pieces joined end to end where they share a grid edge."""
    links = {}
    for a, b in contour_pieces(xs, ys, values, level):
        links.setdefault(a, []).append(b)
        links.setdefault(b, []).append(a)
    lines, seen = [], set()
    ends = [e for e, found in links.items() if len(found) == 1]  # open curves first
    for start in ends + list(links):
        if start in seen:
            continue
        chain, here, before = [start], start, None
        seen.add(start)
        while True:
            onward = [e for e in links[here] if e != before and e not in seen]
            if not onward:
                if start in links[here] and len(chain) > 2:
                    chain.append(start)  # a closed curve comes back to where it began
                break
            before, here = here, onward[0]
            chain.append(here)
            seen.add(here)
        lines.append([_crossing(xs, ys, values, e, level) for e in chain])
    return lines


def smooth_path(points):
    """A path through the polyline `points`, its corners rounded: straight to the first
    midpoint, then a quadratic curve through each midpoint with the vertex between them
    as its control. It keeps within the polyline's cells, so within the grid's own
    reach of the samples."""
    path = QPainterPath()
    if len(points) < 3:
        path.moveTo(points[0])
        for p in points[1:]:
            path.lineTo(p)
        return path
    closed = points[0] == points[-1]
    if closed:
        points = points[:-1]
        middles = [(points[k] + points[(k + 1) % len(points)]) / 2 for k in range(len(points))]
        path.moveTo(middles[-1])
        for k, p in enumerate(points):
            path.quadTo(p, middles[k])
        return path
    path.moveTo(points[0])
    for k in range(1, len(points) - 1):
        path.quadTo(points[k], (points[k] + points[k + 1]) / 2)
    path.lineTo(points[-1])
    return path


def draw_heat_map(painter, to_screen, samples, scale):
    """phi as a wash of colour: an image with a pixel per node, drawn smoothly over the
    nodes' cells, mapped onto the screen as `to_screen` draws the plane's points, (a, b)
    to (px, py): a rectangle in the plane view, a parallelogram on a plane of the solid
    view, which draws a plane by an affine map. A node on top of a body, where phi has
    no value, falling without end toward it, takes the scale's lowest colour, as every
    value below the scale does."""
    xs, ys, phi = samples["xs"], samples["ys"], samples["phi"]
    if scale is None or len(xs) < 2 or len(ys) < 2:
        return
    image = QImage(len(xs), len(ys), QImage.Format.Format_ARGB32_Premultiplied)
    alpha = round(255 * WASH)
    deepest = mapped(POTENTIAL_MAP, 0.0, alpha)
    for j, row in enumerate(phi):
        for i, value in enumerate(row):
            colour = (
                deepest if value is None else mapped(POTENTIAL_MAP, scale.fraction(value), alpha)
            )
            image.setPixelColor(i, j, colour)
    dx, dy = xs[1] - xs[0], ys[1] - ys[0]
    corner = to_screen(xs[0] - 0.5 * dx, ys[0] - 0.5 * dy)  # pixel (0, 0)'s outer corner
    along = to_screen(xs[0] + 0.5 * dx, ys[0] - 0.5 * dy)  # one pixel on along the first axis
    up = to_screen(xs[0] - 0.5 * dx, ys[0] + 0.5 * dy)  # and along the second
    mapping = QTransform(
        along[0] - corner[0], along[1] - corner[1],
        up[0] - corner[0], up[1] - corner[1],
        corner[0], corner[1],
    )  # fmt: skip
    painter.save()
    painter.setRenderHint(painter.RenderHint.SmoothPixmapTransform)
    painter.setTransform(mapping, True)
    painter.drawImage(QRectF(0.0, 0.0, len(xs), len(ys)), image)
    painter.restore()


def draw_contours(painter, to_screen, samples, levels):
    """The equipotentials at `levels`, thin dark grey curves."""
    painter.setPen(QPen(CONTOUR, 1.0))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for level in levels:
        for line in contour_lines(samples["xs"], samples["ys"], samples["phi"], level):
            if len(line) > 1:
                painter.drawPath(smooth_path([QPointF(*to_screen(*p)) for p in line]))


def arrow_polygon(tail, tip, head_length, head_width, notch=0.25):
    """A filled arrowhead at `tip` pointing away from `tail`: a dart, its back notched
    by `notch` of its length, so the head reads as a point."""
    dx, dy = tip.x() - tail.x(), tip.y() - tail.y()
    length = math.hypot(dx, dy) or 1.0
    ux, uy = dx / length, dy / length
    back = QPointF(tip.x() - head_length * ux, tip.y() - head_length * uy)
    inner = QPointF(back.x() + notch * head_length * ux, back.y() + notch * head_length * uy)
    half = 0.5 * head_width
    return QPolygonF(
        [
            tip,
            QPointF(back.x() + half * uy, back.y() - half * ux),
            inner,
            QPointF(back.x() - half * uy, back.y() + half * ux),
        ]
    )


def draw_field_arrows(painter, to_screen, offset, samples, scale):
    """g as arrows of one length, about ARROW_PIXELS apart at whole numbers of nodes,
    each centred on its node, pointing along g as `offset` draws a step on the screen
    and coloured by |g| on `scale`; a grey cross where g has no value. One length in the
    scene: in the solid view an arrow along the line of sight is foreshortened, as any
    vector is. Returns [(centre, tail, tip, (i, j))] for each arrow drawn, so that a
    pointer over one can be given its node's values."""
    xs, ys = samples["xs"], samples["ys"]
    if len(xs) < 2 or len(ys) < 2:
        return []
    origin = to_screen(xs[0], ys[0])
    node = max(
        math.dist(origin, to_screen(xs[1], ys[0])), math.dist(origin, to_screen(xs[0], ys[1]))
    )
    every = max(1, round(ARROW_PIXELS / max(node, 1e-9)))
    length = FIELD_ARROW * every * node
    head = min(9.0, 0.36 * length)
    halo = QPen(QColor(255, 255, 255, 215), 3.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
    cross = QPen(QColor(110, 110, 110, 200), 1.2)
    drawn = []
    start_i = _anchored(xs, every)
    start_j = _anchored(ys, every)
    for j in range(start_j, len(ys), every):
        for i in range(start_i, len(xs), every):
            centre = QPointF(*to_screen(xs[i], ys[j]))
            g = samples["g"][j][i]
            if g is None:
                painter.setPen(cross)
                painter.drawLine(centre + QPointF(-2.5, -2.5), centre + QPointF(2.5, 2.5))
                painter.drawLine(centre + QPointF(-2.5, 2.5), centre + QPointF(2.5, -2.5))
                continue
            px, py = offset(*g)
            size = samples["g_size"][j][i]
            colour = mapped(FIELD_MAP, scale.fraction(size))
            if math.hypot(px, py) < 0.06 * size or not size > 0.0 or not math.isfinite(size):
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QBrush(colour))
                painter.drawEllipse(centre, 1.8, 1.8)
                continue
            ux, uy = px / size, py / size
            tail = QPointF(centre.x() - 0.5 * length * ux, centre.y() - 0.5 * length * uy)
            tip = QPointF(centre.x() + 0.5 * length * ux, centre.y() + 0.5 * length * uy)
            seen = math.hypot(tip.x() - tail.x(), tip.y() - tail.y())
            dart = min(head, 0.55 * seen)  # a foreshortened arrow keeps a head it can hold
            back = (tip.x() - tail.x()) / seen, (tip.y() - tail.y()) / seen
            neck = QPointF(tip.x() - 0.8 * dart * back[0], tip.y() - 0.8 * dart * back[1])
            head_shape = arrow_polygon(tail, tip, dart, 0.9 * dart)
            painter.setPen(halo)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawLine(tail, neck)
            painter.setPen(QPen(QColor(255, 255, 255, 215), 1.6, Qt.PenStyle.SolidLine,
                                Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))  # fmt: skip
            painter.drawPolygon(head_shape)
            painter.setPen(QPen(colour, 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap))
            painter.drawLine(tail, neck)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(colour))
            painter.drawPolygon(head_shape)
            drawn.append((centre, tail, tip, (i, j)))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    return drawn


def _anchored(values, every):
    """The first node index to draw an arrow at, so arrows sit at the nodes whose
    index from the lattice's origin is a multiple of `every`: panning keeps them where
    they are in the scene."""
    if len(values) < 2:
        return 0
    step = values[1] - values[0]
    if step == 0.0:
        return 0
    first = round(values[0] / step)
    return (-first) % every


def draw_colour_bar(painter, rect, scale, choice, title, ink, marks=(), wash=1.0):
    """A colour bar in `rect`: the map's colours from the scale's low end at the left to
    its high end at the right, `title` above, tick values below, small marks at the
    values in `marks` (the equipotentials' levels), and a point at the low end where
    the scale is clipped there. `wash` draws the colours at the heat map's opacity."""
    metrics = painter.fontMetrics()
    painter.setPen(ink)
    painter.drawText(QPointF(rect.left(), rect.top() - 4), title)
    gradient = QLinearGradient(rect.topLeft(), rect.topRight())
    for k in range(17):  # one value everywhere: the one colour it is drawn in
        t = 0.5 if scale.flat else k / 16
        gradient.setColorAt(k / 16, mapped(choice, t, round(255 * wash)))
    painter.setPen(QPen(QColor(ink.red(), ink.green(), ink.blue(), 120), 0.8))
    painter.setBrush(QBrush(gradient))
    painter.drawRect(rect)
    for end, clipped in enumerate(scale.clipped):  # a point beyond each clipped end
        if not clipped:
            continue
        edge, out = (rect.left(), -7.0) if end == 0 else (rect.right(), 7.0)
        point = QPolygonF(
            [
                QPointF(edge + out, rect.center().y()),
                QPointF(edge, rect.top()),
                QPointF(edge, rect.bottom()),
            ]
        )
        painter.setBrush(QBrush(mapped(choice, float(end), round(255 * wash))))
        painter.drawPolygon(point)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(40, 40, 40, 170), 1.0))
    for value in marks:
        x = rect.left() + scale.fraction(value) * rect.width()
        painter.drawLine(QPointF(x, rect.top()), QPointF(x, rect.top() + 3))
    placed = []
    for value, t in scale.ticks():
        x = rect.left() + t * rect.width()
        text = number(value, 3)
        wide = metrics.horizontalAdvance(text)
        left = min(max(x - 0.5 * wide, rect.left() - 4), rect.right() + 4 - wide)
        if placed and left < placed[-1] + 4:
            continue
        placed.append(left + wide)
        painter.setPen(QPen(ink, 1.0))
        painter.drawLine(QPointF(x, rect.bottom()), QPointF(x, rect.bottom() + 3))
        painter.drawText(QPointF(left, rect.bottom() + 4 + metrics.ascent()), text)
