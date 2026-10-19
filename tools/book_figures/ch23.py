"""Chapter 23's figures and numbers, "The same speed for everyone": Michelson and Morley's
interferometer and their readings of 1887, a light clock at rest and moving, the lines of
simultaneity of two frames, and the twins' world lines.

Each function returns one SVG element as text, for {{svg:ch23.NAME}}, or a number the text
reads by {{eval:...}}. Every number is Tier 13b's arithmetic (engine/tier13b_relativity/), or
a source's figure from the records of simulation/datasets/relativity.py and particles.py.
"""

import math
from fractions import Fraction

from book_figures.ch0_marks import (
    Frame,
    arrow,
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
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from engine.tier13b_relativity import functions
from engine.tier13b_relativity.lorentz import add_velocities, gamma_of_speed, rapidity
from engine.tier13b_relativity.spacetime import C
from engine.tier1_vectors.vector import Vector2

# --- the speeds and the factor γ -----------------------------------------------------------------


def speed(share):
    """A speed given as a share of c, written as a decimal text: share × c."""
    return decimal(share, DIMENSIONLESS) * C


def gamma(share):
    """γ = 1/√(1 − β²) at the speed share × c (A13.4)."""
    return gamma_of_speed(speed(share))


def tick(share, length="1"):
    """A light clock's tick, γ 2L/c, at the speed share × c, mirrors `length` metres apart
    across the motion."""
    return gamma(share) * 2.0 * decimal(length, METRE) / C


def composed(first, second):
    """Lorentz's sum of two speeds along one line, each a share of c: the result over c."""
    total = add_velocities(Vector2(speed(first), 0.0 * C), Vector2(speed(second), 0.0 * C))
    return total[0] / C


def ten_boosts():
    """Ten boosts of 0.5 c, each from the last frame: (the sum of the rapidities, the speed over c)."""
    phi = rapidity(Vector2(speed("0.5"), 0.0 * C))
    total = 10.0 * phi
    return total, functions.tanh(total)


# --- the muons -------------------------------------------------------------------------------------


def muon_life():
    """The positive muon's mean life at rest, MuLan's record."""
    from simulation.datasets.particles import PARTICLES

    return PARTICLES["positive muon's mean life at rest"].value


def ring():
    """Bailey's stored muons: (γ, γ τ₀ with MuLan's τ₀, the measured μ⁺ life, its σ)."""
    from simulation.datasets.relativity import RELATIVITY

    g = RELATIVITY["Lorentz factor of the stored muons"].value
    life = RELATIVITY["positive muon's mean life in the ring"]
    return g, g * muon_life(), life.value, life.sigma


def mount_washington():
    """Frisch and Smith's fall of 1907 m at 0.9952 c: (γ, the ground's time, the muon's time,
    the share surviving by the muon's clock, the share by one clock for all)."""
    g = gamma("0.9952")
    ground = decimal("1907", METRE) / speed("0.9952")
    own = ground / g
    tau = muon_life()
    return g, ground, own, functions.exp(-(own / tau)), functions.exp(-(ground / tau))


# --- Michelson and Morley ----------------------------------------------------------------------------


def mm_expected():
    """The ether theory's shift on turning, 2 (D/λ) β², with D/λ = 2 × 10⁷ and β = 10⁻⁴, as
    Michelson and Morley worked it; and the exact 4 (D/λ)(γ² − γ) at β = 10⁻⁴."""
    approx = 2 * Fraction(2 * 10**7) * Fraction(1, 10**4) ** 2
    beta = Fraction(1, 10**4)
    g2 = 1 / (1 - beta**2)
    exact = 4 * Fraction(2 * 10**7) * (g2 - math.sqrt(g2))
    return float(approx), float(exact)


def mm_reduced():
    """The readings of 1887 reduced: for noon and for evening, each day's seventeen readings
    corrected for the drift between the first and the last mark, averaged over the three days,
    less their mean, in wavelengths (one division 0.02). Returns (noon, evening), 17 values each."""
    from simulation.datasets.relativity import (
        MICHELSON_MORLEY_DIVISION,
        MICHELSON_MORLEY_EVENING,
        MICHELSON_MORLEY_NOON,
    )

    division = float(MICHELSON_MORLEY_DIVISION)
    out = []
    for days in (MICHELSON_MORLEY_NOON, MICHELSON_MORLEY_EVENING):
        corrected = []
        for row in days:
            r = [float(x) for x in row]
            drift = r[-1] - r[0]
            corrected.append([v - drift * k / 16 for k, v in enumerate(r)])
        mean = [sum(day[k] for day in corrected) / len(corrected) for k in range(17)]
        centre = sum(mean[:16]) / 16
        out.append([(v - centre) * division for v in mean])
    return tuple(out)


def mm_amplitude():
    """The amplitude, in wavelengths, of the half-turn term cos 2θ fitted to each reduced curve,
    noon and evening: the size of a shift with the period the ether predicts."""
    amplitudes = []
    for curve in mm_reduced():
        a = b = 0.0
        for k in range(16):
            angle = 2 * math.pi * k / 16
            a += curve[k] * math.cos(2 * angle)
            b += curve[k] * math.sin(2 * angle)
        amplitudes.append(2 * math.hypot(a, b) / 16)
    return tuple(amplitudes)


def mm_readings():
    """The reduced noon and evening curves against the turning of the stone, beside the half-turn
    curve the ether predicts, of amplitude 0.2 wavelength (a 0.4 shift between the arms' swap)."""
    noon, evening = mm_reduced()
    frame = Frame(70, 26, 440, 210, (0, 16), (-0.25, 0.25))
    body = [frame.axes(ticks(0, 16, 2), ticks(-0.2, 0.2, 0.1, digits=1), "mark of the turn (16 to a turn)", "shift, wavelengths")]
    expected = [(k / 4, 0.2 * math.cos(2 * 2 * math.pi * (k / 4) / 16)) for k in range(65)]
    body.append(line(frame, expected, "truth", 1.6, "6 4"))
    body.append(line(frame, list(enumerate(noon)), "range", 2.0))
    body.append(dots(frame, list(enumerate(noon)), "range", 3.0))
    body.append(line(frame, list(enumerate(evening)), "refuse", 2.0))
    body.append(dots(frame, list(enumerate(evening)), "refuse", 3.0))
    body.append(key(90, 296, [("range", "noon, July 8, 9 and 11, 1887", "dot"),
                              ("refuse", "evening, July 8, 9 and 12", "dot"),
                              ("truth", "the ether's prediction at the Earth's orbital speed", "dash")]))  # fmt: skip
    return svg(540, 356, "Michelson and Morley's readings of 1887 beside the ether's prediction", "".join(body))


def mm_apparatus():
    """Michelson and Morley's interferometer in outline: the lamp, the half-silvered plate, the two
    arms at right angles each folded by mirrors to about 11 m of path, the compensating plate, the
    telescope, and the stone slab floating on mercury so that the whole could be turned."""
    body = []
    cx, cy = 280.0, 170.0
    body.append(f'<rect x="{cx - 150:.1f}" y="{cy - 150:.1f}" width="300" height="300" rx="6" '
                'style="fill:var(--wash, #eef3fb);fill-opacity:0.5;stroke:var(--ink-3)"/>')  # fmt: skip
    body.append(text(cx + 144, cy - 134, "stone slab, 1.5 m square, floating on mercury", "end", "ink-2", 10))
    # the splitter at the centre, at 45°
    body.append(segment(cx - 12, cy + 12, cx + 12, cy - 12, "ink", 3.0))
    body.append(text(cx - 16, cy + 30, "half-silvered plate", "end", "ink-2", 10))
    # lamp from the left
    body.append(f'<circle cx="{cx - 190:.1f}" cy="{cy:.1f}" r="10" style="fill:var(--refuse);fill-opacity:0.4;stroke:var(--refuse)"/>')
    body.append(text(cx - 190, cy - 16, "lamp", "middle", "refuse", 10))
    body.append(arrow(cx - 178, cy, 160, 0, "refuse", 1.6, 7))
    # arm 1 to the right, folded: drawn as a zigzag between two mirror rows
    xs = [cx + 20 + 20 * k for k in range(7)]
    for k, x in enumerate(xs[:-1]):
        y0, y1 = (cy, cy - 14) if k % 2 == 0 else (cy - 14, cy)
        body.append(segment(x, y0, xs[k + 1], y1, "range", 1.4))
    body.append(segment(xs[-1] + 4, cy - 30, xs[-1] + 4, cy + 16, "ink", 3.0))
    body.append(text(cx + 80, cy - 40, "arm 1: about 11 m of path, folded by mirrors", "middle", "range", 10))
    # arm 2 upward, folded
    ys = [cy - 20 - 20 * k for k in range(7)]
    for k, y in enumerate(ys[:-1]):
        x0, x1 = (cx, cx + 14) if k % 2 == 0 else (cx + 14, cx)
        body.append(segment(x0, y, x1, ys[k + 1], "truth", 1.4))
    body.append(segment(cx - 16, ys[-1] - 4, cx + 30, ys[-1] - 4, "ink", 3.0))
    body.append(text(cx - 20, cy - 80, "arm 2: the same, at right angles", "end", "truth", 10))
    # telescope below
    body.append(arrow(cx, cy + 14, 0, 100, "ink-2", 1.6, 7))
    body.append(f'<rect x="{cx - 8:.1f}" y="{cy + 116:.1f}" width="16" height="26" style="fill:none;stroke:var(--ink)"/>')
    body.append(text(cx + 14, cy + 132, "telescope: the fringes", "start", "ink-2", 10))
    return svg(560, 340, "Michelson and Morley's interferometer of 1887 in outline", "".join(body))


# --- a light clock at rest and moving ---------------------------------------------------------------


def light_clock():
    """A light clock of mirrors L apart: at rest the pulse runs straight up and down; moving at v
    across the mirrors' line it runs along a diagonal, c Δt/2 long, while the clock moves v Δt/2."""
    body = []
    base, top = 230.0, 70.0
    # at rest
    x = 90.0
    body.append(segment(x - 30, top, x + 30, top, "ink", 3.0))
    body.append(segment(x - 30, base, x + 30, base, "ink", 3.0))
    body.append(arrow(x - 6, base - 4, 0, top - base + 8, "truth", 1.8, 7))
    body.append(arrow(x + 6, top + 4, 0, base - top - 8, "truth", 1.8, 7))
    body.append(text(x - 40, (base + top) / 2, "L", "end", "ink", 13))
    body.append(text(x, base + 26, "at rest: a tick is 2L/c", "middle", "ink-2", 10))
    # moving: three positions of the clock
    x0, step = 250.0, 110.0
    for k in range(3):
        xc = x0 + k * step
        body.append(segment(xc - 24, top, xc + 24, top, "ink", 3.0 if k != 1 else 1.4))
        body.append(segment(xc - 24, base, xc + 24, base, "ink", 3.0 if k != 1 else 1.4))
    body.append(arrow(x0, base - 4, step - 4, top - base + 8, "truth", 1.8, 7))
    body.append(arrow(x0 + step, top + 4, step - 4, base - top - 8, "truth", 1.8, 7))
    body.append(segment(x0, base + 8, x0 + step, base + 8, "ink-2", 1.0))
    body.append(text(x0 + step / 2, base + 22, "v Δt/2", "middle", "ink-2", 11))
    body.append(segment(x0 + step + 34, top, x0 + step + 34, base, "ink-2", 1.0, "3 3"))
    body.append(text(x0 + step + 40, (base + top) / 2, "L", "start", "ink", 13))
    body.append(text(x0 + step / 2 - 14, (base + top) / 2 - 6, "c Δt/2", "end", "truth", 11))
    body.append(arrow(x0 + 2 * step + 30, (base + top) / 2, 40, 0, "range", 1.8, 7))
    body.append(text(x0 + 2 * step + 50, (base + top) / 2 - 10, "v", "middle", "range", 12))
    body.append(text(x0 + step, base + 44, "moving at v: (c Δt/2)² = L² + (v Δt/2)²", "middle", "ink-2", 10))
    return svg(580, 290, "A light clock at rest and the same clock moving", "".join(body))


# --- simultaneity: two frames' lines of equal time ------------------------------------------------------


def train_flash():
    """A train 300 m long at 0.6 c, a flash from its middle: the moments its rear and front are lit,
    in the train's frame (both at once) and in the ground's, each in seconds, by the Lorentz
    transformation of the train-frame events."""
    from engine.tier13b_relativity.lorentz import Boost
    from engine.tier13b_relativity.spacetime import event, time_of

    half = decimal("150", METRE)
    t_train = half / C
    boost = Boost(Vector2(-speed("0.6"), 0.0 * C))  # from the train's frame to the ground's
    rear = boost.event(event(t_train, Vector2(-half, 0.0 * METRE)))
    front = boost.event(event(t_train, Vector2(half, 0.0 * METRE)))
    return t_train, time_of(rear), time_of(front)


def simultaneity():
    """The train's flash on a spacetime diagram, ct against x in the ground's frame: the world lines of
    the train's rear, middle and front, the two light rays from the middle, the ground's line of equal
    time (level) and the train's line of equal time through the two lightings (tilted)."""
    beta = 0.6
    g = 1 / math.sqrt(1 - beta * beta)
    L = 300.0 / g  # the train's length in the ground's frame
    frame = Frame(70, 20, 440, 300, (-260, 380), (-20, 340))
    body = [frame.axes(ticks(-200, 300, 100), ticks(0, 300, 100), "x, m (ground)", "ct, m")]
    for x0, words in ((-L / 2, "rear"), (0.0, "middle"), (L / 2, "front")):
        pts = [(x0 + beta * ct, ct) for ct in (0, 330)]
        body.append(line(frame, pts, "ink-3", 1.6))
        body.append(text(frame.x(x0 + beta * 330), frame.y(330) - 6, words, "middle", "ink-2", 10))
    # light from the middle at ct = 0
    ct_rear = (L / 2) / (1 + beta)
    ct_front = (L / 2) / (1 - beta)
    body.append(line(frame, [(0, 0), (-ct_rear, ct_rear)], "truth", 1.8))
    body.append(line(frame, [(0, 0), (ct_front, ct_front)], "truth", 1.8))
    rear_event = (-ct_rear, ct_rear)
    front_event = (ct_front, ct_front)
    body.append(dots(frame, [rear_event, front_event], "range", 4.0))
    # the train's line of equal time through the two events, and the ground's through the rear event
    body.append(line(frame, [rear_event, front_event], "range", 1.6, "6 4"))
    body.append(line(frame, [(-260, ct_rear), (380, ct_rear)], "refuse", 1.2, "2 4"))
    body.append(key(90, 384, [("truth", "light from the middle of the train"),
                              ("range", "the train's line of equal time: both ends lit at once", "dash"),
                              ("refuse", "the ground's line of equal time through the rear's lighting", "dotted")]))  # fmt: skip
    return svg(540, 446, "One flash, two lines of equal time", "".join(body))


def barn_gap():
    """The pole at γ = 2 and the barn 10 m long: (the pole's speed over c, √3/2; the time between the
    two door-shuttings in the pole's frame, γ v (10 m)/c², by equation (lorentz-t), in seconds)."""
    from engine.tier0_kinematics_scalar.quantity import sqrt

    beta = sqrt(decimal("0.75", DIMENSIONLESS))
    g = decimal("2", DIMENSIONLESS)
    return beta, g * beta * decimal("10", METRE) / C


# --- the presets' runs, read for the blocks "In the simulation" -------------------------------------


def preset_rows(key_):
    """The rows a preset sets beside its records, as the sandbox shows them (Chapter 24's reader)."""
    from book_figures.ch24 import evidence

    return evidence(key_)


def bound_of(row):
    """|x| ≤ b for a row's prediction: the largest size its range allows."""
    return abs(row["prediction"]["value"]) + row["prediction"]["radius"]


def mm_preset():
    """MICHELSON_AND_MORLEY's run against the twentieth of a fringe: the rigid arms' shift, its
    radius and verdict; the contracted arm's bound and verdict; the ether wind v/c it sets."""
    from simulation.presets import tier13b

    rigid, contracted = preset_rows("MICHELSON_AND_MORLEY")[:2]
    return {
        "rigid": rigid["prediction"]["value"],
        "rigid radius": rigid["prediction"]["radius"],
        "rigid verdict": rigid["verdict"],
        "contracted bound": bound_of(contracted),
        "contracted verdict": contracted["verdict"],
        "wind": tier13b.ETHER_WIND.value,
    }


def galileo_shift():
    """GALILEOS_UNIVERSE's ether shift on turning through a right angle, and its verdict."""
    row = preset_rows("GALILEOS_UNIVERSE")[0]
    return row["prediction"]["value"], row["verdict"]


def twin_clocks():
    """TWIN_PARADOX run to its stop: the traveller's own clock and home's, in seconds."""
    from book_figures.ch24 import _run
    from simulation.presets.evidence import named

    scene = _run("TWIN_PARADOX")
    traveller = scene.proper_time(named(scene, "Travelling twin").id)
    home = scene.proper_time(named(scene, "Home twin").id)
    return traveller, home


def frisch_smith():
    """Frisch and Smith's dilation factor, the record."""
    from simulation.datasets.relativity import RELATIVITY

    return RELATIVITY["time dilation factor of muons from Mount Washington"]


# --- the twins ---------------------------------------------------------------------------------------


def twins_ages():
    """The traveller at 0.8 c for 4 light-years out and back, with a turnaround of 0.1 year of the home
    frame at a steady proper acceleration: (the turnaround's proper time, the traveller's age, home's),
    in years."""
    T = decimal("0.1", DIMENSIONLESS)
    turn = decimal("0.75", DIMENSIONLESS) * T * functions.log(decimal("3", DIMENSIONLESS))
    coasting_home = decimal("10", DIMENSIONLESS) - T
    coasting_own = coasting_home / gamma("0.8")
    return turn, coasting_own + turn, decimal("10", DIMENSIONLESS)


def twins():
    """World lines of the twins on ct against x, in light-years: home's straight up, the traveller's
    out at 0.8 c and back, with yearly marks of each one's own clock."""
    frame = Frame(70, 20, 300, 340, (-0.5, 5.0), (0, 10.4))
    body = [frame.axes(ticks(0, 4, 1), ticks(0, 10, 2), "x, light-years", "ct, years")]
    body.append(line(frame, [(0, 0), (0, 10)], "range", 2.2))
    body.append(line(frame, [(0, 0), (4, 5), (0, 10)], "truth", 2.2))
    home = [(0, k) for k in range(11)]
    body.append(dots(frame, home, "range", 2.8))
    own = [(0.8 * 5 * k / 3, 5 * k / 3) for k in range(4)] + [(4 - 0.8 * 5 * k / 3, 5 + 5 * k / 3) for k in range(1, 4)]
    body.append(dots(frame, own, "truth", 3.4))
    body.append(text(frame.x(0) + 8, frame.y(10) + 4, "home: 10 years", "start", "range", 10))
    body.append(text(frame.x(4) + 8, frame.y(5) + 4, "turnaround", "start", "truth", 10))
    body.append(key(90, 424, [("range", "home, a mark each year of its clock", "dot"),
                              ("truth", "the traveller, a mark each year of its clock", "dot")]))  # fmt: skip
    return svg(420, 470, "The twins' world lines", "".join(body))
