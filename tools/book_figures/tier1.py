"""Chapter 1's figures, each drawn from numbers the engine works out as the chapter is
built: Tier 1's vectors and calculator (closed_form), its particle stepped by forward
Euler axis by axis, and the scene's runs of the chapter's presets, with their ranges.

Derivations: docs/notes/tier_notes/tier1.md.
"""

import functools

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.special import angles
from physics.kinematics import vector_closed_form as closed_form
from physics.kinematics.vector_particle import Particle
from mathematics.geometry.vector import Vector2

from book_figures._draw import (
    SERIES,
    Frame,
    bar,
    clipped,
    dots,
    label,
    legend,
    line,
    nice,
    number,
    pointer,
    polygon,
    segment,
    shade,
    svg,
    ticks,
)

ORIGIN = Vector2(0.0 * METRE, 0.0 * METRE)
GREEN, AMBER, VIOLET = SERIES[2], SERIES[3], SERIES[4]


def metres(x, y):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def speeds(x, y):
    return Vector2(decimal(x, METRE_PER_SECOND), decimal(y, METRE_PER_SECOND))


def pull(g):
    """A level field of g m/s² downward, (0, −g)."""
    return Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal(f"-{g}", METRE_PER_SECOND_SQUARED))


def earth_pull():
    """The Earth's surface pull, G M / R² downward, (0, −g_R): the pull the presets stand on."""
    from simulation.mechanics.uniform_field import surface_pull

    return Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth"))


def seconds(text):
    return decimal(text, SECOND)


def launch(speed, degrees):
    """The velocity of a launch at `speed` m/s and `degrees` above the level, by the
    engine's polar (A1.8, A1.9)."""
    angle = angles.degrees(decimal(str(degrees), DIMENSIONLESS))
    return angles.polar(decimal(str(speed), METRE_PER_SECOND), angle)


def xy(vector):
    return vector[0].value, vector[1].value


def pair(vector, digits=4):
    """A flat vector's nominal components as a book prints them: (−3, 4)."""
    return f"({number(vector[0].value, digits)}, {number(vector[1].value, digits)})"


@functools.lru_cache(maxsize=None)
def _run(key, step=None):
    """A preset's scene run to its stop; at another step size if `step` is given."""
    from simulation.presets import find_preset, load

    scene = load(find_preset(key))
    if step is not None:
        scene.set_step_size(seconds(step))
    scene.run()
    return scene


def _bodies(scene):
    """{name: id} for the scene's bodies."""
    return {body.name: body.id for body in scene.objects()}


def _path(trace, every=1):
    """The (x, y) samples of a body's trace, every `every`-th one and the last."""
    xs, ys = trace.column("x", 0), trace.column("x", 1)
    picked = list(range(0, len(xs), every))
    if picked[-1] != len(xs) - 1:
        picked.append(len(xs) - 1)
    return [(xs[i], ys[i]) for i in picked]


def _sample(trace, index):
    """A body's recorded position at one sample, as a vector with its ranges."""
    return Vector2(
        Quantity(trace.column("x", 0)[index], METRE, trace.radii("x", 0)[index]),
        Quantity(trace.column("x", 1)[index], METRE, trace.radii("x", 1)[index]),
    )


def _plane(left, top, width, xs, ys):
    """A frame with one scale on both axes, so that a circle stays a circle."""
    height = width * (ys[1] - ys[0]) / (xs[1] - xs[0])
    return Frame(left, top, width, height, xs, ys)


def _arrow(frame, start, end, ink, width=2.2, head=8.0):
    (x0, y0), (x1, y1) = start, end
    return pointer(frame.x(x0), frame.y(y0), frame.x(x1) - frame.x(x0), frame.y(y1) - frame.y(y0),
                   ink, width, head)  # fmt: skip


def _ball(frame, x, y, ink, radius=5.0, hollow=False):
    fill = "var(--paper)" if hollow else ink
    return (f'<circle cx="{frame.x(x):.1f}" cy="{frame.y(y):.1f}" r="{radius}" '
            f'style="fill:{fill};stroke:{ink};stroke-width:1.4"/>')  # fmt: skip


# --- vectors add tip to tail, and velocity is a limit of chords ------------------------------------


def vector_sum():
    """Left: a = (3, 0) m and b = (0, 4) m added both ways round, tip to tail, by the
    engine's Vector: one sum, (3, 4) m, and its length √(3² + 4²) = 5 m. Right: the
    45° ball's position from the calculator, and the chords from its place at 0.5 s,
    (x(0.5 s + Δt) − x(0.5 s))/Δt worked as vectors, closing on the velocity at 0.5 s."""
    a, b = metres("3", "0"), metres("0", "4")
    total, other = a + b, b + a
    length = total.magnitude()

    left = _plane(40, 24, 236, (-0.6, 6.4), (-0.6, 4.8))
    parts = [left.axes(ticks(0, 6, 1), ticks(0, 4, 1), "x, m", "y, m")]
    parts.append(polygon([(left.x(0), left.y(0)), (left.x(3), left.y(0)), (left.x(3), left.y(4)),
                          (left.x(0), left.y(4))], "var(--wash)", 0.9))  # fmt: skip
    parts.append(_arrow(left, (0, 0), xy(a), "range"))
    parts.append(_arrow(left, xy(a), xy(total), GREEN))
    parts.append(_arrow(left, (0, 0), xy(b), GREEN, 1.4))
    parts.append(_arrow(left, xy(b), xy(other), "range", 1.4))
    parts.append(_arrow(left, (0, 0), xy(total), "truth", 2.6, 10))
    parts.append(label(left.x(1.5), left.y(0) - 6, "a", "middle", ink="range", size=12, weight=600))
    parts.append(label(left.x(1.5), left.y(4) - 6, "a", "middle", ink="range", size=12, weight=600))
    parts.append(label(left.x(3) + 6, left.y(0.9), "b", ink=GREEN, size=12, weight=600))
    parts.append(label(left.x(0) + 6, left.y(2.6), "b", ink=GREEN, size=12, weight=600))
    shown = f"{number(length.value)} m" + ("" if length.radius else ", exactly")
    for k, words in enumerate((f"a = {pair(a)} m", f"b = {pair(b)} m", "a + b = b + a",
                               f"  = {pair(total)} m", f"|a + b| = {shown}")):  # fmt: skip
        ink = "truth" if k >= 2 else ("range" if k == 0 else GREEN)
        parts.append(label(left.x(3.4), left.y(3.6) + 14 * k, words, ink=ink, size=10))

    v0, g = launch(20, 45), pull("9.8")
    start = seconds("0.5")
    here = closed_form.position_at(ORIGIN, v0, g, start)
    tangent = closed_form.velocity_at(v0, g, start)
    right = Frame(390, 24, 290, 236, (0, 22), (0, 12))
    parts.append(right.axes(ticks(0, 20, 5), ticks(0, 12, 4), "x, m", "y, m"))
    curve = [
        xy(closed_form.position_at(ORIGIN, v0, g, seconds(f"{k / 20:.2f}"))) for k in range(0, 42)
    ]
    marks = [line(right, curve, "ink-3", 1.4)]
    rows = []
    for step, ink in (("1", AMBER), ("0.5", VIOLET), ("0.25", GREEN), ("0.1", "range")):
        later = closed_form.position_at(ORIGIN, v0, g, start + seconds(step))
        chord = (later - here) * (1.0 / seconds(step))
        marks.append(line(right, [xy(here), xy(later)], ink, 1.6))
        marks.append(dots(right, [xy(later)], ink, 3.2))
        rows.append((ink, f"Δt = {step} s: ({chord[0].value:.3f}, {chord[1].value:.3f})"))
    reach = [
        xy(here),
        (here[0].value + 0.6 * tangent[0].value, here[1].value + 0.6 * tangent[1].value),
    ]
    marks.append(line(right, reach, "truth", 2.0, "6 4"))
    marks.append(dots(right, [xy(here)], "ink", 4.0))
    parts.append(clipped(right, "vector-sum-chords", "".join(marks)))
    parts.append(label(right.x(here[0].value) - 8, right.y(here[1].value) + 4, "x(0.5 s)", "end", ink="ink",
                       size=10))  # fmt: skip
    rows.append(("truth", f"v(0.5 s) = ({tangent[0].value:.3f}, {tangent[1].value:.3f})"))
    parts.append(
        label(right.x(8.2), right.y(4.7), "the chords' velocities, m/s:", ink="ink", size=10)
    )
    parts.append(legend(right.x(8.2), right.y(4.7) + 17, rows, 15))
    return svg(700, 300, "Two vectors added both ways round, and chords closing on a velocity",
               "".join(parts))  # fmt: skip


# --- the two balls from the table's edge ------------------------------------------------------------


def strobe():
    """ROLLED_OFF_A_TABLE stepped every 1 ms: a ball rolled off a 1.225 m table at 3 m/s
    and one let go beside it, drawn every 0.05 s as a flash would catch them. Their
    heights are equal at every step to the last bit, so each flash's line is level."""
    scene = _run("ROLLED_OFF_A_TABLE", "0.001")
    named = _bodies(scene)
    rolled, dropped = scene.trace(named["Rolled ball"]), scene.trace(named["Dropped ball"])
    same = list(rolled.column("x", 1)) == list(dropped.column("x", 1)) and list(
        rolled.radii("x", 1)
    ) == list(dropped.radii("x", 1))
    count = len(rolled.time) - 1
    v0, g = speeds("3", "0"), earth_pull()
    top = metres("0", "1.225")
    curve = [xy(closed_form.position_at(top, v0, g, seconds(f"{k / 100:.2f}"))) for k in range(51)]

    frame = _plane(64, 24, 470, (-0.55, 1.75), (-0.08, 1.4))
    parts = [frame.axes(ticks(-0.5, 1.5, 0.5), ticks(0, 1.25, 0.25), "x, m", "height y, m")]
    parts.append(polygon([(frame.x(-0.55), frame.y(1.225)), (frame.x(0), frame.y(1.225)),
                          (frame.x(0), frame.y(1.185)), (frame.x(-0.55), frame.y(1.185))],
                         "var(--rule-strong)", 1.0))  # fmt: skip
    parts.append(segment(frame.x(-0.04), frame.y(1.185), frame.x(-0.04), frame.y(0), "ink-3", 2))
    parts.append(segment(frame.x(-0.55), frame.y(0), frame.x(1.75), frame.y(0), "ink-2", 1.2))
    marks = [line(frame, curve, "truth", 1.4, "4 3")]
    for i in range(0, count + 1, 50):
        (_, y), (rx, ry) = _path_point(dropped, i), _path_point(rolled, i)
        marks.append(segment(frame.x(0), frame.y(y), frame.x(rx), frame.y(ry), "ink-3", 0.8, "2 3"))
        marks.append(_ball(frame, 0.0, y, GREEN, 5.0))
        marks.append(_ball(frame, rx, ry, "var(--range)", 5.0))
    parts.append(clipped(frame, "strobe", "".join(marks)))
    (land,) = [t for t in closed_form.times_at(top, v0, g, 1, 0.0 * METRE) if t.value > 0]
    where = closed_form.position_at(top, v0, g, land)
    parts.append(label(frame.x(where[0].value) - 8, frame.y(0) - 8,
                       f"lands {nice(where[0].value, 4)} m out at {nice(land.value, 4)} s", "end",
                       ink="truth", size=10))  # fmt: skip
    parts.append(legend(frame.x(0.75), frame.y(1.3), [("range", "rolled off at 3 m/s"),
                                                     (GREEN, "let go beside it"),
                                                     ("truth", "the calculator's path")]))  # fmt: skip
    verdict = "equal to the last bit" if same else "unequal"
    parts.append(label(frame.x(0.75), frame.y(1.3) + 58, f"heights at all {count} steps: {verdict}",
                       ink="pass" if same else "fail", size=10))  # fmt: skip
    return svg(560, 360, "Two balls from a table's edge, flashed every 0.05 s", "".join(parts))


def _path_point(trace, index):
    return trace.column("x", 0)[index], trace.column("x", 1)[index]


# --- the ball at 45 degrees --------------------------------------------------------------------------


def launch_45():
    """LAUNCH_45: 20 m/s at 45° under the Earth's surface pull, stepped every 1 ms. Left: forward Euler's
    path (every 0.1 s) on the calculator's parabola, with the time of flight T, the range
    R and the height H the calculator gives. Right: the landing enlarged, the height's
    range at each step boundary, the window of x the landing lies in, and the
    calculator's landing point."""
    scene = _run("LAUNCH_45")
    ball = scene.objects()[0].id
    trace = scene.trace(ball)
    top_event, landing = scene.occurrences()
    v0, g = launch(20, 45), scene.objects()[0].given_a  # the preset's own pull
    curve = [
        xy(closed_form.position_at(ORIGIN, v0, g, seconds(f"{k / 50:.2f}"))) for k in range(146)
    ]
    _, flight = closed_form.times_at(ORIGIN, v0, g, 1, 0.0 * METRE)
    reach = closed_form.position_at(ORIGIN, v0, g, flight)
    peak_time = top_event.calculator  # the calculator's moment v_y = 0
    peak = closed_form.position_at(ORIGIN, v0, g, peak_time)

    whole = _plane(52, 30, 380, (-2, 44), (-5, 14))
    parts = [whole.axes(ticks(0, 40, 10), ticks(0, 12, 4), "x, m", "y, m")]
    marks = [segment(whole.x(-2), whole.y(0), whole.x(44), whole.y(0), "ink-2", 1.2),
             line(whole, curve, "truth", 2.0),
             dots(whole, _path(trace, 100), "range", 2.6)]  # fmt: skip
    parts.append(clipped(whole, "launch-whole", "".join(marks)))
    px, py = whole.x(peak[0].value), whole.y(peak[1].value)
    parts.append(segment(px, py, px, whole.y(0), "ink-3", 1.0, "3 3"))
    parts.append(label(px + 5, whole.y(5), f"H = {nice(peak[1].value, 5)} m", ink="ink", size=10))
    parts.append(
        label(px, py - 8, f"top at {nice(peak_time.value, 5)} s", "middle", ink="ink", size=10)
    )
    y_ground = whole.y(-1.6)
    parts.append(_arrow(whole, (reach[0].value / 2, -1.6), (0, -1.6), "ink-2", 1.0, 6))
    parts.append(_arrow(whole, (reach[0].value / 2, -1.6), (reach[0].value, -1.6), "ink-2", 1.0, 6))
    parts.append(label(whole.x(reach[0].value / 2), y_ground + 16,
                       f"R = {nice(reach[0].value, 5)} m, landing at T = {nice(flight.value, 6)} s",
                       "middle", ink="ink", size=10))  # fmt: skip
    parts.append(legend(whole.x(30), whole.y(13), [("truth", "the calculator"),
                                                  ("range", "Euler, every 0.1 s")], 15))  # fmt: skip

    mid = round(reach[0].value, 2)  # the zoom is centred on the calculator's landing
    low, high = mid - 0.05, mid + 0.05
    zoom = Frame(520, 30, 160, 230, (low, high), (-0.06, 0.06))
    parts.append(zoom.axes([(mid - 0.03, f"{mid - 0.03:.2f}"), (mid + 0.03, f"{mid + 0.03:.2f}")],
                           ticks(-0.05, 0.05, 0.05), "x, m", "y, m"))  # fmt: skip
    ahead = scene.copy()
    ahead.step()  # the boundary past the landing, where its window closes (A0.28)
    more = ahead.trace(ball)
    xs, ys, radii = more.column("x", 0), more.column("x", 1), more.radii("x", 1)
    near = [i for i, x in enumerate(xs) if low - 0.005 <= x <= high + 0.005]
    window = landing.state_windows[ball][0][0]
    marks = [shade(zoom, window.lower, window.upper, -0.06, 0.06, "range", 0.12),
             segment(zoom.x(low), zoom.y(0), zoom.x(high), zoom.y(0), "ink-2", 1.2),
             line(zoom, curve, "truth", 1.6)]  # fmt: skip
    for i in near:
        across = ys[i] - radii[i] <= 0 <= ys[i] + radii[i]
        ink = AMBER if across else "range"
        marks.append(bar(zoom, xs[i], ys[i] - radii[i], ys[i] + radii[i], ink, 1.6, 3))
        marks.append(dots(zoom, [(xs[i], ys[i])], ink, 2.6))
    marks.append(dots(zoom, [xy(reach)], "truth", 3.6))
    parts.append(clipped(zoom, "launch-zoom", "".join(marks)))
    below = zoom.top + zoom.height + 48
    parts.append(label(zoom.left - 40, below, f"x window: {window.lower:.4f} to {window.upper:.4f} m",
                       ink="range", size=9))  # fmt: skip
    parts.append(label(zoom.left - 40, below + 12, f"calculator: {nice(reach[0].value, 5)} m",
                       ink="truth", size=9))  # fmt: skip
    parts.append(label(zoom.left - 40, below + 24, "amber: the height's range holds 0", ink=AMBER,
                       size=9))  # fmt: skip
    return svg(
        700, 350, "The ball launched at 45 degrees, and its landing enlarged", "".join(parts)
    )


# --- complementary angles -------------------------------------------------------------------------------


ANGLES = (15, 30, 45, 60, 75)


def _flight(speed, degrees, g):
    """(velocity, time of flight, range) of a launch from the ground, by the calculator."""
    v0 = launch(speed, degrees)
    found = [t for t in closed_form.times_at(ORIGIN, v0, g, 1, 0.0 * METRE) if t.value > 0]
    if not found:
        return v0, None, None
    (flight,) = found
    return v0, flight, closed_form.position_at(ORIGIN, v0, g, flight)[0]


def complementary():
    """COMPLEMENTARY_ANGLES' launches at 20 m/s and 15, 30, 45, 60 and 75 degrees, by the
    calculator. Left: their paths, θ and 90° − θ landing at one place. Right: the range
    the calculator gives at every whole degree, R = v² sin 2θ / g, largest at 45°, under the Earth's
    surface pull."""
    g = earth_pull()
    left = _plane(52, 24, 330, (-2, 44), (-1.5, 21))
    parts = [left.axes(ticks(0, 40, 10), ticks(0, 20, 5), "x, m", "y, m")]
    marks, notes = [segment(left.x(-2), left.y(0), left.x(44), left.y(0), "ink-2", 1.2)], []
    inks = {15: GREEN, 75: GREEN, 30: VIOLET, 60: VIOLET, 45: "truth"}
    landed = {}
    for degrees in ANGLES:
        v0, flight, reach = _flight(20, degrees, g)
        landed[degrees] = reach
        steps = 40
        curve = [
            xy(closed_form.position_at(ORIGIN, v0, g, flight * (k / steps)))
            for k in range(steps + 1)
        ]
        marks.append(line(left, curve, inks[degrees], 1.8, None if degrees <= 45 else "5 3"))
        marks.append(dots(left, [(reach.value, 0.0)], inks[degrees], 3.4))
        top = max(curve, key=lambda p: p[1])
        notes.append(label(left.x(top[0]), left.y(top[1]) - 5, f"{degrees}°", "middle",
                           ink=inks[degrees], size=10))  # fmt: skip
    parts.append(clipped(left, "complementary-paths", "".join(marks)))
    parts.append("".join(notes))
    parts.append(label(left.x(25), left.y(19.5), "solid: 15°, 30°, 45°", size=10))
    parts.append(label(left.x(25), left.y(19.5) + 13, "dashed: 60°, 75°", size=10))

    right = Frame(470, 24, 210, 236, (0, 90), (0, 44))
    parts.append(right.axes([(a, f"{a}°") for a in range(0, 91, 15)], ticks(0, 40, 10),
                            "launch angle θ", "range R, m"))  # fmt: skip
    curve = []
    for degrees in range(0, 91):
        _, _, reach = _flight(20, degrees, g)
        curve.append((degrees, 0.0 if reach is None else reach.value))
    parts.append(line(right, curve, "ink-2", 1.6))
    for low, high in ((15, 75), (30, 60)):
        same = landed[low].value
        parts.append(segment(right.x(low), right.y(same), right.x(high), right.y(same), inks[low], 1.2,
                             "3 3"))  # fmt: skip
        parts.append(label(right.x(45), right.y(same) + 13, f"{nice(same, 5)} m", "middle",
                           ink=inks[low], size=10))  # fmt: skip
    for degrees in ANGLES:
        parts.append(dots(right, [(degrees, landed[degrees].value)], inks[degrees], 3.6))
    parts.append(label(right.x(45), right.y(landed[45].value) - 9,
                       f"45°: {nice(landed[45].value, 5)} m", "middle", ink="truth", size=10))  # fmt: skip
    return svg(700, 320, "Launches at five angles, and the range against the angle", "".join(parts))


# --- Euler's parabola ---------------------------------------------------------------------------------


def euler_parabola():
    """20 m/s at 45° stepped by forward Euler every 0.25 s, beside the calculator's
    parabola. Euler's points lie on a parabola of their own, of the same curvature
    −g/(2 v_x²), its slope at the launch raised by g dt/(2 v_x)."""
    v0, g, dt = launch(20, 45), pull("9.8"), seconds("0.25")
    ball = Particle(ORIGIN, v0, g)
    points = [xy(ball.x)]
    for _ in range(12):
        ball.step(dt)
        points.append(xy(ball.x))
    vx, vy = v0[0], v0[1]
    gravity = decimal("9.8", METRE_PER_SECOND_SQUARED)
    curvature = -(gravity / (vx * vx * 2.0))
    raised = vy / vx + gravity * dt / (vx * 2.0)
    true_curve = [
        xy(closed_form.position_at(ORIGIN, v0, g, seconds(f"{k / 20:.2f}"))) for k in range(62)
    ]
    euler_curve = []
    for k in range(0, 46):
        x = decimal(f"{k}", METRE)
        euler_curve.append((x.value, (raised * x + curvature * x * x).value))

    frame = _plane(56, 24, 450, (-2, 46), (-6.5, 12.5))
    parts = [frame.axes(ticks(0, 40, 10), ticks(0, 12, 4), "x, m", "y, m")]
    marks = [segment(frame.x(-2), frame.y(0), frame.x(46), frame.y(0), "ink-2", 1.2),
             line(frame, true_curve, "truth", 2.0),
             line(frame, euler_curve, "range", 1.2, "5 3"),
             dots(frame, points, "range", 3.4)]  # fmt: skip
    parts.append(clipped(frame, "euler-parabola", "".join(marks)))
    parts.append(legend(frame.x(1), frame.y(-1.8), [
        ("truth", "the calculator: slope 1 at the launch"),
        ("range", f"Euler every 0.25 s: slope {nice(raised.value, 5)}"),
    ], 15))  # fmt: skip
    parts.append(label(frame.x(1), frame.y(-1.8) + 32,
                       f"both curve by −g/(2 v_x²) = {number(curvature.value, 5)} per m", ink="ink",
                       size=10))  # fmt: skip
    return svg(540, 290, "Forward Euler's path is a parabola of the same curvature", "".join(parts))


# --- one lob on a train and on the platform -------------------------------------------------------------


def train_catch():
    """CATCH_ON_A_TRAIN stepped every 10 ms: one lob, 4 m forward and 4.91 m/s up, thrown on
    a train at 30 m/s and on the platform. Left: both seen from the platform, every
    0.25 s. Right: each ball's place less its thrower's, worked by the engine sample by
    sample: one path, and both catches at 1 s."""
    scene = _run("CATCH_ON_A_TRAIN", "0.01")
    named = _bodies(scene)
    trains = {name: scene.trace(named[name]) for name in named}
    ball, thrower = trains["Ball on the train"], trains["Thrower on the train"]
    still, stand = trains["Ball on the platform"], trains["Thrower on the platform"]
    catcher = trains["Catcher on the train"]
    upto = [i for i, t in enumerate(ball.time) if t <= 1.0 + 1e-9]

    left = Frame(52, 24, 330, 200, (-2, 42), (-0.5, 2.0))
    parts = [left.axes(ticks(0, 40, 10), ticks(0, 2, 0.5), "x along the track, m", "y, m")]
    marks = [segment(left.x(-2), left.y(0), left.x(42), left.y(0), "ink-2", 1.0)]
    marks.append(line(left, [_path_point(ball, i) for i in upto], "truth", 2.0))
    marks.append(line(left, [_path_point(still, i) for i in upto], "range", 2.0))
    for i in upto[::25]:
        marks.append(_ball(left, *_path_point(ball, i), "var(--truth)", 3.5))
        marks.append(segment(left.x(thrower.column("x", 0)[i]), left.y(-0.3),
                             left.x(catcher.column("x", 0)[i]), left.y(-0.3), "ink-3", 3))  # fmt: skip
    parts.append(clipped(left, "train-ground", "".join(marks)))
    parts.append(legend(left.x(14), left.y(1.85), [("truth", "thrown on the train, 34 m"),
                                                  ("range", "thrown on the platform, 4 m"),
                                                  ("ink-3", "the train's thrower to catcher")],
                        15))  # fmt: skip

    right = Frame(470, 24, 210, 200, (-0.3, 4.5), (-0.5, 2.0))
    parts.append(right.axes(ticks(0, 4, 1), ticks(0, 2, 0.5), "x − the thrower's, m", "y, m"))
    seen_train = [_sample(ball, i) - _sample(thrower, i) for i in upto]
    seen_still = [_sample(still, i) - _sample(stand, i) for i in upto]
    marks = [segment(right.x(-0.3), right.y(0), right.x(4.5), right.y(0), "ink-2", 1.0),
             line(right, [xy(p) for p in seen_train], "truth", 5.0, opacity=0.5),
             line(right, [xy(p) for p in seen_still], "range", 1.6)]  # fmt: skip
    parts.append(clipped(right, "train-thrower", "".join(marks)))
    half = upto[len(upto) // 2]
    at_half = seen_train[upto.index(half)]
    parts.append(dots(right, [xy(at_half)], "ink", 3.4))
    parts.append(label(right.x(at_half[0].value), right.y(1.62),
                       f"{ball.time[half]:g} s: ({nice(at_half[0].value, 4)}, {nice(at_half[1].value, 4)}"
                       f" ± {number(at_half[1].radius, 2)}) m", "middle", ink="ink", size=9))  # fmt: skip
    caught = [e for e in scene.occurrences() if e.validated]
    parts.append(label(right.x(2), right.y(-0.3), f"caught: {len(caught)} of 2 validated",
                       "middle", ink="pass", size=9))  # fmt: skip
    return svg(700, 290, "One lob on a train and on the platform, seen from each", "".join(parts))


# --- one ball, two trains ---------------------------------------------------------------------------


def two_trains():
    """ONE_BALL_TWO_TRAINS stepped every 10 ms: a ball tossed up at 4.91 m/s beside two
    trains at 10 m/s, one steady, one speeding up at 2 m/s². Left: from the ground.
    Right: the ball's place less each thrower's, worked by the engine: straight up and
    down for the steady train, a parabola falling back 1 m for the speeding one."""
    scene = _run("ONE_BALL_TWO_TRAINS", "0.01")
    named = _bodies(scene)
    ball = scene.trace(named["Ball"])
    steady = scene.trace(named["Thrower on the steady train"])
    speeding = scene.trace(named["Thrower on the speeding train"])
    upto = [i for i, t in enumerate(ball.time) if t <= 1.0 + 1e-9]

    left = Frame(52, 24, 300, 200, (-1, 12), (-0.4, 1.6))
    parts = [left.axes(ticks(0, 12, 2), ticks(0, 1.5, 0.5), "x, m", "y, m")]
    marks = [segment(left.x(-1), left.y(0), left.x(12), left.y(0), "ink-2", 1.0),
             line(left, [_path_point(ball, i) for i in upto], "ink", 2.0)]  # fmt: skip
    for i in upto[::25]:
        marks.append(_ball(left, *_path_point(ball, i), "var(--ink)", 3.2))
        marks.append(_ball(left, steady.column("x", 0)[i], -0.12, "var(--range)", 3.6))
        marks.append(_ball(left, speeding.column("x", 0)[i], -0.28, "var(--truth)", 3.6))
    parts.append(clipped(left, "trains-ground", "".join(marks)))
    parts.append(legend(left.left, left.top + left.height + 52, [
        ("ink", "the ball, from the ground"), ("range", "steady thrower, 10 m/s"),
        ("truth", "speeding thrower, from 10 m/s at 2 m/s²")], 15))  # fmt: skip

    right = Frame(450, 24, 230, 200, (-1.4, 0.6), (-0.4, 1.6))
    parts.append(
        right.axes(ticks(-1, 0.5, 0.5), ticks(0, 1.5, 0.5), "x − the thrower's, m", "y, m")
    )
    calm = [_sample(ball, i) - _sample(steady, i) for i in upto]
    hurried = [_sample(ball, i) - _sample(speeding, i) for i in upto]
    marks = [segment(right.x(-1.4), right.y(0), right.x(0.6), right.y(0), "ink-2", 1.0),
             line(right, [xy(p) for p in calm], "range", 2.0),
             line(right, [xy(p) for p in hurried], "truth", 2.0)]  # fmt: skip
    parts.append(clipped(right, "trains-seen", "".join(marks)))
    end = hurried[-1]
    parts.append(dots(right, [xy(end)], "truth", 3.6))
    parts.append(label(right.x(-1.3), right.y(0) + 14,
                       f"{number(end[0].value, 4)} ± {number(end[0].radius, 1)} m at 1 s", ink="truth",
                       size=9))  # fmt: skip
    parts.append(
        legend(
            right.left,
            right.top + right.height + 52,
            [("range", "seen from the steady train"), ("truth", "seen from the speeding train")],
            15,
        )
    )
    return svg(700, 340, "A ball tossed beside a steady and a speeding train", "".join(parts))


# --- the monkey and the hunter -------------------------------------------------------------------------


def monkey():
    """MONKEY_AND_HUNTER stepped every 10 ms: a dart aimed at a monkey 20 m along and 10 m
    up, fired at (20, 10) m/s as the monkey lets go. Left: from the ground, every 0.25 s;
    each line from dart to monkey lies along the line of aim. Right: the dart's place
    less the monkey's, worked by the engine: a straight line to zero at 1 s."""
    scene = _run("MONKEY_AND_HUNTER", "0.01")
    named = _bodies(scene)
    dart, ape = scene.trace(named["Dart"]), scene.trace(named["Monkey"])
    upto = [i for i, t in enumerate(dart.time) if t <= 1.0 + 1e-9]
    meeting = scene.occurrences()[0]

    left = _plane(48, 24, 300, (-1.5, 22), (-1, 12))
    parts = [left.axes(ticks(0, 20, 5), ticks(0, 10, 5), "x, m", "y, m")]
    marks = [segment(left.x(-1.5), left.y(0), left.x(22), left.y(0), "ink-2", 1.0),
             line(left, [(0, 0), (20, 10)], "ink-3", 1.0, "5 4"),
             line(left, [_path_point(dart, i) for i in upto], "range", 2.0),
             line(left, [_path_point(ape, i) for i in upto], GREEN, 2.0)]  # fmt: skip
    for i in upto[::25]:
        d, m = _path_point(dart, i), _path_point(ape, i)
        marks.append(
            segment(left.x(d[0]), left.y(d[1]), left.x(m[0]), left.y(m[1]), "ink-3", 1.0, "2 2")
        )
        marks.append(_ball(left, *d, "var(--range)", 3.4))
        marks.append(_ball(left, *m, GREEN, 4.2))
    parts.append(clipped(left, "monkey-ground", "".join(marks)))
    parts.append(label(left.x(10), left.y(5) - 22, "line of aim", "middle", ink="ink-3", size=9))
    parts.append(legend(left.x(0), left.y(11.4), [("range", "dart, (20, 10) m/s"),
                                                 (GREEN, "monkey, let go at the shot")], 15))  # fmt: skip

    right = _plane(450, 24, 230, (-22, 2), (-11, 1.5))
    parts.append(right.axes(ticks(-20, 0, 5), ticks(-10, 0, 5), "dart − monkey, x, m", "y, m"))
    seen = [_sample(dart, i) - _sample(ape, i) for i in upto]
    marks = [line(right, [xy(p) for p in seen], "range", 2.0)]
    marks += [_ball(right, *xy(seen[upto.index(i)]), "var(--range)", 3.4) for i in upto[::25]]
    parts.append(clipped(right, "monkey-seen", "".join(marks)))
    parts.append(_ball(right, 0, 0, GREEN, 5.0))
    window = meeting.window
    parts.append(label(right.x(-1), right.y(0) - 10, f"meet in {window.lower:.2f} to {window.upper:.2f} s",
                       "end", ink="pass", size=9))  # fmt: skip
    parts.append(label(right.x(-13), right.y(-9.6), "a straight line at (20, 10) m/s", ink="range",
                       size=9))  # fmt: skip
    return svg(700, 270, "The monkey and the hunter, from the ground and from the monkey",
               "".join(parts))  # fmt: skip


# --- Galileo's chords ----------------------------------------------------------------------------------


def chords():
    """GALILEOS_CHORDS: from the top of a circle 19.6 m tall, bodies down the diameter and
    down chords 30° and 60° from the vertical, each with the acceleration the preset gives
    it, placed by the calculator every 0.5 s. At each moment the three lie on one circle
    through the top, ½ g t² across: every chord's end is reached at 2 s."""
    from simulation.presets import find_preset, load

    scene = load(find_preset("GALILEOS_CHORDS"))
    starts = [scene.reading(body.id) for body in scene.objects()]
    frame = _plane(40, 20, 300, (-11, 13), (-1.2, 21))
    parts = [frame.axes(ticks(-10, 10, 5), ticks(0, 20, 5), "x, m", "y, m")]
    top = (0.0, 19.6)
    ring = frame.x(9.8) - frame.x(0)
    marks = [
        f'<circle cx="{frame.x(0):.1f}" cy="{frame.y(9.8):.1f}" r="{ring:.1f}" '
        'style="fill:none;stroke:var(--ink-2);stroke-width:1.4"/>'
    ]
    inks = [SERIES[0], GREEN, AMBER]
    worst = 0.0
    for moment in ("0.5", "1", "1.5", "2"):
        t = seconds(moment)
        places = [closed_form.position_at(r.x, r.v, r.a, t) for r in starts]
        across = decimal("19.6", METRE) - places[0][1]  # how far the diameter's body has fallen
        centre = metres("0", "19.6") - Vector2(0.0 * METRE, across * 0.5)
        radius = across * 0.5
        for place in places[1:]:
            gap = (place - centre).magnitude() - radius
            worst = max(worst, abs(gap.value) + gap.radius)
        px = frame.x(radius.value) - frame.x(0)
        marks.append(
            f'<circle cx="{frame.x(0):.1f}" cy="{frame.y(centre[1].value):.1f}" r="{px:.1f}" '
            'style="fill:none;stroke:var(--truth);stroke-width:1;stroke-dasharray:4 3"/>'
        )
        for ink, place in zip(inks, places):
            marks.append(_ball(frame, *xy(place), ink, 3.6))
        bottom = 19.6 - across.value
        marks.append(label(frame.x(-0.5), frame.y(bottom) + 4, f"{moment} s", "end", ink="truth",
                           size=9))  # fmt: skip
    for ink, start in zip(inks, starts):
        end = closed_form.position_at(start.x, start.v, start.a, seconds("2"))
        marks.append(line(frame, [top, xy(end)], ink, 1.2))
    parts.append(clipped(frame, "chords", "".join(marks)))
    key = frame.left + frame.width + 24
    parts.append(legend(key, 40, [(inks[0], "down the diameter"), (inks[1], "chord 30° from vertical"),
                                  (inks[2], "chord 60° from vertical"),
                                  ("truth", "a circle ½ g t² across")], 16))  # fmt: skip
    for k, words in enumerate(("the places every 0.5 s, from", "the calculator; each body lies",
                               f"within {number(worst, 2)} m of", "its moment's circle")):  # fmt: skip
        parts.append(label(key, 120 + 13 * k, words, ink="ink", size=10))
    return svg(600, 330, "Galileo's chords: bodies down chords of a circle stay on circles",
               "".join(parts))  # fmt: skip


# --- velocities through a moving medium ---------------------------------------------------------------


def velocity_triangles():
    """Three Galilean additions, each by the engine's vector arithmetic: a boat heading
    across at 4 m/s in a 3 m/s current; the same boat heading upstream at (−3, 4) m/s;
    and rain falling at 8 m/s seen from a car doing 6 m/s."""
    current = speeds("3", "0")
    cases = [
        ("Heading across", speeds("0", "4"), current, "+", "over the ground", (-1, 4.5), (-0.6, 4.6)),
        ("Heading upstream", speeds("-3", "4"), current, "+", "over the ground", (-4, 1.5), (-0.6, 4.6)),
        ("Rain, from a car", speeds("0", "-8"), speeds("6", "0"), "−", "seen from the car", (-7, 1.5),
         (-8.6, 0.6)),
    ]  # fmt: skip
    parts = []
    for k, (name, own, other, sign, result_name, xs, ys) in enumerate(cases):
        result = own + other if sign == "+" else closed_form.relative_velocity(own, other)
        size = result.magnitude()
        scale = min(170 / (xs[1] - xs[0]), 200 / (ys[1] - ys[0]))
        frame = Frame(30 + 235 * k, 40, scale * (xs[1] - xs[0]), scale * (ys[1] - ys[0]), xs, ys)
        added = other if sign == "+" else -other
        tip = own + added
        parts.append(segment(frame.x(xs[0]), frame.y(0), frame.x(xs[1]), frame.y(0),
                             "var(--rule-strong)", 0.8))  # fmt: skip
        parts.append(_arrow(frame, (0, 0), xy(own), "range"))
        parts.append(_arrow(frame, xy(own), xy(tip), GREEN))
        parts.append(_arrow(frame, (0, 0), xy(result), "truth", 2.6, 10))
        parts.append(label(30 + 235 * k, 20, name, ink="ink", size=11, weight=600))
        side = 1 if own[0].value >= 0 else -1
        parts.append(label(frame.x(0) + 6 * side, frame.y(own[1].value / 2), pair(own),
                           "start" if side > 0 else "end", ink="range", size=10))  # fmt: skip
        parts.append(label(frame.x((own[0].value + tip[0].value) / 2), frame.y(own[1].value) - 8,
                           f"{sign} {pair(other)}", "middle", ink=GREEN, size=10))  # fmt: skip
        below = 40 + 214
        parts.append(label(30 + 235 * k, below, f"{result_name}:", ink="truth", size=10))
        parts.append(label(30 + 235 * k, below + 13, f"{pair(result)} m/s, {nice(size.value, 4)} m/s",
                           ink="truth", size=10))  # fmt: skip
    return svg(700, 280, "Velocities added through a moving medium", "".join(parts))
