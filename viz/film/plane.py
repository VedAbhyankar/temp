"""The layout "plane": a scene's bodies drawn on its axes, with their paths, velocities and readings.

The generic layout of the language's films (a program with no `shot` is shown by one plane shot over the whole run).
It is drawn on white with dark text. On two or more axes the first axis runs across and the second up; on one axis
the axis runs up. The view is the rectangle that holds every body's whole path (the shot's "bounds", set by the
renderer from the run; the paths so far where it is absent), drawn to one scale on both axes: the box takes the
shape of the motion, so a drop is a tall box and a throw a wide one, and ticks and grid lines stand in metres.

Each body is a shaded disc at its place, its name beside it (placed clear of the other names), an arrow for its
velocity, a solid trail behind it and the rest of its path ahead as a thin dotted line. A ring marks a body at an
event the scene's watches noticed. Beside the view stand the clock and, for each body, its place and its speed;
below it, the film's timeline.

Smooth motion. The scene steps at its own `step`, which is not the film's frame time. A frame is drawn at its own
clock, between two of the scene's samples (the trace holds a sample at every step boundary, with x and v): the
place is the cubic through the two samples' places and velocities (exact for a constant acceleration), the velocity
is the line between their velocities. This only places the picture between recorded states; no physics is computed
here, and a frame at a step boundary shows that sample as it is.

Drawing only: every number is the simulation's reading (scene.reading, scene.trace), in SI units.
"""

import math
from bisect import bisect_right

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QFontMetricsF, QPainterPath, QPen, QPolygonF, QRadialGradient

from simulation.observables import film_readings
from viz.film import theme

NOTES = (
    "The plane layout draws each body as a disc at its place on the scene's axes, drawn to one scale on both axes "
    "(a scene of one axis has its axis upward), with the trail the body has made behind it, the rest of its path "
    "ahead as a dotted line, and an arrow for its velocity. The view holds every body's whole path; its ticks are "
    "in metres.",
    "Beside the view stand the scene's clock and, for each body, its place and its speed, as the simulation reads "
    "them at that moment, rounded to the digits the view's span can show. Each frame is placed at its own clock "
    "between two of the scene's recorded steps, by the cubic through their places and velocities.",
)
TRAIL_POINTS = 700  # a path's points drawn at most, the last always among them
GHOST_POINTS = 500  # the points kept of a body's whole path
AXIS_NAMES = ("x", "y", "z", "w")
MIN_ACROSS = 0.45  # the across span of a motion with none, as a share of the up span (the box is not a sliver)
FILL = 0.94  # the share of the view region the box takes


# ---- the scene's samples between steps ---------------------------------------------------------------------------


def sample(trace, axes, clock):
    """(place, velocity) of a body at `clock`, as plain floats per axis: between the two samples of its trace that
    hold the clock, the Hermite cubic through their places and velocities for the place and the line between their
    velocities for the velocity. Before the first sample and after the last, that sample."""
    times = trace.time
    count = len(times)
    if count == 0:
        return [0.0] * axes, [0.0] * axes
    hi = bisect_right(times, clock)
    if hi >= count:
        i = count - 1
        return ([trace.column("x", a)[i] for a in range(axes)], [trace.column("v", a)[i] for a in range(axes)])
    if hi == 0:
        return ([trace.column("x", a)[0] for a in range(axes)], [trace.column("v", a)[0] for a in range(axes)])
    lo = hi - 1
    h = times[hi] - times[lo]
    if h <= 0.0:  # a body moved by hand has two samples at one moment: the later
        return ([trace.column("x", a)[hi] for a in range(axes)], [trace.column("v", a)[hi] for a in range(axes)])
    s = (clock - times[lo]) / h
    h00, h10 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s
    h01, h11 = -2 * s**3 + 3 * s**2, s**3 - s**2
    place, velocity = [], []
    for a in range(axes):
        x, v = trace.column("x", a), trace.column("v", a)
        place.append(h00 * x[lo] + h10 * h * v[lo] + h01 * x[hi] + h11 * h * v[hi])
        velocity.append(v[lo] + s * (v[hi] - v[lo]))
    return place, velocity


def _speed(velocity):
    return math.sqrt(sum(p * p for p in velocity))


def paths(scene):
    """Each body's trail so far: (name, [[axis 0 values], [axis 1 values], ...])."""
    out = []
    for name, trace in film_readings.plane_traces(scene):
        out.append((name, [list(trace.column("x", axis)) for axis in range(scene.axes)]))
    return out


def bounds_of(scene):
    """The whole of every path and fixed anchor so far: [(low, high)] per axis; None before any sample."""
    box = None
    for _, columns in paths(scene):
        for axis, column in enumerate(columns):
            if not column:
                continue
            if box is None:
                box = [None] * len(columns)
            low, high = min(column), max(column)
            box[axis] = (low, high) if box[axis] is None else (min(box[axis][0], low), max(box[axis][1], high))
    for _, coords in film_readings.plane_anchors(scene):
        if box is None:
            box = [(c, c) for c in coords]
        else:
            for axis, c in enumerate(coords[: len(box)]):
                box[axis] = (c, c) if box[axis] is None else (min(box[axis][0], c), max(box[axis][1], c))
    return box


def _thinned(values, limit):
    stride = max(1, -(-len(values) // limit))
    kept = list(range(0, len(values), stride))
    if kept and kept[-1] != len(values) - 1:
        kept.append(len(values) - 1)
    return kept


def _events(scene):
    """The events the scene's watches noticed: [(clock, body name, place)], the body the watch names first."""
    out = []
    objects = {obj.id: obj for obj in scene.objects()}
    for occurrence in scene.occurrences():
        ids = occurrence.watch.object_ids
        if not ids or ids[0] not in objects:
            continue
        clock = occurrence.noticed.value
        place, _ = sample(scene.trace(ids[0]), scene.axes, clock)
        out.append((clock, objects[ids[0]].name, place))
    return out


def fit_scene(scene, film):
    """Set what each plane shot of `film` that has none takes from `scene`, a scene run to the furthest clock the
    film reaches: "bounds" (the whole of every path), "ghost" (each body's whole path, thinned), "vmax" (the
    greatest speed of any body) and "events" (what the watches noticed). The view then holds every body's whole path
    in every frame, and the arrows share one scale."""
    shots = [shot for shot in film["shots"] if shot["layout"] == "plane" and "bounds" not in shot]
    if not shots:
        return
    box = bounds_of(scene)
    ghost, vmax = [], 0.0
    for name, trace in film_readings.plane_traces(scene):
        columns = [list(trace.column("x", axis)) for axis in range(scene.axes)]
        speeds = [_speed([trace.column("v", a)[i] for a in range(scene.axes)]) for i in _thinned(trace.time, 4000)]
        vmax = max([vmax, *speeds])
        keep = _thinned(columns[0], GHOST_POINTS) if columns else []
        ghost.append((name, [[column[i] for i in keep] for column in columns]))
    events = _events(scene)
    for shot in shots:
        if box is not None:
            shot["bounds"] = box
        shot["ghost"], shot["vmax"], shot["events"] = ghost, vmax, events


def fit(make_scene, film):
    """fit_scene on a fresh scene run to the furthest clock the film reaches."""
    if not [shot for shot in film["shots"] if shot["layout"] == "plane" and "bounds" not in shot]:
        return
    end = max(shot["clock"][1] for shot in film["shots"])
    scene = make_scene()
    while scene.time.value < end - 1e-15 * max(end, 1e-300) and not scene.stopped:
        scene.step()
    fit_scene(scene, film)


# ---- the view ----------------------------------------------------------------------------------------------------


def _nice_step(span, count=6):
    """A step of 1, 2 or 5 times a power of ten giving about `count` ticks over `span`."""
    raw = span / count
    power = 10.0 ** math.floor(math.log10(raw))
    for factor in (1.0, 2.0, 5.0, 10.0):
        if raw <= factor * power:
            return factor * power
    return 10.0 * power


def _ticks(low, high, count=6):
    step = _nice_step(high - low, count)
    first = math.ceil(low / step - 1e-9) * step
    return [first + k * step for k in range(int((high - first) / step + 1e-9) + 1)], step


def _tick_label(value, step):
    decimals = max(0, -math.floor(math.log10(step) + 1e-9))
    text = f"{value:.{decimals}f}"
    return text[1:] if False else ("0" if float(text) == 0.0 else text.replace("-", "−"))


def _decimals(span):
    """The digits after the point that show about four significant digits of a length of `span`."""
    return min(9, max(0, 3 - math.floor(math.log10(span)))) if span > 0 else 3


def rounded(value, decimals):
    """`value` rounded to `decimals` places, with a true minus sign and no sign on a zero."""
    text = f"{value:.{decimals}f}"
    return text.lstrip("-") if float(text) == 0.0 else text.replace("-", "\u2212")


class View:
    """The view of one frame: the box, the scale and the map from a place to a point of the frame."""

    def __init__(self, scene, shot, size):
        width, height = size
        self.s = height / 1080.0
        s = self.s
        self.axes = scene.axes
        self.region = QRectF(0.075 * width, 0.15 * height, 0.665 * width, 0.69 * height)
        given = shot.get("bounds")
        limits = [tuple(b) for b in given] if given else bounds_of(scene)
        if limits is None:
            limits = [(0.0, 1.0)] * self.axes
        limits = list(limits) + [(-0.5, 0.5)] * (2 - len(limits))
        self.up = 1 if self.axes > 1 else 0
        self.across = 0 if self.axes > 1 else None
        lo_u, hi_u = limits[self.up]
        if hi_u - lo_u <= 0.0:
            lo_u, hi_u = lo_u - 0.5, hi_u + 0.5
        pad = 0.07 * (hi_u - lo_u)
        self.u0, self.u1 = lo_u - pad, hi_u + pad
        up_span = self.u1 - self.u0
        self.across_real = False
        if self.across is None:
            self.a0 = self.a1 = 0.0
            a_span = MIN_ACROSS * up_span
        else:
            lo_a, hi_a = limits[self.across]
            real = hi_a - lo_a
            self.across_real = real > 0.02 * up_span  # a column of a motion straight up and down has no across axis
            if real <= 0.0:
                lo_a, hi_a = lo_a - 0.5 * up_span * MIN_ACROSS, hi_a + 0.5 * up_span * MIN_ACROSS
            pad = 0.07 * (hi_a - lo_a)
            self.a0, self.a1 = lo_a - pad, hi_a + pad
            a_span = self.a1 - self.a0
            if a_span < MIN_ACROSS * up_span:  # keep the box from being a sliver: widen about its middle
                mid = 0.5 * (self.a0 + self.a1)
                self.a0, self.a1 = mid - 0.5 * MIN_ACROSS * up_span, mid + 0.5 * MIN_ACROSS * up_span
                a_span = self.a1 - self.a0
            if up_span < 0.36 * a_span:  # keep wide/1D scenes from collapsing into a thin horizontal strip
                mid_u = 0.5 * (self.u0 + self.u1)
                half_u = 0.5 * 0.36 * a_span
                self.u0, self.u1 = mid_u - half_u, mid_u + half_u
                up_span = self.u1 - self.u0
        self.scale = min(FILL * self.region.width() / a_span, FILL * self.region.height() / up_span)
        w, h = self.scale * a_span, self.scale * up_span
        gap, side = 0.06 * width, 0.17 * width
        axis_room = 84 * s  # the left tick labels
        group = axis_room + w + gap + side  # the view and the readings beside it, centred together
        self.left = 0.5 * (width - group)
        c = self.region.center()
        self.box = QRectF(self.left + axis_room, c.y() - 0.5 * h, w, h)
        self.side_x, self.side_right = self.box.right() + gap, self.box.right() + gap + side
        self.right = self.side_right
        self.decimals = _decimals(max(up_span, a_span))

    def point(self, values):
        y = self.box.bottom() - (values[self.up] - self.u0) * self.scale
        if self.across is None:
            return QPointF(self.box.center().x(), y)
        return QPointF(self.box.left() + (values[self.across] - self.a0) * self.scale, y)

    def inside(self, point):
        return self.box.adjusted(-2, -2, 2, 2).contains(point)


def _draw_axes(painter, view, palette):
    s, box = view.s, view.box
    painter.setBrush(Qt.BrushStyle.NoBrush)
    ups, up_step = _ticks(view.u0, view.u1, 7 if box.height() > 500 * s else 5)
    painter.setFont(theme.sans(19 * s))
    metrics = QFontMetricsF(painter.font())
    for value in ups:  # the upward axis
        values = [0.0] * view.axes
        values[view.up] = value
        y = view.point(values).y()
        painter.setPen(QPen(palette.rule if value == 0 else palette.grid, (1.8 if value == 0 else 1.2) * s))
        painter.drawLine(QPointF(box.left(), y), QPointF(box.right(), y))
        text = _tick_label(value, up_step)
        painter.setPen(palette.dim)
        painter.drawText(QPointF(box.left() - 14 * s - metrics.horizontalAdvance(text), y + 6.5 * s), text)
    if view.across is not None and view.across_real:
        acs, a_step = _ticks(view.a0, view.a1, 7)
        for value in acs:
            values = [0.0] * view.axes
            values[view.across] = value
            x = view.point(values).x()
            painter.setPen(QPen(palette.rule if value == 0 else palette.grid, (1.8 if value == 0 else 1.2) * s))
            painter.drawLine(QPointF(x, box.top()), QPointF(x, box.bottom()))
            text = _tick_label(value, a_step)
            painter.setPen(palette.dim)
            painter.drawText(QPointF(x - 0.5 * metrics.horizontalAdvance(text), box.bottom() + 30 * s), text)
    painter.setPen(QPen(palette.rule, 1.6 * s))
    painter.drawLine(box.bottomLeft(), box.bottomRight())
    painter.drawLine(box.topLeft(), box.bottomLeft())
    painter.setFont(theme.sans(20 * s, QFont.Weight.Medium))
    painter.setPen(palette.dim)
    names = AXIS_NAMES + tuple(f"x{k}" for k in range(4, 40))
    up_name = names[view.up] if view.axes > 1 else names[0]
    painter.drawText(QPointF(box.left() - 70 * s, box.top() - 22 * s), f"{up_name} (m)")
    if view.across is not None and view.across_real:
        label = f"{names[view.across]} (m)"
        painter.drawText(QPointF(box.right() - QFontMetricsF(painter.font()).horizontalAdvance(label),
                                 box.bottom() + 62 * s), label)


def _arrow(painter, tail, head, colour, s):
    """A line from `tail` to `head` with a filled head, in `colour`."""
    dx, dy = head.x() - tail.x(), head.y() - tail.y()
    length = math.hypot(dx, dy)
    if length < 6 * s:
        return
    ux, uy = dx / length, dy / length
    size = min(14 * s, 0.4 * length)
    base = QPointF(head.x() - ux * size, head.y() - uy * size)
    painter.setPen(QPen(colour, 2.6 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(tail, base)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(colour)
    painter.drawPolygon(QPolygonF([head, QPointF(base.x() - uy * 0.45 * size, base.y() + ux * 0.45 * size),
                                   QPointF(base.x() + uy * 0.45 * size, base.y() - ux * 0.45 * size)]))


def _disc(painter, centre, radius, colour, paper):
    """A shaded disc with a paper-coloured rim: lighter toward its upper left."""
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(0, 0, 0, 28))
    painter.drawEllipse(QPointF(centre.x() + 0.18 * radius, centre.y() + 0.28 * radius), radius * 1.15, radius * 1.15)
    painter.setBrush(paper)
    painter.drawEllipse(centre, radius + 2.5, radius + 2.5)
    gradient = QRadialGradient(QPointF(centre.x() - 0.35 * radius, centre.y() - 0.4 * radius), 1.5 * radius)
    gradient.setColorAt(0.0, colour.lighter(150))
    gradient.setColorAt(0.55, colour)
    gradient.setColorAt(1.0, colour.darker(125))
    painter.setBrush(QBrush(gradient))
    painter.drawEllipse(centre, radius, radius)


def _label(painter, text, rect, colour, paper):
    """`text` in `colour` with a paper halo, in `rect` (left, baseline from its bottom)."""
    path = QPainterPath()
    path.addText(QPointF(rect.left(), rect.bottom() - painter.fontMetrics().descent()), painter.font(), text)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    halo = QColor(paper)
    halo.setAlpha(235)
    painter.setPen(QPen(halo, 6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    painter.drawPath(path)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(colour)
    painter.drawPath(path)


def _overlap(a, b):
    """The area two rectangles share."""
    inter = a.intersected(b)
    return max(inter.width(), 0.0) * max(inter.height(), 0.0) if a.intersects(b) else 0.0


def _place_labels(view, anchors, widths, height, avoid, memory, ink=()):
    """A rectangle for each name beside its body, from sixteen positions around it (two rings of eight): the one
    that overlaps least with the names already placed, the bodies and the arrow tips in `avoid`, and the view's
    edge. `memory` (name -> the option last chosen) keeps a name where it was while that stays about as good, so
    names do not hop between frames."""
    s = view.s
    placed, out = [], []
    discs = [QRectF(p.x() - 14 * s, p.y() - 14 * s, 28 * s, 28 * s) for p in avoid]
    box = view.box.adjusted(3, 3, -3, -3)
    for key, p, w in anchors:
        options = []
        for ring in (16 * s, 38 * s):
            options += [(ring, -ring - height), (ring, 0.35 * ring), (-ring - w, -ring - height),
                        (-ring - w, 0.35 * ring), (-0.5 * w, -1.3 * ring - height), (-0.5 * w, 1.1 * ring),
                        (ring, -0.5 * (ring + height)), (-ring - w, -0.5 * (ring + height))]  # fmt: skip
        best = None
        for index, (dx, dy) in enumerate(options):
            rect = QRectF(p.x() + dx, p.y() + dy, w, height)
            outside = rect.width() * rect.height() - _overlap(rect, box)
            cost = 1000.0 * outside + sum(_overlap(rect, other) for other in placed + discs)
            left, top, right, bottom = rect.left(), rect.top(), rect.right(), rect.bottom()
            cost += 4.0 * s * s * sum(1 for x, y in ink if left <= x <= right and top <= y <= bottom)  # on a trail
            cost += 0.0 if memory.get(key) == index else 10.0 * s * s
            cost += 90.0 * s * s if index >= 8 else 0.0  # the outer ring only when the inner one is taken
            cost += 0.01 * index
            if best is None or cost < best[0]:
                best = (cost, index, rect)
        memory[key] = best[1]
        placed.append(best[2])
        out.append(best[2])
    return out


def _bodies(painter, scene, shot, context, view, palette, clock):
    s = view.s
    painter.save()
    painter.setClipRect(view.box.adjusted(-6 * s, -6 * s, 6 * s, 6 * s))
    states = []
    ink = []  # points of the trails drawn, for the names to keep off
    for index, (name, trace) in enumerate(film_readings.plane_traces(scene)):
        colour = palette.series[index % len(palette.series)]
        place, velocity = sample(trace, scene.axes, clock)
        states.append((name, colour, place, velocity, trace))
    anchors_list = film_readings.plane_anchors(scene)
    place_map = {name: place for name, _, place, _, _ in states}
    for aname, acoords in anchors_list:
        place_map[aname] = acoords
    for end_a, end_b in film_readings.plane_links(scene):
        if end_a in place_map and end_b in place_map:
            pa, pb = view.point(place_map[end_a]), view.point(place_map[end_b])
            painter.setPen(QPen(palette.dim, 3.0 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(pa, pb)
    ghosts = {name: columns for name, columns in shot.get("ghost", [])}
    for name, colour, place, velocity, trace in states:  # the path ahead, then the trail made
        columns = ghosts.get(name)
        if columns and columns[0]:
            dotted = QColor(colour)
            dotted.setAlpha(110)
            pen = QPen(dotted, 2.2 * s, Qt.PenStyle.CustomDashLine, Qt.PenCapStyle.RoundCap)
            pen.setDashPattern([0.1, 3.2])
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPolyline(QPolygonF([view.point([c[i] for c in columns]) for i in range(len(columns[0]))]))
        times = trace.time
        upto = bisect_right(times, clock)
        kept = _thinned(range(upto), TRAIL_POINTS) if upto else []
        line = [view.point([trace.column("x", a)[i] for a in range(scene.axes)]) for i in kept]
        line.append(view.point(place))
        painter.setPen(QPen(colour, 3.4 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPolyline(QPolygonF(line))
        ink += [(q.x(), q.y()) for q in line[:: max(1, len(line) // 120)]]
    rings = []
    for when, name, place in shot.get("events", []):  # a ring where a watch noticed a body
        if when <= clock + 1e-12:
            for found, colour, *_ in states:
                if found == name:
                    centre = view.point(place)
                    painter.setPen(QPen(colour, 2.4 * s))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawEllipse(centre, 17 * s, 17 * s)
                    rings.append(centre)
                    break
    anchor_centres = []
    for aname, acoords in anchors_list:
        pt = view.point(acoords)
        anchor_centres.append((aname, pt))
        painter.setPen(QPen(palette.ink, 2.2 * s))
        painter.setBrush(palette.paper)
        painter.drawEllipse(pt, 7.5 * s, 7.5 * s)
        painter.drawLine(QPointF(pt.x() - 12 * s, pt.y()), QPointF(pt.x() + 12 * s, pt.y()))
        painter.drawLine(QPointF(pt.x(), pt.y() - 12 * s), QPointF(pt.x(), pt.y() + 12 * s))
    centres = [view.point(place) for _, _, place, _, _ in states]
    vmax = shot.get("vmax") or max([_speed(v) for _, _, _, v, _ in states] + [1e-300])
    reach = 0.2 * min(view.box.width(), view.box.height())
    tips = []
    for (name, colour, place, velocity, _), centre in zip(states, centres):  # the velocity arrow
        speed = _speed(velocity)
        if vmax > 0 and speed > 1e-9 * vmax:
            across = velocity[view.across] if view.across is not None else 0.0
            dx, dy = across * view.scale, -velocity[view.up] * view.scale
            norm = math.hypot(dx, dy)
            if norm > 0:
                length = reach * speed / vmax
                tip = QPointF(centre.x() + dx / norm * length, centre.y() + dy / norm * length)
                _arrow(painter, centre, tip, colour, s)
                tips.append(tip)
    for (name, colour, *_), centre in zip(states, centres):
        _disc(painter, centre, 10.5 * s, colour, palette.paper)
    painter.setFont(theme.sans(23 * s, QFont.Weight.Medium))
    metrics = QFontMetricsF(painter.font())
    widths = [metrics.horizontalAdvance(name) for name, *_ in states]
    anchors = [(name, c, w) for (name, *_), c, w in zip(states, centres, widths)]
    for aname, pt in anchor_centres:
        anchors.append((aname, pt, metrics.horizontalAdvance(aname)))
    rects = _place_labels(
        view,
        anchors,
        widths,
        metrics.height(),
        centres + [pt for _, pt in anchor_centres] + tips + rings,
        context.setdefault("labels", {}),
        ink,
    )
    for (name, colour, *_), rect in zip(states, rects[: len(states)]):
        _label(painter, name, rect, colour.darker(112), palette.paper)
    for (aname, _), rect in zip(anchor_centres, rects[len(states) :]):
        _label(painter, aname, rect, palette.dim, palette.paper)
    painter.restore()
    return states


def _sidebar(painter, scene, context, view, palette, clock, states):
    width, height = context["size"]
    s = view.s
    x = view.side_x
    right = view.side_right
    y = 0.15 * height
    painter.setPen(palette.dim)
    painter.setFont(theme.sans(18 * s, QFont.Weight.Medium))
    painter.drawText(QPointF(x, y), "TIME")
    t_span = max(context.get("clock_end", 1.0), 1e-300)
    decimals = min(9, max(1, 3 - math.floor(math.log10(t_span))))
    painter.setPen(palette.ink)
    painter.setFont(theme.readout_font(52 * s))
    big = f"{clock:.{decimals}f}"
    painter.drawText(QPointF(x, y + 58 * s), big)
    advance = QFontMetricsF(painter.font()).horizontalAdvance(big)
    painter.setPen(palette.dim)
    painter.setFont(theme.sans(26 * s))
    painter.drawText(QPointF(x + advance + 10 * s, y + 58 * s), "s")
    y += 118 * s
    painter.setPen(QPen(palette.grid, 1.4 * s))
    painter.drawLine(QPointF(x, y), QPointF(right, y))
    y += 34 * s
    shown = states[:6]
    names = AXIS_NAMES + tuple(f"x{k}" for k in range(4, 40))
    row = 27 * s
    for name, colour, place, velocity, _ in shown:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(colour)
        painter.drawEllipse(QPointF(x + 8 * s, y - 8 * s), 7 * s, 7 * s)
        painter.setPen(palette.ink)
        painter.setFont(theme.sans(23 * s, QFont.Weight.Medium))
        painter.drawText(QPointF(x + 28 * s, y), name)
        painter.setFont(theme.readout_font(19 * s))
        painter.setPen(palette.ink)
        lines = [(names[a] if scene.axes > 1 else names[0], place[a], "m") for a in range(min(scene.axes, 3))]
        lines.append(("speed", _speed(velocity), "m/s"))
        y += row
        for label, value, unit in lines:
            painter.setPen(palette.dim)
            painter.drawText(QPointF(x + 28 * s, y), f"{label:<5}")
            painter.setPen(palette.ink)
            text = rounded(value, view.decimals)
            value_x = right - QFontMetricsF(painter.font()).horizontalAdvance(f"{text} {unit:<3}")
            painter.drawText(QPointF(value_x, y), f"{text} {unit}")
            y += row
        y += 14 * s
    if len(states) > len(shown):
        painter.setPen(palette.dim)
        painter.setFont(theme.sans(19 * s))
        painter.drawText(QPointF(x, y), f"and {len(states) - len(shown)} more")
        y += row
    energy = film_readings.plane_energy(scene, clock)
    if energy is not None and y + 4 * row < 0.84 * height:
        ke, pe, tot = energy
        painter.setPen(QPen(palette.grid, 1.4 * s))
        painter.drawLine(QPointF(x, y - 4 * s), QPointF(right, y - 4 * s))
        y += 26 * s
        painter.setPen(palette.dim)
        painter.setFont(theme.sans(17 * s, QFont.Weight.Medium))
        painter.drawText(QPointF(x, y), "ENERGY")
        y += row
        painter.setFont(theme.readout_font(19 * s))
        for label, val in (("T", ke), ("U", pe), ("E", tot)):
            painter.setPen(palette.dim)
            painter.drawText(QPointF(x + 12 * s, y), f"{label:<5}")
            painter.setPen(palette.ink)
            text = rounded(val, 3)
            value_x = right - QFontMetricsF(painter.font()).horizontalAdvance(f"{text} J  ")
            painter.drawText(QPointF(value_x, y), f"{text} J")
            y += row
    painter.setPen(palette.dim)
    painter.setFont(theme.sans(15 * s))
    painter.drawText(QPointF(x, 0.875 * height), "Readings of the simulation, rounded for display.")


def _timeline(painter, shot, context, view, palette, clock):
    width, height = context["size"]
    s = view.s
    left, right, y = view.left, view.right, 0.955 * height
    end = max(context.get("clock_end", 1.0), 1e-300)
    painter.setPen(QPen(palette.grid, 4 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(QPointF(left, y), QPointF(right, y))
    done = left + (right - left) * min(max(clock / end, 0.0), 1.0)
    painter.setPen(QPen(palette.ink, 4 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(QPointF(left, y), QPointF(done, y))
    for when, _, _ in shot.get("events", []):
        x = left + (right - left) * min(max(when / end, 0.0), 1.0)
        painter.setPen(QPen(palette.dim, 2 * s))
        painter.drawLine(QPointF(x, y - 9 * s), QPointF(x, y + 9 * s))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(palette.ink)
    painter.drawEllipse(QPointF(done, y), 7.5 * s, 7.5 * s)
    painter.setFont(theme.sans(16 * s))
    painter.setPen(palette.dim)
    metrics = QFontMetricsF(painter.font())
    painter.drawText(QPointF(left, y + 30 * s), "0 s")
    text = f"{end:.4g} s"
    painter.drawText(QPointF(right - metrics.horizontalAdvance(text), y + 30 * s), text)


def draw(painter, scene, shot, context):
    """One frame: the title, the view with the paths and the bodies, the readings beside it, and the timeline."""
    width, height = context["size"]
    palette = theme.PAPER
    clock = context.get("clock", scene.time.value)
    view = View(scene, shot, (width, height))
    s = view.s
    context["left"] = view.left  # the caption stands at the group's left edge
    title = context.get("title")
    if title:
        painter.setFont(theme.sans(34 * s, QFont.Weight.DemiBold))
        painter.setPen(palette.ink)
        painter.drawText(QPointF(view.left, 0.075 * height), title)
    _draw_axes(painter, view, palette)
    states = _bodies(painter, scene, shot, context, view, palette, clock)
    _sidebar(painter, scene, context, view, palette, clock, states)
    _timeline(painter, shot, context, view, palette, clock)
