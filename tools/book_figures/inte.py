"""Interlude E's figures, "Fields on a grid": the Yee cell and its leapfrog, the domains of
dependence, the stability boundary, the dispersion of the grid's waves, a pulse stepped at
and past the Courant limit, and the absorbing layer electric and matched.

The numbers come from the engine's grid (engine/tier11c_fields_that_move/yee.py) and its
dispersion relation (dispersion.py). The engine refuses a step past the Courant limit (A11.36).
To show what such a step does, `line_run` writes out the grid's two half-steps on a periodic line
in the same floating-point operations as `YeeGrid.half_step`, and `checked` holds it to YeeGrid
bit for bit below the limit before any figure uses it.

Each function returns one SVG element as text, for {{svg:inte.NAME}}.
"""

import cmath
import functools
import math

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    arrow,
    clipped,
    decades,
    dots,
    key,
    number,
    line,
    segment,
    shade,
    svg,
    text,
    ticks,
    title,
)
from engine.tier11c_fields_that_move import dispersion, layer_reflection, refinement
from engine.tier11c_fields_that_move.yee import CourantError, YeeGrid, courant_limit

CELLS = 200  # the periodic line's cells
CENTRE = 100.0  # the pulse's centre, in cells
WIDTH = 4.0  # the Gaussian's standard width, in cells
E_INK, B_INK = SERIES[2], SERIES[4]


def gaussian(x):
    """The painted pulse, E_y = e^(−(x − 100)² / (2 · 4²)) V/m, x in cells."""
    return math.exp(-((x - CENTRE) ** 2) / (2.0 * WIDTH**2))


def line_run(courant, steps, stop=math.inf):
    """E_y on the periodic line after `steps` whole steps at Courant number S, the pulse painted
    and released from rest, and the largest |E_y| after each step. The half-steps, written out:
        c B_z(i + ½) ← c B_z(i + ½) + (−S)(E_y(i + 1) − E_y(i))
        E_y(i) ← E_y(i) + (−S)(c B_z(i + ½) − c B_z(i − ½))
    with c B_z half a step back set to (S/2)(E_y(i + 1) − E_y(i)), as YeeGrid.start_at_rest.
    The run ends early once the largest |E_y| passes `stop`."""
    n = CELLS
    e = [gaussian(float(i)) for i in range(n)]
    half = 0.5 * courant
    cb = [0.0 + half * (e[(i + 1) % n] - e[i]) for i in range(n)]
    k = -courant
    largest = []
    for _ in range(steps):
        cb = [b + k * (e[(i + 1) % n] - e[i]) for i, b in enumerate(cb)]
        e = [x + k * (cb[i] - cb[i - 1]) for i, x in enumerate(e)]
        largest.append(max(map(abs, e)))
        if largest[-1] > stop:
            break
    return e, largest


@functools.lru_cache(maxsize=None)
def checked(courant=0.99, steps=60):
    """True once line_run equals YeeGrid's E_y bit for bit at S = 0.99 after 60 steps; a
    difference stops the build."""
    grid = YeeGrid((CELLS,), 1.0, courant)
    grid.paint("E", 1, lambda place: gaussian(place[0]))
    grid.start_at_rest()
    for _ in range(steps):
        grid.step()
    mine, _ = line_run(courant, steps)
    if grid.E[1][:CELLS] != mine:
        raise AssertionError(
            "inte.line_run differs from YeeGrid: the figures would not be the engine's"
        )
    return True


def refusal(courant, axes):
    """The engine's words refusing S on a grid of `axes` axes, or "" where it accepts it."""
    try:
        YeeGrid((8,) * axes, 1.0, courant)
    except CourantError as error:
        return str(error)
    return ""


def exact_line(x, distance):
    """Nature's E_y at x cells, the pulse released from rest having run `distance` cells each
    way, repeated with the line's period: ½ (f(x − d) + f(x + d))."""

    def repeated(u):
        return sum(gaussian(u + m * CELLS) for m in (-2, -1, 0, 1, 2))

    return 0.5 * (repeated(x - distance) + repeated(x + distance))


def growth_per_step(courant, axes=1):
    """The factor by which the fastest-growing wave grows each step at S, on `axes` axes:
    1 up to S √d = 1, and (S √d + √(S² d − 1))² past it (equation IE.growth)."""
    x = courant * math.sqrt(axes)
    return 1.0 if x <= 1.0 else (x + math.sqrt(x * x - 1.0)) ** 2


@functools.lru_cache(maxsize=None)
def measured_growth(courant):
    """The growth per step the hand-stepped line shows past the limit, over the last 10 steps
    before its largest |E_y| passes 10⁸ V/m (grown from rounding, 10⁻¹⁶ of the pulse)."""
    checked()
    _, largest = line_run(courant, 3000, stop=1e8)
    end = next(n for n, value in enumerate(largest) if value > 1e8)
    return (largest[end] / largest[end - 10]) ** 0.1, end


@functools.lru_cache(maxsize=None)
def pulse_error(courant, steps):
    """The largest |E_y − nature's| over the line after `steps` steps at S (V/m), with the
    engine's proven bound beside it: (error, bound)."""
    checked()
    e, _ = line_run(courant, steps)
    distance = courant * steps
    error = max(abs(value - exact_line(float(i), distance)) for i, value in enumerate(e))
    bound = dispersion.pulse_error_bound((CELLS,), courant, 1.0, WIDTH, steps)
    return error, bound


@functools.lru_cache(maxsize=None)
def refined_line(scale):
    """E_y on a YeeGrid line of 200 × scale cells of 1/scale after light has run 150 coarse
    cells each way at S = 0.5, the pulse painted and released from rest (V/m)."""
    grid = YeeGrid((CELLS * scale,), 1.0 / scale, 0.5)
    grid.paint("E", 1, lambda place: gaussian(place[0]))
    grid.start_at_rest()
    for _ in range(300 * scale):
        grid.step()
    return tuple(grid.E[1][: CELLS * scale])


def refined(scale, at):
    """E_y read at x = `at` coarse cells on the refined line, and nature's value there, V/m."""
    return refined_line(scale)[at * scale], exact_line(float(at), 150.0)


def refinement_rows(at=150):
    """[(scale, value, its error against nature)] for the runs at 1, 2 and 4 times the coarse
    line's cells, read at x = `at`, with the engine's refinement estimate of the coarse run's
    error and the order the three runs show."""
    rows = [(scale, *refined(scale, at)) for scale in (1, 2, 4)]
    values = [value for _, value, _ in rows]
    estimate = refinement.estimate(values[0], values[1])
    order = refinement.observed_order(*values)
    return [(s, v, v - truth) for s, v, truth in rows], estimate, order


@functools.lru_cache(maxsize=None)
def radius_after(courant, steps):
    """The rounding radius YeeGrid declares (V/m) for the pulse on the line after `steps` steps."""
    grid = YeeGrid((CELLS,), 1.0, courant)
    grid.paint("E", 1, lambda place: gaussian(place[0]))
    grid.start_at_rest()
    for _ in range(steps):
        grid.step()
    return grid.radius()


@functools.lru_cache(maxsize=None)
def bump_divergence():
    """A bump of E_x, e^(−r²/8) V/m, painted on a plane of 32 × 32 cells: the largest |δ · E| at
    the start, and the largest change of δ · E at any node over 100 steps at S = 0.5, V/m."""
    grid = YeeGrid((32, 32), 1.0, 0.5, polarization="in plane")
    grid.paint("E", 0, lambda p: math.exp(-((p[0] - 16) ** 2 + (p[1] - 16) ** 2) / 8.0))
    start = grid.divergence()
    for _ in range(100):
        grid.step()
    end = grid.divergence()
    return max(map(abs, start)), max(abs(a - b) for a, b in zip(start, end))


def interior_energy(grid):
    """The sum of E_y² and c B_z² over the places between a line's absorbing layers, its
    interior, (V/m)²."""
    total = 0.0
    for field, axis, array in (("E", 1, grid.E[1]), ("B", 2, grid.cB[2])):
        for index in range(grid.size):
            if grid.inside(grid.place(field, axis, grid.unflat(index))):
                total += array[index] ** 2
    return total


@functools.lru_cache(maxsize=None)
def layer_return(layer=12, loss=0.5, matched=False):
    """The share of the pulse's energy back inside a line of 400 cells with absorbing ends,
    `layer` cells of graded loss up to `loss`, electric alone unless `matched` adds the matched
    magnetic loss, after 600 steps at S = 0.5: the pulse has met the layers and what they return
    has come back in, and none has met them again. At those steps the layers hold under 3e-5 of
    the energy at the start, so the share is the reflection; layer_reflection.measure_reflection
    reads it as an energy flowing back in, 35.32% of the conserved energy against this plain
    sum's 35.20%."""
    grid = YeeGrid(
        (400,), 1.0, 0.5, boundary="absorbing", layer=layer, loss=loss, matched=matched
    )
    grid.paint("E", 1, lambda place: gaussian(place[0] - 100.0))
    grid.start_at_rest()
    start = interior_energy(grid)
    for _ in range(600):
        grid.step()
    return interior_energy(grid) / start


@functools.lru_cache(maxsize=None)
def layer_share(layer=12, loss=0.5, matched=True, width=4.0, axes=1, polarization="across"):
    """The engine's own reading of the share of a Gaussian pulse's energy that an absorbing layer
    returns, `layer_reflection.measure_reflection` at S = 0.5: (low, high), the range from
    rounding. `width` is the pulse's standard deviation in cells; on a plane (axes = 2) the
    reading is an estimate (A11.41). `layer_return` above reads the plain sum of squares on a
    line, which is 35.20% against this reading's 35.32% for the electric loss alone."""
    found = layer_reflection.measure_reflection(
        axes, 0.5, layer, loss, width, polarization=polarization, matched=matched
    )
    return found["returned"]


def layer_percent(layer=12, loss=0.5, matched=True, width=4.0, axes=1, polarization="across"):
    """layer_share in per cent, the middle of its range."""
    low, high = layer_share(layer, loss, matched, width, axes, polarization)
    return 50.0 * (low + high)


@functools.lru_cache(maxsize=None)
def layer_account(matched):
    """The line of `layer_return` (400 cells, a Gaussian 4 cells wide at the middle, a layer of 12
    cells with loss up to 0.5 at each end) after 600 steps at S = 0.5, read twice: what the layers
    have taken, `grid.absorbed`, and what the grid still holds, both over the energy at the
    start (the discrete energy W of step 0); and the largest the sum of the two differs from 1
    by, the count's proven range over W. Returns (taken, held, gap, bound)."""
    grid = YeeGrid((400,), 1.0, 0.5, boundary="absorbing", layer=12, loss=0.5, matched=matched)
    grid.paint("E", 1, lambda place: gaussian(place[0] - 100.0))
    grid.start_at_rest()
    start = grid.staggered_energy_sum()
    for _ in range(600):
        grid.step()
    held = grid.staggered_energy_sum() / start
    taken = grid.absorbed.value / start
    bound = grid.absorbed.bound(grid.rounding.radius()) / start
    return taken, held, abs(1.0 - taken - held), bound


def returned_integral(matched, steps=500):
    """The sum of E_y over the first 200 cells of the line of `layer_return` after `steps` steps,
    over the same sum at step 300, when the half-pulse is on its way to the layer and the sum is
    its integral, w √(2π) / 2 = 5.013 V/m · cell: -1 would be the slow part returned whole with
    its sign turned."""
    return sum(layer_snapshot(matched, steps)) / sum(layer_snapshot(True, 300))


def face_reflection(loss):
    """The share of a wave's energy a sharp face returns at normal incidence when the medium
    beyond it has an electric loss alone, loss = σ_e / (ω ε₀): Z / Z₀ = 1 / √(1 + i loss) and
    r = (Z − Z₀) / (Z + Z₀), the share |r|². With the magnetic loss matched, Z = Z₀ and the
    share is zero at every loss."""
    z = 1.0 / cmath.sqrt(1.0 + 1j * loss)
    return abs((z - 1.0) / (z + 1.0)) ** 2


def oblique_reflection(angle, loss):
    """The share a sharp face of the matched medium (Z = Z₀, index n = 1 + i loss) returns for a
    wave arriving at `angle` degrees from the normal: r = (cos θ − cos θ_t) / (cos θ + cos θ_t)
    with sin θ_t = sin θ / n, for either polarization, the impedances being equal."""
    theta = math.radians(angle)
    n = 1.0 + 1j * loss
    cos_t = cmath.sqrt(1.0 - (math.sin(theta) / n) ** 2)
    return abs((math.cos(theta) - cos_t) / (math.cos(theta) + cos_t)) ** 2


@functools.lru_cache(maxsize=None)
def layer_snapshot(matched, steps):
    """E_y along the first 200 cells of the line of `layer_return` after `steps` steps, V/m."""
    grid = YeeGrid((400,), 1.0, 0.5, boundary="absorbing", layer=12, loss=0.5, matched=matched)
    grid.paint("E", 1, lambda place: gaussian(place[0] - 100.0))
    grid.start_at_rest()
    for _ in range(steps):
        grid.step()
    return tuple(grid.E[1][:200])


# --- Figure: the Yee cell and the leapfrog -------------------------------------------------------


def _project(x, y, z, ox, oy, s):
    """An oblique view of the cell: x toward the reader and down to the left, y right, z up."""
    return ox + s * (y - 0.48 * x), oy - s * (z - 0.34 * x)


def yee_cell():
    """Yee's cell with E on the middle of its edges and c B at the middle of its faces, beside the
    leapfrog of a line in space and time."""
    ox, oy, s = 140.0, 236.0, 150.0
    body = [title(20, 22, "the cell: E on the edges, c B on the faces")]
    corners = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    for a in corners:
        for b in corners:
            if a < b and sum(abs(p - q) for p, q in zip(a, b)) == 1:
                hidden = (0, 0, 0) in (a, b)
                pa, pb = _project(*a, ox, oy, s), _project(*b, ox, oy, s)
                body.append(segment(*pa, *pb, "ink-3", 1.1, "4 3" if hidden else None))
    unit = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    names = ("x", "y", "z")
    for axis in range(3):  # E_a on the four edges along a
        others = [b for b in range(3) if b != axis]
        for u in (0, 1):
            for v in (0, 1):
                place = [0.0, 0.0, 0.0]
                place[axis], place[others[0]], place[others[1]] = 0.5, u, v
                start = _project(*[p - 0.13 * d for p, d in zip(place, unit[axis])], ox, oy, s)
                end = _project(*[p + 0.13 * d for p, d in zip(place, unit[axis])], ox, oy, s)
                body.append(arrow(*start, end[0] - start[0], end[1] - start[1], E_INK, 2.0, 6.0))
        for side in (0, 1):  # c B_a at the middle of the two faces across a
            place = [0.5, 0.5, 0.5]
            place[axis] = side
            start = _project(*[p - 0.11 * d for p, d in zip(place, unit[axis])], ox, oy, s)
            end = _project(*[p + 0.11 * d for p, d in zip(place, unit[axis])], ox, oy, s)
            body.append(arrow(*start, end[0] - start[0], end[1] - start[1], B_INK, 2.0, 6.0))
    for axis, words in enumerate(names):
        end = _project(*[1.32 * d for d in unit[axis]], ox, oy, s)
        start = _project(0, 0, 0, ox, oy, s)
        body.append(segment(*start, *end, "ink-3", 0.8))
        body.append(text(end[0] + (-10 if axis == 0 else 6), end[1] + (12 if axis == 0 else -4), words,
                         ink="ink-2", italic=True))  # fmt: skip
    body.append(key(30, 352, [(E_INK, "E: middle of each edge, along it"),
                              (B_INK, "c B: middle of each face, across it")]))  # fmt: skip
    body.append(_leapfrog(380, 40))
    return svg(720, 390, "The Yee cell and the leapfrog in space and time", "".join(body))


def _leapfrog(left, top):
    """The line's leapfrog: E_y at whole nodes and whole steps, c B_z at half nodes and half
    steps; the arrows show what each half-step reads."""
    frame = Frame(left + 34, top + 10, 270, 230, (-1.5, 1.5), (-0.75, 1.25))
    body = [title(left, top - 18, "the leapfrog: x across, t up")]
    for n in (0, 1):
        body.append(dots(frame, [(i, n) for i in (-1, 0, 1)], E_INK, 5.0))
    for n in (-0.5, 0.5):
        for i in (-1.5, -0.5, 0.5, 1.5):
            x, y = frame.x(i), frame.y(n)
            body.append(f'<rect x="{x - 4.5:.1f}" y="{y - 4.5:.1f}" width="9" height="9" '
                        f'style="fill:{B_INK};stroke:var(--paper, #fff);stroke-width:1"/>')  # fmt: skip
    for n, words in ((0, "n"), (1, "n + 1")):
        body.append(text(frame.left - 14, frame.y(n) + 4, words, "end", "ink-2", 10))
    for n, words in ((-0.5, "n − ½"), (0.5, "n + ½")):
        body.append(text(frame.left - 14, frame.y(n) + 4, words, "end", "ink-2", 10))
    for i, words in ((-1, "i − 1"), (0, "i"), (1, "i + 1")):
        body.append(text(frame.x(i), frame.top + frame.height + 16, words, "middle", "ink-2", 10))

    def reach(a, b, ink):
        (x0, y0), (x1, y1) = (frame.x(a[0]), frame.y(a[1])), (frame.x(b[0]), frame.y(b[1]))
        dx, dy = x1 - x0, y1 - y0
        size = math.hypot(dx, dy)
        trim = 8.0 / size
        return arrow(
            x0 + trim * dx, y0 + trim * dy, dx * (1 - 2 * trim), dy * (1 - 2 * trim), ink, 1.4, 5.0
        )

    for a in ((0, 0), (1, 0), (0.5, -0.5)):  # Faraday: c B(i + ½) at n + ½ from E at n
        body.append(reach(a, (0.5, 0.5), B_INK))
    for a in ((-0.5, 0.5), (0.5, 0.5), (0, 0)):  # Ampère-Maxwell: E(i) at n + 1 from c B at n + ½
        body.append(reach(a, (0, 1), E_INK))
    return "".join(body)


# --- Figure: the domains of dependence -------------------------------------------------------------


def domains():
    """The grid's domain of dependence of one value, against light's, at S = 0.5 and S = 1.5."""
    body = []
    for panel, courant in enumerate((0.5, 1.5)):
        left = 30 + panel * 350
        frame = Frame(left + 10, 40, 300, 200, (-6.5, 6.5), (-0.4, 4.4))
        body.append(
            title(
                left,
                24,
                f"S = {courant}: light {'inside' if courant <= 1 else 'outside'} the grid's reach",
            )
        )
        top = (0.0, 4.0)
        reach = [(i, n) for n in range(5) for i in range(-(4 - n), 5 - n)]
        body.append(dots(frame, reach, E_INK, 3.4))
        others = [(i, n) for n in range(5) for i in range(-6, 7) if (i, n) not in reach]
        body.append(dots(frame, others, "ink-3", 1.6))
        body.append(line(frame, [(-4.0, 0.0), top, (4.0, 0.0)], E_INK, 1.4, "5 3"))
        spread = 4.0 * courant
        body.append(line(frame, [(-spread, 0.0), top, (spread, 0.0)], "truth", 2.0))
        body.append(
            segment(frame.left, frame.y(0), frame.left + frame.width, frame.y(0), "ink-3", 0.8)
        )
        body.append(text(frame.x(0), frame.y(0) + 18, "the start", "middle", "ink-2", 10))
    body.append(key(40, 290, [(E_INK, "the grid's reach: one cell a step, ds / dt = c / S", "dash"),
                              ("truth", "light's reach: c dt = S cells a step")]))  # fmt: skip
    return svg(720, 330, "The domains of dependence of the grid and of light", "".join(body))


# --- Figure: the stability boundary -----------------------------------------------------------------


def stability():
    """The growth per step of the fastest wave against S on one, two and three axes, with the
    growth the hand-stepped line shows past S = 1."""
    frame = Frame(70, 30, 470, 250, (0.0, 1.4), (0.8, 4.2))
    body = [frame.axes(ticks(0, 1.4, 0.2, digits=1), ticks(1.0, 4.0, 0.5, digits=1),
                       "Courant number S = c dt / ds", "growth a step")]  # fmt: skip
    xs = [k / 400.0 for k in range(0, 561)]
    marks = []
    for axes, ink in ((1, "truth"), (2, SERIES[3]), (3, SERIES[5])):
        marks.append(line(frame, [(x, growth_per_step(x, axes)) for x in xs], ink, 2.0))
        limit = courant_limit(axes)
        marks.append(
            segment(frame.x(limit), frame.y(1.0), frame.x(limit), frame.y(0.8), ink, 1.0, "3 3")
        )
    measured = [(s, measured_growth(s)[0]) for s in (1.005, 1.02, 1.05, 1.1, 1.2, 1.3)]
    marks.append(dots(frame, measured, "range", 3.6))
    body.append(clipped(frame, "inte-stability", "".join(marks)))
    for axes, words in ((1, "1"), (2, "1/√2"), (3, "1/√3")):
        body.append(
            text(frame.x(courant_limit(axes)) - 4, frame.y(1.0) - 6, words, "end", "ink-2", 10)
        )
    body.append(key(90, 330, [
        ("truth", "a line: (S + √(S² − 1))² past S = 1"),
        (SERIES[3], "a plane: past S = 1/√2"),
        (SERIES[5], "space: past S = 1/√3"),
        ("range", "the line stepped past its limit, growth measured", "dot"),
    ]))  # fmt: skip
    return svg(
        580, 410, "Growth per step of the fastest wave against the Courant number", "".join(body)
    )


# --- Figure: the dispersion error ---------------------------------------------------------------------

RESOLUTIONS = (4, 5, 6, 8, 10, 13, 16, 20, 25, 32, 40, 50, 64, 80, 100)
DIRECTIONS = (
    ("along an axis, S = 0.5", (1.0,), 0.5, "truth"),
    ("along an axis, S = 0.9", (1.0,), 0.9, SERIES[3]),
    ("a plane's diagonal, S = 0.5", "plane", 0.5, SERIES[5]),
    ("space's diagonal, S = 0.5", "space", 0.5, SERIES[6]),
)


def _direction(spec):
    if spec == "plane":
        return dispersion.diagonal(2)
    if spec == "space":
        return dispersion.diagonal(3)
    return spec


def phase_errors(spec, courant):
    """[(N, |ω/(c k) − 1|)] at each resolution N, from dispersion.phase_error, a proven range."""
    direction = _direction(spec)
    return [(n, -dispersion.phase_error(n, courant, direction).value) for n in RESOLUTIONS]


def leading_term(direction, courant, n):
    """π² (Σ n_a⁴ − S²) / (6 N²): the phase error's leading term (equation IE.anisotropy)."""
    return math.pi**2 * (math.fsum(c**4 for c in direction) - courant**2) / (6.0 * n * n)


def dispersion_error():
    """The phase speed's relative error against cells a wavelength, on log scales; and its
    dependence on the direction in a plane at 10 cells a wavelength."""
    frame = Frame(70, 52, 300, 250, (3.5, 110), (1e-5, 0.2), xlog=True, ylog=True)
    body = [title(20, 16, "phase speed's error against cells a wavelength"),
            frame.axes([(4, "4"), (10, "10"), (20, "20"), (40, "40"), (100, "100")], decades(-5, -1),
                       "cells a wavelength N", "c − v_p over c")]  # fmt: skip
    marks = []
    for _, spec, courant, ink in DIRECTIONS:
        points = phase_errors(spec, courant)
        direction = _direction(spec)
        marks.append(
            line(
                frame,
                [(n, leading_term(direction, courant, n)) for n in (3.5, 110)],
                ink,
                1.0,
                "5 3",
            )
        )
        marks.append(dots(frame, points, ink, 3.0))
    body.append(clipped(frame, "inte-dispersion", "".join(marks)))
    polar = Frame(470, 52, 220, 250, (0, 90), (-1.4, 0.05))
    body.append(title(440, 16, "in a plane, N = 10"))
    body.append(polar.axes(ticks(0, 90, 15), ticks(-1.4, 0.0, 0.2, digits=1), "direction, degrees from x",
                           "error, %"))  # fmt: skip
    curves = []
    for courant, ink in ((0.5, "truth"), (0.7, SERIES[3])):
        points = []
        for k in range(0, 91, 3):
            phi = math.radians(k)
            error = dispersion.phase_error(10, courant, (math.cos(phi), math.sin(phi)))
            points.append((k, 100.0 * error.value))
        curves.append(line(polar, points, ink, 2.0))
        curves.append(
            text(polar.x(12), polar.y(points[0][1]) - 8, f"S = {courant}", "start", ink, 10)
        )
    body.append(clipped(polar, "inte-polar", "".join(curves)))
    entries = [(ink, words, "dot") for words, _, _, ink in DIRECTIONS]
    body.append(
        key(90, 358, entries + [("ink-3", "the leading term π²(Σ n_a⁴ − S²)/(6N²)", "dash")])
    )
    return svg(720, 455, "Phase speed error against resolution and direction", "".join(body))


# --- Figure: a pulse at and past the limit -----------------------------------------------------------


def pulse():
    """The pulse after running 150 cells each way at S = 0.5 and at S = 1, against nature's;
    and the largest |E_y| step by step at S = 1, 1.01 and 1.05."""
    checked()
    frame = Frame(60, 52, 300, 240, (118, 182), (-0.12, 0.56))
    body = [
        title(20, 16, "after 150 cells each way: near x = 150"),
        frame.axes(ticks(120, 180, 20), ticks(-0.1, 0.5, 0.1, digits=1), "x, cells", "E_y, V/m"),
    ]
    xs = list(range(118, 183))
    marks = [
        line(
            frame,
            [(x / 4.0 + 0.0, exact_line(x / 4.0, 150.0)) for x in range(472, 729)],
            "truth",
            2.4,
        )
    ]
    for courant, steps, ink in ((0.5, 300, "range"), (1.0, 150, SERIES[3])):
        e, _ = line_run(courant, steps)
        marks.append(line(frame, [(x, e[x]) for x in xs], ink, 1.4))
        marks.append(dots(frame, [(x, e[x]) for x in xs], ink, 2.2))
    body.append(clipped(frame, "inte-pulse", "".join(marks)))
    growth = Frame(460, 52, 230, 240, (0, 300), (1e-17, 1e9), ylog=True)
    body.append(title(440, 16, "largest |E_y| after each step"))
    body.append(growth.axes(ticks(0, 300, 100), decades(-16, 8, 4), "steps", "V/m"))
    curves = []
    for courant, ink in ((1.0, SERIES[3]), (1.01, "refuse"), (1.05, SERIES[4])):
        _, largest = line_run(courant, 300, stop=1e10)
        shown = [(n + 1, v) for n, v in enumerate(largest) if 1e-17 < v < 1e9]
        curves.append(line(growth, shown, ink, 2.0))
        if courant > 1.0:
            end_n, end_v = shown[-1]
            g = growth_per_step(courant)
            curves.append(
                line(growth, [(end_n - 120, end_v / g**120), (end_n, end_v)], "truth", 1.0, "4 3")
            )
    body.append(clipped(growth, "inte-growth", "".join(curves)))
    body.append(key(70, 348, [
        ("truth", "nature: ½ (f(x − ct) + f(x + ct)); dashed, the growth (S + √(S² − 1))² per step"),
        ("range", "the grid at S = 0.5, 300 steps"),
        (SERIES[3], "the grid at S = 1, 150 steps: on nature's line"),
        ("refuse", "S = 1.01, stepped by hand past the engine's refusal"),
        (SERIES[4], "S = 1.05"),
    ]))  # fmt: skip
    return svg(720, 445, "A pulse stepped at and past the Courant limit", "".join(body))


# --- Figure: the absorbing layer, electric and matched ------------------------------------------


def layer():
    """Three views of the absorbing layer: the energy a sharp face returns at normal incidence
    against the loss σ_e / (ω ε₀) (electric loss alone, and matched); E_y along a line before
    and after the pulse meets the layer, for each layer; and the share of the pulse's energy
    each layer returns against its thickness, by the engine's reading."""
    face = Frame(60, 52, 300, 200, (0.01, 100.0), (0.0, 1.0), xlog=True)
    body = [
        title(20, 16, "a sharp face, normal incidence"),
        face.axes(decades(-2, 2), ticks(0.0, 1.0, 0.25, digits=2), "loss s = σₑ / (ω ε₀)", "share returned"),
    ]
    losses = [10.0 ** (k / 20.0 - 2.0) for k in range(81)]
    curves = [
        line(face, [(s, face_reflection(s)) for s in losses], "refuse", 2.4),
        segment(face.x(0.01), face.y(0.0), face.x(100.0), face.y(0.0), SERIES[2], 2.6),
        dots(face, [(1.0, face_reflection(1.0))], "refuse", 3.4),
    ]
    body.append(clipped(face, "inte-face", "".join(curves)))
    at_one = face_reflection(1.0)
    body.append(text(face.x(1.0) - 14, face.y(at_one) - 26, f"{number(at_one, 2)} at s = 1", "end", "ink-2"))
    body.append(segment(face.x(1.0) - 3, face.y(at_one) - 6, face.x(1.0) - 12, face.y(at_one) - 21, "ink-3", 1.0))
    body.append(text(face.x(0.012), face.y(0.0) - 8, "matched: zero", ink="ink-2"))

    snap = Frame(440, 52, 250, 200, (0, 200), (-0.6, 0.6))
    body.append(title(420, 16, "E_y along the line, left half"))
    body.append(snap.axes(ticks(0, 200, 50), ticks(-0.5, 0.5, 0.25, digits=2), "x, cells", "E_y, V/m"))
    marks = [shade(snap, 0, 12, -0.6, 0.6, "ink-3", 0.18)]
    xs = list(range(200))
    before = layer_snapshot(True, 300)
    marks.append(line(snap, list(zip(xs, before)), "ink-3", 1.6))
    marks.append(line(snap, list(zip(xs, layer_snapshot(False, 450))), "refuse", 2.2))
    marks.append(line(snap, list(zip(xs, layer_snapshot(True, 450))), SERIES[2], 2.2))
    body.append(clipped(snap, "inte-snap", "".join(marks)))
    body.append(text(snap.x(2), snap.y(-0.53), "layer", ink="ink-2", size=10))

    sweep = Frame(60, 350, 300, 170, (0, 26), (1e-13, 1.0), ylog=True)
    body.append(title(20, 318, "returned against the layer's thickness"))
    body.append(sweep.axes(ticks(0, 25, 5), decades(-12, 0, 2), "layer, cells", "share"))
    thick = (4, 6, 8, 12, 16, 24)
    unmatched = [(n, 0.5 * sum(layer_share(n, 0.5, False))) for n in thick]
    matched = [(n, 0.5 * sum(layer_share(n, 0.5, True))) for n in thick]
    body.append(clipped(sweep, "inte-sweep", "".join([
        line(sweep, unmatched, "refuse", 2.0), dots(sweep, unmatched, "refuse", 3.0),
        line(sweep, matched, SERIES[2], 2.0), dots(sweep, matched, SERIES[2], 3.0),
    ])))  # fmt: skip
    body.append(key(420, 370, [
        (SERIES[2], "matched: c B damped as E is"),
        ("refuse", "electric loss alone"),
        ("ink-3", "the pulse before it arrives, step 300", "line"),
    ]))  # fmt: skip
    old, new = layer_percent(12, 0.5, False) / 100, layer_percent(12, 0.5, True) / 100
    notes = (
        "at step 450 the electric loss alone has",
        "sent back an inverted, broader pulse:",
        f"{number(old, 4)} of the energy at 12 cells;",
        f"the matched layer, {number(new, 3)}.",
    )
    for k, words in enumerate(notes):
        body.append(text(420, 430 + 14 * k, words, ink="ink-2", size=10))
    return svg(720, 570, "The absorbing layer, electric loss alone and matched", "".join(body))
