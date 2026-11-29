"""Field figures: field_lines (streamlines of a sampled field) and equipotentials (contours of a sampled
potential), alone or on one another, with the sources marked and named.

The caller gives the field as a function (x, y) -> (Ex, Ey) and the potential as (x, y) -> V, both
computed by the engine; the figure traces the lines (fourth-order Runge-Kutta in pixel space, stopping
at the frame or a source) and the contours (marching squares), nothing else.
"""

import math

from figlib._draw import Placer, arrow, circle, colour, finish, segment


def _frame(width, ratio):
    w = width
    h = round(width * (ratio[1] if width < 420 else ratio[0]))
    return w, h


def _trace(field, x, y, bounds, sources, direction, step, limit=900):
    """Points of the field line through (x, y), moving along (direction = 1) or against the field."""
    x0, x1, y0, y1 = bounds
    pts = [(x, y)]
    scale = max(x1 - x0, y1 - y0)
    ds = step * scale

    def unit(px, py):
        ex, ey = field(px, py)
        n = math.hypot(ex, ey)
        return (direction * ex / n, direction * ey / n) if n > 0 else (0.0, 0.0)

    for _ in range(limit):
        k1 = unit(x, y)
        k2 = unit(x + 0.5 * ds * k1[0], y + 0.5 * ds * k1[1])
        k3 = unit(x + 0.5 * ds * k2[0], y + 0.5 * ds * k2[1])
        k4 = unit(x + ds * k3[0], y + ds * k3[1])
        x += ds * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]) / 6
        y += ds * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]) / 6
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            break
        pts.append((x, y))
        if any(math.hypot(x - sx, y - sy) < 0.02 * scale for sx, sy, _ in sources):
            break
    return pts


def _contours(potential, bounds, level, n):
    """Segments of the curve potential = level on an n by n grid (marching squares, linear on the edges)."""
    x0, x1, y0, y1 = bounds
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    ys = [y0 + (y1 - y0) * j / n for j in range(n + 1)]
    v = [[potential(x, y) - level for y in ys] for x in xs]
    segs = []

    def cut(p, q, a, b):
        t = a / (a - b)
        return (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))

    for i in range(n):
        for j in range(n):
            c = [(xs[i], ys[j], v[i][j]), (xs[i + 1], ys[j], v[i + 1][j]), (xs[i + 1], ys[j + 1], v[i + 1][j + 1]), (xs[i], ys[j + 1], v[i][j + 1])]
            hits = []
            for k in range(4):
                p, q = c[k], c[(k + 1) % 4]
                if (p[2] > 0) != (q[2] > 0):
                    hits.append(cut(p[:2], q[:2], p[2], q[2]))
            if len(hits) == 2:
                segs.append((hits[0], hits[1]))
            elif len(hits) == 4:
                segs += [(hits[0], hits[1]), (hits[2], hits[3])]
    return segs


def _map(bounds, w, h, margin):
    x0, x1, y0, y1 = bounds
    s = min((w - 2 * margin) / (x1 - x0), (h - 2 * margin) / (y1 - y0))
    ox = (w - (x1 - x0) * s) / 2
    oy = (h - (y1 - y0) * s) / 2
    return lambda x, y: (ox + (x - x0) * s, h - oy - (y - y0) * s), s


def _draw(field, potential, levels, bounds, sources, seeds, width, ratio, unit, caption, line_ink, equi_ink):
    w, h = _frame(width, ratio)
    to, s = _map(bounds, w, h, 14)
    placer = Placer(w, h)
    out = []
    px0, py1 = to(bounds[0], bounds[2])
    px1, py0 = to(bounds[1], bounds[3])
    out.append(f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{px1 - px0:.1f}" height="{py1 - py0:.1f}" style="fill:none;stroke:var(--rule);stroke-width:1"/>')
    if potential is not None:
        for lv in levels:
            for (a, b), (c, d) in _contours(potential, bounds, lv, 70):
                x1_, y1_ = to(a, b)
                x2_, y2_ = to(c, d)
                out.append(segment(x1_, y1_, x2_, y2_, equi_ink, 1.5))
    if field is not None:
        for sx, sy in seeds:
            for direction in (1, -1):
                pts = _trace(field, sx, sy, bounds, sources, direction, 0.004)
                if len(pts) < 3:
                    continue
                pix = [to(*p) for p in pts]
                out.append('<polyline points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pix) + f'" style="fill:none;stroke:{colour(line_ink)};stroke-width:1.5"/>')
                m = len(pix) // 2
                if direction == 1 and m > 1:
                    (xa, ya), (xb, yb) = pix[m - 1], pix[m]
                    out.append(arrow(xa, ya, xb - xa, yb - ya, line_ink, 1.5, 7.0))
    for sx, sy, name_ in sources:
        cx, cy = to(sx, sy)
        sign = name_[0]
        out.append(circle(cx, cy, 7, "truth" if sign == "+" else "range", 0.9, 1.2))
        out.append(segment(cx - 3.5, cy, cx + 3.5, cy, "#ffffff", 1.8))
        if sign == "+":
            out.append(segment(cx, cy - 3.5, cx, cy + 3.5, "#ffffff", 1.8))
        placer.avoid_box((cx - 8, cy - 8, cx + 8, cy + 8))
    for sx, sy, name_ in sources:
        cx, cy = to(sx, sy)
        out.append(placer.put(cx, cy, name_, "middle", "ink", 11, offsets=[(0, -14, "middle"), (0, 20, "middle"), (16, 4, "start"), (-16, 4, "end")]))
    return finish(w, h, caption, "".join(out))


def field_lines(field, bounds, sources, seeds, *, width=560, caption="Lines of the field", ink="range",
                potential=None, levels=(), equi_ink="ink-3", unit=""):
    """Lines of the field through the `seeds` ((x, y) places), each followed both ways to the frame or a
    source, an arrow at its middle; `sources` are (x, y, "+ q = ...") names with the sign first; `bounds` =
    (xmin, xmax, ymin, ymax). Equipotentials of `potential` at `levels` may be drawn beneath."""
    return _draw(field, potential, levels, bounds, sources, seeds, width, (0.7, 0.95), unit, caption, ink, equi_ink)


def equipotentials(potential, levels, bounds, sources, *, width=560, caption="Equipotentials", ink="ink-3",
                   field=None, seeds=(), unit=""):
    """Contours of `potential` at `levels` (marching squares on a 70 by 70 grid), the sources marked; with a
    `field` and `seeds`, its lines over them."""
    return _draw(field, potential, levels, bounds, sources, seeds, width, (0.7, 0.95), unit, caption, "range", ink)
