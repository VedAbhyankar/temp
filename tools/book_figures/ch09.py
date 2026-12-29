"""Chapter 9's figures, "Fields and potentials": the pull of a mountain summed from its parts,
equipotentials and the forces drawn from them in two metrics, and the field inside a
uniform planet, each from the engine's arithmetic (physics/gravitation/).

Each function returns one SVG element as text, for {{svg:ch09.NAME}}.
"""

import functools
import math

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    arrow,
    clipped,
    key,
    line,
    segment,
    svg,
    text,
    ticks,
    title,
)
from mathematics.core.quantity import METRE, Quantity, decimal
from mathematics.geometry.vector import Vector2, Vector3
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.analysis import calculus
from physics.gravitation import gravity
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS, G

ARCSEC = 180.0 * 3600.0 / math.pi

# --- Newton's hemispherical mountain -----------------------------------------------------------

MOUNTAIN = 4828.0  # m: three miles high, six broad (the radius of the hemisphere)


@functools.lru_cache(maxsize=None)
def hemisphere_pull(cells=24):
    """The pull of a hemisphere of rock at a point on the rim of its base, summed by the
    engine from cubes of side 2a/cells, each a point mass at its centre, the rock of the
    Earth's mean density 3 G M / (4 pi G R^3): (the pull, the surface field G M / R^2,
    the deflection in arcseconds, the number of cubes)."""
    a = MOUNTAIN
    density = 3.0 * EARTH_GM / (4.0 * math.pi * G * EARTH_RADIUS**3)
    h = 2.0 * a / cells
    cube = density * Quantity(h**3, METRE * METRE * METRE)
    rim = Vector3(Quantity(a, METRE), Quantity(0.0, METRE), Quantity(0.0, METRE))
    total, count = None, 0
    for i in range(cells):
        x = -a + (i + 0.5) * h
        for j in range(cells):
            y = -a + (j + 0.5) * h
            for k in range(cells // 2):
                z = (k + 0.5) * h
                if x * x + y * y + z * z <= a * a:
                    at = Vector3(Quantity(x, METRE), Quantity(y, METRE), Quantity(z, METRE))
                    pull = gravity.acceleration(cube, at, rim)
                    total = pull if total is None else total + pull
                    count += 1
    surface = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)
    return total, surface, -total[0].value / surface.value * ARCSEC, count


def plumb_line():
    """A plumb line at the foot of the hemisphere: the Earth's pull down, the mountain's
    sideways and upward, and their sum, the line's direction, its tilt exaggerated."""
    total, surface, seconds, count = hemisphere_pull()
    frame = Frame(30, 30, 500, 250, (-1.6, 1.9), (-0.25, 1.5))
    body = []
    arc = [(math.cos(t * math.pi / 60), math.sin(t * math.pi / 60)) for t in range(61)]
    drawn = " ".join(f"{frame.x(x):.1f},{frame.y(y):.1f}" for x, y in arc)
    body.append(f'<polygon points="{drawn}" style="fill:#e8edf2;stroke:#8a929c;stroke-width:1.2"/>')
    body.append(segment(frame.x(-1.6), frame.y(0), frame.x(1.9), frame.y(0), "ink-3", 1.2))
    body.append(text(frame.x(0), frame.y(0.45), "hemisphere of rock", "middle", "ink-2", 11))
    body.append(text(frame.x(0), frame.y(0.45) + 15, "a = 4828 m, density 5513 kg/m³", "middle", "ink-2", 10))
    x0, y0 = frame.x(1.2), frame.y(1.3)
    tilt = 0.30  # the drawn tilt, exaggerated about 800 times
    body.append(segment(x0, y0, x0, y0 + 150, "ink-3", 1.0, "4 3"))
    body.append(segment(x0, y0, x0 - 150 * math.sin(tilt), y0 + 150 * math.cos(tilt), "ink", 1.6))
    body.append(f'<circle cx="{x0 - 150 * math.sin(tilt):.1f}" cy="{y0 + 150 * math.cos(tilt):.1f}" r="6" style="fill:#454c55"/>')
    bx, by = 90, 40  # the pulls on the bob, as an inset
    body.append(title(40, 24, "the pulls on the bob"))
    body.append(arrow(bx, by, 0, 90, "truth", 2.2))
    body.append(arrow(bx, by, -36, 0, "range", 2.2))
    body.append(text(bx + 8, by + 80, f"Earth: {surface.value:.4f} m/s² down", "start", "truth", 10))
    body.append(text(bx + 8, by + 4, f"mountain: {-total[0].value:.5f} m/s² across,", "start", "range", 10))
    body.append(text(bx + 8, by + 18, f"and {total[2].value:.5f} m/s² up", "start", "range", 10))
    body.append(text(x0 - 10, y0 - 10, f"tilt {seconds:.1f}″ toward the mountain", "middle", "ink", 11))
    body.append(text(30, 312, f"The mountain's pull summed by the engine from {count} cubes of 402 m;", "start", "ink-2", 10))
    body.append(text(30, 327, "the drawing exaggerates the tilt about 800 times.", "start", "ink-2", 10))
    return svg(560, 336, "A plumb line pulled aside by a hemispherical mountain", "".join(body))


# --- equipotentials and forces in two metrics ---------------------------------------------------

GM_SOURCE = decimal("1e12", KILOGRAM)


def _taxicab_potential(x):
    """φ = −G M / (|x| + |y|), the taxicab potential of 10¹² kg at the origin, J/kg."""
    return -(G * GM_SOURCE) / (abs(x[0]) + abs(x[1]))


def _euclid_potential(x):
    return -(G * GM_SOURCE) / calculus.sqrt(x.dot(x))


def _taxicab_force(x):
    """The taxicab force law per kilogram: G M / |d|₁² along −d / |d|₁ (d from the mass)."""
    size = abs(x[0]) + abs(x[1])
    return x * (-(G * GM_SOURCE) / (size * size * size))


GRID = [(-12 + 4 * i, -12 + 4 * j) for i in range(7) for j in range(7) if (i, j) != (3, 3)]


def _panel(frame, potential, force, contour, name, label):
    body = [title(frame.left, frame.top - 8, label)]
    marks = []
    for level in (6, 9, 12, 15):
        marks.append(line(frame, contour(level), "ink-3", 1.0))
    for gx, gy in GRID:
        if gx == 0 or gy == 0:
            continue  # the taxicab potential has no slope on the axes through the mass (A5.17)
        place = Vector2(Quantity(float(gx), METRE), Quantity(float(gy), METRE))
        grad = -calculus.gradient(potential, place)
        law = force(place)
        for vec, ink in ((grad, "range"), (law, "refuse")):
            vx, vy = vec[0].value, vec[1].value
            size = math.hypot(vx, vy)
            scale = 22.0 / size
            marks.append(arrow(frame.x(gx), frame.y(gy), vx * scale, -vy * scale, ink, 1.6, 6))
    body.append(clipped(frame, name, "".join(marks)))
    body.append(f'<circle cx="{frame.x(0):.1f}" cy="{frame.y(0):.1f}" r="4" style="fill:#1b1f24"/>')
    return "".join(body)


def equipotentials():
    """Left: the Euclidean potential's circles, with −∇φ (blue) and the force law (amber) at
    each place, one on the other. Right: the taxicab potential's diamonds, with −∇φ square
    to their sides and the taxicab force law along the line to the mass."""
    left = Frame(20, 34, 250, 250, (-14, 14), (-14, 14))
    right = Frame(296, 34, 250, 250, (-14, 14), (-14, 14))

    def circle(level):
        return [(level * math.cos(t * math.pi / 40), level * math.sin(t * math.pi / 40)) for t in range(81)]

    def diamond(level):
        return [(level, 0), (0, level), (-level, 0), (0, -level), (level, 0)]

    body = [
        _panel(left, _euclid_potential, lambda x: gravity.acceleration(GM_SOURCE, Vector2(0.0 * METRE, 0.0 * METRE), x),
               circle, "ch09-euclid", "Euclidean space"),
        _panel(right, _taxicab_potential, _taxicab_force, diamond, "ch09-taxicab", "taxicab space"),
        key(40, 316, [
            ("range", "−∇φ, the force from the potential, by dual numbers"),
            ("refuse", "the force law along the line to the mass"),
            ("ink-3", "places of equal potential"),
        ]),
    ]  # fmt: skip
    return svg(560, 370, "Equipotentials and forces in Euclidean and taxicab space", "".join(body))


# --- the field inside a uniform planet -------------------------------------------------------


def inside_rows():
    """[(r / R, g)]: the field of a uniform Earth, G M r / R³ inside and G M / r² outside,
    from Gauss's law, in the engine's arithmetic, m/s²."""
    rows = []
    for k in range(0, 61):
        s = k / 20.0
        r = EARTH_RADIUS * max(s, 1e-9)
        g = EARTH_GM * r / EARTH_RADIUS**3 if s <= 1.0 else EARTH_GM / (r * r)
        rows.append((s, g.value))
    return rows


def inside_sphere():
    """The pull of a uniform Earth against the distance from its centre: rising in
    proportion inside, falling as the inverse square outside."""
    rows = inside_rows()
    frame = Frame(70, 30, 450, 220, (0, 3), (0, 10.5))
    body = [frame.axes(ticks(0, 3, 0.5, digits=1), ticks(0, 10, 2), "r / R", "g, m/s²")]
    body.append(line(frame, [r for r in rows if r[0] <= 1.0], "range", 2.2))
    body.append(line(frame, [r for r in rows if r[0] >= 1.0], "truth", 2.2))
    body.append(segment(frame.x(1), frame.top, frame.x(1), frame.top + frame.height, "ink-3", 1.0, "3 3"))
    body.append(text(frame.x(0.5), frame.y(3.2), "G M r / R³", "middle", "range", 11))
    body.append(text(frame.x(1.9), frame.y(3.6), "G M / r²", "middle", "truth", 11))
    body.append(text(frame.x(1) + 4, frame.y(10.2), "the surface, 9.82 m/s²", "start", "ink-2", 10))
    return svg(560, 290, "The field of a uniform Earth inside and outside", "".join(body))

# Chapter 9 of the rewrite, "Newton's laws": drawn in part1_newton.py.
from book_figures.part1_newton import (  # noqa: E402,F401
    apparatus,
    collisions,
    lemma2,
    lemma7,
    pendulums,
    turntable,
)
