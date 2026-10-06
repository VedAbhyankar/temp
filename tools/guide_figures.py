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
    from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE_PER_SECOND, SECOND
    from engine.tier1_vectors import angles
    from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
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
