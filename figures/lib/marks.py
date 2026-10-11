"""The marks every figure shares: arrows with their origin dot, vectors coloured by magnitude
with their legend, angle arcs, dimension lines, scale bars, the exaggeration mark and axes.

Each mark draws on a Canvas, registers the space it takes, and places its label through the
canvas's placer, so no label overlaps another or crosses a mark.
"""

import math

from figures.lib import style
from figures.lib.geometry import Box, P, polar


def values(vector):
    """A vector's components as floats: a reading's figure (simulation.readings.figure), or any
    sequence whose items are numbers or carry `.value` (a Vector of Quantity components)."""
    if isinstance(vector, dict):
        return [c["value"] for c in vector["components"]]
    return [getattr(c, "value", c) for c in vector]


def _line(a, b, ink, width, dash=None):
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{a.x:.1f}" y1="{a.y:.1f}" x2="{b.x:.1f}" y2="{b.y:.1f}" stroke="{ink}" '
        f'stroke-width="{width}" stroke-linecap="round"{dashed}/>'
    )


def _head(tip, direction, ink, length=style.HEAD_LENGTH, half=style.HEAD_HALF_WIDTH):
    u = direction.unit()
    base = tip - length * u
    side = half * u.normal()
    corners = (tip, base + side, base - side)
    drawn = " ".join(f"{c.x:.1f},{c.y:.1f}" for c in corners)
    return f'<polygon points="{drawn}" fill="{ink}"/>'


def origin_dot(canvas, at, ink):
    """The dot at a vector's tail: the point the vector acts at, ringed in white to stand clear."""
    canvas.add(
        f'<circle cx="{at.x:.1f}" cy="{at.y:.1f}" r="{style.ORIGIN_DOT}" fill="{ink}" '
        f'stroke="{style.PAPER}" stroke-width="1.2"/>'
    )
    r = style.ORIGIN_DOT
    canvas.avoid_box(Box(at.x - r, at.y - r, at.x + r, at.y + r))


def _away(unit_sign):
    """The label directions beyond a sign pair, the diagonal first, without the zero direction."""
    sx, sy = unit_sign
    return tuple(d for d in ((sx, sy), (sx, 0), (0, sy)) if d != (0, 0))


def arrow(canvas, tail, tip, label, ink=style.INK, width=style.ARROW_WIDTH, dash=None, prefer=None, origin=None):
    """An arrow from `tail` to `tip` (page points), anchored by its origin dot at the tail, its
    label placed beyond the head where that is free; returns the label's Box.

    label: a line or lines naming the arrow; an arrow without a name is refused (figures/README.md).
    origin: the name of the point the arrow acts at, placed behind the tail where it is free; a
    pair of arrows from one point names it once, on the first."""
    if not label:
        raise ValueError("every arrow is named on the page (figures/README.md, rule 4)")
    d = tip - tail
    shaft_end = tip - (style.HEAD_LENGTH * 0.8) * d.unit() if d.norm() > style.HEAD_LENGTH else tail
    canvas.add(_line(tail, shaft_end, ink, width, dash))
    canvas.add(_head(tip, d, ink))
    origin_dot(canvas, tail, ink)
    canvas.avoid_segment(tail, tip)
    u = d.unit()
    beyond = (_sign(u.x), _sign(u.y))
    if origin:
        origin_name(canvas, tail, origin, tuple(-s for s in beyond))
    order = prefer or _away(beyond)
    return canvas.label(tip, label, ink=ink, prefer=order)


def origin_name(canvas, at, name, away=(0, 0)):
    """The name of the point arrows act at, placed beside its dot on the side `away` (a sign pair,
    e.g. (-1, 1) for up and to the left) where it is free; call it after the arrows at that point."""
    return canvas.label(at, name, ink=style.INK_2, size=style.SMALL, prefer=_away(away), leader=False)


def _sign(a, dead=0.38):
    return 0 if abs(a) < dead else (1 if a > 0 else -1)


def vector(canvas, at, vec, scale, magnitudes, label, factor=1.0, prefer=None, origin=None):
    """A vector drawn from page point `at`: length `scale` pixels per unit times `factor`, colour
    its true magnitude on `magnitudes` (style.Magnitudes). Returns (tip, colour).

    vec: a reading's figure or a Vector, scene axes (y up); factor: an exaggeration, marked by
    the caller with exaggeration() when it is not 1; origin: the name of the point it acts at."""
    v = values(vec)
    magnitude = math.hypot(*v)
    tip = at + (scale * factor) * P(v[0], -v[1])
    ink = magnitudes.colour(magnitude)
    arrow(canvas, at, tip, label, ink, prefer=prefer, origin=origin)
    return tip, ink


def reference_line(canvas, a, b, name, ink=style.INK_3, label=False, prefer=()):
    """A dashed guide from a to b (page points), a mark of the figure: named on the page beside
    its middle when `label`, else in the caption's key (Canvas.name_mark)."""
    canvas.add(_line(a, b, ink, 1.0, dash="4 3"))
    canvas.avoid_segment(a, b)
    return canvas.name_mark(name, 0.5 * (a + b), label, ink=ink, prefer=prefer)


def colour_bar(canvas, top_left, magnitudes, ticks, length=180.0, thickness=10.0, title=None):
    """The legend of colour as magnitude: a bar of the ramp with ticks at `ticks` (magnitudes)."""
    steps = 48
    cell = length / steps
    for k in range(steps):
        f = (k + 0.5) / steps
        canvas.add(
            f'<rect x="{top_left.x + k * cell:.1f}" y="{top_left.y:.1f}" width="{cell + 0.4:.1f}" '
            f'height="{thickness}" fill="{style.ramp(f)}"/>'
        )
    canvas.avoid_box(Box(top_left.x, top_left.y, top_left.x + length, top_left.y + thickness))
    if title:
        canvas.text(top_left + P(0, -5), title, style.SMALL, style.INK)
    for value, words in ticks:
        x = top_left.x + length * magnitudes.fraction(value)
        a, b = P(x, top_left.y + thickness), P(x, top_left.y + thickness + 4)
        canvas.add(_line(a, b, style.INK, 1.0))
        canvas.text(P(x, b.y + style.SMALL), words, style.SMALL, style.INK_2, "middle")


def angle_arc(canvas, centre, start, end, radius, label, ink=style.INK):
    """An arc at `centre` from direction `start` to `end` (radians, anticlockwise, y up), the
    angle's label placed outside the arc at its middle."""
    sweep = end - start
    a, b = centre + polar(start, radius), centre + polar(end, radius)
    large = 1 if abs(sweep) > math.pi else 0
    turn = 0 if sweep > 0 else 1  # SVG's y is down: anticlockwise on the page is sweep-flag 0
    canvas.add(
        f'<path d="M {a.x:.1f} {a.y:.1f} A {radius} {radius} 0 {large} {turn} {b.x:.1f} {b.y:.1f}" '
        f'fill="none" stroke="{ink}" stroke-width="1.1"/>'
    )
    # The arc is an obstacle for the labels: its chords, sixteen to the sweep.
    steps = 16
    points = [centre + polar(start + sweep * k / steps, radius) for k in range(steps + 1)]
    for p, q in zip(points, points[1:]):
        canvas.avoid_segment(p, q)
    middle = centre + polar(start + sweep / 2.0, radius)
    out = polar(start + sweep / 2.0)
    return canvas.label(middle, label, ink=ink, size=style.SMALL, prefer=((_sign(out.x), _sign(out.y)),))


def dimension_line(canvas, a, b, label, offset=16.0, ink=style.INK_2):
    """A dimension line beside the segment a to b, offset to its left (on the page), with
    extension lines, arrowheads at both ends and the length's label at its middle."""
    n = offset * (b - a).unit().normal()
    a2, b2 = a + n, b + n
    canvas.add(_line(a + 0.2 * n, a2 + 0.25 * n, ink, 0.8))
    canvas.add(_line(b + 0.2 * n, b2 + 0.25 * n, ink, 0.8))
    canvas.add(_line(a2, b2, ink, 1.0))
    canvas.add(_head(a2, a2 - b2, ink, 7.0, 3.0))
    canvas.add(_head(b2, b2 - a2, ink, 7.0, 3.0))
    canvas.avoid_segment(a2, b2)
    canvas.avoid_segment(a + 0.2 * n, a2 + 0.25 * n)
    canvas.avoid_segment(b + 0.2 * n, b2 + 0.25 * n)
    middle = 0.5 * (a2 + b2)
    side = n.unit()
    return canvas.label(middle, label, ink=ink, size=style.SMALL, prefer=((_sign(side.x), _sign(side.y)),), leader=False)


def scale_bar(canvas, left, pixels, label, ink=style.INK):
    """A bar `pixels` long from page point `left`, with end ticks and what it measures."""
    right = left + P(pixels, 0)
    canvas.add(_line(left, right, ink, 2.0))
    for end in (left, right):
        canvas.add(_line(end + P(0, -4), end + P(0, 4), ink, 1.2))
    canvas.avoid_box(Box(left.x, left.y - 4, right.x, left.y + 4))
    canvas.text(P(left.x + pixels / 2.0, left.y - 9), label, style.SMALL, ink, "middle")


def exaggeration(canvas, at, factor, what, prefer=((1, -1),)):
    """The exaggeration mark, on the figure beside what it enlarges: a red ring at `at` and a
    boxed note naming the factor and the true value, so no reader takes the page as scale.

    what: lines of the note, the first headed by "× factor" when a factor is given."""
    canvas.add(
        f'<circle cx="{at.x:.1f}" cy="{at.y:.1f}" r="5" fill="none" stroke="{style.EXAGGERATED}" '
        f'stroke-width="1.4"/>'
    )
    canvas.avoid_box(Box(at.x - 5, at.y - 5, at.x + 5, at.y + 5))
    what = list(what)
    lines = ([f"× {factor:g}: {what[0]}"] if factor else [what[0]]) + what[1:]
    box = canvas.label(at, lines, ink=style.EXAGGERATED, size=style.SMALL, prefer=prefer)
    framed = box.grown(3.0)
    canvas.add(
        f'<rect x="{framed.left:.1f}" y="{framed.top:.1f}" width="{framed.right - framed.left:.1f}" '
        f'height="{framed.bottom - framed.top:.1f}" fill="none" stroke="{style.EXAGGERATED}" '
        f'stroke-width="0.9" rx="3"/>'
    )
    corners = [P(framed.left, framed.top), P(framed.right, framed.top), P(framed.right, framed.bottom)]
    corners.append(P(framed.left, framed.bottom))
    for k in range(4):  # the frame's four edges: the note's own text lies inside them
        canvas.avoid_segment(corners[k], corners[(k + 1) % 4])
    return framed


def axes(canvas, frame, x_ticks, y_ticks, x_title, y_title):
    """Axes along the frame's left and bottom edges, ticks (value, words) in scene units, each
    axis titled with its quantity and unit, e.g. "x (10⁹ m)"."""
    box = frame.box
    corner = P(box.left, box.bottom)
    canvas.add(_line(corner, P(box.right, box.bottom), style.INK, 1.0))
    canvas.add(_line(corner, P(box.left, box.top), style.INK, 1.0))
    canvas.avoid_segment(corner, P(box.right, box.bottom))
    canvas.avoid_segment(corner, P(box.left, box.top))
    for value, words in x_ticks:
        x = frame(value, frame.y_range[0]).x
        canvas.add(_line(P(x, box.bottom), P(x, box.bottom + 4), style.INK, 1.0))
        canvas.text(P(x, box.bottom + 6 + style.SMALL), words, style.SMALL, style.INK_2, "middle")
    for value, words in y_ticks:
        y = frame(frame.x_range[0], value).y
        canvas.add(_line(P(box.left - 4, y), P(box.left, y), style.INK, 1.0))
        canvas.text(P(box.left - 7, y + style.SMALL * 0.35), words, style.SMALL, style.INK_2, "end")
    canvas.text(P(box.right, box.bottom + 8 + 2.3 * style.SMALL), x_title, style.SMALL, style.INK, "end")
    canvas.text(P(box.left - 7, box.top - 8), y_title, style.SMALL, style.INK, "start")
