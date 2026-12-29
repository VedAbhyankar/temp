"""Tier 4's figures, each drawn from numbers the engine works out as the lesson is built:
runs of the tier's presets, read through simulation.readings with their ranges.

Derivations: docs/notes/tier_notes/tier4.md.
"""

import functools

from mathematics.core.quantity import METRE, Quantity

from book_figures._draw import (
    SERIES,
    Frame,
    clipped,
    dots,
    label,
    legend,
    line,
    segment,
    shade,
    svg,
    ticks,
)


@functools.cache
def _run(key):
    """A preset's scene, run to its stop, once per build."""
    from simulation.presets import find_preset, load

    scene = load(find_preset(key))
    scene.run()
    return scene


def _named(scene):
    return {body.name: body for body in scene.objects()}


def _place(trace, axis, index):
    """One recorded coordinate as a quantity with its range: the engine's own number."""
    return Quantity(trace.column("x", axis)[index], METRE, trace.radii("x", axis)[index])


# --- the centre of mass falls as a stone -------------------------------------------------------


def centre_of_mass_falls():
    """MUNCHHAUSEN run to 0.6 s: the heights of the horse, the Baron and the stone against
    time, every 0.02 s, and the centre of mass of horse and Baron worked from the engine's
    places with their ranges, lying on the stone's curve."""
    scene = _run("MUNCHHAUSEN")
    named = _named(scene)
    frame = Frame(70, 24, 560, 260, (0, 0.6), (-8.5, 3.5))
    parts = [frame.axes(ticks(0, 0.6, 0.1, " s"), ticks(-8, 3, 1, " m"), "time", "height, m")]
    marks = [shade(frame, 0, 0.2, -8.5, 3.5, SERIES[3], 0.08)]
    horse, baron, stone = (named[name] for name in ("Horse", "Baron", "Stone"))
    traces = {body.name: scene.trace(body.id) for body in (horse, baron, stone)}
    times = traces["Horse"].time
    every = list(range(0, len(times), 20))  # every 0.02 s at steps of 1 ms
    for k, (name, dash) in enumerate((("Horse", None), ("Baron", None), ("Stone", "6 4"))):
        points = [(times[i], traces[name].column("x", 1)[i]) for i in every]
        marks.append(line(frame, points, SERIES[k], 2.0, dash))
    total = horse.mass + baron.mass
    centre = []
    for i in every:
        y = (horse.mass * _place(traces["Horse"], 1, i) + baron.mass * _place(traces["Baron"], 1, i))
        centre.append((times[i], (y / total).value))
    marks.append(dots(frame, centre, "range", 3.0, hollow=True))
    parts.append(clipped(frame, "centre", "".join(marks)))
    parts.append(label(frame.x(0.1), frame.y(3.3), "the heave", "middle", ink=SERIES[3], size=10))
    parts.append(legend(frame.x(0.33), frame.y(3.2), [
        (SERIES[0], "horse, 500 kg"),
        (SERIES[1], "Baron, 80 kg"),
        (SERIES[2], "stone, dashed"),
        ("range", "centre of mass of horse and Baron, rings"),
    ]))  # fmt: skip
    return svg(680, 330, "Heights of the horse, the Baron, the stone and the pair's centre of mass",
               "".join(parts))  # fmt: skip


# --- Newton's pendulums against Descartes's rules ----------------------------------------------


def newton_and_descartes():
    """NEWTONS_PENDULUM_COLLISIONS's evidence: each case's imbalance of the two changes of
    motion by Newton's rule and by Descartes's, beside the measurement 0 ± 0.018 with its
    3σ and 5σ bands."""
    from simulation.observables import readings
    from simulation.presets import find_preset, load

    preset = find_preset("NEWTONS_PENDULUM_COLLISIONS")
    rows = readings.evidence(load(preset), preset)
    sigma = rows[0]["sigma"]["value"]
    frame = Frame(130, 24, 400, 230, (-1.8, 1.3), (0, 6))
    parts = [frame.axes(ticks(-1.5, 1.0, 0.5), [], "(Δp_A + Δp_B) / p_A", "")]
    marks = [
        shade(frame, -5 * sigma, 5 * sigma, 0, 6, "truth", 0.08),
        shade(frame, -3 * sigma, 3 * sigma, 0, 6, "truth", 0.16),
    ]
    for k, row in enumerate(rows):
        y = 5.5 - k
        value = row["prediction"]["value"]
        ink = SERIES[0] if row["theory"].startswith("Newton") else SERIES[1]
        marks.append(dots(frame, [(value, y)], ink, 4.0))
        words = row["theory"].split(":")[0]
        far = row["separation"]
        verdict = f"{row['verdict']}, {far:.1f}σ" if far else row["verdict"]
        parts.append(label(frame.x(-1.8) - 8, frame.y(y) + 4, words, "end", ink=ink, size=11))
        parts.append(label(frame.x(1.3) + 12, frame.y(y) + 4, verdict, "start", ink=ink, size=10))
    parts.append(clipped(frame, "rules", "".join(marks)))
    parts.append(segment(frame.x(0), frame.y(0), frame.x(0), frame.y(6), "truth", 1.0, "3 3"))
    parts.append(legend(frame.x(-1.8), frame.y(0) + 52, [
        ("truth", f"Newton's pendulums: 0 ± {sigma:.3f}, 3σ and 5σ shaded"),
        (SERIES[0], "Newton's rule"),
        (SERIES[1], "Descartes's rules"),
    ]))  # fmt: skip
    return svg(680, 350, "Newton's and Descartes's rules beside Newton's pendulums",
               "".join(parts))  # fmt: skip


# --- two balls in, two balls out ---------------------------------------------------------------


def two_in_two_out():
    """CRADLE_TWO_IN_TWO_OUT run to 0.3 s: each ball's place along the row against time,
    every 2 ms: two come in, the velocities are handed down the row, two leave."""
    scene = _run("CRADLE_TWO_IN_TWO_OUT")
    frame = Frame(70, 24, 560, 250, (0, 0.3), (-0.15, 0.3))
    parts = [frame.axes(ticks(0, 0.3, 0.05, " s"), ticks(-0.1, 0.3, 0.1, " m"), "time",
                        "place along the row, m")]  # fmt: skip
    marks = []
    for k, body in enumerate(scene.objects()):
        trace = scene.trace(body.id)
        picked = list(range(0, len(trace.time), 20))  # every 2 ms at steps of 0.1 ms
        points = [(trace.time[i], trace.column("x", 0)[i]) for i in picked]
        marks.append(line(frame, points, SERIES[k], 2.0))
    parts.append(clipped(frame, "cradle", "".join(marks)))
    parts.append(legend(frame.x(0.005), frame.y(0.29), [
        (SERIES[k], f"ball {k + 1}") for k in range(5)
    ]))  # fmt: skip
    return svg(680, 320, "Five balls of a cradle: two come in, two leave", "".join(parts))
