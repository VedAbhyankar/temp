"""Tier 3's figures, each drawn from numbers the engine works out as the lesson is built:
runs of the tier's presets, read through simulation.readings with their ranges.

Derivations: docs/notes/tier_notes/tier3.md.
"""

import functools

from mathematics.core.quantity import METRE, METRE_PER_SECOND, Quantity
from mathematics.geometry.vector import Vector

from book_figures._draw import (
    SERIES,
    Frame,
    band,
    bar,
    clipped,
    dots,
    label,
    legend,
    line,
    nice,
    number,
    segment,
    shade,
    svg,
    ticks,
)

AMBER = "#b06d00"


@functools.cache
def _run(key):
    """A preset's scene, run to its stop, once per build."""
    from simulation.presets import find_preset, load

    scene = load(find_preset(key))
    scene.run()
    return scene


def _named(scene):
    return {body.name: body for body in scene.objects()}


def _along(trace, role, axis, index):
    """One recorded component as a quantity with its range: the engine's own number."""
    unit = METRE if role == "x" else METRE_PER_SECOND
    return Quantity(trace.column(role, axis)[index], unit, trace.radii(role, axis)[index])


def _every(trace, seconds):
    """The indices of the recorded steps every `seconds`, the first and last kept."""
    times = trace.time
    picked, next_time = [], 0.0
    for i, t in enumerate(times):
        if t >= next_time - 1e-9:
            picked.append(i)
            next_time += seconds
    if picked[-1] != len(times) - 1:
        picked.append(len(times) - 1)
    return picked


# --- the speed counts twice --------------------------------------------------------------------


def speed_counts_twice():
    """CRASH_AS_A_FALL run to the second landing: each car's v² against the height it has
    fallen, every 0.1 s until it reaches the ground, beside the line v² = 2 g h with the
    pull at the ground, g = G M / R², read from the scene's field."""
    scene = _run("CRASH_AS_A_FALL")
    named = _named(scene)
    g = -scene.field_at(Vector.zero(2, METRE))[1]
    frame = Frame(76, 26, 560, 250, (0, 165), (0, 3300))
    parts = [frame.axes(ticks(0, 160, 20, " m"), ticks(0, 3200, 800), "height fallen",
                        "v², m²/s²")]  # fmt: skip
    marks = []
    inks = (SERIES[0], SERIES[2])
    ends = []
    for k, name in enumerate(("Car at 100 km/h", "Car at 200 km/h")):
        trace = scene.trace(named[name].id)
        start = _along(trace, "x", 1, 0)
        points = []
        for i in _every(trace, 0.1):
            height = _along(trace, "x", 1, i)
            if height.value < 0.0:
                break
            v = _along(trace, "v", 1, i)
            points.append(((start - height).value, (v * v).value))
        if k == 0:
            marks.append(dots(frame, points, inks[k], 4.2, hollow=True))
        else:
            marks.append(dots(frame, points, inks[k], 2.2))
        ends.append((start.value, points[-1][1]))
    marks.append(line(frame, [(0, 0), (165, 2 * g.value * 165)], "truth", 1.4, "6 4"))
    parts.append(clipped(frame, "speed-twice", "".join(marks)))
    for k, (fallen, squared) in enumerate(ends):
        words = ("39.29 m: 100 km/h", "157.15 m: 200 km/h")[k]
        parts.append(label(frame.x(fallen) - 6, frame.y(squared) - 10, words, "end",
                           ink=inks[k], size=11, weight=600))  # fmt: skip
        parts.append(segment(frame.x(fallen), frame.y(0), frame.x(fallen), frame.y(squared),
                             inks[k], 1.0, "3 3"))  # fmt: skip
    parts.append(legend(frame.x(4), frame.y(3050), [
        (inks[0], "car dropped from 39.29 m, rings"),
        (inks[1], "car dropped from 157.15 m, dots"),
        ("truth", f"v² = 2 g h, g = {nice(g.value, 7)} m/s²"),
    ]))  # fmt: skip
    return svg(680, 320, "The square of the speed against the height fallen, for two cars",
               "".join(parts))  # fmt: skip


# --- work seen from a train --------------------------------------------------------------------


def work_in_two_frames():
    """WORK_SEEN_FROM_A_TRAIN run to 1 s. Left: each ball's kinetic energy against time.
    Right: each body's work account at 1 s, the hand's work with its range beside the
    kinetic energy gained."""
    from simulation.observables import readings

    scene = _run("WORK_SEEN_FROM_A_TRAIN")
    named = _named(scene)
    left = Frame(70, 30, 270, 240, (0, 1), (0, 1700))
    parts = [left.axes(ticks(0, 1, 0.25, " s"), ticks(0, 1600, 400), "time",
                       "kinetic energy, J")]  # fmt: skip
    marks = [shade(left, 0, 0.2, 0, 1700, AMBER, 0.08)]
    for k, (name, dash) in enumerate((("Ball thrown on the platform", None),
                                      ("Ball thrown on the train", "6 4"))):  # fmt: skip
        body = named[name]
        trace = scene.trace(body.id)
        points = []
        for i in _every(trace, 0.02):
            v = _along(trace, "v", 0, i)
            points.append((trace.time[i], (body.mass * v * v * 0.5).value))
        marks.append(line(left, points, "range", 2.2, dash))
    parts.append(clipped(left, "frames-left", "".join(marks)))
    parts.append(label(left.x(0.1), left.y(60) - 14, "the push", "middle", ink=AMBER, size=10))
    parts.append(label(left.x(0.97), left.y(1600) + 16, "train's ball: 900 → 1600 J", "end",
                       ink="range", size=10))  # fmt: skip
    parts.append(label(left.x(0.97), left.y(100) - 8, "platform's ball: 0 → 100 J", "end",
                       ink="range", size=10))  # fmt: skip

    right = Frame(440, 30, 240, 240, (0.4, 3.6), (-850, 850))
    rows = (("platform", "Ball thrown on the platform"),
            ("on train", "Ball thrown on the train"), ("train", "Train"))  # fmt: skip
    parts.append(right.axes([(k + 1, words) for k, (words, _) in enumerate(rows)],
                            ticks(-800, 800, 400), "the ball or the train",
                            "work and kinetic energy gained, J"))  # fmt: skip
    parts.append(segment(right.x(0.4), right.y(0), right.x(3.6), right.y(0), "ink-3", 1.0))
    for k, (_, name) in enumerate(rows, start=1):
        account = readings.work_done(scene, named[name].id)
        work, gained = account["total"], account["kinetic_change"]
        low, high = work["value"] - work["radius"], work["value"] + work["radius"]
        parts.append(bar(right, k - 0.08, low, high, "range", 1.6, 5))
        parts.append(dots(right, [(k - 0.08, work["value"])], "range", 3.6))
        parts.append(dots(right, [(k + 0.08, gained["value"])], "truth", 6.0, hollow=True))
        above = work["value"] >= 0
        parts.append(label(right.x(k), right.y(work["value"]) + (-12 if above else 22),
                           number(gained["value"], 6) + " J", "middle", ink="ink", size=10,
                           weight=600))  # fmt: skip
    parts.append(legend(right.x(0.5), right.y(-250), [("range", "work done, its range"),
                                                     ("truth", "kinetic energy gained")]))  # fmt: skip
    return svg(700, 330, "The same push does 100 J on a ball at rest and 700 J on a ball on a train",
               "".join(parts))  # fmt: skip


# --- the pull switched on ----------------------------------------------------------------------


def pull_switched_on():
    """PULL_SWITCHED_ON_MID_FLIGHT run to its landing. Left: the ball's speed against its
    height every 0.05 s, the climb before the switch dashed. Right: the mechanical energy
    counted by the law in force at the end (readings.energy_history), with its range."""
    from simulation.observables import readings

    scene = _run("PULL_SWITCHED_ON_MID_FLIGHT")
    [ball] = scene.objects()
    trace = scene.trace(ball.id)
    left = Frame(64, 30, 270, 240, (0, 17), (0, 19))
    parts = [left.axes(ticks(0, 16, 4, " m"), ticks(0, 18, 3), "height",
                       "speed, m/s")]  # fmt: skip
    before, rising, falling = [], [], []
    for i in _every(trace, 0.05):
        height = _along(trace, "x", 1, i).value
        v = _along(trace, "v", 1, i).value
        if height < 0.0:
            continue
        point = (height, abs(v))
        if trace.time[i] <= 1.0 + 1e-9:
            before.append(point)
        elif v > 0.0:
            rising.append(point)
        else:
            falling.append(point)
    marks = [line(left, before, "ink-2", 2.2, "6 4"),
             line(left, [before[-1]] + rising, "range", 2.2),
             line(left, rising[-1:] + falling, "range", 2.2)]  # fmt: skip
    marks.append(dots(left, before, "ink-2", 2.0))
    marks.append(dots(left, rising + falling, "range", 2.0))
    parts.append(clipped(left, "switch-left", "".join(marks)))
    landed = scene.occurrences()[-1].calculator_states[ball.id][1][1]
    parts.append(label(left.x(0.4), left.y(10) - 8, "up, no pull: 10 m/s", ink="ink-2", size=10))
    parts.append(label(left.x(0.6), left.y(18.2), f"down: {nice(-landed.value, 6)} m/s at 0 m",
                       ink="range", size=10, weight=600))  # fmt: skip
    parts.append(label(left.x(10.6), left.y(12.6), "the pull on,", ink=AMBER, size=10))
    parts.append(label(left.x(10.6), left.y(12.6) + 13, "10 m up", ink=AMBER, size=10))

    history = readings.energy_history(scene, ball.id)
    right = Frame(420, 30, 250, 240, (0, 4), (0, 170))
    parts.append(right.axes(ticks(0, 4, 1, " s"), ticks(0, 160, 40), "time",
                            "mechanical energy by today's law, J"))  # fmt: skip
    rows = history[::25] + history[-1:]
    times = [row["time"] for row in rows]
    values = [row["mechanical"]["value"] for row in rows]
    lows = [row["mechanical"]["value"] - row["mechanical"]["radius"] for row in rows]
    highs = [row["mechanical"]["value"] + row["mechanical"]["radius"] for row in rows]
    marks = [shade(right, 0, 1, 0, 170, AMBER, 0.08),
             band(right, times, lows, highs, "range", 0.2),
             line(right, list(zip(times, values)), "range", 2.2)]  # fmt: skip
    parts.append(clipped(right, "switch-right", "".join(marks)))
    parts.append(label(right.x(0.5), right.y(160), "no pull", "middle", ink=AMBER, size=10))
    after = min(history, key=lambda row: abs(row["time"] - 1.0))["mechanical"]["value"]
    parts.append(label(right.x(3.9), right.y(values[-1]) - 10, f"{nice(after, 6)} J from 1 s",
                       "end", ink="range", size=10, weight=600))  # fmt: skip
    parts.append(label(right.x(0.08), right.y(50) + 16, "50 J", ink="range", size=10))
    return svg(700, 320, "A ball thrown up while the pull is off returns faster than it was thrown",
               "".join(parts))  # fmt: skip


# --- Euler's energy drift ----------------------------------------------------------------------


def energy_drift():
    """EULER_ENERGY_DRIFT run to 10 s at dt = 0.1 s: the ball's mechanical energy less its
    start, with its range, beside ½ m g² t dt, g the field the scene's ball feels."""
    from simulation.observables import readings

    scene = _run("EULER_ENERGY_DRIFT")
    [ball] = scene.objects()
    history = readings.energy_history(scene, ball.id)
    start = history[0]["mechanical"]["value"]
    g = scene.weight(ball.id).magnitude() / ball.mass
    dt = scene.step_size
    times = [row["time"] for row in history]
    drift = [row["mechanical"]["value"] - start for row in history]
    lows = [d - row["mechanical"]["radius"] for d, row in zip(drift, history)]
    highs = [d + row["mechanical"]["radius"] for d, row in zip(drift, history)]
    expected = [(ball.mass * g * g * dt * 0.5).value * t for t in times]
    frame = Frame(70, 26, 560, 240, (0, 10), (-55, 105))
    parts = [frame.axes(ticks(0, 10, 2, " s"), ticks(-40, 100, 20), "time",
                        "mechanical energy less its start, J")]  # fmt: skip
    marks = [segment(frame.x(0), frame.y(0), frame.x(10), frame.y(0), "ink-3", 1.0, "3 3"),
             band(frame, times, lows, highs, "range", 0.18),
             line(frame, list(zip(times, drift)), "range", 3.0),
             line(frame, list(zip(times, expected)), "truth", 1.6, "5 4")]  # fmt: skip
    parts.append(clipped(frame, "drift", "".join(marks)))
    parts.append(label(frame.x(9.9), frame.y(drift[-1]) - 10, f"{nice(drift[-1], 4)} J at 10 s",
                       "end", ink="range", size=11, weight=600))  # fmt: skip
    parts.append(legend(frame.x(0.3), frame.y(92), [
        ("range", "the run, its range shaded"),
        ("truth", "½ m g² t dt"),
    ]))  # fmt: skip
    parts.append(label(frame.x(0.3), frame.y(-30), "the start, which every range holds",
                       ink="ink-2", size=10))  # fmt: skip
    return svg(680, 310, "Forward Euler's energy drift for a falling ball", "".join(parts))


# --- Joule's paddle-wheel: the energy's path -----------------------------------------------------


def joule_paddle():
    """JOULES_PADDLE run to the floor: the weights' potential and kinetic energy, the heat the
    paddles' drag has made, the start less the mechanical energy (A9.18), and on the right the
    water's rise, that heat over the bath's capacity (A3.13), at 60 moments of the 26 s fall."""
    from simulation.observables import readings

    scene = _run("JOULES_PADDLE")
    history = readings.system_history(scene, nominal=True, most=60)
    start = history[0]["mechanical"]["value"]
    capacity = scene.heat_bath().value
    rows = history
    times = [row["time"] for row in rows]
    potential = [row["potential"]["value"] - history[-1]["potential"]["value"] for row in rows]
    heat = [start - row["mechanical"]["value"] for row in rows]
    kinetic = [row["kinetic"]["value"] for row in rows]
    frame = Frame(70, 26, 520, 240, (0, 27), (0, 450))
    parts = [frame.axes(ticks(0, 27, 5, " s"), ticks(0, 450, 100), "time",
                        "energy of one fall, J")]  # fmt: skip
    marks = [line(frame, list(zip(times, potential)), "truth", 2.2),
             line(frame, list(zip(times, heat)), "range", 2.8),
             line(frame, list(zip(times, kinetic)), AMBER, 1.6, "5 4")]  # fmt: skip
    parts.append(clipped(frame, "joule", "".join(marks)))
    for joules in (0, 100, 200, 300, 400):  # the right-hand scale: the water's rise, mK
        parts.append(label(frame.x(27) + 8, frame.y(joules) + 4,
                           f"{nice(joules / capacity * 1000, 3)} mK", ink="range", size=10))  # fmt: skip
    parts.append(label(frame.x(27) + 8, frame.y(450) - 8, "water's rise", ink="range", size=10))
    end = heat[-1]
    parts.append(label(frame.x(26.5), frame.y(end) - 10,
                       f"{nice(end, 6)} J, {nice(end / capacity * 1000, 4)} mK", "end",
                       ink="range", size=11, weight=600))  # fmt: skip
    parts.append(legend(frame.x(6.5), frame.y(80), [
        ("truth", "potential energy above the floor"),
        ("range", "heat in the water, start less mechanical"),
        (AMBER, "kinetic energy, 0.0495 J"),
    ]))  # fmt: skip
    return svg(680, 310, "Joule's paddle-wheel: one fall's energy goes to the water",
               "".join(parts))  # fmt: skip
