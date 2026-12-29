"""Chapter 6's figures, "Momentum and collisions": each drawn from a preset's run, from the
engine's arithmetic on quantities with ranges, or from a source's printed figures, cited
where they are held (docs/book/dossiers/06.md).

Each function returns one SVG element as text, for {{svg:ch06.NAME}}.
"""

from fractions import Fraction

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    arrow,
    dots,
    group,
    key,
    line,
    number,
    segment,
    shade,
    svg,
    text,
    ticks,
    title,
)
from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.momentum import collisions
from simulation import presets
from simulation.observables import readings

# --- Newton's pendulum collisions (Principia, Laws of Motion, Scholium) ---------------------------

# The three cases Newton gives, in "parts of motion" (momentum along the line, the first body's
# direction positive): (A before, B before, A after, B after), as printed.
NEWTON_CASES = (
    ("A strikes B at rest", 9, 0, 2, 7),
    ("they meet head on", 12, -6, -2, 8),
    ("A overtakes B", 14, 5, 5, 14),
)
# The ratios of the speed of parting to the speed of meeting he reports (same Scholium).
NEWTON_RATIOS = (("wool", Fraction(5, 9)), ("glass", Fraction(15, 16)))


def implied_ratio(case):
    """For two equal bodies, parts of motion are velocities: the ratio of the speed of
    parting to the speed of meeting, exact."""
    _, a0, b0, a1, b1 = case
    return Fraction(b1 - a1, a0 - b0)


def newton_parts():
    """Newton's three cases as bars of parts of motion before and after, each pair's sum
    written beneath, and the ratio of parting to meeting speeds they imply for equal bodies."""
    panels = []
    for k, case in enumerate(NEWTON_CASES):
        words, a0, b0, a1, b1 = case
        frame = Frame(34, 36, 130, 170, (0, 4), (-8, 16))
        marks = [frame.axes([(1, "before"), (3, "after")], ticks(-8, 16, 4) if k == 0 else [], "", "parts" if k == 0 else "")]
        for x, a, b in ((1, a0, b0), (3, a1, b1)):
            marks.append(shade(frame, x - 0.6, x - 0.05, min(0, a), max(0, a), SERIES[0], 0.7))
            marks.append(shade(frame, x + 0.05, x + 0.6, min(0, b), max(0, b), SERIES[1], 0.7))
            marks.append(text(frame.x(x - 0.33), frame.y(max(a, 0)) - 4, str(a), "middle", "ink", 10))
            marks.append(text(frame.x(x + 0.33), frame.y(max(b, 0)) - 4, str(b), "middle", "ink", 10))
            marks.append(text(frame.x(x), frame.y(-8) - 6, f"sum {a + b}", "middle", "ink-2", 9.5))
        ratio = implied_ratio(case)
        marks.append(title(34, 16, words, 11))
        marks.append(text(34, 30, f"equal bodies: parting/meeting = {ratio.numerator}/{ratio.denominator}", "start", "ink-2", 9.5))
        panels.append(group(k * 180, 0, "".join(marks)))
    legend = key(40, 250, [(SERIES[0], "body A"), (SERIES[1], "body B")], step=15)
    return svg(540, 285, "Newton's three collisions, in parts of motion", "".join(panels) + legend)


# --- head-on elastic collisions (STOP_SHOT, BOWLING) ----------------------------------------------


def _run(key, dt=None):
    """A preset run to its stop, at its own step or at the coarser step dt (decimal text)."""
    scene = presets.load(presets.find_preset(key))
    if dt is not None:
        scene.set_step_size(decimal(dt, SECOND))
    scene.run()
    return scene


def _vx(scene, body, every):
    trace = scene.trace(body.id)
    values = trace.column("v", 0)
    picked = list(range(0, len(trace.time), every)) + [len(trace.time) - 1]
    return [(trace.time[i], values[i]) for i in picked]


def head_on():
    """Two head-on elastic collisions, each body's velocity along the line against time: equal
    billiard balls exchange their velocities; a bowling ball four times the pin's mass goes on."""
    panels = []
    for k, (key_, top, bottom, every) in enumerate((("STOP_SHOT", 2.5, -0.5, 5), ("BOWLING", 9.0, -1.0, 5))):
        scene = _run(key_, "0.001")
        bodies = [o for o in scene.objects() if o.mass is not None][:2]
        end = scene.time.value
        frame = Frame(52, 34, 196, 170, (0, end), (bottom, top))
        marks = [frame.axes(ticks(0, end, end / 2, digits=2), ticks(bottom, top, (top - bottom) / 5, digits=1), "t, s", "vₓ, m/s")]
        hit = scene.collisions()[0].time.value
        marks.append(segment(frame.x(hit), frame.y(top), frame.x(hit), frame.y(bottom), "ink-3", 1.0, "3 3"))
        for i, body in enumerate(bodies):
            rows = _vx(scene, body, every)
            marks.append(line(frame, rows, SERIES[i], 2.0))
            marks.append(text(frame.x(end) - 3, frame.y(rows[-1][1]) - 6, f"{body.name}, {number(rows[-1][1], 3)} m/s", "end", SERIES[i], 9.5))
        marks.append(text(frame.x(hit) + 4, frame.y(top) + 12, f"collision at {number(hit, 4)} s", "start", "ink-2", 9.5))
        marks.append(title(52, 18, "A stop shot" if k == 0 else "A bowling ball and a pin"))
        panels.append(group(k * 270, 0, "".join(marks)))
    return svg(540, 250, "Two head-on elastic collisions", "".join(panels))


# --- the cut shot: equal masses leave at right angles (CUT_SHOT) ----------------------------------


def cut_shot_rows():
    """The cut shot of CUT_SHOT, resolved by the engine's closed form at the moment of first
    contact: the cue ball at (0.1, 0) m moving at (2, 0) m/s, the object ball at rest at
    (0.1456, 0.0342) m, their centres 0.057 m apart, two radii of 0.0285 m. Each ball's
    velocity before and after, as figures."""
    mass = decimal("0.17", KILOGRAM)
    x1 = Vector2(decimal("0.1", METRE), 0.0 * METRE)
    x2 = Vector2(decimal("0.1456", METRE), decimal("0.0342", METRE))
    v1 = Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    v2 = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    after = collisions.elastic(mass, x1, v1, mass, x2, v2)
    return {
        "velocities_before": [readings.figure(v1), readings.figure(v2)],
        "velocities_after": [readings.figure(v) for v in after],
    }


def cut_shot():
    """The velocities of the cut shot before and after the collision, drawn from one point:
    the two after add to the one before, and stand at right angles."""
    row = cut_shot_rows()

    def comps(v):
        return [c["value"] for c in v["components"]]

    before = comps(row["velocities_before"][0])
    after = [comps(v) for v in row["velocities_after"]]
    frame = Frame(150, 20, 240, 240, (-0.2, 2.2), (-1.2, 1.2))
    body = [frame.axes(ticks(0, 2, 0.5, digits=1), ticks(-1, 1, 0.5, digits=1), "vₓ, m/s", "v_y, m/s")]
    ox, oy = frame.x(0), frame.y(0)

    def vec(v, ink, width=2.4):
        return arrow(ox, oy, frame.x(v[0]) - ox, frame.y(v[1]) - oy, ink, width)

    body.append(vec(before, "truth", 2.0))
    body.append(vec(after[0], SERIES[0]))
    body.append(vec(after[1], SERIES[1]))
    tip0 = (frame.x(after[0][0]), frame.y(after[0][1]))
    body.append(segment(tip0[0], tip0[1], frame.x(before[0]), frame.y(before[1]), "ink-3", 1.0, "4 3"))
    body.append(text(frame.x(before[0]) + 6, frame.y(before[1]) + 4, f"cue before ({number(before[0], 3)}, {number(before[1], 3)})", "start", "truth", 9.5))
    for v, ink, name in ((after[0], SERIES[0], "cue after"), (after[1], SERIES[1], "object ball after")):
        body.append(text(frame.x(v[0]) + 6, frame.y(v[1]) + (14 if v[1] < 0 else -6), f"{name} ({number(v[0], 3)}, {number(v[1], 3)})", "start", ink, 9.5))
    dot = sum(a * b for a, b in zip(*after))
    body.append(text(18, 300 - 20, f"product of the two velocities after: {number(dot, 3)} m²/s², at right angles", "start", "ink-2", 10))
    return svg(540, 300, "The cut shot's velocities before and after", "".join(body))


# --- restitution: the share of the energy of approach kept --------------------------------------


def restitution():
    """The share of the kinetic energy of the bodies' relative motion that a collision keeps,
    e², against the ratio e of parting to meeting speeds, worked in the engine's arithmetic;
    Newton's measured ratios marked, and the bent universe e > 1 shaded."""
    es = [decimal(f"{k / 100:.2f}", DIMENSIONLESS) for k in range(0, 131, 2)]
    frame = Frame(66, 24, 430, 210, (0, 1.3), (0, 1.7))
    body = [frame.axes(ticks(0, 1.3, 0.25, digits=2), ticks(0, 1.6, 0.4, digits=1), "e, parting speed over meeting speed", "share of the energy kept")]
    body.append(shade(frame, 1.0, 1.3, 0, 1.7, "refuse", 0.10))
    body.append(text(frame.x(1.15), frame.y(1.6), "e > 1: energy made", "middle", "refuse", 10))
    body.append(line(frame, [(e.value, (e * e).value) for e in es], "range", 2.2))
    marks = []
    for name, ratio in NEWTON_RATIOS:
        e = decimal(str(ratio.numerator), DIMENSIONLESS) / decimal(str(ratio.denominator), DIMENSIONLESS)
        kept = e * e
        marks.append((e.value, kept.value))
        body.append(text(frame.x(e.value) - 6, frame.y(kept.value) - 8, f"{name}, {ratio.numerator}/{ratio.denominator}: {number(kept.value, 3)}", "end", "ink", 10))
    body.append(dots(frame, marks, "truth", 4.0))
    body.append(text(frame.x(0.02), frame.y(0.06), "sticking: all of it lost", "start", "ink-2", 9.5))
    body.append(text(frame.x(1.0) - 4, frame.y(1.0) + 16, "elastic", "end", "ink-2", 9.5))
    return svg(540, 280, "The share of the energy of approach a collision keeps", "".join(body))


# --- Chapters 5 and 6 of the rewrite, "Falling" and "Space and projectiles" (tools/book_figures/part1_fall.py) ---

from book_figures.part1_fall import *  # noqa: E402,F401,F403
