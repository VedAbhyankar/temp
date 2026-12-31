"""The guides' drawings, each made from the engine's own numbers as a page is
built (tools/build_guide.py's {{svg:NAME}}). A function here returns one SVG
element as text; every value it draws is worked out by the engine at that
moment, and the drawing only places it. Colours are the guides' own: blue for a
range the engine computed, pink for an exact value, and for sizes a scale from
pale to deep that reads on white.
"""

import html
import math

from mathematics.core.quantity import METRE, IndeterminateError, decimal
from mathematics.geometry.metric import EUCLIDEAN, MANHATTAN
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation import fields
from simulation import world as world_module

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
    parts.append(
        f'<rect x="0" y="0" width="{size}" height="{size}" fill="#fbfcfd" stroke="#d4dde5"/>'
    )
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


# --- the Earth's pull and the uniform field (Tier 5) ----------------------------------------

_EARTH_PANELS = (
    ("20 000 km round the Earth", (-2.0e7, 2.0e7), (-2.6e7, 1.4e7)),
    ("1000 km above the ground", (-5.0e5, 5.0e5), (0.0, 1.0e6)),
    ("100 m above the ground", (-50.0, 50.0), (0.0, 100.0)),
)


def earth_zooms():
    """The Earth's pull at three scales, arrows of one length shaded by its size on
    one log scale for all three: round the planet the arrows point to its centre and
    pale with distance; 1000 km up they lean in and pale with height; in 100 m they
    are parallel and one shade, the uniform field's look, the size differing by a
    few parts in a hundred thousand. Places inside the Earth are left out: the pull
    there is not the pull of a point."""
    earth = fields.PlanetField("earth", 2)
    count, size, gap = 9, 260, 30
    panels = []
    for title, (x0, x1), (y0, y1) in _EARTH_PANELS:
        rows = []
        for i in range(count):
            for j in range(count):
                x = x0 + (x1 - x0) * i / (count - 1)
                y = y0 + (y1 - y0) * j / (count - 1)
                place = Vector2(decimal(repr(x), METRE), decimal(repr(y), METRE))
                if math.hypot(x, y + earth.radius.value) < earth.radius.value:
                    continue
                g = earth.field_at(place)
                rows.append((x, y, g[0].value, g[1].value))
        panels.append((title, (x0, x1), (y0, y1), rows))
    every = [math.hypot(gx, gy) for *_, rows in panels for (_, _, gx, gy) in rows]
    low, high = math.log(min(every)), math.log(max(every))
    parts = []
    for k, (title, (x0, x1), (y0, y1), rows) in enumerate(panels):
        ox = k * (size + gap)
        sx = (size - 30) / (x1 - x0)
        sy = (size - 30) / (y1 - y0)
        parts.append(f'<g transform="translate({ox},0)">')
        parts.append(f'<rect width="{size}" height="{size}" fill="#fbfcfd" stroke="#d4dde5"/>')
        if k == 0:  # the Earth itself, to scale
            cx, cy = 15 + (0.0 - x0) * sx, 15 + (y1 + earth.radius.value) * sy
            parts.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{earth.radius.value * sx:.1f}" '
                f'fill="#d9e6d2" stroke="#7d9b73"/>'
            )
        if k == 1:  # the ground, curving away
            cx, cy, r = (
                15 + (0.0 - x0) * sx,
                15 + (y1 + earth.radius.value) * sy,
                earth.radius.value,
            )
            parts.append(
                f'<clipPath id="clip{k}"><rect width="{size}" height="{size}"/></clipPath>'
                f'<circle clip-path="url(#clip{k})" cx="{cx:.1f}" cy="{cy:.1f}" '
                f'r="{r * sx:.1f}" fill="#d9e6d2" stroke="#7d9b73"/>'
            )
        sizes = []
        for x, y, gx, gy in rows:
            t = (math.log(math.hypot(gx, gy)) - low) / (high - low)
            sizes.append(math.hypot(gx, gy))
            parts.append(_arrow(15 + (x - x0) * sx, 15 + (y1 - y) * sy, gx, -gy, _shade(t)))
        parts.append(
            f'<text x="{size / 2:.0f}" y="{size + 18}" text-anchor="middle" font-size="13" '
            f'fill="#132130">{html.escape(title)}</text>'
            f'<text x="{size / 2:.0f}" y="{size + 36}" text-anchor="middle" font-size="12" '
            f'fill="#44566a">|g| from {min(sizes):.6g} to {max(sizes):.6g} m/s²</text></g>'
        )
    width = 3 * size + 2 * gap
    return (
        f'<svg class="guide-figure" viewBox="0 0 {width} {size + 44}" role="img" '
        f'aria-label="The Earth\'s pull at three scales" '
        f'style="max-width:100%;height:auto;font-family:var(--font-body)">'
        + "".join(parts)
        + "</svg>"
    )


_SCENES = (
    # name, start height (m), launch speed (m/s), launch angle (deg), step (s)
    ("a ball dropped from 20 m", "20", "0", 0, "0.001"),
    ("a ball thrown at 30 m/s, 45 degrees up", "0", "30", 45, "0.001"),
    ("a ball dropped from 490 m", "490", "0", 0, "0.01"),
    ("a shell fired at 300 m/s, 45 degrees up", "0", "300", 45, "0.01"),
    ("a probe dropped from 10 km", "10000", "0", 0, "0.01"),
    ("a probe dropped from 100 km", "100000", "0", 0, "0.05"),
)


def _flight(height, speed, angle, step, planet):
    """One flight, forward Euler at `step`, in the Earth's real pull or in a uniform
    field of its pull at the ground, until the uniform run lands: the scene, the body."""
    from mathematics.core.quantity import DIMENSIONLESS, METRE_PER_SECOND, SECOND
    from mathematics.special import angles
    from physics.gravitation.units import EARTH_GM, EARTH_RADIUS
    from simulation.scene import Scene

    scene = Scene(step_size=decimal(step, SECOND), axes=2)
    if planet:
        scene.set_planet("earth")
    else:
        g0 = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)
        scene.set_gravity(Vector2(0.0 * g0, -g0))
    v = angles.polar(
        decimal(speed, METRE_PER_SECOND), angles.degrees(decimal(str(angle), DIMENSIONLESS))
    )
    body = scene.add_body("Body", Vector2(0.0 * METRE, decimal(height, METRE)), v,
                          decimal("1", KILOGRAM))  # fmt: skip
    return scene, body


def earth_tolerances():
    """For each flight, run twice by forward Euler: in a uniform field of the Earth's
    pull at the ground, G M / R^2, and in the Earth's real pull. Both are stepped the
    same number of steps, until the uniform run reaches the ground. The table gives
    how far apart the two runs end, beside the real run's own declared range at that
    step, and says whether the uniform field is within the run's tolerance: whether
    the run, as declared, could tell the two apart at all."""
    rows = []
    for name, height, speed, angle, step in _SCENES:
        uniform, u_body = _flight(height, speed, angle, step, planet=False)
        real, r_body = _flight(height, speed, angle, step, planet=True)
        uniform.stop_when(uniform.watch_position(u_body.id, 0.0 * METRE, axis=1))
        steps = 0
        while not uniform.stopped and steps < 200_000:
            uniform.step()
            real.step()
            steps += 1
        xu, xr = uniform.reading(u_body.id).x, real.reading(r_body.id).x
        apart = max(abs(a.value - b.value) for a, b in zip(xu, xr))
        declared = max(c.radius for c in xr)
        model = r_body.phases[-1].model
        bound = max(c.upper for c in model[0]) if model else 0.0
        verdict = "within its tolerance" if apart <= declared else "beyond it: use the real pull"
        colour = "var(--pass)" if apart <= declared else "var(--fail)"
        rows.append(
            f"<tr><td>{html.escape(name)}</td><td>{step} s × {steps}</td>"
            f"<td>{uniform.time.value:.6g} s</td><td>{apart:.3g} m</td><td>{declared:.3g} m</td>"
            f'<td>{bound:.3g} m</td><td style="color:{colour}">{verdict}</td></tr>'
        )
    return (
        '<div class="table-scroll"><table><thead><tr><th>Flight</th><th>Steps</th>'
        "<th>Flight time</th><th>Uniform and real runs apart</th>"
        "<th>Real run's declared range</th><th>Closed form's model bound</th>"
        "<th>The uniform field is</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


# --- charts: a frame, axes and marks, in the guides' colours ----------------------------
#
# The charts below take their colours from the page's own CSS, by class (.axis, .grid,
# .band) or by its custom properties (var(--range) and the rest), so that each reads on
# white and in the dark theme alike.

_INK = {
    "range": "var(--range)",
    "truth": "var(--truth)",
    "pass": "var(--pass)",
    "refuse": "var(--refuse)",
    "ink": "var(--ink)",
    "ink-2": "var(--ink-2)",
    "ink-3": "var(--ink-3)",
}


def _svg(width, height, label, body):
    """One drawing, scaled to the column's width."""
    return (
        f'<svg class="guide-figure" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="{html.escape(label)}" style="font-family:var(--font-mono)">{body}</svg>'
    )


def _text(x, y, words, anchor="start", strong=False, colour=None, size=11):
    css = ' class="label-strong"' if strong else ""
    fill = f' style="fill:{_INK.get(colour, colour)}"' if colour else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}"{css}{fill}>'
        f"{html.escape(words)}</text>"
    )


def _segment(x1, y1, x2, y2, colour="ink-3", width=1.2, dash=None):
    style = f"stroke:{_INK.get(colour, colour)};stroke-width:{width}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" style="{style}"/>'


def _pointer(x, y, dx, dy, colour, width=2.0, head=7.0):
    """An arrow from (x, y) to (x + dx, y + dy), in SVG coordinates, its head drawn."""
    size = math.hypot(dx, dy)
    if size == 0.0:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2" style="fill:{_INK.get(colour, colour)}"/>'
    ux, uy = dx / size, dy / size
    x2, y2 = x + dx, y + dy
    left = (x2 - ux * head - uy * head * 0.5, y2 - uy * head + ux * head * 0.5)
    right = (x2 - ux * head + uy * head * 0.5, y2 - uy * head - ux * head * 0.5)
    ink = _INK.get(colour, colour)
    return (
        f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2 - ux * head * 0.6:.1f}" '
        f'y2="{y2 - uy * head * 0.6:.1f}" style="stroke:{ink};stroke-width:{width}"/>'
        f'<polygon points="{x2:.1f},{y2:.1f} {left[0]:.1f},{left[1]:.1f} {right[0]:.1f},'
        f'{right[1]:.1f}" style="fill:{ink}"/>'
    )


class _Frame:
    """A plotting area: data to pixels, on a linear or a log scale on each axis."""

    def __init__(self, left, top, width, height, xs, ys, xlog=False, ylog=False):
        self.left, self.top, self.width, self.height = left, top, width, height
        self.xlog, self.ylog = xlog, ylog
        self.xs = tuple(math.log10(v) for v in xs) if xlog else tuple(xs)
        self.ys = tuple(math.log10(v) for v in ys) if ylog else tuple(ys)

    def x(self, value):
        value = math.log10(value) if self.xlog else value
        return self.left + (value - self.xs[0]) / (self.xs[1] - self.xs[0]) * self.width

    def y(self, value):
        value = math.log10(value) if self.ylog else value
        return self.top + (self.ys[1] - value) / (self.ys[1] - self.ys[0]) * self.height

    def axes(self, xticks, yticks, xlabel="", ylabel=""):
        """The frame's axes with gridlines at the ticks, each tick (value, label)."""
        right, bottom = self.left + self.width, self.top + self.height
        parts = []
        for value, label in yticks:
            y = self.y(value)
            parts.append(
                f'<line class="grid" x1="{self.left:.1f}" y1="{y:.1f}" x2="{right:.1f}" '
                f'y2="{y:.1f}"/>'
            )
            parts.append(_text(self.left - 6, y + 4, label, "end"))
        for value, label in xticks:
            x = self.x(value)
            parts.append(
                f'<line class="grid" x1="{x:.1f}" y1="{self.top:.1f}" x2="{x:.1f}" '
                f'y2="{bottom:.1f}"/>'
            )
            parts.append(_text(x, bottom + 16, label, "middle"))
        parts.append(
            f'<line class="axis" x1="{self.left:.1f}" y1="{bottom:.1f}" x2="{right:.1f}" '
            f'y2="{bottom:.1f}"/><line class="axis" x1="{self.left:.1f}" y1="{self.top:.1f}" '
            f'x2="{self.left:.1f}" y2="{bottom:.1f}"/>'
        )
        if xlabel:
            parts.append(_text(self.left + self.width / 2, bottom + 34, xlabel, "middle"))
        if ylabel:
            parts.append(_text(self.left - 6, self.top - 10, ylabel, "start"))
        return "".join(parts)

    def line(self, points, colour="range", width=2.0, dash=None):
        """A polyline through (x, y) data points."""
        drawn = " ".join(f"{self.x(a):.1f},{self.y(b):.1f}" for a, b in points)
        style = f"fill:none;stroke:{_INK[colour]};stroke-width:{width};stroke-linejoin:round"
        if dash:
            style += f";stroke-dasharray:{dash}"
        return f'<polyline points="{drawn}" style="{style}"/>'

    def band(self, xs, lows, highs):
        """The region between two curves: a range, value ± radius, over time."""
        top = [f"{self.x(a):.1f},{self.y(b):.1f}" for a, b in zip(xs, highs)]
        bottom = [f"{self.x(a):.1f},{self.y(b):.1f}" for a, b in zip(reversed(xs), reversed(lows))]
        return f'<polygon class="band" points="{" ".join(top + bottom)}"/>'

    def dots(self, points, colour="range", radius=2.6):
        return "".join(
            f'<circle cx="{self.x(a):.1f}" cy="{self.y(b):.1f}" r="{radius}" '
            f'style="fill:{_INK[colour]};stroke:var(--sheet);stroke-width:1"/>'
            for a, b in points
        )


def _legend(x, y, entries, step=18):
    """A key of short lines, each (colour, words), from (x, y) down."""
    parts = []
    for colour, words in entries:
        parts.append(_segment(x, y - 4, x + 22, y - 4, colour, 2.4))
        parts.append(_text(x + 30, y, words, colour=colour))
        y += step
    return "".join(parts)


def _powers_of_ten(low, high, every=1):
    return [(10.0**k, f"1e{k}") for k in range(low, high + 1, every)]


# --- Tier 1: sines and cosines with proven ranges, and the metric -------------------------


def sine_series_terms():
    """The size of each term of sin x's series, x - x^3/3! + x^5/5! - ..., at three
    angles, worked in the engine's arithmetic as mathematics/special/angles.py's
    _series works them (each term the last times -x^2 / ((n+1)(n+2))), up to the first
    term below 1e-20, the one left out, whose size bounds the rest (A1.8)."""
    from mathematics.core.quantity import Quantity
    from mathematics.special import angles

    frame = _Frame(70, 24, 470, 250, (0, 55), (1e-22, 1e4), ylog=True)
    parts = [frame.axes([(n, str(n)) for n in range(0, 56, 5)], _powers_of_ten(-22, 4, 2),
                        "the power n of the term xⁿ/n!", "size of the term")]  # fmt: skip
    limit = frame.y(angles.NEGLIGIBLE_TERM)
    parts.append(_segment(frame.left, limit, frame.left + frame.width, limit, "refuse", 1.4, "5 4"))
    parts.append(_text(frame.x(35), limit + 15, "the sum stops below 1e-20", colour="refuse"))
    key = []
    for x, colour in ((0.5, "range"), (3.0, "pass"), (8.0, "truth")):
        angle = Quantity(x)
        term, power, points = angle, 1, [(1, x)]
        while True:
            term = -term * angle * angle / float((power + 1) * (power + 2))
            power += 2
            size = abs(term).upper
            points.append((power, max(size, 1e-22)))
            if size < angles.NEGLIGIBLE_TERM:
                break
        parts.append(frame.line(points, colour, 1.8))
        parts.append(frame.dots(points[:-1], colour))
        last = points[-1]
        parts.append(
            f'<circle cx="{frame.x(last[0]):.1f}" cy="{frame.y(last[1]):.1f}" r="3.8" '
            f'style="fill:var(--sheet);stroke:{_INK[colour]};stroke-width:1.8"/>'
        )
        key.append((colour, f"x = {x:g} rad: {len(points) - 1} terms summed"))
    parts.append(_legend(frame.x(28), frame.y(1e3), key))
    return _svg(
        560, 320, "The sizes of the terms of the sine series at three angles", "".join(parts)
    )


def sine_radius():
    """The radius of the engine's sin x and cos x for x from 0 to 8 rad (A1.8): the
    rounding of the series, which grows with its largest term, about e^x / sqrt(2 pi x)."""
    from mathematics.core.quantity import Quantity
    from mathematics.special import angles

    frame = _Frame(70, 24, 470, 230, (0, 8), (1e-17, 1e-11), ylog=True)
    parts = [frame.axes([(n, str(n)) for n in range(0, 9)], _powers_of_ten(-17, -11),
                        "the angle x, in radians", "radius of the range")]  # fmt: skip
    xs = [k * 0.05 for k in range(0, 161)]
    for function, colour in ((angles.sin, "range"), (angles.cos, "truth")):
        points = [(x, max(function(Quantity(x)).radius, 1e-17)) for x in xs]
        parts.append(frame.line(points, colour, 1.6))
    parts.append(_legend(frame.x(0.3), frame.y(3e-12), [("range", "sin x"), ("truth", "cos x")]))
    return _svg(560, 300, "The radius of the engine's sine and cosine against the angle",
                "".join(parts))  # fmt: skip


def unit_circles():
    """The places one metre from the origin, by each of the three metrics (A1.3): each
    direction (cos t, sin t), from the engine's own cos and sin, scaled to length one by
    the metric's direction(). The marks are the walk (3, 4) m scaled so: (0.6, 0.8) by
    Pythagoras, (3/7, 4/7) by the taxicab, (0.75, 1) by the largest component."""
    from mathematics.special import angles
    from mathematics.geometry.metric import CHEBYSHEV

    size = 340
    frame = _Frame(40, 20, size - 60, size - 60, (-1.25, 1.25), (-1.25, 1.25))
    ticks = [(v, f"{v:g}") for v in (-1, -0.5, 0, 0.5, 1)]
    parts = [frame.axes(ticks, ticks)]
    walk = Vector2(decimal("3", METRE), decimal("4", METRE))
    count, legend_y = 96, 40
    for metric, colour, name in ((EUCLIDEAN, "range", "Euclidean: √(x² + y²) = 1"),
                                 (MANHATTAN, "truth", "manhattan: |x| + |y| = 1"),
                                 (CHEBYSHEV, "pass", "chebyshev: max(|x|, |y|) = 1")):  # fmt: skip
        points = []
        for k in range(count + 1):
            t = angles.PI * (2.0 * k / count)
            unit = metric.direction(Vector2(angles.cos(t) * METRE, angles.sin(t) * METRE))
            points.append((unit[0].value, unit[1].value))
        parts.append(frame.line(points, colour, 1.8))
        mark = metric.direction(walk)
        parts.append(frame.dots([(mark[0].value, mark[1].value)], colour, 4.0))
        parts.append(_text(size, legend_y, name, colour=colour, strong=True))
        parts.append(_text(size, legend_y + 16,
                           f"(3, 4) scaled to it: ({mark[0].value:.4g}, {mark[1].value:.4g})"))  # fmt: skip
        legend_y += 50
    parts.append(_segment(frame.x(0), frame.y(0), frame.x(0.75), frame.y(1), "ink-3", 1, "3 3"))
    return _svg(size + 250, size, "The places one metre from the origin by three metrics",
                "".join(parts))  # fmt: skip


# --- Tier 2: a = F / m, Euler's declared error, and the calculator's check ----------------


def _pushed_cart():
    """A 20 kg cart pushed by 200 N along x for 2 s, then coasting to 3 s, stepped every
    10 ms: the scene the Tier 2 guide runs."""
    from mathematics.core.quantity import METRE_PER_SECOND, SECOND
    from mathematics.core.units_dynamics import NEWTON
    from simulation.scene import Scene

    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    cart = scene.add_body("Cart", Vector2(0.0 * METRE, 0.0 * METRE), rest, decimal("20", KILOGRAM))
    scene.set_force(cart.id, "push", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))
    scene.schedule_force(cart.id, decimal("2", SECOND), "push", None)
    scene.stop_at_time(decimal("3", SECOND))
    scene.run()
    return scene, cart


def euler_error_axis():
    """The pushed cart's simulated position less the calculator's, along x, at every
    recorded step, with the range forward Euler declared for it (simulation.readings.
    error_history): the band's top edge is the calculator, zero, from the first step to
    the last. The lag grows as 1/2 a t dt while the push acts, and stays at 0.1 m once it
    ends (A1.7, A0.29)."""
    from simulation.observables import readings

    scene, cart = _pushed_cart()
    rows = readings.error_history(scene, cart.id)
    times = [row["time"] for row in rows]
    values = [row["x_error"][0]["value"] for row in rows]
    radii = [row["x_error"][0]["radius"] for row in rows]
    frame = _Frame(78, 30, 470, 240, (0, 3), (-0.3, 0.04))
    ticks = [(v / 100, f"{v / 100:g}") for v in range(-30, 5, 5)]
    parts = [frame.axes([(t, f"{t:g} s") for t in (0, 0.5, 1, 1.5, 2, 2.5, 3)], ticks,
                        "time", "simulated x − calculator's x, m")]  # fmt: skip
    parts.append(frame.band(times, [v - r for v, r in zip(values, radii)],
                            [v + r for v, r in zip(values, radii)]))  # fmt: skip
    parts.append(frame.line([(0, 0), (3, 0)], "truth", 2.2))
    parts.append(frame.line(list(zip(times, values)), "range", 2.0))
    parts.append(_segment(frame.x(2), frame.top, frame.x(2), frame.top + frame.height, "ink-3",
                          1, "4 3"))  # fmt: skip
    parts.append(_text(frame.x(2) + 6, frame.top + 12, "the push ends at 2 s"))
    parts.append(_legend(frame.x(0.08), frame.y(-0.215), [
        ("truth", "the calculator: zero by definition"),
        ("range", "the simulation's nominal x, lagging"),
    ]))  # fmt: skip
    parts.append(_text(frame.x(0.11), frame.y(-0.215) + 36, "shaded: the range Euler declared",
                       colour="range"))  # fmt: skip
    return _svg(570, 320, "The cart's simulated position less the calculator's, with its range",
                "".join(parts))  # fmt: skip


# --- Tier 3: work stretch by stretch, and forward Euler's energy drift ---------------------


def energy_drift():
    """A 1 kg ball dropped from 490 m and stepped every 0.1 s for 10 s under forward
    Euler: its mechanical energy less the 4802 J it started with, at every recorded step
    (simulation.readings.energy_history), with its range. The nominal value climbs by
    1/2 m g^2 t dt, 48.02 J at 10 s; the range is as wide, and its lower edge stays on
    the energy the ball started with (A3.5)."""
    from mathematics.core.quantity import METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND
    from simulation.observables import readings
    from simulation.scene import Scene

    scene = Scene(step_size=decimal("0.1", SECOND), axes=2)
    scene.set_integrator("explicit euler")
    scene.set_gravity(Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)))
    ball = scene.add_body(
        "Ball",
        Vector2(0.0 * METRE, decimal("490.0", METRE)),
        Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        decimal("1.0", KILOGRAM),
    )
    scene.stop_at_time(decimal("10.0", SECOND))
    scene.run()
    rows = readings.energy_history(scene, ball.id)
    start = rows[0]["mechanical"]["value"]
    times = [row["time"] for row in rows]
    gains = [row["mechanical"]["value"] - start for row in rows]
    radii = [row["mechanical"]["radius"] for row in rows]
    frame = _Frame(70, 30, 470, 230, (0, 10), (-10, 100))
    parts = [frame.axes([(t, f"{t:g} s") for t in range(0, 11, 2)],
                        [(e, f"{e:g}") for e in range(0, 101, 20)],
                        "time", "mechanical energy − its start, J")]  # fmt: skip
    parts.append(frame.band(times, [g - r for g, r in zip(gains, radii)],
                            [g + r for g, r in zip(gains, radii)]))  # fmt: skip
    parts.append(frame.line([(0, 0), (10, 0)], "truth", 2.2))
    parts.append(frame.line(list(zip(times, gains)), "range", 2.0))
    parts.append(frame.dots([(times[-1], gains[-1])], "range", 3.4))
    parts.append(_text(frame.x(times[-1]) - 6, frame.y(gains[-1]) - 10,
                       f"+{gains[-1]:.2f} J ± {radii[-1]:.2f} J", "end", colour="range"))  # fmt: skip
    parts.append(_legend(frame.x(0.4), frame.y(88), [
        ("truth", "the exact motion: mechanical energy kept"),
        ("range", "forward Euler's nominal energy, climbing"),
    ]))  # fmt: skip
    parts.append(_text(frame.x(0.45), frame.y(88) + 36, "shaded: its declared range",
                       colour="range"))  # fmt: skip
    return _svg(560, 310, "A falling ball's mechanical energy under forward Euler, with its range",
                "".join(parts))  # fmt: skip


# --- Tier 4: two point masses colliding ----------------------------------------------------


def cut_shot():
    """A cut shot at the moment of contact: a 0.17 kg cue ball at 2 m/s strikes an
    identical ball at rest, whose centre lies 0.057 m away along (0.6, 0.8). The
    velocities after are tier4_momentum.collisions.elastic's: each ball's change lies
    along the line of centres, and the two leave at right angles (A4.5, A4.6)."""
    from mathematics.core.quantity import METRE_PER_SECOND
    from physics.momentum import collisions

    mass = decimal("0.17", KILOGRAM)
    cue, struck = Vector2(0.0 * METRE, 0.0 * METRE), Vector2(decimal("0.0342", METRE),
                                                            decimal("0.0456", METRE))  # fmt: skip
    before = Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    still = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    after_cue, after_struck = collisions.elastic(mass, cue, before, mass, struck, still)
    metres, speed = 1400.0, 110.0  # pixels per metre of the table, per m/s of velocity
    ox, oy = 130.0, 250.0

    def place(v):
        return ox + v[0].value * metres, oy - v[1].value * metres

    def arrow(start, v, colour, dash=False):
        x, y = start
        if dash:
            return _segment(x, y, x + v[0].value * speed, y - v[1].value * speed, colour, 1.6,
                            "6 4") + _pointer(x + v[0].value * speed * 0.9,
                                              y - v[1].value * speed * 0.9,
                                              v[0].value * speed * 0.1,
                                              -v[1].value * speed * 0.1, colour, 1.6)  # fmt: skip
        return _pointer(x, y, v[0].value * speed, -v[1].value * speed, colour, 2.4, 9)

    radius = 0.0285 * metres
    parts = []
    a, b = place(cue), place(struck)
    dx, dy = b[0] - a[0], b[1] - a[1]
    parts.append(_segment(a[0] - dx * 1.0, a[1] - dy * 1.0, b[0] + dx * 2.4, b[1] + dy * 2.4,
                          "ink-3", 1.0, "2 4"))  # fmt: skip
    parts.append(_text(b[0] + dx * 2.4 + 6, b[1] + dy * 2.4 + 4, "line of centres", colour="ink-2"))
    for centre, colour in ((a, "range"), (b, "truth")):
        ink = _INK[colour]
        parts.append(
            f'<circle cx="{centre[0]:.1f}" cy="{centre[1]:.1f}" r="{radius:.1f}" '
            f'style="fill:color-mix(in srgb, {ink} 10%, transparent);stroke:{ink};'
            f'stroke-width:1.6"/>'
        )
    parts.append(arrow(a, before, "ink-2", dash=True))
    parts.append(arrow(a, after_cue, "range"))
    parts.append(arrow(b, after_struck, "truth"))
    tip_cue = (a[0] + after_cue[0].value * speed, a[1] - after_cue[1].value * speed)
    tip_struck = (b[0] + after_struck[0].value * speed, b[1] - after_struck[1].value * speed)
    tip_before = (a[0] + before[0].value * speed, a[1] - before[1].value * speed)
    parts.append(_text(tip_before[0] + 8, tip_before[1] + 4, "cue ball before: (2, 0) m/s",
                       colour="ink-2"))  # fmt: skip
    parts.append(_text(tip_cue[0] + 8, tip_cue[1] + 14,
                       f"cue ball after: ({after_cue[0].value:.2f}, {after_cue[1].value:.2f}) m/s",
                       colour="range"))  # fmt: skip
    parts.append(_text(tip_struck[0] + 10, tip_struck[1] - 2,
                       f"struck ball after: ({after_struck[0].value:.2f}, "
                       f"{after_struck[1].value:.2f}) m/s", colour="truth"))  # fmt: skip
    return _svg(560, 380, "A cut shot: the cue ball and the struck ball leave at right angles",
                "".join(parts))  # fmt: skip


# --- Tier 6: rotation in a plane ------------------------------------------------------------


def cross_area():
    """Two flat vectors, a = (3, 0) m and b = (1, 2) m, and the parallelogram they span:
    its signed area is Vector.cross, a x b = a_x b_y - a_y b_x, worked out by the engine,
    positive because b lies counterclockwise of a (A1.6)."""
    a = Vector2(decimal("3", METRE), 0.0 * METRE)
    b = Vector2(decimal("1", METRE), decimal("2", METRE))
    area, back = a.cross(b), b.cross(a)
    frame = _Frame(50, 20, 420, 210, (-0.5, 4.5), (-0.25, 2.25))
    parts = [frame.axes([(v, f"{v:g}") for v in range(0, 5)], [(v, f"{v:g}") for v in (0, 1, 2)],
                        "x, m", "y, m")]  # fmt: skip
    corners = [(0, 0), (a[0].value, a[1].value), ((a + b)[0].value, (a + b)[1].value),
               (b[0].value, b[1].value)]  # fmt: skip
    drawn = " ".join(f"{frame.x(p):.1f},{frame.y(q):.1f}" for p, q in corners)
    parts.append(f'<polygon class="band" points="{drawn}" style="stroke-dasharray:4 3"/>')
    for v, colour, name in ((a, "range", "a = (3, 0) m"), (b, "truth", "b = (1, 2) m")):
        x1, y1 = frame.x(v[0].value), frame.y(v[1].value)
        parts.append(_pointer(frame.x(0), frame.y(0), x1 - frame.x(0), y1 - frame.y(0), colour,
                              2.4, 9))  # fmt: skip
        parts.append(_text(x1 + 8, y1 + (16 if v is a else -6), name, colour=colour, strong=True))
    middle = frame.x((a + b)[0].value / 2), frame.y((a + b)[1].value / 2)
    parts.append(_text(middle[0], middle[1] - 4, f"a × b = {area.value:g} m²", "middle",
                       strong=True))  # fmt: skip
    parts.append(_text(middle[0], middle[1] + 14, f"b × a = {back.value:g} m²", "middle"))
    # the turn from a to b: counterclockwise, a quarter-circle arc near the origin
    r0 = 34.0
    ox, oy = frame.x(0), frame.y(0)
    end_angle = math.atan2(b[1].value, b[0].value)
    ex, ey = ox + r0 * math.cos(end_angle), oy - r0 * math.sin(end_angle)
    parts.append(
        f'<path d="M{ox + r0:.1f},{oy:.1f} A{r0},{r0} 0 0 0 {ex:.1f},{ey:.1f}" '
        f'style="fill:none;stroke:var(--ink-2);stroke-width:1.2"/>'
    )
    return _svg(500, 280, "The parallelogram two flat vectors span, and its signed area",
                "".join(parts))  # fmt: skip


def _asteroid(shape, sources, speed):
    """Tier 5's asteroid as a rigid body: 2e9 kg, 10 000 km from a 6e24 kg planet, on
    a circular orbit, lying at 45 degrees to the line to the planet and not turning."""
    from mathematics.core.quantity import DIMENSIONLESS, METRE_PER_SECOND
    from mathematics.special.angles import degrees
    from physics.rotation import turning
    from physics.rotation.body import RigidBody

    body = RigidBody(Vector2(decimal("1e7", METRE), 0.0 * METRE),
                     Vector2(0.0 * METRE_PER_SECOND, speed), decimal("2e9", KILOGRAM), shape,
                     orientation=degrees(decimal("45", DIMENSIONLESS)))  # fmt: skip
    return body, turning.Tumbling(body, sources)


def asteroid_spin():
    """The asteroid's spin over 600 one-second steps of velocity Verlet (engine/
    tier6_rotation/turning.py's Tumbling), with the range the half-step estimate
    declares (A6.8): the planet pulls its near lump harder than its far one, and turns it
    clockwise, toward the line between them (A6.6)."""
    from mathematics.core.quantity import SECOND
    from physics.gravitation import gravity
    from physics.rotation import shapes

    planet, centre = decimal("6e24", KILOGRAM), Vector2(0.0 * METRE, 0.0 * METRE)
    speed = gravity.circular_speed(planet, decimal("1e7", METRE))
    body, run = _asteroid(shapes.Dumbbell(decimal("100", METRE)), [(planet, centre)], speed)
    times, spins, radii = [0.0], [0.0], [0.0]
    for k in range(1, 601):
        run.step(decimal("1", SECOND))
        times.append(float(k))
        spins.append(body.omega.value * 1e4)
        radii.append(body.omega.radius * 1e4)
    frame = _Frame(70, 26, 470, 220, (0, 600), (-3.6, 0.4))
    parts = [frame.axes([(t, f"{t:g} s") for t in range(0, 601, 100)],
                        [(v, f"{v:g}") for v in (-3, -2, -1, 0)],
                        "time", "spin ω, 10⁻⁴ rad/s")]  # fmt: skip
    parts.append(frame.band(times, [s - r for s, r in zip(spins, radii)],
                            [s + r for s, r in zip(spins, radii)]))  # fmt: skip
    parts.append(frame.line([(0, 0), (600, 0)], "ink-3", 1.2, "4 3"))
    parts.append(frame.line(list(zip(times, spins)), "range", 2.0))
    end = times[-1], spins[-1]
    parts.append(frame.dots([end], "range", 3.4))
    parts.append(_text(frame.x(end[0]) - 8, frame.y(end[1]) + 18,
                       f"{spins[-1]:.3f} ± {radii[-1]:.3f} × 10⁻⁴ rad/s", "end",
                       colour="range"))  # fmt: skip
    parts.append(_text(frame.x(10), frame.y(0) - 8, "not turning at the start", colour="ink-2"))
    return _svg(560, 300, "The asteroid's spin, turned by the planet's pull, with its range",
                "".join(parts))  # fmt: skip


# --- Tier 7: the separating axis test and the impulse at a corner ------------------------


def _tier7_box(height):
    """The guide's 0.4 m by 0.2 m box tilted 30 degrees, its centre `height` m up, and a
    floor 4 m wide with its top at y = 0: their outlines, worked by the engine (A7.1)."""
    from mathematics.core.quantity import DIMENSIONLESS
    from mathematics.special import angles
    from physics.rotation import shapes
    from physics.collision import outline

    tilt = angles.degrees(decimal("30", DIMENSIONLESS))
    box = outline.outline(shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
                          Vector2(0.0 * METRE, decimal(height, METRE)), tilt)  # fmt: skip
    floor = outline.outline(shapes.Box(decimal("4", METRE), decimal("1", METRE)),
                            Vector2(0.0 * METRE, decimal("-0.5", METRE)), 0.0 * DIMENSIONLESS)  # fmt: skip
    return box, floor


def separating_axes():
    """The box 0.05 m above the floor, its lowest corner nearest, and each outline's
    shadow on two axes: the floor's top normal (0, 1), where a gap shows, so a line
    separates them (A7.3); and the box's own face normal at 30 degrees, where the shadows
    overlap. The separations are the engine's narrow.separations."""
    from physics.collision import narrow

    box, floor = _tier7_box("0.2366")
    gaps = narrow.separations(floor, box)
    corners = [(c[0].value, c[1].value) for c in box.corners]
    scale, ox, oy = 520.0, 230.0, 250.0

    def at(x, y):
        return ox + x * scale, oy - y * scale

    parts = []
    left, top = at(-0.42, 0.0)
    right, _ = at(0.42, 0.0)
    parts.append(f'<rect x="{left:.1f}" y="{top:.1f}" width="{right - left:.1f}" height="40" '
                 f'class="band"/>')  # fmt: skip
    parts.append(_text(left + 6, top + 26, "Floor: top at y = 0"))
    drawn = " ".join("{:.1f},{:.1f}".format(*at(x, y)) for x, y in corners)
    parts.append(f'<polygon points="{drawn}" style="fill:none;stroke:var(--range);'
                 f'stroke-width:2"/>')  # fmt: skip
    lowest = min(corners, key=lambda c: c[1])
    # the floor's normal: shadows on a vertical axis at the right
    axis_x = at(0.5, 0.0)[0]
    parts.append(_segment(axis_x, at(0, -0.06)[1], axis_x, at(0, 0.45)[1], "ink-3", 1.2))
    parts.append(_text(axis_x + 6, at(0, 0.45)[1] + 4, "axis n = (0, 1)", strong=True))
    parts.append(_text(axis_x + 10, at(0, 0.3)[1], "the box's shadow"))
    parts.append(_text(axis_x + 10, at(0, -0.04)[1], "the floor's"))
    high = max(c[1] for c in corners)
    parts.append(_segment(axis_x, at(0, lowest[1])[1], axis_x, at(0, high)[1], "range", 5))
    parts.append(_segment(axis_x, at(0, 0.0)[1], axis_x, at(0, -0.06)[1], "ink-2", 5))
    gap_y = 0.5 * lowest[1]
    parts.append(_text(axis_x + 10, at(0, gap_y)[1] + 4,
                       f"gap {gaps[1].value * 1000:.1f} mm: apart"))  # fmt: skip
    parts.append(_segment(at(lowest[0], lowest[1])[0], at(0, lowest[1])[1], axis_x,
                          at(0, lowest[1])[1], "ink-3", 0.8, "3 3"))  # fmt: skip
    parts.append(_segment(at(-0.42, 0)[0], at(0, 0)[1], axis_x, at(0, 0)[1], "ink-3", 0.8,
                          "3 3"))  # fmt: skip
    parts.append(_text(at(lowest[0], lowest[1])[0] - 8, at(0, lowest[1])[1] - 4,
                       "lowest corner", "end"))  # fmt: skip
    # the separating line, dashed, through the gap's middle
    parts.append(_segment(at(-0.42, gap_y)[0], at(0, gap_y)[1], at(0.42, gap_y)[0],
                          at(0, gap_y)[1], "truth", 1.4, "6 4"))  # fmt: skip
    parts.append(_text(at(-0.42, gap_y)[0], at(0, gap_y)[1] - 6, "a separating line",
                       colour="truth", strong=True))  # fmt: skip
    return _svg(700, 300, "A box above a floor and its shadow on the floor's normal",
                "".join(parts))  # fmt: skip


def corner_impulse():
    """The box at the moment its lowest corner meets the floor: the offset r from its
    centre to the corner, the push j n at the corner along n = (0, 1), and the lever arm
    r x n, the distance from the centre to the push's line, which turns the box (A7.5)."""
    box, _ = _tier7_box("0.186603")
    corners = [(c[0].value, c[1].value) for c in box.corners]
    centre = (box.centre[0].value, box.centre[1].value)
    lowest = min(corners, key=lambda c: c[1])
    r = (lowest[0] - centre[0], lowest[1] - centre[1])
    lever = r[0] * 1.0 - r[1] * 0.0  # r x n with n = (0, 1)
    scale, ox, oy = 560.0, 260.0, 262.0

    def at(x, y):
        return ox + x * scale, oy - y * scale

    parts = []
    left, top = at(-0.34, 0.0)
    right, _ = at(0.34, 0.0)
    parts.append(f'<rect x="{left:.1f}" y="{top:.1f}" width="{right - left:.1f}" height="24" '
                 f'class="band"/>')  # fmt: skip
    drawn = " ".join("{:.1f},{:.1f}".format(*at(x, y)) for x, y in corners)
    parts.append(f'<polygon points="{drawn}" style="fill:none;stroke:var(--range);'
                 f'stroke-width:2"/>')  # fmt: skip
    cx, cy = at(*centre)
    px, py = at(*lowest)
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3" style="fill:var(--ink)"/>')
    parts.append(_text(cx + 8, cy + 16, "centre"))
    parts.append(_pointer(cx, cy, px - cx, py - cy, "ink-2", 1.6, 8))
    parts.append(_text((cx + px) / 2 + 10, (cy + py) / 2 + 12,
                       f"r = ({r[0]:.4f}, {r[1]:.4f}) m"))  # fmt: skip
    parts.append(_pointer(px, py, 0.0, -80.0, "truth", 2.4, 10))
    parts.append(_text(px - 10, py - 50, "j n, n = (0, 1)", "end", colour="truth",
                       strong=True))  # fmt: skip
    # the push's line, and the lever arm from the centre to it
    parts.append(_segment(px, py, px, at(0, 0.36)[1], "truth", 1.0, "5 4"))
    parts.append(_segment(cx, cy, px, cy, "refuse", 2.2))
    parts.append(_text((cx + px) / 2, cy - 10, f"lever arm r × n = {lever:.4f} m", "middle",
                       colour="refuse", strong=True))  # fmt: skip
    return _svg(560, 300, "The push at a box's corner and its lever arm about the centre",
                "".join(parts))  # fmt: skip


# --- Tier 5, re-opened: the World's error -------------------------------------------------


def _circling(steps_per_orbit, exact_inputs=False):
    """tests/test_tier5_gravitation.py's circle: 1 kg round 1e12 kg at 10 m, stepped by
    velocity Verlet at T / steps_per_orbit. With exact_inputs, G is its middle taken as
    exact and the speed and the step 2.5 m/s and 0.125 s, so that nothing is seeded.
    Returns the World, the body, the step, and (G M, v0, h), each a float with its
    radius, for a 50-digit run to start from."""
    from mathematics.core.quantity import METRE_PER_SECOND, SECOND, Quantity
    from physics.dynamics.particle import Particle
    from physics.gravitation import gravity, laws as integrators
    from physics.gravitation.units import G

    mass, origin = decimal("1e12", KILOGRAM), Vector2(0.0 * METRE, 0.0 * METRE)
    if exact_inputs:
        constant = Quantity(G.value, G.dimension)

        def accelerations(masses, positions, given=None):
            return [gravity.acceleration(mass, origin, x, constant) for x in positions]

        law = integrators.Law(accelerations, lambda masses, positions: None, uniform=False)
        speed, dt = decimal("2.5", METRE_PER_SECOND), decimal("0.125", SECOND)
    else:
        law = integrators.fixed_masses([(mass, origin)])
        speed = gravity.circular_speed(mass, decimal("10", METRE))
        dt = gravity.period(mass, decimal("10", METRE)) * (1.0 / steps_per_orbit)
        constant = G
    moon = Particle(x=Vector2(decimal("10", METRE), 0.0 * METRE),
                    v=Vector2(0.0 * METRE_PER_SECOND, speed), mass=decimal("1", KILOGRAM))  # fmt: skip
    world = world_module.World([moon], law, "velocity verlet")
    inputs = ((constant.value * mass.value, constant.radius * mass.value),
              (speed.value, speed.radius), (dt.value, dt.radius))  # fmt: skip
    return world, moon, dt, inputs


def _verlet_in_decimals(gm, v0, h, steps):
    """Velocity Verlet round a mass at the origin from (10, 0) m at (0, v0), worked in
    50-digit decimals, which stand in for exact arithmetic: (x, y, vx, vy) after each
    step. gm, v0, h: decimal.Decimal."""
    import decimal as decimals

    with decimals.localcontext(decimals.Context(prec=50)):

        def pull(p):
            r2 = p[0] * p[0] + p[1] * p[1]
            scale = -gm / (r2 * r2.sqrt())
            return [scale * p[0], scale * p[1]]

        x, v = [decimals.Decimal(10), decimals.Decimal(0)], [decimals.Decimal(0), v0]
        found, a = [], pull(x)
        for _ in range(steps):
            x = [p + w * h + c * (h * h / 2) for p, w, c in zip(x, v, a)]
            a1 = pull(x)
            v = [w + (c + c1) * (h / 2) for w, c, c1 in zip(v, a, a1)]
            a = a1
            found.append(x + v)
        return found


def _nominal(world):
    """The World's nominal run, its places then its velocities, as floats."""
    xs, vs = world._main
    return [c.value for x in xs for c in x] + [c.value for v in vs for c in v]


def world_wrapping():
    """The wrapping effect, worked by the engine's Enclosure (A5.25). A square of
    deviations turns by 2 pi / 16 each step. Boxed square to the axes after every step,
    its half-width grows by cos t + sin t a step; carried as a parallelepiped whose
    columns turn with it, it stays the turned square."""
    from mathematics.core.enclosure import Enclosure

    turn = 2.0 * math.pi / 16
    c, s = math.cos(turn), math.sin(turn)
    turned = Enclosure([1.0, 1.0])
    boxes = [1.0]
    for _ in range(4):
        image = [[c * col[0] - s * col[1], s * col[0] + c * col[1]] for col in turned.carried()]
        turned.advance(image, [0.0, 0.0], [1.0, 1.0])
        boxes.append(boxes[-1] * (c + s))
    size, cx, cy = 26.0, 190.0, 160.0
    parts = []
    for k, half in enumerate(boxes):
        w = half * size
        parts.append(
            f'<rect x="{cx - w:.1f}" y="{cy - w:.1f}" width="{2 * w:.1f}" height="{2 * w:.1f}" '
            f'style="fill:none;stroke:var(--range);stroke-width:{1.0 + 0.3 * k:.1f};'
            f'stroke-opacity:{0.35 + 0.15 * k:.2f}"/>'
        )
    columns, widths = turned.columns, turned.widths
    corners = []
    for su, sv in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        px = su * widths[0] * columns[0][0] + sv * widths[1] * columns[1][0]
        py = su * widths[0] * columns[0][1] + sv * widths[1] * columns[1][1]
        corners.append(f"{cx + px * size:.1f},{cy - py * size:.1f}")
    parts.append(
        f'<polygon points="{" ".join(corners)}" style="fill:none;stroke:var(--truth);'
        f'stroke-width:2.4"/>'
    )
    parts.append(_text(cx, 300, "four steps of a turn in sixteen", "middle"))
    one_turn = (c + s) ** 16
    fine = (math.cos(2 * math.pi / 1000) + math.sin(2 * math.pi / 1000)) ** 1000
    parts.append(_legend(370, 60, [
        ("range", "boxed square to the axes each step"),
        ("truth", "the parallelepiped, turned with it"),
    ]))  # fmt: skip
    parts.append(_text(370, 118, f"box half-width after 4 steps: {boxes[-1]:.3f}"))
    parts.append(_text(370, 136, f"parallelepiped widths: {widths[0]:.6f}, {widths[1]:.6f}"))
    parts.append(_text(370, 166, f"one turn in 16 steps, boxed: × {one_turn:.1f}"))
    parts.append(_text(370, 184, f"one turn in 1000 steps, boxed: × {fine:.0f}"))
    parts.append(_text(370, 202, f"e^(2π) = {math.exp(2 * math.pi):.0f}"))
    return _svg(700, 320, "A turning square of deviations, boxed each step and carried turned",
                "".join(parts))  # fmt: skip


def world_corners():
    """The circle's run from each of the eight corners of G's, the speed's and the step's
    ranges, worked in 50 digits, less the nominal run, across the track (y), over one
    orbit of 200 steps; shaded, the declared first order, second order and rest, F + Q + R
    (A5.23 to A5.25). The farthest corner rides the shaded edge."""
    import decimal as decimals
    import itertools

    world, _, dt, ((gm, r_gm), (v0, r_v), (h, r_h)) = _circling(200)
    runs = []
    for sg, sv, sh in itertools.product((-1, 1), repeat=3):
        runs.append(_verlet_in_decimals(
            decimals.Decimal(gm) + sg * decimals.Decimal(r_gm),
            decimals.Decimal(v0) + sv * decimals.Decimal(r_v),
            decimals.Decimal(h) + sh * decimals.Decimal(r_h), 200))  # fmt: skip
    steps, bounds, gaps = [0], [0.0], [[0.0] for _ in runs]
    for k in range(200):
        world.step(dt)
        made = _nominal(world)
        steps.append(k + 1)
        bounds.append(world.sensitivity.declared()[1] * 100)
        for run, gap in zip(runs, gaps):
            gap.append(float(run[k][1] - decimals.Decimal(made[1])) * 100)
    frame = _Frame(70, 26, 470, 230, (0, 200), (-3, 3))
    parts = [frame.axes([(n, f"{n}") for n in range(0, 201, 50)],
                        [(v, f"{v:g}") for v in (-3, -2, -1, 0, 1, 2, 3)],
                        "steps of one orbit", "corner run − nominal run, on y, cm")]  # fmt: skip
    parts.append(frame.band(steps, [-b for b in bounds], bounds))
    for gap in gaps:
        parts.append(frame.line(list(zip(steps, gap)), "truth", 1.2))
    parts.append(_text(frame.x(196), frame.y(bounds[-1]) - 8,
                       f"declared ± {bounds[-1]:.3f} cm", "end", colour="range"))  # fmt: skip
    farthest = max(abs(gap[-1]) for gap in gaps)
    parts.append(_text(frame.x(196), frame.y(-bounds[-1]) + 18,
                       f"farthest corner {farthest:.3f} cm", "end", colour="truth"))  # fmt: skip
    return _svg(560, 300, "Eight corner runs and the declared range across the track",
                "".join(parts))  # fmt: skip


def world_rest_growth():
    """Three orbits of the circle at 200 steps each: the first order F, the second order
    Q and the rest R, the larger of x and y, after every step (A5.23 to A5.25); R twice,
    with the slopes' spread taken over the whole box (the method before the Hessian) and
    as the World takes it now, by the Hessian where the spread leads (A5.24)."""
    from mathematics.analysis import sensitivity

    def run(loose):
        original = sensitivity._Pull.spread
        if loose:  # every kick takes the spread over the whole box
            sensitivity._Pull.spread = lambda pull, reach, tight=False: pull.loose
        try:
            world, _, dt, _ = _circling(200)
            rows = []
            for _ in range(600):
                world.step(dt)
                carried = world.sensitivity
                rows.append((max(carried.first_order()[:2]), max(carried.second_order()[:2]),
                             max(carried.rest.hull()[:2])))  # fmt: skip
            return rows
        finally:
            sensitivity._Pull.spread = original

    now, before = run(False), run(True)
    steps = list(range(1, 601))
    frame = _Frame(78, 26, 450, 250, (0, 600), (1e-12, 1e2), ylog=True)
    parts = [frame.axes([(n, f"{n}") for n in range(0, 601, 200)], _powers_of_ten(-12, 2, 2),
                        "steps, 200 an orbit", "metres, the larger of x and y")]  # fmt: skip
    parts.append(frame.line([(n, row[0]) for n, row in zip(steps, now)], "ink-2", 1.6))
    parts.append(frame.line([(n, row[1]) for n, row in zip(steps, now)], "ink-3", 1.6, "4 3"))
    parts.append(frame.line([(n, max(row[2], 1e-12)) for n, row in zip(steps, before)],
                            "refuse", 2.0))  # fmt: skip
    parts.append(frame.line([(n, max(row[2], 1e-12)) for n, row in zip(steps, now)], "range", 2.2))
    parts.append(_legend(frame.x(14), frame.y(3e1), [
        ("ink-2", f"first order F: {now[-1][0]:.3g} m"),
        ("ink-3", f"second order Q: {now[-1][1]:.2g} m"),
        ("refuse", f"rest R, spread over the box: {before[-1][2]:.3g} m"),
        ("range", f"rest R, spread by the Hessian: {now[-1][2]:.2g} m"),
    ], 17))  # fmt: skip
    return _svg(560, 330, "The first order, the second and the rest over three orbits",
                "".join(parts))  # fmt: skip


def world_rounding():
    """The circle with every input exact (G its middle, 2.5 m/s, 0.125 s): the nominal
    run less the 50-digit run, the largest of its four numbers, after every step, and
    the rest the World declares, its rounding alone (A5.25)."""
    import decimal as decimals

    world, _, dt, ((gm, _), (v0, _), (h, _)) = _circling(0, exact_inputs=True)
    truth = _verlet_in_decimals(decimals.Decimal(gm), decimals.Decimal(v0),
                                decimals.Decimal(h), 200)  # fmt: skip
    steps, errors, bounds = [], [], []
    for k, state in enumerate(truth):
        world.step(dt)
        made = _nominal(world)
        steps.append(k + 1)
        errors.append(max(float(abs(decimals.Decimal(m) - t)) for m, t in zip(made, state)))
        bounds.append(max(world.sensitivity.declared()))
    frame = _Frame(78, 26, 450, 230, (0, 200), (1e-17, 1e-11), ylog=True)
    parts = [frame.axes([(n, f"{n}") for n in range(0, 201, 50)], _powers_of_ten(-17, -11),
                        "steps, 0.125 s each", "metres or m/s, the largest of four")]  # fmt: skip
    parts.append(frame.line(list(zip(steps, bounds)), "range", 2.2))
    parts.append(frame.line([(n, max(e, 1e-17)) for n, e in zip(steps, errors)], "truth", 1.4))
    parts.append(_legend(frame.x(8), frame.y(3e-12), [
        ("range", f"the declared rest: {bounds[-1]:.2g} after 200 steps"),
        ("truth", f"the rounding, against 50 digits: {errors[-1]:.2g}"),
    ]))  # fmt: skip
    return _svg(560, 300, "The rounding of the nominal run and the rest that holds it",
                "".join(parts))  # fmt: skip


# --- Tier 11a: the Boris step ----------------------------------------------------------------


def _boris_inputs(omega_dt):
    """A proton at 10^6 m/s across 1 T in a plane, stepped at Omega dt = omega_dt: the charge,
    the mass, B, the first velocity, the step, the exact radius and Omega, as Quantities."""
    from mathematics.core.quantity import DIMENSIONLESS, METRE_PER_SECOND, Quantity
    from physics.electromagnetism.charge.units import ELEMENTARY_CHARGE, PROTON_MASS, TESLA

    q, m, b = ELEMENTARY_CHARGE, PROTON_MASS, decimal("1", TESLA)
    speed = decimal("1e6", METRE_PER_SECOND)
    omega = q * b / m
    dt = Quantity(omega_dt, DIMENSIONLESS) / omega
    return q, m, b, Vector2(speed, 0.0 * METRE_PER_SECOND), dt, speed / omega, omega


def boris_polygon():
    """Boris's orbit at Omega dt = 0.5: thirteen steps from the origin, its vertices joined,
    on the circle the vertices share, beside the true circle and the true places at the same
    times. The polygon's circle is larger by sqrt(1 + (Omega dt/2)^2) and its vertices fall
    behind the true places by Omega dt - 2 atan(Omega dt/2) a step (A11.12)."""
    from physics.electromagnetism.charge import lorentz

    q, m, b, v, dt, radius, omega = _boris_inputs(0.5)
    r = radius.value
    origin = Vector2(0.0 * METRE, 0.0 * METRE)
    vertices = []
    for n in range(14):
        place, _ = lorentz.boris_orbit(origin, v, q, m, b, dt, n)
        vertices.append((place[0].value / r, place[1].value / r))
    truth = [(math.sin(0.5 * n), -(1.0 - math.cos(0.5 * n))) for n in range(14)]
    factor = lorentz.boris_radius_factor(omega * dt).value
    size, scale, cx, cy = 300, 118.0, 405.0, 40.0

    def px(point):
        return cx + scale * point[0], cy - scale * point[1]

    circle = (
        f'<circle cx="{px((0, -1))[0]:.1f}" cy="{px((0, -1))[1]:.1f}" r="{scale:.1f}" '
        f'style="fill:none;stroke:{_INK["ink-3"]};stroke-width:1.4;stroke-dasharray:5 4"/>'
    )
    # the polygon's own circle: the vertices lie at `factor` times the radius from the centre
    centre = _circumcentre(vertices[0], vertices[1], vertices[2])
    wide = (
        f'<circle cx="{px(centre)[0]:.1f}" cy="{px(centre)[1]:.1f}" r="{scale * factor:.1f}" '
        f'style="fill:none;stroke:{_INK["range"]};stroke-width:1;stroke-dasharray:2 3"/>'
    )
    polygon = " ".join(f"{px(p)[0]:.1f},{py:.1f}" for p, py in ((p, px(p)[1]) for p in vertices))
    parts = [circle, wide]
    parts.append(
        f'<polyline points="{polygon}" style="fill:none;stroke:{_INK["range"]};'
        'stroke-width:1.8;stroke-linejoin:round"/>'
    )
    for p in truth:
        parts.append(
            f'<circle cx="{px(p)[0]:.1f}" cy="{px(p)[1]:.1f}" r="2.6" '
            f'style="fill:{_INK["truth"]}"/>'
        )
    for p in vertices:
        parts.append(
            f'<circle cx="{px(p)[0]:.1f}" cy="{px(p)[1]:.1f}" r="3" style="fill:{_INK["range"]};'
            'stroke:var(--sheet);stroke-width:1"/>'
        )
    lag = lorentz.boris_phase_error(omega * dt).value
    parts.append(_legend(14, 24, [
        ("truth", "the true places at 0.5 rad a step"),
        ("range", "Boris's places, 0.4900 rad a step"),
        ("ink-3", "the true circle, radius m v/(q B)"),
    ]))  # fmt: skip
    parts.append(_text(14, 96, f"vertex circle {factor:.4f} times larger", colour="range"))
    parts.append(_text(14, 114, f"phase lag {abs(lag):.4f} rad a step", colour="range"))
    return _svg(560, size, "Boris's orbit at Omega dt = 0.5 beside the true circle", "".join(parts))


def _circumcentre(a, b, c):
    """The centre of the circle through three points."""
    ax, ay = a
    bx, by = b
    cx, cy = c
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay)
          + (cx * cx + cy * cy) * (ay - by)) / d  # fmt: skip
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx)
          + (cx * cx + cy * cy) * (bx - ax)) / d  # fmt: skip
    return ux, uy


def boris_errors():
    """The two errors against Omega dt on log axes: the polygon's radius too large, and the
    phase it falls behind in a turn. Both fall as (Omega dt)^2: halve the step, a quarter."""
    from mathematics.core.quantity import DIMENSIONLESS, Quantity
    from physics.electromagnetism.charge import lorentz

    steps = [10.0 ** (-2.0 + 0.1 * k) for k in range(0, 17)]  # 0.01 to 0.316
    radius, phase = [], []
    for x in steps:
        dt = Quantity(x, DIMENSIONLESS)
        radius.append((x, lorentz.boris_radius_factor(dt).value - 1.0))
        phase.append((x, abs(lorentz.boris_phase_error(dt).value) * 2.0 * math.pi / x))
    frame = _Frame(78, 26, 450, 230, (0.01, 0.4), (1e-6, 1e-1), xlog=True, ylog=True)
    parts = [frame.axes([(0.01, "0.01"), (0.1, "0.1")], _powers_of_ten(-6, -1),
                        "Omega dt, radians turned by the field in one step", "")]  # fmt: skip
    parts.append(frame.line(radius, "range", 2.2))
    parts.append(frame.line(phase, "truth", 2.2))
    for mark in (0.01, 0.1):
        k = steps.index(min(steps, key=lambda s: abs(s - mark)))
        parts.append(frame.dots([radius[k], phase[k]], "ink"))
    parts.append(_legend(frame.x(0.0125), frame.y(6e-2), [
        ("range", "radius too large: 1.250e-5 at 0.01, 1.249e-3 at 0.1"),
        ("truth", "phase behind a turn: 5.236e-5 and 5.228e-3 rad"),
    ]))  # fmt: skip
    return _svg(560, 300, "Boris's radius and phase errors against Omega dt", "".join(parts))


# --- Tier 0: Zeno's steps, a meeting between two steps, ranges that touch, a clock's ticks ---


def _bar(frame, x, low, high, colour, width=2.4):
    """A range at one abscissa: a vertical bar from its lower to its upper end."""
    return (
        f'<line x1="{frame.x(x):.1f}" y1="{frame.y(low):.1f}" x2="{frame.x(x):.1f}" '
        f'y2="{frame.y(high):.1f}" style="stroke:{_INK[colour]};stroke-width:{width};'
        f'stroke-linecap:round"/>'
    )


def zeno_residual():
    """The time Zeno's steps leave. Achilles runs 10 m/s after a tortoise at 1 m/s with 100 m
    of start; his n-th step takes a tenth of the (n-1)-th, 10 s first. The engine sums the
    steps and takes the sum from the meeting's 100/9 s: the time left after n steps, with
    its range. It falls tenfold a step until the range reaches zero; from there the engine
    claims no finer difference (A0.8, A0.9)."""
    from mathematics.core.quantity import SECOND, agrees

    limit = decimal("100", SECOND) / 9.0
    term = total = decimal("10", SECOND)
    rows = []
    for n in range(1, 19):
        rows.append((n, limit - total))
        term = term / 10.0
        total = total + term
    floor = 1e-17
    frame = _Frame(78, 26, 450, 230, (0.5, 18.5), (floor, 10.0), ylog=True)
    parts = [frame.axes([(n, str(n)) for n in (1, 3, 5, 7, 9, 11, 13, 15, 17)],
                        _powers_of_ten(-17, 1, 2), "steps summed, n",
                        "time left after n steps, s")]  # fmt: skip
    parts.append(frame.line([(n, (10.0 / 9.0) * 10.0 ** (1 - n)) for n in range(1, 19)],
                            "truth", 1.4, "4 3"))
    first_zero = None
    for n, left in rows:
        if agrees(left, 0.0 * SECOND):
            first_zero = first_zero or n
            parts.append(_bar(frame, n, floor, max(left.upper, floor), "refuse", 3.0))
        else:
            parts.append(_bar(frame, n, left.lower, left.upper, "range", 3.0))
            parts.append(frame.dots([(n, left.value)], "range", 2.8))
    parts.append(_text(frame.x(first_zero) - 8, frame.y(4e-17),
                       f"from n = {first_zero} the range holds 0", "end", colour="refuse"))
    parts.append(_legend(frame.x(7.6), frame.y(3.0), [
        ("range", "100/9 s less the n steps' sum, with its range"),
        ("truth", "(10/9) 10^(1-n) s, exactly"),
        ("refuse", "a range that holds zero"),
    ]))  # fmt: skip
    return _svg(560, 330, "The time Zeno's steps leave against the number of steps summed",
                "".join(parts))  # fmt: skip


def _chase(step, until):
    """The police car from rest at 3 m/s^2 after a speeder at 30 m/s, both from x = 0, stepped
    by `step` to `until` with a meeting watch kept: the scene, and the gap (police less
    speeder) at every boundary."""
    from mathematics.core.quantity import METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND
    from simulation.scene import Scene

    scene = Scene(step_size=decimal(step, SECOND))
    police = scene.add_object("Police car", x=0.0 * METRE, v=0.0 * METRE_PER_SECOND,
                              a=decimal("3", METRE_PER_SECOND_SQUARED))  # fmt: skip
    speeder = scene.add_object("Speeder", x=0.0 * METRE, v=decimal("30", METRE_PER_SECOND),
                               a=0.0 * METRE_PER_SECOND_SQUARED)  # fmt: skip
    scene.watch_meeting(police.id, speeder.id)
    rows = []
    while scene.time.value < until:
        rows.append((scene.time.value, scene.reading(police.id).x - scene.reading(speeder.id).x))
        scene.step()
    rows.append((scene.time.value, scene.reading(police.id).x - scene.reading(speeder.id).x))
    return scene, rows


def meeting_window():
    """The chase of the CHASE preset stepped every second (the preset steps every hundredth), to the
    gap's range at each boundary near the meeting: blue where the gap is surely on one side
    of zero, amber where its range holds zero. The window the scene proves runs from the
    last boundary surely before to the first surely after (A0.28), and holds the calculator's
    moment (A0.30)."""
    from mathematics.core.quantity import METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND
    from physics.kinematics import line_closed_form as closed_form

    scene, rows = _chase("1", 25)
    event = scene.occurrences()[0]
    window = (event.window.lower, event.window.upper)
    moment = event.calculator.value
    noticed = event.noticed.value
    frame = _Frame(78, 26, 450, 250, (16.5, 24.5), (-130.0, 100.0))
    parts = [frame.axes([(t, f"{t}") for t in range(17, 25, 1)],
                        [(v, f"{v}") for v in range(-120, 101, 40)],
                        "time, s", "police car's place less the speeder's, m")]  # fmt: skip
    parts.append(f'<rect class="window-band" x="{frame.x(window[0]):.1f}" y="{frame.top:.1f}" '
                 f'width="{frame.x(window[1]) - frame.x(window[0]):.1f}" '
                 f'height="{frame.height:.1f}"/>')  # fmt: skip
    parts.append(_segment(frame.left, frame.y(0), frame.left + frame.width, frame.y(0), "ink", 1.2))
    curve = []
    for k in range(0, 86):
        t = 16.5 + k * 0.1
        tt = decimal(f"{t:.1f}", SECOND)
        gap = (closed_form.position_at(0.0 * METRE, 0.0 * METRE_PER_SECOND,
                                       decimal("3", METRE_PER_SECOND_SQUARED), tt)
               - closed_form.position_at(0.0 * METRE, decimal("30", METRE_PER_SECOND),
                                         0.0 * METRE_PER_SECOND_SQUARED, tt))  # fmt: skip
        if -130.0 <= gap.value <= 100.0:
            curve.append((t, gap.value))
    parts.append(frame.line(curve, "truth", 1.8, "5 3"))
    for t, gap in rows:
        if not 16.5 <= t <= 24.0:
            continue
        colour = "refuse" if gap.lower <= 0.0 <= gap.upper else "range"
        parts.append(_bar(frame, t, max(gap.lower, -128.0), min(gap.upper, 98.0), colour, 3.0))
        if -128.0 <= gap.value <= 98.0:
            parts.append(frame.dots([(t, gap.value)], colour, 3.0))
    parts.append(frame.dots([(moment, 0.0)], "truth", 5.0))
    parts.append(_text(frame.x(window[0]) + 5, frame.top + 14,
                       f"window {window[0]:g} to {window[1]:g} s"))  # fmt: skip
    parts.append(_text(frame.x(moment) - 7, frame.y(0) - 10, f"calculator {moment:g} s", "end",
                       colour="truth"))  # fmt: skip
    parts.append(_text(frame.x(noticed) + 6, frame.y(0) + 28, f"noticed {noticed:g} s"))
    parts.append(_legend(frame.x(21.7), frame.y(-70), [
        ("range", "surely on one side of 0"),
        ("refuse", "the range holds 0"),
        ("truth", "the calculator's gap"),
    ]))  # fmt: skip
    return _svg(560, 340, "The gap's range at each step boundary near a meeting, and the window",
                "".join(parts))  # fmt: skip


def _gap_series(first, second, step, until):
    """(time, second's place less first's) at every boundary to `until`, from the engine,
    with a meeting watch kept as the sandbox keeps it."""
    from mathematics.core.quantity import SECOND
    from simulation.scene import Scene

    scene = Scene(step_size=decimal(step, SECOND))
    a, b = scene.add_object("A", **first), scene.add_object("B", **second)
    scene.watch_meeting(a.id, b.id)
    rows = []
    while scene.time.value < until:
        rows.append((scene.time.value, scene.reading(b.id).x - scene.reading(a.id).x))
        scene.step()
    return rows


def gap_ranges():
    """Two gaps whose ranges reach zero. Left, MEETING_OF_RANGES: Achilles at 10 +- 0.1 m/s
    after a tortoise at 1 +- 0.05 m/s and 100 +- 0.5 m: the gap's range closes on zero and
    leaves it, so the meeting lies in a stretch of time. Right, TWO_CARS_THAT_MAY_HAVE_MET:
    two cars at 3 +- 0.05 m/s, 5 m apart: the range widens past zero at 50 s and stays, so no
    moment of meeting exists in the ranges (A0.11, A0.19)."""
    from mathematics.core.quantity import (
        METRE_PER_SECOND,
        METRE_PER_SECOND_SQUARED,
        agrees,
        between,
    )

    M, V, Z = METRE, METRE_PER_SECOND, 0.0 * METRE_PER_SECOND_SQUARED
    achilles = dict(x=decimal("0.0", M), v=between(decimal("9.9", V), decimal("10.1", V)), a=Z)
    tortoise = dict(x=between(decimal("99.5", M), decimal("100.5", M)),
                    v=between(decimal("0.95", V), decimal("1.05", V)), a=Z)  # fmt: skip
    chase = _gap_series(achilles, tortoise, "0.05", 12.5)
    holds = [t for t, g in chase if agrees(g, 0.0 * M)]
    ahead = dict(x=decimal("5.0", M), v=between(decimal("2.95", V), decimal("3.05", V)), a=Z)
    behind = dict(x=decimal("0.0", M), v=between(decimal("2.95", V), decimal("3.05", V)), a=Z)
    cars = _gap_series(behind, ahead, "0.5", 80)
    touch = [t for t, g in cars if agrees(g, 0.0 * M)][0]

    left = _Frame(64, 52, 220, 230, (9.5, 12.5), (-8.0, 16.0))
    parts = [left.axes([(t, f"{t:g}") for t in (10, 11, 12)],
                       [(v, f"{v}") for v in (-8, 0, 8, 16)],
                       "time, s", "tortoise's place less Achilles's, m")]  # fmt: skip
    window = [(t, g) for t, g in chase if 10.0 <= t <= 12.05]
    parts.append(left.band([t for t, _ in window], [max(g.lower, -8.0) for _, g in window],
                           [min(g.upper, 16.0) for _, g in window]))  # fmt: skip
    parts.append(_segment(left.left, left.y(0), left.left + left.width, left.y(0), "ink", 1.2))
    parts.append(left.line([(t, g.value) for t, g in window if -8.0 <= g.value <= 16.0], "range", 1.8))
    for t in (holds[0], holds[-1]):
        parts.append(_segment(left.x(t), left.top, left.x(t), left.top + left.height, "refuse",
                              1.4, "4 3"))  # fmt: skip
    parts.append(_text(left.x(holds[0]) - 5, left.top + 14, f"{holds[0]:.2f} s", "end",
                       colour="refuse"))  # fmt: skip
    parts.append(_text(left.x(holds[-1]) + 5, left.top + 14, f"{holds[-1]:.2f} s", colour="refuse"))
    parts.append(_text(left.left - 40, left.top - 36, "a gap that closes: the meeting is a stretch",
                       colour="ink"))  # fmt: skip

    right = _Frame(374, 52, 200, 230, (0, 80), (-10.0, 20.0))
    parts.append(right.axes([(t, f"{t}") for t in (0, 20, 40, 60, 80)],
                            [(v, f"{v}") for v in (-10, 0, 10, 20)],
                            "time, s", "car ahead's place less the car behind's, m"))  # fmt: skip
    parts.append(right.band([t for t, _ in cars], [max(g.lower, -10.0) for _, g in cars],
                            [min(g.upper, 20.0) for _, g in cars]))  # fmt: skip
    parts.append(_segment(right.left, right.y(0), right.left + right.width, right.y(0), "ink", 1.2))
    parts.append(right.line([(t, g.value) for t, g in cars], "range", 1.8))
    parts.append(_segment(right.x(touch), right.top, right.x(touch), right.top + right.height,
                          "refuse", 1.4, "4 3"))  # fmt: skip
    parts.append(_text(right.x(touch) - 5, right.top + 14, f"{touch:g} s", "end", colour="refuse"))
    parts.append(_text(right.left - 40, right.top - 36, "a gap that stays: no moment of meeting",
                       colour="ink"))  # fmt: skip
    return _svg(620, 350, "Two gaps whose ranges reach zero: one leaves it, one stays",
                "".join(parts))  # fmt: skip


def patriot_lag():
    """The Patriot's register against the exact clock: the time the register lags after the
    hours the GAO's Appendix II prints, as the scene's clock register (A0.46) reads it, with
    the printed figure beside. The register holds 1/10 s in 23 binary places, cut (A0.44):
    each tick loses 0.1 x 2^-20 s, so the lag grows in proportion to the ticks."""
    from mathematics.core.quantity import METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND
    from simulation.datasets.patriot import GAO_TABLE
    from simulation.scene import Scene

    scene = Scene(step_size=decimal("360", SECOND))
    scene.set_clock_register(decimal("0.1", SECOND), 23)
    scene.add_object("Scud", x=0.0 * METRE, v=decimal("1676.4", METRE_PER_SECOND),
                     a=0.0 * METRE_PER_SECOND_SQUARED)  # fmt: skip
    points = [(0.0, 0.0)]
    printed = []
    for hours, text, _ in GAO_TABLE:
        scene.stop_at_time(decimal(str(3600 * int(hours)), SECOND))
        scene.run()
        points.append((float(hours), scene.register_lag().value))
        printed.append((float(hours), float(text)))
    frame = _Frame(78, 26, 450, 230, (0, 104), (0.0, 0.4))
    parts = [frame.axes([(h, f"{h}") for h in (0, 20, 40, 60, 80, 100)],
                        [(v / 10, f"{v / 10:g}") for v in range(0, 5)],
                        "hours of running", "the register's time behind the clock's, s")]  # fmt: skip
    parts.append(frame.line(points, "range", 2.0))
    parts.append(frame.dots(points[1:], "range", 3.4))
    parts.extend(
        f'<circle cx="{frame.x(a):.1f}" cy="{frame.y(b):.1f}" r="6.5" '
        f'style="fill:none;stroke:{_INK["truth"]};stroke-width:2"/>' for a, b in printed
    )
    parts.append(_legend(frame.x(4), frame.y(0.36), [
        ("range", "the scene's register: n x 0.1 x 2^-20 s"),
        ("truth", "the GAO's Appendix II, as printed"),
    ]))  # fmt: skip
    return _svg(560, 320, "The Patriot register's lag against the hours run, with the GAO's table",
                "".join(parts))  # fmt: skip
