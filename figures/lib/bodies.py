"""The bodies a figure draws: a point, a disc, a rectangle, a hemisphere, a spring and a rope.

Each takes page points and pixel sizes (a Frame converts from the scene), draws in the style's
body colours and registers its space so labels keep clear of it.
"""

import math

from figures.lib import style
from figures.lib.geometry import Box, P, polar

# Every body takes `name`: drawn beside it when `label` is True, else named in the caption's
# key (figures.lib.caption.Caption); a body named nowhere is refused when the figure is written.


def point(canvas, at, name, ink=style.INK, radius=4.0, label=False):
    """A point mass: a filled dot."""
    canvas.add(f'<circle cx="{at.x:.1f}" cy="{at.y:.1f}" r="{radius}" fill="{ink}"/>')
    canvas.avoid_box(Box(at.x - radius, at.y - radius, at.x + radius, at.y + radius))
    canvas.name_mark(name, at, label)


def disc(canvas, centre, radius, name, fill=style.ROCK, edge=style.ROCK_EDGE, centre_mark=True, label=False):
    """A disc, its centre marked with a small cross."""
    canvas.add(
        f'<circle cx="{centre.x:.1f}" cy="{centre.y:.1f}" r="{radius:.1f}" fill="{fill}" '
        f'stroke="{edge}" stroke-width="{style.STROKE}"/>'
    )
    if centre_mark:
        for d in (P(3, 0), P(0, 3)):
            a, b = centre - d, centre + d
            canvas.add(f'<line x1="{a.x:.1f}" y1="{a.y:.1f}" x2="{b.x:.1f}" y2="{b.y:.1f}" stroke="{edge}"/>')
    canvas.avoid_box(Box(centre.x - radius, centre.y - radius, centre.x + radius, centre.y + radius))
    canvas.name_mark(name, centre + P(radius, -radius), label)


def rectangle(canvas, centre, width, height, name, angle=0.0, fill=style.ROCK, edge=style.ROCK_EDGE, label=False):
    """A rectangle about its centre, turned `angle` radians anticlockwise."""
    u, v = polar(angle, width / 2.0), polar(angle + math.pi / 2.0, height / 2.0)
    corners = (centre + u + v, centre - u + v, centre - u - v, centre + u - v)
    drawn = " ".join(f"{c.x:.1f},{c.y:.1f}" for c in corners)
    canvas.add(f'<polygon points="{drawn}" fill="{fill}" stroke="{edge}" stroke-width="{style.STROKE}"/>')
    canvas.avoid_box(Box(min(c.x for c in corners), min(c.y for c in corners),
                         max(c.x for c in corners), max(c.y for c in corners)))  # fmt: skip
    canvas.name_mark(name, corners[0], label)


def hemisphere(canvas, centre, radius, name, fill=style.ROCK, edge=style.ROCK_EDGE, segments=72, label=False):
    """A hemisphere seen side on, standing on its base: a half disc above `centre`."""
    rim = [centre + polar(math.pi * k / segments, radius) for k in range(segments + 1)]
    drawn = " ".join(f"{c.x:.1f},{c.y:.1f}" for c in rim)
    canvas.add(f'<polygon points="{drawn}" fill="{fill}" stroke="{edge}" stroke-width="{style.STROKE}"/>')
    canvas.avoid_box(Box(centre.x - radius, centre.y - radius, centre.x + radius, centre.y))
    canvas.name_mark(name, centre + P(0, -radius), label, prefer=((0, -1),))


def spring(canvas, a, b, name, coils=8, half_width=7.0, ink=style.INK, end=0.12, label=False):
    """A coil spring from a to b: straight ends, then a zigzag of `coils` turns."""
    d = b - a
    n = half_width * d.unit().normal()
    start, stop = a + end * d, b - end * d
    points = [a, start]
    for k in range(2 * coils):
        t = (k + 0.5) / (2 * coils)
        points.append(start + t * (stop - start) + (1 if k % 2 == 0 else -1) * n)
    points += [stop, b]
    drawn = " ".join(f"{c.x:.1f},{c.y:.1f}" for c in points)
    canvas.add(f'<polyline points="{drawn}" fill="none" stroke="{ink}" stroke-width="1.3" stroke-linejoin="round"/>')
    canvas.avoid_segment(a + n, b + n)
    canvas.avoid_segment(a - n, b - n)
    canvas.name_mark(name, 0.5 * (a + b), label)


def rope(canvas, a, b, name, ink=style.INK_2, width=1.6, label=False):
    """A rope or a thread from a to b, taut."""
    canvas.add(
        f'<line x1="{a.x:.1f}" y1="{a.y:.1f}" x2="{b.x:.1f}" y2="{b.y:.1f}" stroke="{ink}" '
        f'stroke-width="{width}" stroke-linecap="round"/>'
    )
    canvas.avoid_segment(a, b)
    canvas.name_mark(name, 0.5 * (a + b), label)


def ground(canvas, left, right, name="ground", ink=style.INK_3, label=False, anchor=None, prefer=()):
    """The ground: a line with hatching beneath. Its name, when labelled, sits beside `anchor`
    (default: near the right end, above the line); `prefer` gives the label's directions first."""
    canvas.add(f'<line x1="{left.x:.1f}" y1="{left.y:.1f}" x2="{right.x:.1f}" y2="{right.y:.1f}" stroke="{ink}" stroke-width="1.4"/>')
    x = left.x
    while x < right.x - 6:
        canvas.add(f'<line x1="{x + 6:.1f}" y1="{left.y:.1f}" x2="{x:.1f}" y2="{left.y + 6:.1f}" stroke="{ink}" stroke-width="0.8"/>')
        x += 9
    canvas.avoid_box(Box(left.x, left.y - 1, right.x, left.y + 6))
    canvas.name_mark(name, anchor if anchor is not None else right + P(-30, 0), label, prefer=prefer)
