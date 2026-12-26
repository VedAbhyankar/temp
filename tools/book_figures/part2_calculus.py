"""The figures of Chapter 11, "The calculus": the brachistochrone race drawn from the run of its world, and the
constructions of the chapter's sources drawn from their geometry.

The race is reduced by part2_calculus_runs.py into part2_calculus_runs.json; the figure reads that file and computes
nothing of the physics. Leibniz's characteristic triangle, Bernoulli's layered medium, the Taylor polynomials of the
sine and the epsilon-delta picture compute their geometry from the numbers in their captions.

ch11.py names these functions for {{svg:ch11.NAME}}.
"""

import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import SERIES, Frame, colour, dots, key, line, segment, shade, svg, text, ticks

RUNS = Path(__file__).with_name("part2_calculus_runs.json")
BLUE, PINK, GREEN, AMBER = SERIES[0], SERIES[1], SERIES[2], SERIES[3]


@functools.lru_cache(maxsize=None)
def runs():
    return json.loads(RUNS.read_text())


def _path(points, ink="ink-2", width=1.4, dash=None):
    drawn = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    style = f"fill:none;stroke:{colour(ink)};stroke-width:{width};stroke-linejoin:round"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<polyline points="{drawn}" style="{style}"/>'


def _dot(x, y, ink="ink", r=2.8):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" style="fill:{colour(ink)};stroke:none"/>'


# --- the brachistochrone ---------------------------------------------------------------------------------


def _wire_places(race):
    """The three wires as (x, height) in metres, from the world's own place expressions."""
    big_r, theta_b, a = race["R"], race["theta_B"], race["a"]
    straight = [(k / 50 * big_r, 2.0 - k / 50 * big_r) for k in range(51)]
    circle = [(big_r - big_r * math.cos(c), 2.0 - big_r * math.sin(c)) for c in [math.pi / 2 * k / 80 for k in range(81)]]
    cycloid = [(a * (p - math.sin(p)), 2.0 - a * (1 - math.cos(p))) for p in [theta_b * k / 120 for k in range(121)]]
    return straight, circle, cycloid


def brachistochrone():
    """Left: the three wires from A to B and each bead's place every 0.1 s, read from the run. Right: the time
    each bead takes to reach B, the run against the closed form."""
    race = runs()["BRACHISTOCHRONE"]
    rows = race["rows"]
    straight, circle, cycloid = _wire_places(race)
    frame = Frame(52, 30, 250, 250, (-0.05, 1.15), (0.85, 2.05))
    body = [frame.axes(ticks(0, 1, 0.25), ticks(1, 2, 0.25), "across (m)", "height (m)")]
    for points, ink in ((straight, AMBER), (circle, GREEN), (cycloid, BLUE)):
        body.append(line(frame, points, ink, 1.8))
    series = race["series"]
    big_r, a = race["R"], race["a"]
    marks = {"along": [], "turn": [], "roll": []}
    times = series["t"]
    for target in [0.1 * k for k in range(1, 7)]:
        i = min(range(len(times)), key=lambda j: abs(times[j] - target))
        s, c, p = series["along"][i], series["turn"][i], series["roll"][i]
        if s <= math.sqrt(2) * big_r:
            marks["along"].append((s / math.sqrt(2), 2.0 - s / math.sqrt(2)))
        if c <= math.pi / 2:
            marks["turn"].append((big_r - big_r * math.cos(c), 2.0 - big_r * math.sin(c)))
        if p <= race["theta_B"]:
            marks["roll"].append((a * (p - math.sin(p)), 2.0 - a * (1 - math.cos(p))))
    for name, ink in (("along", AMBER), ("turn", GREEN), ("roll", BLUE)):
        body.append(dots(frame, marks[name], ink, 3.4))
    body.append(_dot(frame.x(0), frame.y(2.0)))
    body.append(text(frame.x(0) + 10, frame.y(2.0) - 2, "A", "start", "ink", 12))
    body.append(_dot(frame.x(1), frame.y(1.0)))
    body.append(text(frame.x(1) + 8, frame.y(1.0) + 4, "B", "start", "ink", 12))
    # the times
    bars = Frame(400, 30, 160, 250, (0.55, 0.65), (3.6, 0.4))
    body.append(bars.axes(ticks(0.56, 0.64, 0.02, digits=2), [], "time from A to B (s)", ""))
    for row, (name, words, ink) in enumerate((("along", "straight line", AMBER), ("turn", "quarter circle", GREEN),
                                               ("roll", "cycloid", BLUE)), start=1):
        y = bars.y(row)
        t_run, t_closed = rows[name]["at_B"], rows[name]["closed_form"]
        body.append(segment(bars.left, y, bars.x(t_run), y, ink, 7))
        body.append(segment(bars.x(t_closed), y - 9, bars.x(t_closed), y + 9, PINK, 1.6))
        body.append(text(bars.left - 6, y + 4, words, "end", ink, 11))
        body.append(text(bars.x(t_run) - 2, y - 9, f"{t_run:.5f} s", "end", "ink-2", 10))
    body.append(key(470, 24, [(PINK, "closed form")]))
    return svg(600, 330, "Three beads from A to B: the wires, their places every 0.1 s, and the times", "".join(body))


# --- Leibniz's characteristic triangle --------------------------------------------------------------------


def characteristic_triangle():
    """The curve of a fall from rest, s = g t²/2 with g = 9.81 m/s², its tangent at t = 1 s, the subtangent, and
    the triangle with sides dt = 0.25 s and ds on the tangent."""
    g, t0, dt = 9.81, 1.0, 0.25
    s0, slope = g * t0 * t0 / 2, g * t0
    frame = Frame(60, 24, 440, 270, (0, 1.5), (0, 8))
    body = [frame.axes(ticks(0, 1.5, 0.25), ticks(0, 8, 2), "time t (s)", "distance fallen s (m)")]
    body.append(line(frame, [(k / 100 * 1.5, g * (k / 100 * 1.5) ** 2 / 2) for k in range(101)], BLUE, 2.0))
    foot = t0 - s0 / slope  # where the tangent meets the time axis
    body.append(line(frame, [(foot, 0.0), (1.42, s0 + slope * (1.42 - t0))], "ink-2", 1.2))
    body.append(segment(frame.x(t0), frame.y(0), frame.x(t0), frame.y(s0), "ink-3", 1.0, "4 3"))
    body.append(segment(frame.x(foot), frame.y(0) - 1, frame.x(t0), frame.y(0) - 1, PINK, 3.0))
    body.append(text((frame.x(foot) + frame.x(t0)) / 2, frame.y(0) - 8, "subtangent 0.5 s", "middle", PINK, 10.5))
    t1, s_tan, s_curve = t0 + dt, s0 + slope * dt, g * (t0 + dt) ** 2 / 2
    body.append(segment(frame.x(t0), frame.y(s0), frame.x(t1), frame.y(s0), GREEN, 2.0))
    body.append(segment(frame.x(t1), frame.y(s0), frame.x(t1), frame.y(s_tan), GREEN, 2.0))
    body.append(segment(frame.x(t1), frame.y(s_tan), frame.x(t1), frame.y(s_curve), AMBER, 2.4))
    body.append(text(frame.x(t0 + dt / 2), frame.y(s0) + 15, "dt", "middle", GREEN, 11, italic=True))
    body.append(text(frame.x(t1) + 6, frame.y(s0 + slope * dt / 2) + 4, "ds = 2.45 m", "start", GREEN, 10.5))
    body.append(text(frame.x(t1) + 6, frame.y((s_tan + s_curve) / 2) + 4, "g dt²/2 = 0.31 m", "start", AMBER, 10.5))
    body.append(_dot(frame.x(t0), frame.y(s0)))
    body.append(text(frame.x(t0) - 6, frame.y(s0) - 6, "(1 s, 4.905 m)", "end", "ink", 10.5))
    return svg(560, 330, "The characteristic triangle on the curve of a fall from rest", "".join(body))


# --- Bernoulli's refraction ------------------------------------------------------------------------------


def refraction():
    """Johann Bernoulli's medium: four layers between A and B, the speed in each that of a fall to its middle,
    the ray bent by Snell's law at each boundary, and the cycloid through A and B."""
    race = runs()["BRACHISTOCHRONE"]
    a, theta_b, g = race["a"], race["theta_B"], race["g"]
    layers = 4
    frame = Frame(52, 26, 300, 300, (-0.05, 1.15), (1.05, -0.15))
    body = [frame.axes(ticks(0, 1, 0.25), ticks(0, 1, 0.25), "across (m)", "depth below A (m)")]
    v_top = math.sqrt(2 * g * 2 * a)  # the speed at the depth where the ray runs level, the cycloid's bottom
    x, ray = 0.0, [(0.0, 0.0)]
    for i in range(layers):
        y_top, y_bottom = i / layers, (i + 1) / layers
        body.append(segment(frame.x(-0.05), frame.y(y_bottom), frame.x(1.15), frame.y(y_bottom), "ink-3", 0.6, "2 3"))
        speed = math.sqrt(2 * g * (y_top + y_bottom) / 2)
        sine = speed / v_top
        x += (y_bottom - y_top) * sine / math.sqrt(1 - sine * sine)
        ray.append((x, y_bottom))
        body.append(text(frame.x(1.15) + 4, frame.y((y_top + y_bottom) / 2) + 4, f"{speed:.2f} m/s", "start", "ink-3", 9.5))
    cycloid = [(a * (p - math.sin(p)), a * (1 - math.cos(p))) for p in [theta_b * k / 120 for k in range(121)]]
    body.append(line(frame, cycloid, BLUE, 1.8))
    body.append(line(frame, ray, PINK, 1.8))
    body.append(dots(frame, ray[1:], PINK, 2.6))
    body.append(text(frame.x(0) + 10, frame.y(0) - 2, "A", "start", "ink", 12))
    body.append(text(frame.x(1) + 8, frame.y(1) - 6, "B", "start", "ink", 12))
    body.append(key(70, 392, [(PINK, f"the ray through {layers} layers, ending {ray[-1][0]:.4f} m across"), (BLUE, "the cycloid")]))
    return svg(460, 430, "Bernoulli's ray through four layers beside the cycloid", "".join(body))


# --- Taylor polynomials of the sine ----------------------------------------------------------------------


def taylor_polynomial(x, degree):
    total, term, k = 0.0, x, 1
    while k <= degree:
        total += term
        term *= -x * x / ((k + 1) * (k + 2))
        k += 2
    return total


def taylor_sine():
    """sin x and its Taylor polynomials of degrees 1, 3, 5, 7 and 9 about 0, for x from 0 to 2π."""
    frame = Frame(60, 20, 460, 280, (0, 2 * math.pi), (-2.5, 2.5))
    xt = [(k * math.pi / 2, ["0", "π/2", "π", "3π/2", "2π"][k]) for k in range(5)]
    body = [frame.axes(xt, ticks(-2, 2, 1), "x (rad)", "")]
    xs = [k / 300 * 2 * math.pi for k in range(301)]
    inks = (AMBER, GREEN, SERIES[4], SERIES[5], PINK)
    for ink, degree in zip(inks, (1, 3, 5, 7, 9)):
        points = [(x, taylor_polynomial(x, degree)) for x in xs if abs(taylor_polynomial(x, degree)) < 2.6]
        body.append(line(frame, points, ink, 1.5))
    body.append(line(frame, [(x, math.sin(x)) for x in xs], BLUE, 2.4))
    body.append(key(536, 40, [(BLUE, "sin x")] + [(ink, f"degree {d}") for ink, d in zip(inks, (1, 3, 5, 7, 9))]))
    return svg(650, 340, "The sine and its Taylor polynomials of degrees 1 to 9", "".join(body))


def taylor_rows():
    """(degree, value at π, bound on the next term) for the table beside the figure."""
    return [(d, taylor_polynomial(math.pi, d), math.pi ** (d + 2) / math.factorial(d + 2)) for d in (1, 3, 5, 7, 9, 11)]


# --- epsilon and delta -----------------------------------------------------------------------------------


def epsilon_delta():
    """The difference quotient of x³ at x = 1, q(h) = 3 + 3h + h², with the band 3 ± ε for ε = 0.5 and the strip
    |h| < δ for δ = min(1, ε/4) = 0.125."""
    eps = 0.5
    delta = min(1.0, eps / 4)
    frame = Frame(60, 20, 440, 280, (-0.5, 0.5), (1.5, 4.9))
    body = [frame.axes(ticks(-0.5, 0.5, 0.25), ticks(2, 4.5, 0.5), "h", "q(h)")]
    body.append(shade(frame, -0.5, 0.5, 3 - eps, 3 + eps, BLUE, 0.12))
    body.append(shade(frame, -delta, delta, 1.5, 4.9, PINK, 0.12))
    hs = [-0.5 + k / 200 for k in range(201)]
    body.append(line(frame, [(h, 3 + 3 * h + h * h) for h in hs], "ink", 1.8))
    inside = [h for h in hs if abs(h) < delta]
    body.append(line(frame, [(h, 3 + 3 * h + h * h) for h in inside], GREEN, 3.0))
    body.append(f'<circle cx="{frame.x(0):.1f}" cy="{frame.y(3):.1f}" r="3.6" '
                'style="fill:var(--paper, #fff);stroke:#1a1a1a;stroke-width:1.4"/>')
    body.append(text(frame.x(0.5) - 4, frame.y(3 + eps) - 5, "3 + ε", "end", BLUE, 10.5))
    body.append(text(frame.x(0.5) - 4, frame.y(3 - eps) + 13, "3 − ε", "end", BLUE, 10.5))
    body.append(text(frame.x(delta) + 3, frame.y(4.75), "δ", "start", PINK, 11))
    body.append(text(frame.x(-delta) - 3, frame.y(4.75), "−δ", "end", PINK, 11))
    return svg(560, 340, "The difference quotient of x cubed at 1 inside the epsilon band for every h in the delta strip", "".join(body))


# --- the fundamental theorem on the run ------------------------------------------------------------------


def strip_numbers(t0=0.30, width=0.05):
    """The cycloid bead's run: the area under its speed from 0 to t0 by the trapezoid rule on the recorded speeds,
    the distance along its wire from the recorded angle, 4a (1 - cos(phi/2)), and the strip [t0, t0 + width]."""
    race = runs()["BRACHISTOCHRONE"]
    series, a = race["series"], race["a"]
    t, v, phi = series["t"], series["speed_roll"], series["roll"]

    def area(upto):
        total = 0.0
        for i in range(1, len(t)):
            if t[i] > upto + 1e-12:
                break
            total += 0.5 * (v[i] + v[i - 1]) * (t[i] - t[i - 1])
        return total

    def index(at):
        return min(range(len(t)), key=lambda j: abs(t[j] - at))

    def along(at):
        return 4 * a * (1 - math.cos(phi[index(at)] / 2))

    inside = [v[i] for i in range(len(t)) if t0 - 1e-12 <= t[i] <= t0 + width + 1e-12]
    return {"t0": t0, "width": width, "area": area(t0), "along": along(t0),
            "low": min(inside) * width, "high": max(inside) * width, "change": along(t0 + width) - along(t0),
            "v0": v[index(t0)], "v1": v[index(t0 + width)]}


def speeds_and_area():
    """Each bead's speed against time until it reaches B, from the run; under the cycloid's, the area from 0 to
    0.30 s shaded and the strip from 0.30 to 0.35 s bounded by its lowest and highest speeds."""
    race = runs()["BRACHISTOCHRONE"]
    rows, series = race["rows"], race["series"]
    numbers = strip_numbers()
    t = series["t"]
    frame = Frame(60, 24, 440, 260, (0, 0.65), (0, 4.8))
    body = [frame.axes(ticks(0, 0.6, 0.1, digits=1), ticks(0, 4, 1), "time t (s)", "speed along the wire (m/s)")]
    t0, t1 = numbers["t0"], numbers["t0"] + numbers["width"]
    under = [(x, y) for x, y in zip(t, series["speed_roll"]) if x <= t0 + 1e-12]
    polygon = [(frame.x(0), frame.y(0))] + [(frame.x(x), frame.y(y)) for x, y in under] + [(frame.x(under[-1][0]), frame.y(0))]
    drawn = " ".join(f"{x:.1f},{y:.1f}" for x, y in polygon)
    body.append(f'<polygon points="{drawn}" style="fill:{colour(BLUE)};fill-opacity:0.14;stroke:none"/>')
    low, high = numbers["low"] / numbers["width"], numbers["high"] / numbers["width"]
    for level, dash in ((low, None), (high, "4 3")):
        body.append(f'<rect x="{frame.x(t0):.1f}" y="{frame.y(level):.1f}" width="{frame.x(t1) - frame.x(t0):.1f}" '
                    f'height="{frame.y(0) - frame.y(level):.1f}" style="fill:none;stroke:{colour(PINK)};stroke-width:1.3'
                    + (f";stroke-dasharray:{dash}" if dash else "") + '"/>')
    for name, ink in (("along", AMBER), ("turn", GREEN), ("roll", BLUE)):
        end = rows[name]["at_B"]
        body.append(line(frame, [(x, y) for x, y in zip(t, series[f"speed_{name}"]) if x <= end], ink, 1.8))
    body.append(text(frame.x(0.2), frame.y(0.45), "area = distance gone", "middle", BLUE, 10.5))
    body.append(text(frame.x(t1) + 4, frame.y(high) - 4, "strip", "start", PINK, 10.5))
    body.append(key(80, 44, [(BLUE, "cycloid"), (GREEN, "quarter circle"), (AMBER, "straight line")]))
    return svg(560, 330, "The beads' speeds against time; the area under the cycloid's speed is the distance it has gone", "".join(body))


# --- Newton's curve ---------------------------------------------------------------------------------------


def newton_curve():
    """Newton's example x³ − a x² + a x y − y³ = 0 with a = 1 m: the line y = x and the ellipse
    x² + x y + y² = a x, which together make it; at P on the ellipse (x = 0.5 m) the tangent of slope
    (3x² − 2a x + a y)/(3y² − a x), the moment along it for ẋo = 0.25 m, and the curve's own point there."""
    a = 1.0
    frame = Frame(60, 20, 350, 420, (-0.1, 1.4), (-1.0, 0.8))
    body = [frame.axes(ticks(0, 1.25, 0.25), ticks(-1.0, 0.75, 0.25), "x (m)", "y (m)")]
    body.append(line(frame, [(-0.1, -0.1), (0.8, 0.8)], AMBER, 1.8))
    # the ellipse x² + x y + y² = a x, as its two branches y = (−x ± √(4a x − 3x²))/2 for 0 ≤ x ≤ 4a/3
    xs = [4 * a / 3 * (1 - math.cos(math.pi * k / 200)) / 2 for k in range(201)]  # crowded at the ends
    upper = [(x, (-x + math.sqrt(max(0.0, 4 * a * x - 3 * x * x))) / 2) for x in xs]
    lower = [(x, (-x - math.sqrt(max(0.0, 4 * a * x - 3 * x * x))) / 2) for x in xs]
    body.append(line(frame, upper + lower[::-1], BLUE, 1.8))
    x0 = 0.5
    y0 = (-x0 + math.sqrt(4 * a * x0 - 3 * x0 * x0)) / 2
    slope = (3 * x0 * x0 - 2 * a * x0 + a * y0) / (3 * y0 * y0 - a * x0)
    body.append(line(frame, [(x0 - 0.45, y0 - 0.45 * slope), (x0 + 0.5, y0 + 0.5 * slope)], "ink-2", 1.1))
    step = 0.25
    x1 = x0 + step
    y_tangent = y0 + slope * step
    y_curve = (-x1 + math.sqrt(4 * a * x1 - 3 * x1 * x1)) / 2
    body.append(segment(frame.x(x0), frame.y(y0), frame.x(x1), frame.y(y0), GREEN, 2.0))
    body.append(segment(frame.x(x1), frame.y(y0), frame.x(x1), frame.y(y_tangent), GREEN, 2.0))
    body.append(segment(frame.x(x1), frame.y(y_tangent), frame.x(x1), frame.y(y_curve), PINK, 2.4))
    body.append(_dot(frame.x(x0), frame.y(y0)))
    body.append(text(frame.x(x0) - 4, frame.y(y0) - 8, "P", "end", "ink", 12))
    body.append(text(frame.x(x0 + step / 2), frame.y(y0) - 6, "ẋo", "middle", GREEN, 11))
    body.append(text(frame.x(x1) + 5, frame.y((y0 + y_tangent) / 2) + 4, "ẏo", "start", GREEN, 11))
    third = a / 3
    for x, words, dx, dy, anchor in ((third, "(a/3, a/3)", -6, -6, "end"), (0.0, "(0, 0)", 8, 14, "start")):
        body.append(_dot(frame.x(x), frame.y(x), "ink-2"))
        body.append(text(frame.x(x) + dx, frame.y(x) + dy, words, anchor, "ink-2", 10))
    body.append(key(250, 60, [(AMBER, "y = x"), (BLUE, "x² + x y + y² = a x")]))
    return svg(440, 480, "Newton's curve: a line and an ellipse, with the tangent and the moment at a point", "".join(body))


def newton_numbers():
    a, x0 = 1.0, 0.5
    y0 = (-x0 + math.sqrt(4 * a * x0 - 3 * x0 * x0)) / 2
    slope = (3 * x0 * x0 - 2 * a * x0 + a * y0) / (3 * y0 * y0 - a * x0)
    x1 = x0 + 0.25
    y_curve = (-x1 + math.sqrt(4 * a * x1 - 3 * x1 * x1)) / 2
    return {"y0": y0, "slope": slope, "rise_tangent": slope * 0.25, "rise_curve": y_curve - y0}


# --- the cycloid against its neighbours ------------------------------------------------------------------


def family_numbers():
    """The five times to B, and the quartic through them: the excess over the cycloid's time is c1 e + c2 e² + c3 e³
    + c4 e⁴, its odd part from the pairs ±0.1 m and ±0.2 m, its even part likewise."""
    rows = runs()["BRACHISTOCHRONE_FAMILY"]["rows"]
    points = sorted((r["bend"], r["at_B"]) for r in rows.values())
    t = dict(points)
    middle = t[0.0]
    odd1, odd2 = (t[0.1] - t[-0.1]) / 2, (t[0.2] - t[-0.2]) / 2
    even1, even2 = (t[0.1] + t[-0.1]) / 2 - middle, (t[0.2] + t[-0.2]) / 2 - middle
    c3 = (odd2 - 2 * odd1) / (0.008 - 0.002)
    c1 = (odd1 - 0.001 * c3) / 0.1
    c4 = (even2 - 4 * even1) / (0.0016 - 0.0004)
    c2 = (even1 - 0.0001 * c4) / 0.01
    return {"points": points, "middle": middle, "coefficients": (c1, c2, c3, c4), "odd": (odd1, odd2),
            "even": (even1, even2), "closed_form": rows["middle"]["closed_form"]}


def family():
    """Left: the cycloid and the four wires bent from it by e (φ/φ_B)² (1 − φ/φ_B). Right: each bead's time to B
    less the cycloid's, against e, from the run, with the quartic through the five times."""
    race = runs()["BRACHISTOCHRONE"]
    a, theta_b = race["a"], race["theta_B"]
    numbers = family_numbers()
    frame = Frame(52, 30, 250, 250, (-0.05, 1.15), (0.85, 2.05))
    body = [frame.axes(ticks(0, 1, 0.25), ticks(1, 2, 0.25), "across (m)", "height (m)")]
    inks = {0.2: AMBER, 0.1: GREEN, 0.0: BLUE, -0.1: SERIES[4], -0.2: PINK}
    for bend, ink in inks.items():
        points = []
        for k in range(121):
            p = theta_b * k / 120
            u = p / theta_b
            points.append((a * (p - math.sin(p)), 2.0 - a * (1 - math.cos(p)) + bend * u * u * (1 - u)))
        body.append(line(frame, points, ink, 1.8 if bend == 0 else 1.3))
    plot = Frame(380, 30, 190, 250, (-0.25, 0.25), (-0.02, 0.38))
    body.append(plot.axes(ticks(-0.2, 0.2, 0.1), ticks(0, 0.35, 0.05, digits=2), "bend e (m)",
                          "time to B less the cycloid's (ms)"))
    c1, c2, c3, c4 = numbers["coefficients"]
    middle = numbers["middle"]
    body.append(line(plot, [(e / 100, 1e3 * (c1 * e / 100 + c2 * (e / 100) ** 2 + c3 * (e / 100) ** 3
                                             + c4 * (e / 100) ** 4)) for e in range(-21, 22)], "ink-3", 1.0))
    for e, t in numbers["points"]:
        body.append(dots(plot, [(e, 1e3 * (t - middle))], inks[round(e, 1)], 4))
    return svg(600, 330, "The cycloid and four neighbours, and the time on each against the bend", "".join(body))
