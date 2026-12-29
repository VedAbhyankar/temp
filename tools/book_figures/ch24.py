"""Chapter 24's figures and numbers, "Spacetime dynamics": Newton's electron that passes c,
Bertozzi's electrons timed and weighed in heat, the momentum that every frame conserves (Lewis
and Tolman's balls, a sticking collision seen from two frames, the 4-momentum), the energy from
the work of a force, Einstein's flashes of 1905 and Rainville's test of E = m c², the speed of
every force (Laplace's bound, the retarded pull, steel's sound, GW170817), Newton's slow limit
with its bound, and the clocks of GPS, NTS-2 and Hafele and Keating.

Each function returns one SVG element as text, for {{svg:ch24.NAME}}, or a number the text reads
by {{eval:...}}. The arithmetic is Tier 13b's (physics/relativity/special/), the constants are
CODATA 2022's record, the measurements the records of simulation/datasets/, and the runs those
of the presets the text names.
"""

import functools
import math

from book_figures.ch0_marks import (
    Frame,
    arrow,
    bar,
    dots,
    key,
    line,
    number,
    segment,
    svg,
    text,
    ticks,
)
from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal, sqrt
from physics.kinematics.records import CODATA_2022
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.relativity.special import limits
from physics.relativity.special.lorentz import (
    Boost,
    add_velocities,
    gamma_of_speed,
    gamma_minus_one,
)
from mathematics.geometry.spacetime import C, FourVector

MEV = decimal("1.602176634e-13", DIMENSIONLESS)  # joules in one MeV, exact since 2019
E_CHARGE = 1.602176634e-19  # C, exact since 2019
DAY = 86400.0  # s
CENTURY = 36525.0 * DAY  # a Julian century, s
YEAR = 365.25 * DAY  # a Julian year, s
AU = decimal("149597870700", METRE)  # exact, IAU 2012
SPEED = METRE / SECOND


def _beta(fraction):
    """A speed, as a share of c given in decimal text, as a Vector2 along x."""
    return Vector2(decimal(fraction, DIMENSIONLESS) * C, 0.0 * C)


@functools.lru_cache(maxsize=None)
def _run(key_):
    """A preset's scene, run to its stop."""
    from simulation import presets

    scene = presets.load(presets.find_preset(key_))
    scene.run()
    return scene


@functools.lru_cache(maxsize=None)
def evidence(key_):
    """The rows a preset sets beside its measurements, as the sandbox shows them."""
    from simulation import presets
    from simulation.observables import readings

    return readings.evidence(_run(key_), presets.find_preset(key_))


def record(label, dataset="relativity"):
    """One measurement of a dataset, by its label."""
    import importlib

    module = importlib.import_module(f"simulation.datasets.{dataset}")
    found = getattr(module, dataset.upper())
    return found[label]


# --- the electron of the opening ----------------------------------------------------------------


def electron_rest_energy_mev():
    """m_e c² in MeV, from CODATA 2022's electron mass and the exact c and e."""
    m = CODATA_2022["electron mass"].value
    return m * C * C / (MEV * decimal("1", METRE * METRE / (SECOND * SECOND)) * decimal("1", m.dimension))


def runaway():
    """Newton's electron from rest in 1 MV/m: (the time it reaches c, in s; how far it has gone
    then, in m; its speed over c as it leaves the plates a metre on). a = e E/m."""
    m = CODATA_2022["electron mass"].value.value
    a = E_CHARGE * 1e6 / m
    t = C.value / a
    rest = electron_rest_energy_mev().value
    return t, 0.5 * a * t * t, math.sqrt(2.0 / rest)


def megavolt():
    """An electron from rest through 1 MV over 1 m: (γ, v/c, the time to cross, in s), the time
    from p = e E t, p = m c √(γ² − 1)."""
    k = decimal("1", DIMENSIONLESS) / electron_rest_energy_mev()
    g = 1.0 + k
    m = CODATA_2022["electron mass"].value.value
    gv = g.value
    return g, sqrt(1.0 - 1.0 / (g * g)), m * C.value * math.sqrt(gv * gv - 1.0) / (E_CHARGE * 1e6)


# --- Bertozzi ---------------------------------------------------------------------------------------


def speeds_squared(kinetic_mev):
    """(Newton's (v/c)² = 2K/(m c²), Einstein's (v/c)² = 1 − 1/γ² with γ = 1 + K/(m c²)), for a
    kinetic energy given in MeV as a decimal text."""
    k = decimal(kinetic_mev, DIMENSIONLESS) / electron_rest_energy_mev()
    newton = 2.0 * k
    g = 1.0 + k
    return newton, 1.0 - 1.0 / (g * g)


def bertozzi_table():
    """Table I as printed, each row with its reduction: (K in MeV, the time printed in s,
    (v/c)² printed, (8.4 m/(t c))² recomputed, the σ of that (v/c)² from the time's σ)."""
    from simulation.datasets.relativity import (
        BERTOZZI_ENERGIES_MEV,
        BERTOZZI_FLIGHT_TIMES,
        BERTOZZI_SPEEDS_SQUARED,
    )

    sigma_t = time_sigma()
    rows = []
    for k, t, b2 in zip(BERTOZZI_ENERGIES_MEV, BERTOZZI_FLIGHT_TIMES, BERTOZZI_SPEEDS_SQUARED):
        reduced = (8.4 / (float(t) * C.value)) ** 2
        rows.append((k, float(t), float(b2), reduced, 2.0 * reduced * sigma_t / float(t)))
    return rows


def time_sigma():
    """The flight time's standard uncertainty, s: the bound 7 × 10⁻¹⁰ s read as rectangular."""
    return record("Bertozzi flight time at 0.5 MeV").sigma.value


def bertozzi_verdicts():
    """The ten rows of flight times from the run of ELECTRONS_AT_THE_ULTIMATE_SPEED, in order:
    for each energy, (Einstein's predicted time, its separation in σ), then Newton's."""
    rows = evidence("ELECTRONS_AT_THE_ULTIMATE_SPEED")[:10]
    return [(r["prediction"]["value"], r["prediction"]["radius"], r["separation"]) for r in rows]


def calorimetry():
    """The calorimeter at the 1.5 and 4.5 MeV settings, reduced from Bertozzi's p. 555: for each,
    (deflection in divisions, joules, electrons counted, MeV an electron), and the verdict rows
    (e V's separation, Newton's ½ m v² at the timed speed and its separation)."""
    from simulation.datasets.relativity import (
        BERTOZZI_COULOMBS_PER_COUNT,
        BERTOZZI_COUNTS,
        BERTOZZI_DEFLECTIONS,
        BERTOZZI_JOULES_PER_DIVISION,
    )

    electrons = float(BERTOZZI_COUNTS) * float(BERTOZZI_COULOMBS_PER_COUNT) / E_CHARGE
    rows = []
    for d in BERTOZZI_DEFLECTIONS:
        joules = float(d) * float(BERTOZZI_JOULES_PER_DIVISION)
        rows.append((float(d), joules, electrons, joules / electrons / MEV.value))
    found = evidence("ELECTRONS_AT_THE_ULTIMATE_SPEED")[10:]
    verdicts = [(r["prediction"]["value"], r["separation"]) for r in found]
    return rows, verdicts


def bertozzi():
    """(v/c)² against the kinetic energy: Newton's straight line, Einstein's curve below 1, and
    Bertozzi's five printed points with the bars their times allow."""
    frame = Frame(70, 26, 440, 230, (0, 16), (0, 2.2))
    body = [frame.axes(ticks(0, 15, 5), ticks(0, 2, 0.5, digits=1), "kinetic energy, MeV", "(v/c)²")]
    rest = electron_rest_energy_mev().value
    newton = [(k / 10, 2 * (k / 10) / rest) for k in range(0, 161) if 2 * (k / 10) / rest <= 2.2]
    einstein = [(k / 10, 1 - 1 / (1 + (k / 10) / rest) ** 2) for k in range(0, 161)]
    body.append(line(frame, newton, "refuse", 1.8, "6 4"))
    body.append(line(frame, einstein, "range", 2.0))
    body.append(segment(frame.x(0), frame.y(1), frame.x(16), frame.y(1), "ink-3", 1.0, "2 3"))
    body.append(text(frame.x(15.8), frame.y(1) - 6, "the speed of light", "end", "ink-3", 10))
    pts = []
    for k, _, b2, _, s in bertozzi_table():
        body.append(bar(frame, float(k), b2 - s, b2 + s, "truth", 1.2, 3.0))
        pts.append((float(k), b2))
    body.append(dots(frame, pts, "truth", 4.0))
    body.append(key(90, 322, [("refuse", "Newton: (v/c)² = 2K/(m c²)", "dash"),
                              ("range", "Einstein: (v/c)² = 1 − 1/(1 + K/(m c²))²"),
                              ("truth", "Bertozzi's (v/c)² as printed, with ± 1σ from his times", "dot")]))  # fmt: skip
    return svg(540, 380, "Bertozzi's electrons against Newton's and Einstein's speeds", "".join(body))


def bertozzi_apparatus():
    """Bertozzi's apparatus in outline: the Van de Graaff, the linear accelerator used for the two
    highest energies, the 8.4 m flight path between two pick-ups timed on an oscilloscope, and the
    aluminium disc whose warming a thermocouple read."""
    body = []
    y = 120.0
    body.append(f'<rect x="20" y="{y - 30:.1f}" width="80" height="60" rx="8" style="fill:none;stroke:var(--ink)"/>')
    body.append(text(60, y - 38, "Van de Graaff", "middle", "ink-2", 10))
    body.append(f'<rect x="110" y="{y - 12:.1f}" width="60" height="24" style="fill:none;stroke:var(--ink-2);stroke-dasharray:4 3"/>')
    body.append(text(140, y + 30, "linear accelerator", "middle", "ink-2", 10))
    body.append(text(140, y + 43, "(4.5 and 15 MeV)", "middle", "ink-3", 9))
    body.append(arrow(100, y, 380, 0, "range", 2.0, 8))
    for x, words in ((190, "pick-up A"), (470, "pick-up B")):
        body.append(f'<rect x="{x - 6:.1f}" y="{y - 16:.1f}" width="12" height="32" style="fill:var(--wash, #eef3fb);stroke:var(--ink)"/>')
        body.append(text(x, y - 24, words, "middle", "ink-2", 10))
    body.append(segment(190, y + 44, 470, y + 44, "ink-2", 1.0))
    body.append(segment(190, y + 39, 190, y + 49, "ink-2", 1.0))
    body.append(segment(470, y + 39, 470, y + 49, "ink-2", 1.0))
    body.append(text(330, y + 60, "8.4 m of flight", "middle", "ink-2", 11))
    body.append(f'<rect x="490" y="{y - 22:.1f}" width="12" height="44" style="fill:var(--refuse);fill-opacity:0.35;stroke:var(--refuse)"/>')
    body.append(text(496, y + 36, "aluminium disc", "middle", "refuse", 10))
    body.append(text(496, y + 49, "and thermocouple", "middle", "refuse", 10))
    body.append(segment(190, y + 16, 190, y + 90, "ink-3", 1.0, "3 3"))
    body.append(segment(470, y + 16, 470, y + 90, "ink-3", 1.0, "3 3"))
    body.append(f'<rect x="250" y="{y + 82:.1f}" width="160" height="40" style="fill:none;stroke:var(--ink)"/>')
    body.append(text(330, y + 106, "oscilloscope: the two pulses", "middle", "ink-2", 10))
    body.append(segment(190, y + 90, 250, y + 100, "ink-3", 1.0, "3 3"))
    body.append(segment(470, y + 90, 410, y + 100, "ink-3", 1.0, "3 3"))
    return svg(540, 260, "Bertozzi's apparatus in outline", "".join(body))


# --- momentum in two frames -------------------------------------------------------------------------


def lewis_tolman(fraction="0.6"):
    """Lewis and Tolman's balls: the share √(1 − β²) by which each observer finds the other's
    ball's change of transverse velocity smaller than his own's, at relative speed β c."""
    return 1.0 / gamma_of_speed(decimal(fraction, DIMENSIONLESS) * C)


def two_frames():
    """Two 1 kg balls at ±0.6 c that stick, in their centre-of-momentum frame S and in the frame
    S′ of the left ball. Returns a dict of numbers in units of kg, c: the right ball's speed in
    S′, Newton's sum of m v before and after in S′ (masses adding to 2 kg), and the 4-momenta
    (E/c, p) of each ball, of the total before and of the composite after, in both frames."""
    one = decimal("1", KILOGRAM)
    left, right = _beta("0.6"), -1.0 * _beta("0.6")
    # S is the centre of momentum: the left ball moves at +0.6 c, the right at −0.6 c.

    def four(mass, v):
        g = gamma_of_speed(v.magnitude())
        return FourVector.of(g * mass * C, g * mass * v)

    p1, p2 = four(one, left), four(one, right)
    whole = p1 + p2
    from physics.relativity.special.collisions import rest_mass

    m_after = rest_mass(whole)
    boost = Boost(left)  # to S′, the frame in which the left ball is at rest
    q1, q2 = boost.four_vector(p1), boost.four_vector(p2)
    after = boost.four_vector(FourVector.of(m_after * C, 0.0 * whole.space_part))
    w = add_velocities(-1.0 * left, right).magnitude() / C  # the right ball's speed in S′
    u = add_velocities(-1.0 * left, Vector2(0.0 * C, 0.0 * C)).magnitude() / C  # the composite's

    def in_c(fv):
        return (fv.time_part / (one * C)).value, (fv.space_part.components[0] / (one * C)).value

    return {
        "w": w.value,
        "u": u.value,
        "newton_before": w.value,
        "newton_after": 2.0 * u.value,
        "rest_mass": (m_after / one).value,
        "S": (in_c(p1), in_c(p2), in_c(whole)),
        "S'": (in_c(q1), in_c(q2), in_c(q1 + q2), in_c(after)),
    }


def two_frames_figure():
    """The sticking collision in two frames: the balls before and the composite after, with each
    velocity, and the sums of Newton's m v and of γ m v in the frame S′."""
    n = two_frames()
    body = []
    for row, (label, before, after) in enumerate((
        ("S: the centre of momentum", ((-1, "+0.6 c"), (1, "−0.6 c")), "at rest, 2.5 kg"),
        ("S′: the left ball at rest", ((-1, "0"), (1, f"−{number(n['w'], 4)} c")), f"−0.6 c, 2.5 kg"),
    )):  # fmt: skip
        y = 60 + row * 130
        body.append(text(20, y - 34, label, "start", "ink", 11))
        body.append(text(150, y - 16, "before", "middle", "ink-3", 10))
        body.append(text(430, y - 16, "after", "middle", "ink-3", 10))
        for (side, words), cx in zip(before, (100, 200)):
            body.append(f'<circle cx="{cx}" cy="{y}" r="12" style="fill:none;stroke:var(--ink)"/>')
            if words != "0":
                body.append(arrow(cx, y + 24, -side * 40, 0, "range", 1.8, 6))
            body.append(text(cx, y + 46, words, "middle", "ink-2", 10))
        body.append(segment(300, y - 24, 300, y + 40, "ink-3", 0.8, "3 3"))
        body.append(f'<circle cx="430" cy="{y}" r="15" style="fill:none;stroke:var(--ink)"/>')
        if row == 1:
            body.append(arrow(430, y + 26, -40, 0, "range", 1.8, 6))
        body.append(text(430, y + 46, after, "middle", "ink-2", 10))
    y = 330
    body.append(text(20, y, f"In S′, Newton's m v: {number(-n['newton_before'], 4)} kg c before, "
                            f"{number(-n['newton_after'], 3)} kg c after.", "start", "refuse", 11))  # fmt: skip
    body.append(text(20, y + 20, f"In S′, γ m v: {number(n[chr(83) + chr(39)][2][1], 4)} kg c before, "
                                 f"{number(n[chr(83) + chr(39)][3][1], 4)} kg c after.", "start", "range", 11))  # fmt: skip
    return svg(540, 360, "A sticking collision seen from two frames", "".join(body))


def mass_shell():
    """The 4-momenta of the sticking collision in the plane of p and E/c: the hyperbolas of rest
    mass 1 kg and 2.5 kg, and in each frame the two balls' 4-momenta added head to tail."""
    n = two_frames()
    frame = Frame(70, 20, 420, 300, (-2.2, 2.2), (0, 3.5))
    body = [frame.axes(ticks(-2, 2, 1), ticks(0, 3, 1), "p, kg c", "E/c, kg c")]
    for m, ink in ((1.0, "ink-3"), (2.5, "ink-3")):
        pts = [(p / 50, math.sqrt(m * m + (p / 50) ** 2)) for p in range(-110, 111)]
        pts = [(a, b) for a, b in pts if b <= 3.5]
        body.append(line(frame, pts, ink, 1.0, "3 3"))
    body.append(text(frame.x(1.9), frame.y(math.sqrt(1 + 1.9 ** 2)) - 6, "m = 1 kg", "end", "ink-3", 10))
    body.append(text(frame.x(-0.05), frame.y(2.5) - 6, "M = 2.5 kg", "end", "ink-3", 10))

    def vec(a, b, ink):
        x0, y0, x1, y1 = frame.x(a[1]), frame.y(a[0]), frame.x(b[1]), frame.y(b[0])
        return arrow(x0, y0, x1 - x0, y1 - y0, ink, 2.0, 7)

    s1, s2, _ = n["S"]
    body.append(vec((0, 0), s1, "range"))
    body.append(vec(s1, (s1[0] + s2[0], s1[1] + s2[1]), "range"))
    q1, q2, _, after = n["S'"]
    body.append(vec((0, 0), q1, "truth"))
    body.append(vec(q1, (q1[0] + q2[0], q1[1] + q2[1]), "truth"))
    body.append(dots(frame, [(0, 2.5), (after[1], after[0])], "ink", 3.5))
    body.append(key(90, 380, [("range", "in S: (1.25, ±0.75) for each ball, the sum (2.5, 0)"),
                              ("truth", f"in S′: (1, 0) and ({number(q2[0], 4)}, {number(q2[1], 4)}), the sum ({number(after[0], 4)}, {number(after[1], 4)})")]))  # fmt: skip
    return svg(540, 420, "The sticking collision's 4-momenta in two frames", "".join(body))


def lewis_tolman_figure():
    """Lewis and Tolman's two balls, in the frame of observer A: A's ball goes up and back at
    1 cm/s; B's ball, carried along at v, goes down and back at √(1 − β²) cm/s across."""
    body = []
    body.append(text(20, 24, "Seen by A: A's ball at rest along x, B's carried along at v", "start", "ink", 11))
    body.append(segment(40, 150, 500, 150, "ink-3", 0.8, "2 3"))
    body.append(text(505, 154, "x", "start", "ink-3", 11))
    body.append(f'<circle cx="200" cy="200" r="11" style="fill:none;stroke:var(--range);stroke-width:1.6"/>')
    body.append(text(180, 230, "A's ball", "end", "range", 10))
    body.append(arrow(200, 186, 0, -26, "range", 1.8, 6))
    body.append(text(210, 175, "1 cm/s across, before", "start", "range", 10))
    body.append(f'<circle cx="260" cy="100" r="11" style="fill:none;stroke:var(--truth);stroke-width:1.6"/>')
    body.append(text(280, 80, "B's ball", "start", "truth", 10))
    body.append(arrow(274, 100, 70, 0, "ink-3", 1.4, 6))
    body.append(text(350, 104, "v along x", "start", "ink-3", 10))
    body.append(arrow(260, 114, 0, 20, "truth", 1.8, 6))
    body.append(text(250, 134, "√(1 − β²) cm/s across", "end", "truth", 10))
    body.append(text(20, 270, "A's second is B's second; B's moving second is longer by γ, so B's", "start", "ink-2", 10))
    body.append(text(20, 286, "1 cm/s is √(1 − β²) cm/s on A's clock, and the change across in a", "start", "ink-2", 10))
    body.append(text(20, 302, "glancing bounce is smaller for B's ball by the same share.", "start", "ink-2", 10))
    return svg(540, 316, "Lewis and Tolman's balls, seen from A's frame", "".join(body))


def steady_force():
    """Under a steady force the proper velocity u grows in a straight line, u = (F/m) t, and the
    speed v = u/√(1 + u²/c²) approaches c without reaching it; Newton reads u as the speed."""
    frame = Frame(70, 26, 420, 220, (0, 5), (0, 3))
    body = [frame.axes(ticks(0, 5, 1), ticks(0, 3, 1), "time, in units of c m/F", "speed over c")]
    body.append(line(frame, [(0, 0), (3, 3)], "refuse", 1.8, "6 4"))
    body.append(line(frame, [(t / 20, (t / 20) / math.sqrt(1 + (t / 20) ** 2)) for t in range(0, 101)], "range", 2.0))
    body.append(segment(frame.x(0), frame.y(1), frame.x(5), frame.y(1), "ink-3", 1.0, "2 3"))
    body.append(text(frame.x(4.9), frame.y(1) - 6, "c", "end", "ink-3", 11))
    body.append(key(90, 290, [("refuse", "Newton: v = (F/m) t, the proper velocity read as a speed", "dash"),
                              ("range", "Einstein: v = u/√(1 + u²/c²), u = (F/m) t")]))  # fmt: skip
    return svg(520, 330, "A steady force: the proper velocity grows, the speed approaches c", "".join(body))


# --- mass and energy -------------------------------------------------------------------------------------


def stuck_balls():
    """Two 1 kg balls meeting head-on at 0.6 c and sticking: (γ, the pair's rest mass in kg, the
    kinetic energy turned to heat in joules)."""
    g = gamma_of_speed(decimal("0.6", DIMENSIONLESS) * C)
    mass = 2.0 * g
    heat = (mass - 2.0) * (C * C).value
    return g, mass, heat


def flashes(fraction="0.6"):
    """Einstein's flashes seen from a frame moving at β: (the exact loss of kinetic energy over
    L, γ − 1; his first order, β²/2; the share the first order leaves out)."""
    g1 = gamma_minus_one(_beta_proper(fraction)).value
    half = 0.5 * float(fraction) ** 2
    return g1, half, 1.0 - half / g1


def _beta_proper(fraction):
    from physics.relativity.special.lorentz import proper_velocity

    return proper_velocity(_beta(fraction))


def flashes_figure():
    """Einstein's body sends two flashes of L/2 each, opposite ways, at rest in one frame; in a
    frame where it moves at v the flashes carry L/2 times γ(1 ± β), together γ L."""
    body = []
    for row, (label, left, right, moving) in enumerate((
        ("In the body's frame", "L/2", "L/2", False),
        ("In a frame where the body moves at v", "γ (1 − β) L/2", "γ (1 + β) L/2", True),
    )):  # fmt: skip
        y = 60 + 110 * row
        body.append(text(20, y - 30, label, "start", "ink", 11))
        body.append(f'<rect x="250" y="{y - 14}" width="40" height="28" style="fill:none;stroke:var(--ink)"/>')
        body.append(arrow(246, y, -150, 0, "truth", 1.8, 7))
        body.append(arrow(294, y, 150, 0, "truth", 1.8, 7))
        body.append(text(160, y - 8, left, "middle", "truth", 10))
        body.append(text(380, y - 8, right, "middle", "truth", 10))
        if moving:
            body.append(arrow(250, y + 28, 40, 0, "range", 1.6, 6))
            body.append(text(296, y + 32, "v", "start", "range", 10))
    body.append(text(20, 250, "The flashes' energies sum to L in the first frame and to γ L in the second.", "start", "ink-2", 10))
    return svg(540, 264, "Einstein's flashes in two frames", "".join(body))


def rainville():
    """(1 − Δ(m c²)/E as measured, its σ, the separation of E = m c²'s zero from it in σ)."""
    m = record("Rainville 2005: 1 - Delta(m c^2)/E")
    return m.value.value, m.sigma.value, abs(m.value.value) / m.sigma.value


# --- the speed of every force ----------------------------------------------------------------------------

# Laplace, Traité IV, Livre X, ch. VII, no. 22 (the GRAVITY_SPEED record's note): the Moon's
# secular equation in a century, and the aberration, in centesimal seconds (400 grades to the
# circle, 100 minutes to the grade, 100 seconds to the minute).
LAPLACE_SECULAR_CENTESIMAL = 31.424757
LAPLACE_ABERRATION_CENTESIMAL = 62.5


def centesimal_to_sexagesimal(seconds):
    """Seconds of the centesimal division as seconds of arc: 360 × 3600 / (400 × 10⁴)."""
    return seconds * 360 * 3600 / (400 * 1e4)


def laplace():
    """(the secular equation in arcseconds, the aberration in arcseconds, the bound c_g/c ≥ ...)."""
    bound = record("Laplace 1805: c / c_g of a pull carried by a finite stream", "gravity_speed")
    return (
        centesimal_to_sexagesimal(LAPLACE_SECULAR_CENTESIMAL),
        centesimal_to_sexagesimal(LAPLACE_ABERRATION_CENTESIMAL),
        1.0 / bound.value.value,
    )


def retarded_spiral():
    """The Earth pulled toward the Sun's retarded place, in the Earth's frame: (the Sun's pull
    g = G M/a², m/s²; the orbital speed v, m/s; the lean v/c; da/dt = 2 v²/c, m/s; the growth
    of a in a century over a; the e-folding time of a, c/(2 g), in years)."""
    from physics.gravitation.units import SUN_GM

    g = (SUN_GM / (AU * AU)).value
    v = sqrt(SUN_GM / AU).value
    c = C.value
    rate = 2 * v * v / c
    return g, v, v / c, rate, rate * CENTURY / AU.value, c / (2 * g) / YEAR


def gw170817():
    """|c_g − c|/c of GW170817's waves, the bound as recorded."""
    return record("GW170817: |c_g - c| / c of gravitational waves", "gravity_speed").value.value


def steel():
    """Mild steel's bar speed of sound and its σ, m/s; c_s/c; a kilometre's push time L/c_s and
    light's L/c, s."""
    m = record("mild steel, bar", "sound")
    cs = m.value.value
    return cs, m.sigma.value, cs / C.value, 1000.0 / cs, 1000.0 / C.value


def sun_news():
    """d/c for one astronomical unit, 149 597 870 700 m exactly: the time the news of the Sun's
    move takes to reach the Earth."""
    return AU / C


def retarded_figure():
    """The pull toward the retarded place: the source's place when the news left, its present
    place, the attracted body, the lean v_s/c and the part of the pull across the line."""
    body = []
    sx, sy = 120, 200
    px, py = 120 + 70, 200
    bx, by = 430, 80
    body.append(f'<circle cx="{sx}" cy="{sy}" r="12" style="fill:none;stroke:var(--ink-3);stroke-dasharray:3 2"/>')
    body.append(text(sx, sy + 32, "where the source was", "middle", "ink-3", 10))
    body.append(text(sx, sy + 45, "when the news left", "middle", "ink-3", 10))
    body.append(f'<circle cx="{px}" cy="{py}" r="12" style="fill:var(--wash, #eef3fb);stroke:var(--ink)"/>')
    body.append(text(px + 18, py + 32, "where it is now", "start", "ink-2", 10))
    body.append(arrow(sx + 14, sy - 18, 50, 0, "range", 1.6, 6))
    body.append(text(sx + 40, sy - 26, "v_s d/c", "middle", "range", 10))
    body.append(f'<circle cx="{bx}" cy="{by}" r="9" style="fill:none;stroke:var(--ink)"/>')
    body.append(text(bx + 14, by - 10, "the attracted body", "start", "ink-2", 10))
    body.append(segment(bx, by, sx, sy, "truth", 1.2, "5 3"))
    body.append(segment(bx, by, px, py, "ink-3", 1.0, "2 3"))
    dx, dy = sx - bx, sy - by
    r = math.hypot(dx, dy)
    body.append(arrow(bx, by, 110 * dx / r, 110 * dy / r, "truth", 2.0, 7))
    body.append(text(bx - 20, by - 18, "the pull, along the line to the old place", "end", "truth", 10))
    body.append(text(bx + 14, by + 8, "the two lines differ by the lean v_s/c", "start", "ink-2", 10))
    return svg(640, 270, "A pull aimed at the retarded place", "".join(body))


# --- Newton's limit --------------------------------------------------------------------------------------


def newton_threshold(share="1e-3"):
    """The speed over c at which γ − 1, Newton's share of error in the speed, reaches `share`."""
    g = 1.0 + decimal(share, DIMENSIONLESS)
    return sqrt(1.0 - 1.0 / (g * g))


def car_error():
    """γ − 1 for a car at 30 m/s."""
    from physics.relativity.special.lorentz import proper_velocity

    v = Vector2(decimal("30", SPEED), 0.0 * C)
    return gamma_minus_one(proper_velocity(v))


def shares(fraction):
    """Newton's four shares of error at β (speed, momentum, kinetic energy, clock), from
    physics/relativity/special/limits.py."""
    v = _beta(fraction)
    from physics.relativity.special.lorentz import proper_velocity

    return (
        limits.speed_error(proper_velocity(v)).value,
        limits.momentum_error(v).value,
        limits.kinetic_energy_error(v).value,
        limits.clock_error(v).value,
    )


def kinetic_bounds(beta_value):
    """The bounds of the Taylor remainder: (3/8) β⁴ ≤ γ − 1 − β²/2 ≤ (3/8) β⁴ (1 − β²)^(−5/2), as
    (lower, the exact γ − 1 − β²/2, upper), worked in floats for a moderate β."""
    x = beta_value * beta_value
    exact = 1.0 / math.sqrt(1.0 - x) - 1.0 - 0.5 * x
    return 0.375 * x * x, exact, 0.375 * x * x * (1.0 - x) ** -2.5


def newton_error():
    """Newton's shares of error against β on logarithmic axes, with the speeds of the text
    marked: the car, the Earth's orbit, a GPS satellite, the opening's electron."""
    frame = Frame(80, 20, 420, 260, (1e-8, 1.0), (1e-17, 10.0), xlog=True, ylog=True)
    from book_figures.ch0_marks import decades

    body = [frame.axes(decades(-8, 0, 2), decades(-16, 0, 4), "speed over c, β", "share of error")]
    betas = [10 ** (-8 + k / 20) for k in range(0, 160)] + [0.95, 0.99]
    gm1 = [(b, (1 / math.sqrt(1 - b * b) - 1) if b > 1e-4 else 0.5 * b * b) for b in betas]
    kin = []
    for b in betas:
        g = 1 / math.sqrt(1 - b * b)
        g1 = (g - 1) if b > 1e-4 else 0.5 * b * b * (1 + 0.75 * b * b)
        kin.append((b, (2 * g + 1) * g1 / (2 * g * g) if b > 1e-4 else 0.75 * b * b))
    body.append(line(frame, gm1, "range", 2.0))
    body.append(line(frame, kin, "truth", 2.0, "6 3"))
    marks = (
        (30 / C.value, "a car at 30 m/s"),
        (retarded_spiral()[2], "the Earth's orbit"),
        (3873.83 / C.value, None),
        (megavolt()[1].value, "the electron at 1 MeV"),
    )
    for b, words in marks:
        y = 0.5 * b * b if b < 1e-4 else 1 / math.sqrt(1 - b * b) - 1
        body.append(dots(frame, [(b, y)], "ink", 3.2))
        if words:
            anchor, dx = ("end", -8) if b > 0.1 else ("start", 6)
            body.append(text(frame.x(b) + dx, frame.y(y) + 14, words, anchor, "ink-2", 10))
    body.append(segment(frame.x(1e-8), frame.y(1e-3), frame.x(1.0), frame.y(1e-3), "ink-3", 0.8, "2 3"))
    body.append(text(frame.x(1.2e-8), frame.y(1e-3) - 5, "10⁻³", "start", "ink-3", 10))
    body.append(key(100, 350, [("range", "γ − 1: the speed's share, and the clock's"),
                               ("truth", "the kinetic energy's share, (2γ + 1)(γ − 1)/(2γ²)", "dash")]))  # fmt: skip
    return svg(540, 390, "Newton's share of error at each speed", "".join(body))


# --- the clocks ------------------------------------------------------------------------------------------


def gps_loss():
    """A GPS clock's loss per day to its speed on a circular orbit of Ashby's a0: (the orbital
    speed, v²/(2c²) × 86 400 s), with the Earth's TT-compatible G M."""
    from physics.gravitation.units import EARTH_GM

    a = record("GPS orbit's semi-major axis").value
    v2 = EARTH_GM / a
    return sqrt(v2), v2 / (2.0 * C * C) * decimal("86400", SECOND)


def gps_run():
    """The run of GPS_CLOCK: the satellite clock's lag behind the scene's after a day, s."""
    from simulation.observables import readings

    return readings.relativity(_run("GPS_CLOCK"))["bodies"][0]["lag"]


def ashby():
    """Ashby's budget, in μs a day: (the speed's loss, G M/(2 a c²); the height's gain,
    −G M/(a c²) − Φ0/c²; the whole gain; the frequency set before launch, Hz)."""
    three_halves = record("3 G M/(2 a c^2) for a GPS orbit").value.value
    phi = record("the geoid's effective potential over c^2").value.value
    speed = three_halves / 3.0
    height = -2.0 * speed - phi
    whole = -record("GPS clock's fractional rate offset").value.value
    f = record("GPS clock's frequency set before launch").value.value
    return speed * DAY * 1e6, height * DAY * 1e6, whole * DAY * 1e6, f


def nts2():
    """NTS-2's rate over the ground's and the run's three predictions, in parts in 10¹²:
    (measured, the speed alone, with the height, general relativity's)."""
    rows = evidence("GPS_CLOCK")
    measured = rows[0]["measured"]["value"]
    return (measured * 1e12,) + tuple(r["prediction"]["value"] * 1e12 for r in rows)


# Hafele and Keating's predicted totals, with their uncertainties, in ns (the HAFELE_KEATING
# records' notes): eastward −40 ± 23, westward 275 ± 21.
HAFELE_PREDICTED = {"east": (-40e-9, 23e-9), "west": (275e-9, 21e-9)}


def hafele():
    """For each direction: (measured, σ, the gravitational part, the kinematic part, the
    separation of the kinematic part alone in σ, the separation of the whole in the combined σ),
    in ns."""
    out = {}
    for way, label, grav in (
        ("east", "time gained by clocks flown eastward", "gravitational part predicted for the eastward flight"),
        ("west", "time gained by clocks flown westward", "gravitational part predicted for the westward flight"),
    ):  # fmt: skip
        m = record(label)
        g = record(grav).value.value
        total, s_pred = HAFELE_PREDICTED[way]
        kin = total - g
        mv, ms = m.value.value, m.sigma.value
        out[way] = (
            mv * 1e9, ms * 1e9, g * 1e9, kin * 1e9,
            abs(kin - mv) / ms, abs(total - mv) / math.hypot(ms, s_pred),
        )  # fmt: skip
    return out


def gps_budget():
    """The GPS clock's rate a day against the ground's: the speed's loss, the height's gain and
    the whole, as bars; the speed's bar carries the run's range."""
    speed, height, whole, _ = ashby()
    frame = Frame(90, 20, 400, 220, (0, 3), (-10, 50))
    body = [frame.axes([(0.5, ""), (1.5, ""), (2.5, "")], ticks(-10, 50, 10), "", "μs a day")]
    for x, value, ink, words in ((0.5, -speed, "refuse", "speed"), (1.5, height, "pass", "height"), (2.5, whole, "range", "the whole")):
        y0, y1 = sorted((frame.y(0), frame.y(value)))
        body.append(f'<rect x="{frame.x(x) - 30:.1f}" y="{y0:.1f}" width="60" height="{y1 - y0:.1f}" '
                    f'style="fill:var(--{ink});fill-opacity:0.35;stroke:var(--{ink})"/>')  # fmt: skip
        body.append(text(frame.x(x), frame.y(0) + 16 if value > 0 else frame.y(value) + 16, words, "middle", "ink-2", 10))
        body.append(text(frame.x(x), frame.y(max(value, 0)) - 6, f"{number(value, 4)}", "middle", "ink", 10))
    body.append(segment(frame.x(0), frame.y(0), frame.x(3), frame.y(0), "ink-3", 1.0))
    return svg(520, 270, "A GPS clock's daily rate against the ground's, in its parts", "".join(body))


# --- the chronology --------------------------------------------------------------------------------------

EVENTS = (
    (1805, "Laplace: gravitation's speed at least 7 × 10⁶ c"),
    (1905, "Einstein: the inertia of a body's energy"),
    (1909, "Lewis and Tolman: the balls in two frames"),
    (1962, "Bertozzi times and weighs fast electrons"),
    (1971, "Hafele and Keating fly clocks round the world"),
    (1977, "NTS-2 carries a caesium clock into orbit"),
    (2005, "Rainville et al.: E = m c² to 4.4 × 10⁻⁷"),
    (2017, "GW170817: gravity's speed within 3 × 10⁻¹⁵ of c"),
)


def chronology():
    """The people and the results the stretch treats, on one axis of years."""
    frame = Frame(40, 20, 560, 10, (1800, 2025), (0, 1))
    body = [segment(frame.x(1800), 40, frame.x(2025), 40, "ink-3", 1.2)]
    for year in range(1800, 2026, 25):
        body.append(segment(frame.x(year), 36, frame.x(year), 44, "ink-3", 1.0))
        body.append(text(frame.x(year), 30, str(year), "middle", "ink-2", 10))
    for k, (year, words) in enumerate(EVENTS):
        y = 64 + 20 * k
        body.append(segment(frame.x(year), 40, frame.x(year), y - 4, "ink-3", 0.8, "2 2"))
        body.append(f'<circle cx="{frame.x(year):.1f}" cy="40" r="3" style="fill:var(--range)"/>')
        anchor = "start" if year < 1900 else "end"
        dx = 5 if anchor == "start" else -5
        body.append(text(frame.x(year) + dx, y, f"{year}  {words}", anchor, "ink", 10))
    return svg(640, 64 + 20 * len(EVENTS), "The stretch's chronology, 1805 to 2017", "".join(body))
