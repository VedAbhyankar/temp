"""The bodies a figure draws: a point, a disc, a rectangle, a hemisphere, a spring and a rope.

Each takes page points and pixel sizes (a Frame converts from the scene), draws in the style's
body colours and registers its space so labels keep clear of it.
"""

import math

from figures.lib import style
from figures.lib.geometry import Box, P, polar


def point(canvas, at, ink=style.INK, radius=4.0):
    """A point mass: a filled dot."""
    canvas.add(f'<circle cx="{at.x:.1f}" cy="{at.y:.1f}" r="{radius}" fill="{ink}"/>')
    canvas.avoid_box(Box(at.x - radius, at.y - radius, at.x + radius, at.y + radius))


def disc(canvas, centre, radius, fill=style.ROCK, edge=style.ROCK_EDGE, centre_mark=True):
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


def rectangle(canvas, centre, width, height, angle=0.0, fill=style.ROCK, edge=style.ROCK_EDGE):
    """A rectangle about its centre, turned `angle` radians anticlockwise."""
    u, v = polar(angle, width / 2.0), polar(angle + math.pi / 2.0, height / 2.0)
    corners = (centre + u + v, centre - u + v, centre - u - v, centre + u - v)
    drawn = " ".join(f"{c.x:.1f},{c.y:.1f}" for c in corners)
    canvas.add(f'<polygon points="{drawn}" fill="{fill}" stroke="{edge}" stroke-width="{style.STROKE}"/>')
    canvas.avoid_box(Box(min(c.x for c in corners), min(c.y for c in corners),
                         max(c.x for c in corners), max(c.y for c in corners)))  # fmt: skip


def hemisphere(canvas, centre, radius, fill=style.ROCK, edge=style.ROCK_EDGE, segments=72):
    """A hemisphere seen side on, standing on its base: a half disc above `centre`."""
    rim = [centre + polar(math.pi * k / segments, radius) for k in range(segments + 1)]
    drawn = " ".join(f"{c.x:.1f},{c.y:.1f}" for c in rim)
    canvas.add(f'<polygon points="{drawn}" fill="{fill}" stroke="{edge}" stroke-width="{style.STROKE}"/>')
    canvas.avoid_box(Box(centre.x - radius, centre.y - radius, centre.x + radius, centre.y))


def spring(canvas, a, b, coils=8, half_width=7.0, ink=style.INK, end=0.12):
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


def rope(canvas, a, b, ink=style.INK_2, width=1.6):
    """A rope or a thread from a to b, taut."""
    canvas.add(
        f'<line x1="{a.x:.1f}" y1="{a.y:.1f}" x2="{b.x:.1f}" y2="{b.y:.1f}" stroke="{ink}" '
        f'stroke-width="{width}" stroke-linecap="round"/>'
    )
    canvas.avoid_segment(a, b)


def ground(canvas, left, right, ink=style.INK_3):
    """The ground: a line with hatching beneath."""
    canvas.add(f'<line x1="{left.x:.1f}" y1="{left.y:.1f}" x2="{right.x:.1f}" y2="{right.y:.1f}" stroke="{ink}" stroke-width="1.4"/>')
    x = left.x
    while x < right.x - 6:
        canvas.add(f'<line x1="{x + 6:.1f}" y1="{left.y:.1f}" x2="{x:.1f}" y2="{left.y + 6:.1f}" stroke="{ink}" stroke-width="0.8"/>')
        x += 9
    canvas.avoid_box(Box(left.x, left.y - 1, right.x, left.y + 6))
