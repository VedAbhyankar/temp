"""Chapter 0's figures, each drawn from numbers the engine works out as the chapter is
built: Tier 0's calculator (closed_form), its particle stepped by forward Euler, and
the scene's runs of the chapter's presets, with their ranges.

Derivations: docs/notes/tier_notes/tier0.md.
"""

from physics.kinematics import line_closed_form as closed_form
from physics.kinematics.line_particle import Particle1D
from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)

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
    polygon,
    segment,
    shade,
    superscript,
    svg,
    ticks,
)

ZERO_X, ZERO_V, ZERO_A = 0.0 * METRE, 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND_SQUARED


def _run(key, step=None):
    """A preset's scene, run to its stop; at another step size if `step` is given."""
    from simulation.presets import find_preset, load

    scene = load(find_preset(key))
    if step is not None:
        scene.set_step_size(decimal(step, SECOND))
    scene.run()
    return scene


def _one_step_on(scene, object_id):
    """A body's trace with one step more than the scene took: the boundary the scene's
    copy ran ahead to, where the event's window closes (A0.28)."""
    ahead = scene.copy()
    ahead.step()
    return ahead.trace(object_id)


# --- Zeno's race ----------------------------------------------------------------------------------


def zeno_race():
    """Achilles at 10 m/s and the tortoise at 1 m/s with 100 m of start. Left: their
    places against time near the meeting, and Zeno's steps between them, each step's
    moment the calculator's (times_at_position) and each place the tortoise's then
    (position_at). Right: the time Zeno's steps leave before the meeting, 100/9 s less
    their sum, step by step, with its range: it falls tenfold a step until binary64 can
    no longer tell it from zero, and the range then reaches zero."""
    fast, slow = decimal("10", METRE_PER_SECOND), decimal("1", METRE_PER_SECOND)
    start = decimal("100", METRE)
    steps, place = [], start
    for _ in range(6):
        (moment,) = closed_form.times_at_position(ZERO_X, fast, ZERO_A, place)
        ahead = closed_form.position_at(start, slow, ZERO_A, moment)
        steps.append((moment, place, ahead))
        place = ahead
    (meeting,) = closed_form.meeting_times(ZERO_X, fast, ZERO_A, start, slow, ZERO_A)
    where = closed_form.position_at(ZERO_X, fast, ZERO_A, meeting)

    left = Frame(58, 24, 300, 250, (9.0, 11.6), (94, 116))
    parts = [
        left.axes(ticks(9, 11.5, 0.5, " s"), ticks(95, 115, 5), "time", "place along the track, m")
    ]
    marks = [line(left, [(9.0, 90.0), (11.6, 116.0)], "range", 2.2),
             line(left, [(9.0, 109.0), (11.6, 111.6)], "#17734a", 2.2)]  # fmt: skip
    previous = None
    for moment, reached, ahead in steps:
        t, x, x_next = moment.value, reached.value, ahead.value
        if previous:
            marks.append(line(left, [previous, (t, x)], "truth", 1.5, "3 2"))
        marks.append(line(left, [(t, x), (t, x_next)], "truth", 1.5, "3 2"))
        marks.append(dots(left, [(t, x)], "truth", 3.0))
        previous = (t, x_next)
    parts.append(clipped(left, "zeno-left", "".join(marks)))
    for k, (moment, reached, _) in enumerate(steps[:2]):
        parts.append(label(left.x(moment.value) + 6, left.y(reached.value) + 4,
                           f"step {k + 1}: {nice(moment.value, 5)} s, {nice(reached.value, 5)} m",
                           ink="truth", size=10))  # fmt: skip
    parts.append(dots(left, [(meeting.value, where.value)], "ink", 4.5, hollow=True))
    parts.append(label(left.x(meeting.value) - 8, left.y(where.value) - 10,
                       f"they meet: {nice(meeting.value, 7)} s, {nice(where.value, 7)} m", "end",
                       ink="ink", size=10))  # fmt: skip
    parts.append(legend(left.x(10.55), left.y(98.2), [("range", "Achilles, 10 m/s"),
                                                    ("#17734a", "tortoise, 1 m/s"),
                                                    ("truth", "Zeno's steps")]))  # fmt: skip

    # the time left after n steps, 100/9 s less the sum of n steps, each a tenth of the last
    limit = decimal("100", SECOND) / 9.0
    term, total, rows = decimal("10", SECOND), decimal("10", SECOND), []
    for n in range(1, 19):
        rows.append((n, limit - total))
        term = term / 10.0
        total = total + term
    right = Frame(430, 24, 250, 250, (0.5, 18.5), (1e-17, 10.0), ylog=True)
    decades = [(10.0**k, f"10{superscript(k)}") for k in range(-17, 2, 3)]
    parts.append(right.axes([(n, str(n)) for n in (1, 4, 7, 10, 13, 16)], decades,
                            "steps summed, n", "time left after n steps, s"))  # fmt: skip
    exact = [(n, (10.0 / 9.0) * 10.0 ** (1 - n)) for n in range(1, 19)]
    parts.append(line(right, exact, "truth", 1.2, "4 3"))
    reached = None
    for n, left_over in rows:
        low, high = left_over.lower, left_over.upper
        if low > 0:
            parts.append(bar(right, n, low, high, "range", 1.4, 2.5))
            parts.append(dots(right, [(n, left_over.value)], "range", 2.6))
        else:
            reached = reached or n
            parts.append(bar(right, n, 1e-17, max(high, 1e-17), "#b06d00", 1.6, 2.5))
    parts.append(label(right.x(reached) - 6, right.y(2e-17),
                       f"from n = {reached}, the range holds 0", "end", ink="#b06d00", size=10))  # fmt: skip
    parts.append(
        label(right.x(5.2), right.y(1e-1), "(10/9) × 10¹⁻ⁿ s exactly", ink="truth", size=10)
    )
    return svg(700, 310, "Zeno's race in space and time, and the time his steps leave",
               "".join(parts))  # fmt: skip


# --- Galileo's odd numbers ------------------------------------------------------------------------


def odd_numbers():
    """A ball falling from rest at 9.8 m/s². Left: its speed against time, a straight
    line, the area under it cut into triangles of ½ × 1 s × 9.8 m/s = 4.9 m; the
    k-th second holds 2k − 1 of them. Right: the ball's place at each whole second
    (position_at), the distances of successive seconds 4.9, 14.7, 24.5, 34.3 m with
    their ranges, as 1 : 3 : 5 : 7."""
    g = decimal("9.8", METRE_PER_SECOND_SQUARED)
    seconds = [decimal(str(k), SECOND) for k in range(5)]
    fallen = [closed_form.position_at(ZERO_X, ZERO_V, g, t) for t in seconds]
    each = [fallen[k] - fallen[k - 1] for k in range(1, 5)]
    unit = each[0]

    left = Frame(64, 24, 300, 250, (0, 4), (0, 46))
    parts = [left.axes(ticks(0, 4, 1, " s"), ticks(0, 40, 10), "time", "speed, m/s")]
    tones = ("#dbe6f6", "#f6dce7")
    for k in range(1, 5):  # second k: k − 1 squares of two triangles, and one triangle on top
        t0, t1 = k - 1, k
        for level in range(k):
            v0, v1 = 9.8 * level, 9.8 * (level + 1)
            px = [(left.x(a), left.y(b)) for a, b in ((t0, v0), (t1, v0), (t1, v1), (t0, v1))]
            parts.append(polygon([px[0], px[1], px[2]], tones[0], 1.0, "#9fb3c8", 0.8))
            if level < k - 1:
                parts.append(polygon([px[0], px[2], px[3]], tones[1], 1.0, "#9fb3c8", 0.8))
        parts.append(label(left.x(k - 0.5), left.y(9.8 * k) - 8, f"{2 * k - 1}", "middle",
                           ink="ink", size=13, weight=600))  # fmt: skip
    parts.append(line(left, [(0, 0), (4, 39.2)], "truth", 2.2))
    parts.append(label(left.x(0.12), left.y(43), "v = g t; each triangle ½ × 1 s × 9.8 m/s = 4.9 m",
                       ink="truth", size=10))  # fmt: skip

    right = Frame(500, 24, 100, 250, (0, 1), (80, 0))
    parts.append(segment(right.x(0.2), right.y(0), right.x(0.2), right.y(80), "ink-3", 1.0))
    for k, depth in enumerate(fallen):
        y = right.y(depth.value)
        parts.append(
            f'<circle cx="{right.x(0.2):.1f}" cy="{y:.1f}" r="6" style="fill:var(--range)"/>'
        )
        parts.append(
            label(right.x(0.2) - 12, y + 4, f"{k} s, {nice(depth.value, 4)} m", "end", size=10)
        )
    for k, gap in enumerate(each, start=1):
        y0, y1 = right.y(fallen[k - 1].value), right.y(fallen[k].value)
        ratio = gap / unit
        parts.append(segment(right.x(0.45), y0 + 3, right.x(0.45), y1 - 3, "range", 1.2))
        parts.append(label(right.x(0.55), (y0 + y1) / 2 + 4,
                           f"{nice(gap.value, 4)} m = {nice(ratio.value, 6)} × 4.9 m", size=10,
                           ink="range"))  # fmt: skip
    worst = max(gap.radius for gap in each)
    parts.append(
        label(
            right.x(0.55), right.y(80) + 22, f"each to ± {number(worst, 2)} m", size=10, ink="range"
        )
    )
    return svg(720, 320, "Galileo's odd numbers: the area under v = g t, second by second",
               "".join(parts))  # fmt: skip


# --- the dropped ball, stepped ----------------------------------------------------------------------


def ball_drop_euler():
    """The dropped ball of HALVING_THE_STEP: 20 m up, under the Earth's surface pull, stepped every 0.1 s.
    Left: the calculator's parabola, x = 20 m − ½ g t², and forward Euler's place at
    every step, each with the range it declared, ½ g t dt wide at t. Right: the landing,
    enlarged: the range around each step, the proven window of the landing (shaded),
    and the calculator's moment, 2.0182 s, inside it."""
    scene = _run("HALVING_THE_STEP")
    ball = scene.objects()[0]
    trace = _one_step_on(scene, ball.id)
    times, places, radii = list(trace.time), list(trace.x), list(trace.x_radius)
    event = scene.occurrences()[0]
    g = scene.objects()[0].given_a  # the preset's own acceleration, the Earth's surface pull
    height = decimal("20", METRE)
    curve = []
    for k in range(0, 231):
        t = decimal(f"{k / 100:.2f}", SECOND)
        curve.append((t.value, closed_form.position_at(height, ZERO_V, g, t).value))
    lows = [x - r for x, r in zip(places, radii)]
    highs = [x + r for x, r in zip(places, radii)]
    window = (event.window.lower, event.window.upper)

    whole = Frame(56, 24, 280, 250, (0, 2.3), (-3, 21))
    parts = [whole.axes(ticks(0, 2.0, 0.5, " s"), ticks(0, 20, 5), "time", "height, m")]
    marks = [shade(whole, *window, -3, 21, "range", 0.1),
             segment(whole.x(0), whole.y(0), whole.x(2.3), whole.y(0), "ink-2", 1.2),
             band(whole, times, lows, highs, "range", 0.18),
             line(whole, curve, "truth", 2.0),
             dots(whole, list(zip(times, places)), "range", 2.2)]  # fmt: skip
    parts.append(clipped(whole, "drop-whole", "".join(marks)))
    parts.append(legend(whole.x(0.08), whole.y(7.5), [("truth", "the calculator"),
                                                     ("range", "Euler, every 0.1 s"),
                                                     ("#8fb0e3", "its declared range")]))  # fmt: skip

    zoom = Frame(420, 24, 260, 250, (1.75, 2.25), (-3.5, 6.5))
    parts.append(zoom.axes(ticks(1.8, 2.2, 0.1, " s", 1), ticks(-3, 6, 1), "time", "height, m"))
    near = [i for i, t in enumerate(times) if 1.75 <= t <= 2.25]
    marks = [shade(zoom, *window, -3.5, 6.5, "range", 0.1),
             segment(zoom.x(1.75), zoom.y(0), zoom.x(2.25), zoom.y(0), "ink-2", 1.2)]  # fmt: skip
    marks += [bar(zoom, times[i], lows[i], highs[i], "range", 1.6, 4) for i in near]
    marks.append(line(zoom, curve, "truth", 2.0))
    marks.append(dots(zoom, [(times[i], places[i]) for i in near], "range", 2.8))
    moment = event.calculator.value
    marks.append(
        segment(zoom.x(moment), zoom.y(-3.5), zoom.x(moment), zoom.y(6.5), "truth", 1.4, "4 3")
    )
    parts.append(clipped(zoom, "drop-zoom", "".join(marks)))
    parts.append(
        label(
            zoom.x(moment) - 4,
            zoom.y(-2.9),
            f"calculator: {nice(moment, 6)} s",
            anchor="end",
            ink="truth",
            size=10,
        )
    )
    parts.append(label(zoom.x(moment) + 4, zoom.y(5.1),
                       f"window {nice(window[0], 3)} to {nice(window[1], 3)} s", ink="range", size=10))  # fmt: skip
    first = near[0]
    parts.append(label(zoom.x(times[first]) + 8, zoom.y(places[first]) + 4,
                       f"± {radii[first]:.3f} m", ink="range", size=10))  # fmt: skip
    return svg(700, 310, "A dropped ball stepped every 0.1 s, beside the calculator's parabola",
               "".join(parts))  # fmt: skip


# --- forward Euler is first order --------------------------------------------------------------------


STEPS = ("0.5", "0.2", "0.1", "0.05", "0.02", "0.01", "0.005", "0.002", "0.001")


def euler_errors(acceleration="2", until=10):
    """[(dt, error, declared radius)] for a car from rest under `acceleration`, stepped by
    forward Euler (Particle1D.step) to `until` seconds: the simulated place less the
    calculator's, and the radius the steps declared."""
    a = decimal(acceleration, METRE_PER_SECOND_SQUARED)
    rows = []
    for step in STEPS:
        dt = decimal(step, SECOND)
        car = Particle1D(ZERO_X, ZERO_V, a)
        count = round(until / dt.value)
        for _ in range(count):
            car.step(dt)
        t = dt * float(count)
        error = car.x - closed_form.position_at(ZERO_X, ZERO_V, a, t)
        rows.append((dt.value, error, car.x.radius))
    return rows


def euler_first_order():
    """Forward Euler's error at 10 s for a car from rest at 2 m/s² (CAR_FROM_REST), at
    nine step sizes from 0.5 s to 1 ms, on logarithmic axes: every point on the line
    ½ a t dt = (10 m/s) × dt, of slope one. The ring round each point is the radius the
    steps declared, the same size: under a constant acceleration the bound is attained."""
    rows = euler_errors()
    frame = Frame(76, 20, 400, 250, (5e-4, 1.0), (5e-3, 10.0), xlog=True, ylog=True)
    xticks = [(v, f"{v:g} s") for v in (0.001, 0.01, 0.1, 1.0)]
    yticks = [(v, f"{v:g} m") for v in (0.01, 0.1, 1.0, 10.0)]
    parts = [
        frame.axes(xticks, yticks, "step size dt", "|Euler's place − the calculator's| at 10 s")
    ]
    marks = [line(frame, [(5e-4, 5e-3), (1.0, 10.0)], "truth", 1.6, "5 4")]
    for dt, error, radius in rows:
        marks.append(f'<circle cx="{frame.x(dt):.1f}" cy="{frame.y(radius):.1f}" r="6.5" '
                     f'style="fill:none;stroke:var(--range);stroke-width:1.2"/>')  # fmt: skip
        marks.append(dots(frame, [(dt, abs(error.value))], "range", 3.0))
    parts.append("".join(marks))
    for dt, error, _ in (rows[0], rows[3], rows[-1]):
        inside = "end" if dt > 0.01 else "start"
        shift, lift = (-10, -8) if inside == "end" else (10, 16)
        parts.append(label(frame.x(dt) + shift, frame.y(abs(error.value)) + lift,
                           f"dt = {dt:g} s: {number(error.value)} m", inside, ink="range",
                           size=10))  # fmt: skip
    parts.append(
        label(
            frame.x(0.03),
            frame.y(0.014),
            "½ a t dt = (10 m/s) × dt",
            ink="truth",
            size=12,
            serif=True,
        )
    )
    parts.append(
        legend(
            frame.x(0.0007), frame.y(4.0), [("range", "the error, dot; the declared radius, ring")]
        )
    )
    return svg(520, 310, "Forward Euler's error at 10 s against the step size", "".join(parts))


# --- the landing's window ---------------------------------------------------------------------------


def event_window():
    """The dropped ball stepped every 0.05 s, near the ground: its height's range at each
    step boundary. Surely above zero (its whole range above), straddling zero, surely
    below. The landing lies after the last boundary surely above and before the first
    surely below: that is the proven window, which holds the calculator's 2.0182 s."""
    scene = _run("HALVING_THE_STEP", step="0.05")
    ball = scene.objects()[0]
    trace = _one_step_on(scene, ball.id)
    event = scene.occurrences()[0]
    frame = Frame(64, 20, 470, 250, (1.825, 2.175), (-2.6, 3.4))
    parts = [frame.axes(ticks(1.85, 2.15, 0.05, " s", 2), ticks(-2, 3, 1), "time", "height, m")]
    g = scene.objects()[0].given_a  # the preset's own acceleration, the Earth's surface pull
    curve = []
    for k in range(180, 221):
        t = decimal(f"{k / 100:.2f}", SECOND)
        curve.append((t.value, closed_form.position_at(decimal("20", METRE), ZERO_V, g, t).value))
    marks = [shade(frame, event.window.lower, event.window.upper, -2.6, 3.4, "range", 0.1),
             segment(frame.x(1.825), frame.y(0), frame.x(2.175), frame.y(0), "ink-2", 1.3),
             line(frame, curve, "truth", 1.8)]  # fmt: skip
    for t, x, r in zip(trace.time, trace.x, trace.x_radius):
        side = "range" if x - r > 0 or x + r < 0 else "#b06d00"
        marks.append(bar(frame, t, x - r, x + r, side, 2.0, 5))
        marks.append(dots(frame, [(t, x)], side, 3.0))
    moment = event.calculator.value
    marks.append(
        segment(frame.x(moment), frame.y(-2.6), frame.x(moment), frame.y(2.6), "truth", 1.4, "4 3")
    )
    parts.append(clipped(frame, "event-window", "".join(marks)))
    lower, upper = event.window.lower, event.window.upper
    y = frame.y(3.05)
    parts.append(segment(frame.x(lower), y, frame.x(upper), y, "range", 1.6))
    parts.append(label((frame.x(lower) + frame.x(upper)) / 2, y - 6,
                       f"proven window: {nice(lower, 4)} to {nice(upper, 4)} s", "middle",
                       ink="range", size=10))  # fmt: skip
    parts.append(label(frame.x(moment) + 4, frame.y(-2.2), f"calculator: {nice(moment, 6)} s",
                       ink="truth", size=10))  # fmt: skip
    parts.append(legend(frame.x(1.835), frame.y(-1.3), [("range", "surely one side of 0"),
                                                      ("#b06d00", "range holds 0")]))  # fmt: skip
    return svg(560, 310, "The proven window of a landing, from the ranges at the step boundaries",
               "".join(parts))  # fmt: skip


# --- one chase on a moving deck and on the quay ------------------------------------------------------


def chase_two_frames():
    """CHASE_ON_A_MOVING_DECK: a cat from rest at 1 m/s² after a mouse at 2 m/s, on a deck
    moving at 5 m/s. Left, seen from the quay: the deck's lines of fixed place lean at
    5 m/s, the cat's path is x = 5t + ½t², the mouse's 7t. Right, seen from the deck,
    x′ = x − 5t worked by the engine for each place: ½t² and 2t, the quay chase exactly.
    Both meet at 4 s, at 28 m along the quay and 8 m along the deck."""
    u, one = decimal("5", METRE_PER_SECOND), decimal("1", METRE_PER_SECOND_SQUARED)
    mouse_v = decimal("7", METRE_PER_SECOND)
    times = [decimal(f"{k / 10:.1f}", SECOND) for k in range(0, 51)]
    cat = [closed_form.position_at(ZERO_X, u, one, t) for t in times]
    mouse = [closed_form.position_at(ZERO_X, mouse_v, ZERO_A, t) for t in times]
    mast = [closed_form.position_at(ZERO_X, u, ZERO_A, t) for t in times]
    found = closed_form.meeting_times(ZERO_X, u, one, ZERO_X, mouse_v, ZERO_A)
    (meeting,) = [m for m in found if m.value > 0]
    met = closed_form.position_at(ZERO_X, u, one, meeting)
    seconds = [t.value for t in times]

    quay = Frame(56, 24, 270, 250, (0, 5), (0, 40))
    parts = [quay.axes(ticks(0, 5, 1, " s"), ticks(0, 40, 10), "time", "place on the quay x, m")]
    marks = [
        line(quay, [(0, fixed), (5, fixed + 25)], "#c3ccd5", 0.9) for fixed in range(-20, 40, 4)
    ]
    marks.append(line(quay, list(zip(seconds, [x.value for x in mast])), "ink-3", 1.4, "5 3"))
    marks.append(line(quay, list(zip(seconds, [x.value for x in cat])), "range", 2.2))
    marks.append(line(quay, list(zip(seconds, [x.value for x in mouse])), "truth", 2.2))
    parts.append(clipped(quay, "chase-quay", "".join(marks)))
    parts.append(dots(quay, [(meeting.value, met.value)], "ink", 4.0, hollow=True))
    parts.append(label(quay.x(meeting.value) - 8, quay.y(met.value) - 8,
                       f"{nice(meeting.value, 6)} s, {nice(met.value, 6)} m", "end", ink="ink", size=10))  # fmt: skip
    parts.append(
        label(quay.x(0.15), quay.y(37), "seen from the quay", ink="ink", size=11, weight=600)
    )
    parts.append(label(quay.x(2.9), quay.y(6), "grey: the deck's", ink="ink-3", size=10))
    parts.append(label(quay.x(2.9), quay.y(6) + 12, "places, and its mast", ink="ink-3", size=10))

    deck = Frame(420, 24, 270, 250, (0, 5), (0, 40))
    parts.append(
        deck.axes(
            ticks(0, 5, 1, " s"), ticks(0, 40, 10), "time", "place on the deck x′ = x − 5t, m"
        )
    )
    cat_on_deck = [x - m for x, m in zip(cat, mast)]  # the engine's subtraction, place by place
    mouse_on_deck = [x - m for x, m in zip(mouse, mast)]
    parts.append(line(deck, list(zip(seconds, [x.value for x in cat_on_deck])), "range", 2.2))
    parts.append(line(deck, list(zip(seconds, [x.value for x in mouse_on_deck])), "truth", 2.2))
    met_on_deck = met - closed_form.position_at(ZERO_X, u, ZERO_A, meeting)
    parts.append(dots(deck, [(meeting.value, met_on_deck.value)], "ink", 4.0, hollow=True))
    parts.append(label(deck.x(meeting.value) - 6, deck.y(met_on_deck.value) - 10,
                       f"{nice(meeting.value, 6)} s, {nice(met_on_deck.value, 6)} m", "end", ink="ink", size=10))  # fmt: skip
    parts.append(
        label(deck.x(0.15), deck.y(37), "seen from the deck", ink="ink", size=11, weight=600)
    )
    parts.append(legend(deck.x(0.2), deck.y(31), [("range", "cat, from rest at 1 m/s²"),
                                                 ("truth", "mouse, 2 m/s on the deck")]))  # fmt: skip
    return svg(720, 310, "One chase seen from the quay and from the deck", "".join(parts))


# --- one meeting on three worlds --------------------------------------------------------------------


WORLDS = (
    ("Earth", "-9.82", SERIES[0]),
    ("Moon", "-1.62", SERIES[2]),
    ("Jupiter", "-24.79", SERIES[3]),
)


def three_worlds():
    """ONE_MEETING_ON_THREE_WORLDS: a ball dropped from 20 m and a ball thrown up at
    20 m/s, on the Earth, the Moon and Jupiter. Left: their heights, each world's pair
    in its colour, meeting at 1 s at three heights. Right: the dropped ball's height
    less the thrown one's, worked by the engine on each world: one straight line,
    20 m − (20 m/s) t, on all three, the pull dropping out."""
    height, speed = decimal("20", METRE), decimal("20", METRE_PER_SECOND)
    times = [decimal(f"{k / 50:.2f}", SECOND) for k in range(0, 81)]
    seconds = [t.value for t in times]
    left = Frame(56, 24, 270, 250, (0, 1.6), (-16, 32))
    parts = [left.axes(ticks(0, 1.6, 0.4, " s", 1), ticks(-10, 30, 10), "time", "height, m")]
    right = Frame(420, 24, 270, 250, (0, 1.6), (-12, 32))
    parts.append(
        right.axes(ticks(0, 1.6, 0.4, " s", 1), ticks(-10, 30, 10), "time", "dropped − thrown, m")
    )
    key, curves, gaps, notes = [], [], [], []
    for index, (world, pull, ink) in enumerate(WORLDS):
        g = decimal(pull, METRE_PER_SECOND_SQUARED)
        dropped = [closed_form.position_at(height, ZERO_V, g, t) for t in times]
        thrown = [closed_form.position_at(ZERO_X, speed, g, t) for t in times]
        curves.append(line(left, list(zip(seconds, [x.value for x in dropped])), ink, 2.0))
        curves.append(line(left, list(zip(seconds, [x.value for x in thrown])), ink, 2.0, "5 3"))
        (meeting,) = closed_form.meeting_times(height, ZERO_V, g, ZERO_X, speed, g)
        where = closed_form.position_at(height, ZERO_V, g, meeting)
        notes.append(dots(left, [(meeting.value, where.value)], ink, 3.8))
        notes.append(label(left.x(0.04), left.y(-3.5) + 13 * index,
                           f"{world}: met at {nice(meeting.value, 4)} s, {nice(where.value, 4)} m up",
                           ink=ink, size=10))  # fmt: skip
        gap = [d - t for d, t in zip(dropped, thrown)]
        gaps.append(line(right, list(zip(seconds, [x.value for x in gap])), ink, 6.0 - 2.0 * index))
        key.append((ink, f"{world}, {pull} m/s²"))
    parts.append(clipped(left, "worlds-left", "".join(curves)))
    parts.append("".join(notes))
    parts.append(clipped(right, "worlds-right", "".join(gaps)))
    parts.append(label(left.x(0.04), left.y(29.5), "solid: dropped from 20 m", size=10))
    parts.append(label(left.x(0.04), left.y(29.5) + 13, "dashed: thrown up at 20 m/s", size=10))
    parts.append(legend(right.x(0.72), right.y(28.5), key, 16))
    parts.append(
        label(
            right.x(0.08),
            right.y(-8),
            "all three: 20 m − (20 m/s) t",
            ink="ink",
            size=12,
            serif=True,
        )
    )
    return svg(720, 310, "A dropped and a thrown ball on three worlds, and the gap between them",
               "".join(parts))  # fmt: skip
