"""Chapter 14's figures, "Waves, and the speed of a push": the chapter's chronology, the
chain's dispersion relation with a short chain's normal modes on it, the speed of sound in
air as Newton, Laplace and the kinetic theory predict it beside the measurements, the falling
slinky's wait against the film, and the error of treating a bar as rigid.

Each function returns one SVG element as text, for {{svg:ch14.NAME}}. The frequencies are
the engine's (physics/oscillation/chain.py), the slinky's collapse time and the rigid
limit's bands its closed forms (closed_form.py, rigid_limit.py), the predictions for air
those of simulation/presets/tier12_piston.py, the measurements those of simulation/datasets.
"""

import math

from book_figures.ch0_marks import (
    Frame,
    decades,
    dots,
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
from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from mathematics.core.units_dynamics import KILOGRAM
from physics.oscillation import chain, closed_form, rigid_limit
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS
from simulation.epistemic.data import compare
from simulation.datasets import find

EVENTS = (
    (1726, "Newton, Principia, 3rd ed., II, props. 48–50: 979 ft/s, then 1142"),
    (1747, "d'Alembert: y = Ψ(t + s) + Γ(t − s) for a string"),
    (1748, "Euler: the string's motion from any starting shape"),
    (1816, "Laplace: the speed times √(c_p/c_v)"),
    (1823, "Moll and van Beek: 332.05 m/s in dry air at 0 °C"),
    (1942, "Hardy, Telfair and Pielemeier: 331.44 m/s"),
    (1993, "Calkin: the falling spring's collapse front"),
    (2012, "Cross and Wheatland film two slinkies at 300 frames/s"),
)


def chronology():
    """The people and the results the chapter treats, on one axis of years."""
    frame = Frame(30, 20, 620, 10, (1700, 2020), (0, 1))
    body = [segment(frame.x(1700), 40, frame.x(2020), 40, "ink-3", 1.2)]
    for year in range(1700, 2021, 50):
        body.append(segment(frame.x(year), 36, frame.x(year), 44, "ink-3", 1.0))
        body.append(text(frame.x(year), 30, str(year), "middle", "ink-2", 10))
    for k, (year, words) in enumerate(EVENTS):
        y = 64 + 20 * k
        body.append(segment(frame.x(year), 40, frame.x(year), y - 4, "ink-3", 0.8, "2 2"))
        body.append(f'<circle cx="{frame.x(year):.1f}" cy="40" r="3" style="fill:var(--range)"/>')
    for k, (year, words) in enumerate(EVENTS):  # the labels over every leader
        y = 64 + 20 * k
        anchor = "start" if year < 1900 else "end"
        dx = 5 if anchor == "start" else -5
        span = 6.1 * (len(words) + 6)
        left = frame.x(year) + dx - (0 if anchor == "start" else span)
        body.append(f'<rect x="{left:.1f}" y="{y - 10}" width="{span:.1f}" height="13" '
                    'style="fill:var(--paper, #fff)"/>')
        body.append(text(frame.x(year) + dx, y, f"{year}  {words}", anchor, "ink", 10))
    return svg(680, 64 + 20 * len(EVENTS), "The chapter's chronology, 1726 to 2012", "".join(body))


# --- the chain ---------------------------------------------------------------------------------

BAR_SPEED = decimal("5200", METRE_PER_SECOND)  # mild steel's bar speed, CRC (simulation/datasets/sound.py)
BAR = decimal("1", METRE)


def bead_chain(count):
    """A_MILLION_BEADS's chain: a 1 kg, 1 m steel bar as `count` beads, k a² / m = c²."""
    spacing = BAR * (1.0 / count)
    bead = decimal("1", KILOGRAM) * (1.0 / count)
    stiffness = bead * (BAR_SPEED / spacing) * (BAR_SPEED / spacing)
    return spacing, bead, stiffness


def lowest_notes(counts=(6, 24)):
    """{count: f_1 in Hz}, the lowest note of a free bar of `count` beads, from its normal
    modes (A9.16)."""
    found = {}
    for count in counts:
        spacing, bead, stiffness = bead_chain(count)
        omega = chain.normal_modes(count, bead, stiffness, "free")[1][0]
        found[count] = omega * (1.0 / (2.0 * math.pi))
    return found


def dispersion():
    """ω(q)/ω_max against q a from 0 to π for a chain, the long-wave line c q beside it, and
    the six-bead bar's free modes on the curve."""
    count = 6
    spacing, bead, stiffness = bead_chain(count)
    top = chain.highest_frequency(bead, stiffness)
    curve = []
    for k in range(0, 121):
        qa = math.pi * k / 120
        omega = chain.dispersion(qa / spacing.value * (1.0 / METRE), spacing, bead, stiffness)
        curve.append((qa, (omega / top).value))
    modes = chain.normal_modes(count, bead, stiffness, "free")
    marks = [(n * math.pi / count, (omega / top).value) for n, (omega, _) in enumerate(modes)]
    frame = Frame(60, 44, 470, 230, (0, math.pi), (0, 1.6))
    body = [title(150, 16, "a chain's angular frequency against its wavenumber")]
    body.append(frame.axes(
        [(0, "0"), (math.pi / 4, "π/4"), (math.pi / 2, "π/2"), (3 * math.pi / 4, "3π/4"), (math.pi, "π")],
        ticks(0, 1.5, 0.5), "q a", "ω / ω_max"))  # fmt: skip
    long_wave = [(0.0, 0.0), (math.pi, math.pi / 2)]
    body.append(line(frame, long_wave, "truth", 1.8, "6 4"))
    body.append(line(frame, curve, "range", 2.4))
    body.append(dots(frame, marks, "range", 4.0))
    for n, (x, y) in enumerate(marks):
        body.append(text(frame.x(x) + 6, frame.y(y) + 14, f"n = {n}", "start", "ink-2", 10))
    body.append(key(300, 214, [("truth", "the continuum, ω = c q", "dash"),
                              ("range", "the chain, 2√(k/m) |sin(q a/2)|"),
                              ("range", "a six-bead free bar's modes", "dot")]))  # fmt: skip
    return svg(560, 316, "The chain's dispersion relation", "".join(body))


# --- sound in air ------------------------------------------------------------------------------


def air_rows():
    """[(words, prediction or None, measurement or None)] for the figure of sound in air."""
    from simulation.presets import tier12_piston as piston

    rows = piston.air_evidence(None)
    found = {}
    for theory, prediction, measurement in rows:
        found.setdefault(theory, prediction)
        found.setdefault(measurement.label, measurement)
    return found


def sound_in_air():
    """The speed of sound in dry air at 0 °C: Newton's isothermal value, Laplace's with the
    two ratios of specific heats of his day, the kinetic theory's γ = 7/5, beside Moll and
    van Beek's cannon of 1823 and Hardy's interferometer of 1942, each measurement with 3σ."""
    found = air_rows()
    predictions = [
        ("Newton, γ = 1", found["Newton's isothermal sound, γ = 1"]),
        ("Laplace, γ = 1.4954 (1816)", found["Laplace 1816, γ = 1.4954 of Delaroche and Bérard"]),
        ("Laplace, γ = 1.3748, Gay-Lussac", found["Laplace with Gay-Lussac and Welter's γ = 1.3748"]),
        ("kinetic theory, γ = 7/5", found["Kinetic theory, γ = 7/5 for a diatomic gas"]),
    ]
    measured = [
        ("Moll and van Beek, 1823", found["dry air at 0 C, Moll and van Beek, 1823"]),
        ("Hardy et al., 1942", found["dry air at 0 C, Hardy, Telfair and Pielemeier"]),
    ]
    rows = len(predictions) + len(measured)
    frame = Frame(200, 34, 340, 26 * rows, (270, 350), (0, rows))
    body = [title(20, 18, "the speed of sound in dry air at 0 °C, m/s")]
    body.append(frame.axes(ticks(270, 350, 20), [], "m/s", ""))
    y = rows - 0.5
    for words, q in predictions:
        body.append(dots(frame, [(q.value, y)], "truth", 4.0))
        body.append(text(190, frame.y(y) + 4, words, "end", "ink", 11))
        body.append(text(frame.x(q.value) + 8, frame.y(y) + 4, number(q.value, 5), "start", "ink-2", 10))
        y -= 1
    for words, m in measured:
        value, sigma = m.value.value, m.sigma.value
        body.append(shade(frame, value - 3 * sigma, value + 3 * sigma, y - 0.3, y + 0.3, "range", 0.25))
        body.append(dots(frame, [(value, y)], "range", 4.0))
        body.append(text(190, frame.y(y) + 4, words, "end", "ink", 11))
        body.append(text(frame.x(value) - 8, frame.y(y) - 8, f"{number(value, 5)} ± {number(sigma, 2)}",
                         "end", "ink-2", 10))  # fmt: skip
        y -= 1
    return svg(560, 34 + 26 * rows + 40, "The speed of sound in air, predicted and measured", "".join(body))


def sound_verdicts():
    """[(theory, measurement label, separation in σ, verdict)] for the text's table."""
    from simulation.presets import tier12_piston as piston

    out = []
    for theory, prediction, measurement in piston.air_evidence(None) + piston.argon_evidence(None):
        result = compare(theory, prediction, measurement)
        out.append((theory, measurement.label, result.separation, result.verdict))
    return out


# --- the slinky --------------------------------------------------------------------------------


def slinky_numbers():
    """Slinky B's collapse time by the ideal model, from its period and from its stretch,
    beside the film: {name: seconds}, with the Earth's pull at its mean radius (A5.27)."""
    rows = find("PENDULUMS").measurements
    mass = rows["Slinky B's mass"].value
    period = rows["Slinky B's observed fundamental period"].value
    measured = rows["Slinky B's collapse time"]
    from_period = closed_form.slinky_collapse_time(mass, mass * 16.0 / (period * period))
    pull = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)
    stretch = decimal("1.14", METRE) - decimal("0.066", METRE)  # Cross and Wheatland, Table I
    from_stretch = closed_form.slinky_collapse_time(mass, mass * pull / (stretch * 2.0))
    crossing = period * 0.25  # the linear wave's crossing, T_0 / 4
    return {
        "period": period,
        "measured": measured,
        "from_period": from_period,
        "from_stretch": from_stretch,
        "crossing": crossing,
        "pull": pull,
        "sigmas": abs(measured.value - from_period).value / measured.sigma.value,
    }


def slinky_verdict():
    """The time slinky B's bottom waits: the film's 0.27 ± 0.01 s with its 3σ band, the ideal
    model from the hanging period and from the hanging stretch, and the linear wave's
    crossing time T_0/4 for comparison."""
    n = slinky_numbers()
    measured = n["measured"]
    value, sigma = measured.value.value, measured.sigma.value
    frame = Frame(220, 34, 320, 130, (0.20, 0.46), (0, 4))
    body = [title(20, 18, "how long slinky B's bottom waits, s")]
    body.append(frame.axes(ticks(0.20, 0.45, 0.05, digits=2), [], "s", ""))
    body.append(shade(frame, value - 3 * sigma, value + 3 * sigma, 3.2, 3.8, "range", 0.22))
    body.append(segment(frame.x(value - sigma), frame.y(3.5), frame.x(value + sigma), frame.y(3.5), "range", 2.2))
    body.append(dots(frame, [(value, 3.5)], "range", 4.0))
    rows = [
        (3.5, "filmed, ± σ and 3σ", None),
        (2.5, "ideal, T₀/√48", n["from_period"].value),
        (1.5, "ideal, from the stretch", n["from_stretch"].value),
        (0.5, "small waves cross, T₀/4", n["crossing"].value),
    ]
    for y, words, x in rows:
        body.append(text(210, frame.y(y) + 4, words, "end", "ink", 11))
        if x is not None:
            ink = "truth" if y > 1 else "ink-2"
            body.append(dots(frame, [(x, y)], ink, 4.0))
            body.append(text(frame.x(x) + 8, frame.y(y) + 4, f"{x:.4f}", "start", "ink-2", 10))
    body.append(text(frame.x(value) + 10, frame.y(3.5) - 8, f"{value} ± {sigma}", "start", "ink-2", 10))
    return svg(560, 210, "The falling slinky's wait, predicted and filmed", "".join(body))


# --- the rigid limit ---------------------------------------------------------------------------


def rigid_bound():
    """The steady push's band (2/3) a τ² against a bar's length, for steel and for a soft rod
    whose sound travels at 5 m/s, each pushed at 1 m/s², beside forward Euler's own
    truncation ½ a dt² at dt = 1 ms."""
    accel = decimal("1", METRE_PER_SECOND_SQUARED)
    lengths = [10.0 ** (k / 10.0) for k in range(-30, 31)]
    frame = Frame(80, 30, 430, 240, (1e-3, 1e3), (1e-14, 1e4), xlog=True, ylog=True)
    body = [title(80, 18, "how far a pushed bar strays from the rigid motion, m")]
    body.append(frame.axes(decades(-3, 3), decades(-14, 4, 3), "the bar's length L, m", ""))
    series = (("range", "5200", "steel, c = 5200 m/s"), ("truth", "5", "a soft rod, c = 5 m/s"))
    for ink, speed, _ in series:
        points = []
        for length in lengths:
            tau = rigid_limit.crossing_time(decimal(repr(length), METRE), decimal(speed, METRE_PER_SECOND))
            band = rigid_limit.steady_push_bound(accel, tau).value
            if 1e-14 <= band <= 1e4:
                points.append((length, band))
        body.append(line(frame, points, ink, 2.2))
    dt = decimal("0.001", SECOND)
    euler = (accel * dt * dt * 0.5).value
    body.append(line(frame, [(1e-3, euler), (1e3, euler)], "ink-2", 1.4, "5 3"))
    crossing = 0.5 * math.sqrt(3.0) * 0.001 * 5200
    body.append(segment(frame.x(crossing), frame.y(euler) - 6, frame.x(crossing), frame.y(euler) + 6, "ink", 1.4))
    body.append(text(frame.x(crossing) + 6, frame.y(euler) + 16, f"L = {number(crossing, 3)} m", "start", "ink-2", 10))
    body.append(key(100, 70, [("range", series[0][2]), ("truth", series[1][2]),
                              ("ink-2", "½ a dt², dt = 1 ms", "dash")]))  # fmt: skip
    return svg(560, 320, "The rigid body's error against a bar's length", "".join(body))


def poisson_from_speeds():
    """Poisson's ratio from the handbook's bulk and bar speeds of mild steel, at the ends of
    their rounding bounds: (low, middle, high)."""
    rows = find("SOUND").measurements
    bulk, rod = rows["mild steel, bulk"], rows["mild steel, bar"]
    a = math.sqrt(3.0)

    def nu(ratio):
        r = ratio * ratio
        return (-(r - 1.0) + math.sqrt((r - 1.0) ** 2 + 8.0 * r * (r - 1.0))) / (4.0 * r)

    b, s = bulk.value.value, rod.value.value
    db, ds = bulk.sigma.value * a, rod.sigma.value * a  # the bound, σ √3
    return nu((b - db) / (s + ds)), nu(b / s), nu((b + db) / (s - ds))


# --- The rewritten Chapter 14, "Rigid bodies" (2026-12-27): its figures are drawn in part2_rigid.py from the runs of
# worlds/book/SPIN_*, LAGRANGE_TOP_* and MOON_LIBRATION*, reduced by part2_rigid_runs.py.

from book_figures.part2_rigid import (  # noqa: E402
    rigid_herpolhode,
    rigid_inertia_ellipse,
    rigid_libration,
    rigid_polhodes,
    rigid_three_spins,
    rigid_top_path,
)


def dzhanibekov_flip() -> str:
    """Integrate Euler's torque-free ODEs near the intermediate axis (I = 1, 2, 3) via RK4 and compare against tanh(lambda t)."""
    from book_figures._late_plots import SERIES, plot_curves

    i1, i2, i3 = 1.0, 2.0, 3.0
    lam = math.sqrt((i2 - i1) * (i3 - i2) / (i1 * i3))  # 1/sqrt(3) = 0.57735
    w1, w2, w3 = 0.02, 1.0, 0.0
    dt = 0.02
    steps = 900  # t from 0 to 18 s
    pts_w1, pts_w2, pts_w3 = [], [], []
    t_cross = None
    for step in range(steps + 1):
        t = step * dt
        pts_w1.append((t, w1))
        pts_w2.append((t, w2))
        pts_w3.append((t, w3))
        if t_cross is None and w2 < 0.0:
            t_cross = t

        def rhs(a1: float, a2: float, a3: float) -> tuple[float, float, float]:
            return (
                (i2 - i3) * a2 * a3 / i1,
                (i3 - i1) * a3 * a1 / i2,
                (i1 - i2) * a1 * a2 / i3,
            )

        k1 = rhs(w1, w2, w3)
        k2 = rhs(w1 + 0.5 * dt * k1[0], w2 + 0.5 * dt * k1[1], w3 + 0.5 * dt * k1[2])
        k3 = rhs(w1 + 0.5 * dt * k2[0], w2 + 0.5 * dt * k2[1], w3 + 0.5 * dt * k2[2])
        k4 = rhs(w1 + dt * k3[0], w2 + dt * k3[1], w3 + dt * k3[2])
        w1 += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        w2 += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        w3 += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

    t0 = t_cross if t_cross is not None else 7.8
    pts_sep = [(t, -math.tanh(lam * (t - t0))) for t, _ in pts_w2 if t <= t0 + 4.5]
    return plot_curves(
        "ch14-dzhanibekov-flip",
        f"Euler RK4 intermediate-axis flip (I = 1, 2, 3, λ = 1/√3 = {lam:.3f}) vs separatrix −tanh(λ(t − t*))",
        "dimensionless time Ω t",
        "body angular velocity ω_k / Ω",
        [
            ("ω₂(t) (intermediate axis reversing ±1)", pts_w2, SERIES[0], None),
            ("ω₁(t) (minor-axis surge during flip)", pts_w1, SERIES[1], "4 3"),
            ("ω₃(t) (major-axis surge during flip)", pts_w3, SERIES[2], "2 2"),
            ("Separatrix −tanh(λ (t − t*))", pts_sep, SERIES[6], "6 2"),
        ],
        x_bounds=(0.0, 18.0),
        y_bounds=(-1.2, 1.45),
    )
