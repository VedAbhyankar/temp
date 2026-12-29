"""Chapter 5's figures, "Work and energy": each drawn from a preset's run, from a scene
built by the Scene's public calls, from the engine's arithmetic on quantities with ranges,
or from a source's printed figures, cited where they are held (docs/book/dossiers/05.md).

Each function returns one SVG element as text, for {{svg:ch05.NAME}}.
"""

from book_figures.ch0_marks import (
    Frame,
    band,
    bar,
    dots,
    group,
    key,
    line,
    number,
    shade,
    svg,
    text,
    ticks,
    title,
)
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
    sqrt,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS
from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene

# --- Leibniz's two bodies (Discourse on Metaphysics, XVII) -----------------------------------------

FOOT = "0.3048"  # m, exactly (NIST SP 811, Appendix B)
POUND = "0.45359237"  # kg, exactly


def leibniz_bodies():
    """Body A, one pound fallen four feet, and body B, four pounds fallen one foot, in the
    Earth's real pull at its mean radius: each one's speed, m v and ½ m v², with ranges."""
    g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)
    rows = []
    for name, pounds, feet in (("A: 1 lb from 4 ft", "1", "4"), ("B: 4 lb from 1 ft", "4", "1")):
        mass = decimal(pounds, DIMENSIONLESS) * decimal(POUND, KILOGRAM)
        height = decimal(feet, DIMENSIONLESS) * decimal(FOOT, METRE)
        speed = sqrt(2 * g * height)
        rows.append((name, mass, height, speed, mass * speed, 0.5 * mass * speed * speed))
    return rows


def leibniz():
    """The two bodies' quantities of motion and their kinetic energies, side by side: the
    first measure differs by a factor of two, the second agrees."""
    rows = leibniz_bodies()
    panels = []
    for k, (label, column, top, step, unit) in enumerate(
        (("quantity of motion, m v", 4, 2.4, 0.4, "kg m/s"), ("kinetic energy, ½ m v²", 5, 6.0, 1.0, "J"))
    ):
        frame = Frame(56, 34, 190, 170, (0, 2), (0, top))
        marks = [frame.axes([(0.5, "A"), (1.5, "B")], ticks(0, top, step, digits=1), "", unit)]
        for i, row in enumerate(rows):
            q = row[column]
            x = 0.5 + i
            marks.append(shade(frame, x - 0.28, x + 0.28, 0, q.value, "range" if k else "truth", 0.55))
            marks.append(bar(frame, x, q.lower, q.upper, "ink"))
            marks.append(text(frame.x(x), frame.y(q.value) - 7, number(q.value, 4), "middle", "ink", 10))
        marks.append(title(56, 18, label))
        panels.append(group(k * 270, 0, "".join(marks)))
    notes = key(60, 250, [("ink-2", "A: 1 lb (0.4536 kg) fallen 4 ft (1.2192 m), at " + number(rows[0][3].value, 4) + " m/s"),
                          ("ink-2", "B: 4 lb (1.8144 kg) fallen 1 ft (0.3048 m), at " + number(rows[1][3].value, 4) + " m/s")])  # fmt: skip
    return svg(540, 290, "Leibniz's two bodies: quantity of motion and kinetic energy", "".join(panels) + notes)


# --- Euler's energy drift (EULER_ENERGY_DRIFT at three steps) ------------------------------------

DRIFT_STEPS = ("0.1", "0.05", "0.025")


def drift_runs():
    """The preset's 1 kg ball dropped from 490 m, run for 10 s at each step size: (dt, rows
    of (t, E - E0, the range of E)), read from the scene's own record."""
    preset = presets.find_preset("EULER_ENERGY_DRIFT")
    runs = []
    for dt in DRIFT_STEPS:
        scene = presets.load(preset)
        scene.set_step_size(decimal(dt, SECOND))
        scene.run()
        body = next(o for o in scene.objects() if o.mass is not None)
        history = readings.energy_history(scene, body.id)
        start = history[0]["mechanical"]["value"]
        rows = [(r["time"], r["mechanical"]["value"] - start, r["mechanical"]["radius"]) for r in history]
        runs.append((dt, rows))
    return runs


def drift():
    """The mechanical energy gained by the falling ball under forward Euler at three step
    sizes, each with the band of its declared range, against ½ m g² t dt."""
    runs = drift_runs()
    frame = Frame(66, 24, 440, 220, (0, 10), (-50, 50))
    body = [frame.axes(ticks(0, 10, 2), ticks(-50, 50, 25), "t, s", "E − E₀, J")]
    marks = []
    inks = ("range", "#17734a", "#6b33a6")
    for (dt, rows), ink in zip(runs, inks):
        marks.append(band(frame, [r[0] for r in rows], [r[1] - r[2] for r in rows],
                          [r[1] + r[2] for r in rows], ink, 0.10))  # fmt: skip
        marks.append(line(frame, [(r[0], r[1]) for r in rows], ink, 2.0))
        end = rows[-1]
        marks.append(text(frame.x(10) - 4, frame.y(end[1]) - 6, f"dt = {dt} s: +{number(end[1], 4)} J", "end", ink, 10))
    marks.append(line(frame, [(0, 0), (10, 0)], "truth", 1.4, "5 3"))
    body.append("".join(marks))
    body.append(key(80, 300, [("truth", "the energy the ball started with, m g h = 4802 J", "dash"),
                                   ("range", "the energy's declared range, as a band", "band")]))  # fmt: skip
    return svg(540, 340, "Euler's energy drift at three step sizes", "".join(body))


# --- a field switched off and on (a law that changes in time) ------------------------------------


def switched_field_run():
    """A 1 kg ball thrown up at 9.8 m/s in a uniform field of 9.8 m/s², the field turned off
    from 0.5 s to 1 s and on again, stepped every millisecond: its energy history."""
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_gravity(Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)))
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("9.8", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.schedule_field("uniform field", decimal("0.5", SECOND), False)
    scene.schedule_field("uniform field", decimal("1", SECOND), True)
    scene.stop_at_time(decimal("2.5", SECOND))
    scene.run()
    return readings.energy_history(scene, ball.id)


def switched_field():
    """Kinetic, potential and mechanical energy of the ball through the run, the stretch
    with the field off shaded: the mechanical energy steps up by m g times the height
    climbed while the field was off."""
    rows = switched_field_run()[::10]
    frame = Frame(66, 24, 440, 210, (0, 2.5), (0, 80))
    body = [frame.axes(ticks(0, 2.5, 0.5, digits=1), ticks(0, 80, 20), "t, s", "energy, J")]
    body.append(shade(frame, 0.5, 1.0, 0, 80, "refuse", 0.10))
    body.append(text(frame.x(0.75), frame.y(76), "field off", "middle", "refuse", 10))
    ts = [r["time"] for r in rows]
    mech = [r["mechanical"] for r in rows]
    body.append(band(frame, ts, [m["value"] - m["radius"] for m in mech], [m["value"] + m["radius"] for m in mech], "range", 0.2))
    body.append(line(frame, [(t, m["value"]) for t, m in zip(ts, mech)], "range", 2.2))
    body.append(line(frame, [(r["time"], r["kinetic"]["value"]) for r in rows], "truth", 1.6))
    body.append(line(frame, [(r["time"], r["potential"]["value"]) for r in rows], "#17734a", 1.6, "5 3"))
    first, last = mech[0], mech[-1]
    body.append(text(frame.x(0.04), frame.y(first["value"]) - 6, f"{number(first['value'], 4)} J", "start", "range", 10))
    body.append(text(frame.x(2.46), frame.y(last["value"]) - 6, f"{number(last['value'], 4)} ± {number(last['radius'], 2)} J", "end", "range", 10))
    body.append(key(80, 292, [("range", "mechanical, K + U"), ("truth", "kinetic, K"), ("#17734a", "potential, U = m g y", "dash")], step=15))
    return svg(540, 340, "A field switched off and on: the energy is not kept", "".join(body))


# --- Joule's mechanical equivalent of heat (Phil. Trans. 140, 1850, Table IX) ---------------------

# (series, material, equivalent in air, equivalent reduced to a vacuum), foot-pounds per pound
# of water per degree Fahrenheit, as printed in Table IX; series 2's in-vacuo figure is the
# one its printed mean with series 3, 774.083, requires (the scan is torn there).
JOULE_TABLE_IX = (
    (1, "water", "773.640", "772.692"),
    (2, "mercury", "773.762", "772.814"),
    (3, "mercury", "776.303", "775.352"),
    (4, "cast iron", "776.997", "776.045"),
    (5, "cast iron", "774.880", "773.930"),
)
# The British thermal unit at 59 °F and at 60 °F, and the foot pound-force, in joules (NIST SP 811,
# Appendix B.8, pp. 45 and 49): the heat to warm a pound of water by 1 °F, in foot-pounds.
BTU_59F, BTU_60F, FOOT_POUND = "1054.80", "1054.68", "1.355818"


def joule_modern():
    """The modern equivalent at 59 °F and 60 °F, in foot-pounds, from SP 811's factors."""
    return [decimal(btu, DIMENSIONLESS) / decimal(FOOT_POUND, DIMENSIONLESS) for btu in (BTU_59F, BTU_60F)]


def joule():
    """Joule's five series, reduced to a vacuum, beside the modern figure for water at the
    temperatures he worked at."""
    modern = joule_modern()
    frame = Frame(70, 26, 430, 200, (0.4, 5.6), (768, 782))
    body = [frame.axes([(k, str(k)) for k in range(1, 6)], ticks(768, 782, 2), "series of experiments", "ft lb per lb °F")]
    low, high = min(m.value for m in modern), max(m.value for m in modern)
    body.append(shade(frame, 0.4, 5.6, low - 0.05, high + 0.05, "truth", 0.35))
    body.append(line(frame, [(0.4, modern[0].value), (5.6, modern[0].value)], "truth", 1.4))
    body.append(text(frame.x(5.55), frame.y(modern[0].value) - 6, f"modern, water at 59–60 °F: {number(modern[0].value, 5)}", "end", "truth", 10))
    body.append(dots(frame, [(n, float(v)) for n, _, _, v in JOULE_TABLE_IX], "range", 4.0))
    body.append(dots(frame, [(n, float(a)) for n, _, a, _ in JOULE_TABLE_IX], "range", 3.0, hollow=True))
    for n, material, _, vacuo in JOULE_TABLE_IX:
        body.append(text(frame.x(n), frame.y(float(vacuo)) + 18, material, "middle", "ink-2", 9.5))
        body.append(text(frame.x(n), frame.y(float(vacuo)) + 30, vacuo, "middle", "ink-2", 9.5))
    body.append(key(84, 284, [("range", "Joule, reduced to a vacuum", "dot"), ("truth", "NIST SP 811: Btu (59 °F) / ft lbf")], step=15))
    return svg(540, 320, "Joule's mechanical equivalent of heat, 1850, beside the modern figure", "".join(body))


# --- Chapters 5 and 6 of the rewrite, "Falling" and "Space and projectiles" (tools/book_figures/part1_fall.py) ---

from book_figures.part1_fall import *  # noqa: E402,F401,F403
