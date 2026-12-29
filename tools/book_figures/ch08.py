"""Chapter 8's figures, "The long run", and Interlude B's, "Truncation, rounding and the
declared error": orbits stepped by the engine's three integrators
(physics/gravitation/laws.py), the World's declared error, three bodies, and
the error of a difference quotient in the engine's arithmetic.

Each function returns one SVG element as text, for {{svg:ch08.NAME}}.
"""

import functools
import math
from types import SimpleNamespace

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    band,
    clipped,
    decades,
    dots,
    key,
    line,
    number,
    segment,
    svg,
    text,
    ticks,
    title,
)
from book_figures.ch07 import nominal_run
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation import gravity, laws as integrators
from simulation import world as world_module

METHODS = ("explicit euler", "symplectic euler", "velocity verlet")
NAMES = {"explicit euler": "forward Euler", "symplectic euler": "symplectic Euler",
         "velocity verlet": "velocity Verlet"}  # fmt: skip
INKS = {"explicit euler": "refuse", "symplectic euler": SERIES[2], "velocity verlet": "range"}

# --- the satellite of SATELLITE_EULER, _SYMPLECTIC and _VERLET ---------------------------------

EARTH = decimal("5.972e24", KILOGRAM)
ORIGIN = Vector2(0.0 * METRE, 0.0 * METRE)


@functools.lru_cache(maxsize=None)
def satellite(method):
    """The satellite 7136.57 km from the Earth's centre at 7473.4 m/s, stepped every 60 s for
    18 000 s, three periods, as the presets start it: [(t, x, v)]."""
    start = Vector2(decimal("7136570", METRE), 0.0 * METRE)
    speed = Vector2(0.0 * METRE_PER_SECOND, decimal("7473.4", METRE_PER_SECOND))
    return nominal_run([(EARTH, ORIGIN)], start, speed, decimal("60", SECOND), 300, method)


def satellite_energy(method):
    """[(t, E)]: the satellite's energy per kilogram, ½ v² − G M / r, along the run, J/kg."""
    law = integrators.fixed_masses([(EARTH, ORIGIN)])
    one = decimal("1", KILOGRAM)
    out = []
    for t, x, v in satellite(method):
        e = 0.5 * v.dot(v) / KG + law.potential_energy([one], [x]) / one
        out.append((t, e.value))
    return out


KG = decimal("1", DIMENSIONLESS)


def spiral():
    """The satellite's three turns under each integrator, drawn on the Earth's plane."""
    frame = Frame(40, 20, 480, 480 * 34.0 / 36.0, (-19, 17), (-17, 17))
    body = [f'<circle cx="{frame.x(0):.1f}" cy="{frame.y(0):.1f}" r="{frame.x(6.371) - frame.x(0):.1f}" '
            'style="fill:#e8edf2;stroke:#c3ccd5"/>']  # fmt: skip
    body.append(text(frame.x(0), frame.y(0) + 4, "Earth", "middle", "ink-3", 10))
    for method in METHODS:
        run = satellite(method)
        path = [(x[0].value / 1e6, x[1].value / 1e6) for _, x, _ in run]
        body.append(line(frame, path, INKS[method], 1.6 if method != "explicit euler" else 2.0))
    far = max(x.magnitude().value for _, x, _ in satellite("explicit euler"))
    body.append(text(frame.x(-15.5), frame.y(-15.2), f"forward Euler: out to {far / 1e3:,.0f} km".replace(",", " "), "start", "refuse", 10))
    body.append(key(70, frame.top + frame.height + 30, [
        ("refuse", "forward Euler"), (SERIES[2], "symplectic Euler"), ("range", "velocity Verlet"),
    ]))  # fmt: skip
    return svg(560, round(frame.top + frame.height + 84), "A satellite's three turns under three integrators", "".join(body))


def energy_drift():
    """The relative change of the satellite's energy over three periods, on a log scale,
    for each integrator."""
    frame = Frame(76, 30, 440, 230, (0, 18000), (1e-10, 1.0), ylog=True)
    body = [frame.axes(ticks(0, 18000, 3000), decades(-10, 0, 2), "time, s", "|E − E₀| / |E₀|")]
    marks = []
    for method in METHODS:
        rows = satellite_energy(method)
        e0 = rows[0][1]
        pts = [(t, max(abs(e - e0) / abs(e0), 1e-12)) for t, e in rows[1:]]
        marks.append(line(frame, pts, INKS[method], 1.6))
    body.append(clipped(frame, "ch08-drift", "".join(marks)))
    body.append(key(92, 312, [
        ("refuse", "forward Euler: the energy climbs every turn"),
        (SERIES[2], "symplectic Euler: it swings within a turn and returns"),
        ("range", "velocity Verlet: the same, smaller by the step squared"),
    ]))  # fmt: skip
    return svg(560, 370, "The satellite's energy error under three integrators", "".join(body))


def energy_numbers():
    """{method: (E at 0, 6000, 12 000, 18 000 s in GJ for the 1000 kg satellite, the largest
    relative change)}."""
    out = {}
    for method in METHODS:
        rows = satellite_energy(method)
        e0 = rows[0][1]
        at = [rows[k][1] * 1000 / 1e9 for k in (0, 100, 200, 300)]
        out[method] = (at, max(abs(e - e0) / abs(e0) for _, e in rows))
    return out


# --- the order of a method: one orbit of a 10 m circle ---------------------------------------

SOURCE = decimal("1e12", KILOGRAM)
RADIUS = decimal("10", METRE)
COUNTS = (25, 50, 100, 200, 400)


@functools.lru_cache(maxsize=None)
def circle_miss(method, steps):
    """How far the nominal run is from the start after one period of the 10 m circle about
    10¹² kg, stepped `steps` times per period, m."""
    speed = gravity.circular_speed(SOURCE, RADIUS)
    period = gravity.period(SOURCE, RADIUS)
    dt = Quantity(period.value / steps, SECOND)
    start = Vector2(RADIUS, 0.0 * METRE)
    run = nominal_run([(SOURCE, ORIGIN)], start, Vector2(0.0 * METRE_PER_SECOND, Quantity(speed.value, METRE_PER_SECOND)), dt, steps, method)
    return (run[-1][1] - start.nominal()).magnitude().value


def halving():
    """The miss after one period against the steps per period, on log scales: forward and
    symplectic Euler fall as 1/N, velocity Verlet as 1/N²."""
    frame = Frame(76, 30, 440, 230, (20, 500), (1e-3, 100), xlog=True, ylog=True)
    body = [frame.axes([(n, str(n)) for n in COUNTS], decades(-3, 2), "steps per period, N", "miss after one period, m")]
    marks = []
    for method in METHODS:
        pts = [(n, circle_miss(method, n)) for n in COUNTS]
        marks.append(line(frame, pts, INKS[method], 1.8))
        marks.append(dots(frame, pts, INKS[method], 3.0))
    body.append(clipped(frame, "ch08-halving", "".join(marks)))
    body.append(key(92, 312, [
        ("refuse", "forward Euler, order 1"),
        (SERIES[2], "symplectic Euler, order 1, its miss after a period falling as 1/N² here"),
        ("range", "velocity Verlet, order 2"),
    ]))  # fmt: skip
    return svg(560, 370, "Miss after one period against the number of steps", "".join(body))


# --- the World's declared error over one period ----------------------------------------------


@functools.lru_cache(maxsize=None)
def declared(method, steps=100):
    """[(t, |the nominal run - the circle|, the declared radius)] for the World run of the 10 m
    circle, every step, the radius the length of the axis radii's vector, m."""
    speed = gravity.circular_speed(SOURCE, RADIUS)
    period = gravity.period(SOURCE, RADIUS)
    law = integrators.fixed_masses([(SOURCE, ORIGIN)])
    body = SimpleNamespace(x=Vector2(RADIUS, 0.0 * METRE), v=Vector2(0.0 * METRE_PER_SECOND, speed),
                           mass=decimal("1", KILOGRAM))  # fmt: skip
    world = world_module.World([body], law, "velocity verlet" if method is None else method)
    dt = period / steps
    w = 2.0 * math.pi / period.value
    rows = []
    for k in range(1, steps + 1):
        world.step(dt)
        t = k * dt.value
        circle = (10.0 * math.cos(w * t), 10.0 * math.sin(w * t))
        miss = math.hypot(body.x[0].value - circle[0], body.x[1].value - circle[1])
        rows.append((t, miss, math.hypot(body.x[0].radius, body.x[1].radius)))
    return rows


def declared_error():
    """The declared range of the World's run of the 10 m circle against the nominal run's
    distance from the circle, over one period at 100 steps, for Verlet and forward Euler."""
    frame = Frame(76, 30, 440, 230, (0, 24.4), (1e-4, 30), ylog=True)
    body = [frame.axes(ticks(0, 24, 4), decades(-4, 1), "time, s", "m")]
    marks = []
    for method in ("velocity verlet", "explicit euler"):
        rows = declared(method)
        ts = [r[0] for r in rows]
        marks.append(band(frame, ts, [1e-4] * len(ts), [r[2] for r in rows], INKS[method], 0.12))
        marks.append(line(frame, [(r[0], max(r[1], 1e-4)) for r in rows], INKS[method], 1.8, "6 3"))
    body.append(clipped(frame, "ch08-declared", "".join(marks)))
    body.append(key(92, 312, [
        ("range", "velocity Verlet: the declared radius", "band"),
        ("range", "velocity Verlet: the nominal run's distance from the circle", "dash"),
        ("refuse", "forward Euler: the same two", "band"),
    ]))  # fmt: skip
    return svg(560, 370, "The World's declared error over one period", "".join(body))


# --- three bodies: the figure eight ----------------------------------------------------------

EIGHT = (
    ("0.97000436", "-0.24308753", "0.466203685", "0.43236573"),
    ("-0.97000436", "0.24308753", "0.466203685", "0.43236573"),
    ("0", "0", "-0.93240737", "-0.86473146"),
)
EIGHT_MASS = "14982844643"  # G m = 1 m³/s²


@functools.lru_cache(maxsize=None)
def figure_eight_run(steps=633, dt="0.01"):
    """The three equal bodies of FIGURE_EIGHT, stepped by velocity Verlet under their mutual
    pulls: (the places of each step, the energies of each step)."""
    law = integrators.mutual_gravitation()
    bodies = [SimpleNamespace(x=Vector2(decimal(x, METRE), decimal(y, METRE)),
                              v=Vector2(decimal(vx, METRE_PER_SECOND), decimal(vy, METRE_PER_SECOND)),
                              mass=decimal(EIGHT_MASS, KILOGRAM)) for x, y, vx, vy in EIGHT]  # fmt: skip
    world = world_module.World(bodies, law, "velocity verlet")
    masses = world.masses()
    xs, vs = [b.x.nominal() for b in bodies], [b.v.nominal() for b in bodies]
    h = decimal(dt, SECOND)
    places, energies = [xs], []

    def energy(xs, vs):
        kinetic = sum((0.5 * m.value * v.dot(v).value for m, v in zip(masses, vs)), 0.0)
        return kinetic + law.potential_energy(masses, xs).value

    energies.append(energy(xs, vs))
    for _ in range(steps):
        xs, vs, _ = world._advance(xs, vs, h)
        xs, vs = [p.nominal() for p in xs], [w.nominal() for w in vs]
        places.append(xs)
        energies.append(energy(xs, vs))
    return places, energies


def figure_eight():
    """The three bodies' paths over one period, each chasing the others round one figure."""
    places, energies = figure_eight_run()
    frame = Frame(40, 20, 480, 480 * 0.8 / 2.6, (-1.3, 1.3), (-0.4, 0.4))
    body = []
    for i in range(3):
        path = [(p[i][0].value, p[i][1].value) for p in places]
        body.append(line(frame, path, SERIES[i], 1.6))
        start = places[0][i]
        body.append(dots(frame, [(start[0].value, start[1].value)], SERIES[i], 4.0))
    end = places[-1][0]
    drift = max(abs(e - energies[0]) / abs(energies[0]) for e in energies)
    back = abs(energies[-1] - energies[0]) / abs(energies[0])
    where = f"({number(end[0].value, 4)}, {number(end[1].value, 4)})"
    body.append(text(40, frame.top + frame.height + 24,
                     f"after 6.33 s, body A at {where} m, from (0.97, −0.2431) m", "start", "ink-2", 11))
    body.append(text(40, frame.top + frame.height + 42,
                     f"energy within {number(drift, 2)} of its start, back to {number(back, 2)}", "start", "ink-2", 11))  # fmt: skip
    return svg(560, round(frame.top + frame.height + 56), "Three equal bodies on a figure eight", "".join(body))


# --- Interlude B: a slope by a difference quotient --------------------------------------------

STEPS_H = tuple(10.0 ** (-k / 2) for k in range(0, 33))  # 1 to 10^-16


@functools.lru_cache(maxsize=None)
def quotient_rows():
    """For φ(r) = −G M / r at r = 10 m, G M = 66.743 m³/s²: the forward difference quotient's
    error against the exact slope G M / r², and the radius the engine's arithmetic gives the
    quotient, for each h: [(h, |error|, radius, truncation bound G M h / r³)]."""
    gm = decimal("66.743", METRE * METRE * METRE / (SECOND * SECOND))
    r = decimal("10", METRE)
    exact = 66.743 / 100.0
    rows = []
    for h in STEPS_H:
        step = Quantity(h, METRE)
        q = ((-(gm / (r + step))) - (-(gm / r))) / step
        rows.append((h, abs(q.value - exact), q.radius, 66.743 * h / 1000.0))
    return rows


def difference_quotient():
    """The error of a forward difference quotient for the slope of φ = −G M / r at 10 m, against
    the step h: truncation falls with h, rounding rises as 1/h, and the engine's range bounds
    the rounding at every h."""
    rows = quotient_rows()
    frame = Frame(76, 30, 440, 230, (1e-16, 1), (1e-17, 10), xlog=True, ylog=True)
    body = [frame.axes(decades(-16, 0, 2), decades(-16, 0, 2), "step h, m", "error in the slope, m/s²")]
    marks = [
        line(frame, [(h, b) for h, _, _, b in rows], "truth", 1.6, "6 3"),
        line(frame, [(h, max(rad, 1e-17)) for h, _, rad, _ in rows], "range", 2.0),
        line(frame, [(h, max(err, 1e-17)) for h, err, _, _ in rows], "ink", 1.4),
        dots(frame, [(h, max(err, 1e-17)) for h, err, _, _ in rows], "ink", 2.4),
    ]
    body.append(clipped(frame, "intb-quotient", "".join(marks)))
    body.append(key(92, 312, [
        ("ink", "the quotient's error against G M / r²", "dot"),
        ("truth", "the truncation bound G M h / r³", "dash"),
        ("range", "the radius of the engine's range: rounding, proven"),
    ]))  # fmt: skip
    return svg(560, 370, "Error of a difference quotient against its step", "".join(body))


def best_step():
    """(h, error) at the least error of the difference quotient."""
    return min(((h, e) for h, e, _, _ in quotient_rows() if e > 0), key=lambda row: row[1])


# --- Interlude B: one step's growth, the stability of each method -----------------------------


def amplification(method, wh):
    """The largest |eigenvalue| of one step of `method` on x'' = −ω² x, at ω h = wh: the
    factor by which the step multiplies the oscillation's size."""
    if method == "explicit euler":
        return math.sqrt(1.0 + wh * wh)
    # symplectic Euler and Verlet: trace 2 − (ωh)², determinant 1
    trace = 2.0 - wh * wh
    if abs(trace) <= 2.0:
        return 1.0
    disc = math.sqrt(trace * trace - 4.0)
    return max(abs((trace + disc) / 2.0), abs((trace - disc) / 2.0))


def stability():
    """The factor one step multiplies an oscillation by, against ω h, for the three methods."""
    xs = [k / 50.0 for k in range(0, 151)]
    frame = Frame(76, 30, 440, 230, (0, 3), (0.9, 3.0))
    body = [frame.axes(ticks(0, 3, 0.5, digits=1), ticks(1.0, 3.0, 0.5, digits=1), "ω h", "growth per step")]
    marks = [
        line(frame, [(x, amplification("explicit euler", x)) for x in xs], "refuse", 2.0),
        line(frame, [(x, amplification("velocity verlet", x)) for x in xs], "range", 2.0),
    ]
    body.append(clipped(frame, "intb-stability", "".join(marks)))
    body.append(segment(frame.x(2.0), frame.top, frame.x(2.0), frame.top + frame.height, "ink-3", 1.0, "3 3"))
    body.append(text(frame.x(2.0) + 4, frame.top + 14, "ω h = 2", "start", "ink-3", 10))
    body.append(key(92, 312, [
        ("refuse", "forward Euler: √(1 + ω²h²), above 1 for every h"),
        ("range", "symplectic Euler and Verlet: 1 up to ω h = 2, then growth"),
    ]))  # fmt: skip
    return svg(560, 360, "Growth of an oscillation per step against omega h", "".join(body))

# Chapter 8 of the rewrite, "Circular motion and the pendulum": drawn in part1_motion.py.
from book_figures.part1_motion import (  # noqa: E402,F401
    cheeks,
    circle_cycloid,
    cycloid_tangent,
    richer,
    wheel,
)
