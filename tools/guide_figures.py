"""The guides' drawings, each made from the engine's own numbers as a page is
built (tools/build_guide.py's {{svg:NAME}}). A function here returns one SVG
element as text; every value it draws is worked out by the engine at that
moment, and the drawing only places it. Colours are the guides' own: blue for a
range the engine computed, pink for an exact value, and for sizes a scale from
pale to deep that reads on white.
"""

import html
import math

from engine.tier0_kinematics_scalar.quantity import METRE, IndeterminateError, decimal
from engine.tier1_vectors.metric import EUCLIDEAN, MANHATTAN
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation import fields

# a scale from pale to deep, for sizes: light blue-grey to deep navy (reads on white)
_SCALE = ((0.80, 0.86, 0.92), (0.45, 0.62, 0.82), (0.18, 0.38, 0.70), (0.07, 0.15, 0.38))


def _shade(t):
    """The colour a fraction t of the way along the scale, as #rrggbb."""
    t = min(1.0, max(0.0, t)) * (len(_SCALE) - 1)
    i = min(int(t), len(_SCALE) - 2)
    f = t - i
    rgb = [a + (b - a) * f for a, b in zip(_SCALE[i], _SCALE[i + 1])]
    return "#" + "".join(f"{round(255 * c):02x}" for c in rgb)


def _arrow(x, y, dx, dy, colour, length=14.0, head=5.0):
    """An arrow of one length from (x, y) along (dx, dy), in SVG coordinates."""
    size = math.hypot(dx, dy)
    if size == 0.0:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.5" fill="{colour}"/>'
    ux, uy = dx / size, dy / size
    x2, y2 = x + ux * length, y + uy * length
    left = (x2 - ux * head - uy * head * 0.55, y2 - uy * head + ux * head * 0.55)
    right = (x2 - ux * head + uy * head * 0.55, y2 - uy * head - ux * head * 0.55)
    return (
        f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{colour}" '
        f'stroke-width="1.6"/><polygon points="{x2:.1f},{y2:.1f} {left[0]:.1f},{left[1]:.1f} '
        f'{right[0]:.1f},{right[1]:.1f}" fill="{colour}"/>'
    )


def _field_panel(field, title, metric, half, count, size, ox, members=((), ())):
    """One panel: the field's direction at a grid of places, arrows of one length,
    shaded by the field's size on a log scale; a cross where it has no value."""
    masses, positions = members
    rows, sizes = [], []
    step = 2.0 * half / (count - 1)
    for i in range(count):
        for j in range(count):
            x, y = -half + i * step, -half + j * step
            place = Vector2(decimal(repr(x), METRE), decimal(repr(y), METRE))
            try:
                g = field.field_at(place, masses, positions, metric)
            except (IndeterminateError, ZeroDivisionError):
                rows.append((x, y, None))
                continue
            gx, gy = g[0].value, g[1].value
            rows.append((x, y, (gx, gy)))
            sizes.append(math.hypot(gx, gy))
    low, high = math.log(min(sizes)), math.log(max(sizes))
    parts = [f'<g transform="translate({ox},0)">']
    parts.append(f'<rect x="0" y="0" width="{size}" height="{size}" fill="#fbfcfd" stroke="#d4dde5"/>')
    scale = (size - 30) / (2.0 * half)
    for x, y, g in rows:
        sx, sy = 15 + (x + half) * scale, 15 + (half - y) * scale
        if g is None:
            parts.append(
                f'<path d="M{sx - 3:.1f},{sy - 3:.1f}l6,6m0,-6l-6,6" stroke="#8a5a00" '
                f'stroke-width="1.2"/>'
            )
            continue
        t = (math.log(math.hypot(*g)) - low) / (high - low) if high > low else 0.5
        parts.append(_arrow(sx, sy, g[0], -g[1], _shade(t)))
    parts.append(
        f'<circle cx="{15 + half * scale:.1f}" cy="{15 + half * scale:.1f}" r="5" fill="#c2185b"/>'
    )
    parts.append(
        f'<text x="{size / 2:.0f}" y="{size + 20}" text-anchor="middle" font-size="13" '
        f'fill="#132130">{html.escape(title)}</text></g>'
    )
    return "".join(parts)


def taxicab_fields():
    """A 1e12 kg mass at the centre of a 20 m square, in taxicab space: the field as
    -grad of -G M / (|dx| + |dy|) beside the field given by the law, G M / r^2 along
    the line to the mass. The gradient points along the diagonals, across the
    diamond-shaped places of equal potential; the law points at the mass. Crosses
    mark the places on the axes through the mass, where |dx| or |dy| has a corner
    and the potential no slope (A5.17)."""
    masses, positions = [decimal("1e12", KILOGRAM)], [Vector2(0.0 * METRE, 0.0 * METRE)]
    size, gap = 300, 40
    panels = [
        _field_panel(fields.Gravitation("potential"), "-grad phi, the potential's field", MANHATTAN,
                     10.0, 11, size, 0, (masses, positions)),  # fmt: skip
        _field_panel(fields.Gravitation("force"), "G M / r² along the line, the law", MANHATTAN,
                     10.0, 11, size, size + gap, (masses, positions)),  # fmt: skip
    ]
    width = 2 * size + gap
    return (
        f'<svg class="guide-figure" viewBox="0 0 {width} {size + 30}" role="img" '
        f'aria-label="Two fields around a mass in taxicab space" '
        f'style="max-width:100%;height:auto;font-family:var(--font-body)">'
        + "".join(panels)
        + "</svg>"
    )


def euclidean_field():
    """The same mass in Euclidean space, where the gradient and the law are one field."""
    masses, positions = [decimal("1e12", KILOGRAM)], [Vector2(0.0 * METRE, 0.0 * METRE)]
    size = 300
    return (
        f'<svg class="guide-figure" viewBox="0 0 {size} {size + 30}" role="img" '
        f'aria-label="The field around a mass in Euclidean space" '
        f'style="max-width:100%;height:auto;font-family:var(--font-body)">'
        + _field_panel(fields.Gravitation("potential"), "Euclidean: -grad phi and the law agree",
                       EUCLIDEAN, 10.0, 11, size, 0, (masses, positions))  # fmt: skip
        + "</svg>"
    )
