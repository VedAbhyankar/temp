"""Chapter 24's figures and numbers, "Spacetime dynamics": Bertozzi's electrons against Newton's
and Einstein's speeds, his apparatus in outline, the speed under a steady force, and the numbers
of energy, mass, gravity at the speed of light, Newton's limit and the GPS clocks.

Each function returns one SVG element as text, for {{svg:ch24.NAME}}, or a number the text reads
by {{eval:...}}. The arithmetic is Tier 13b's (engine/tier13b_relativity/), the constants are
CODATA 2022's record, and Bertozzi's figures the records of simulation/datasets/relativity.py.
"""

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
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, decimal, sqrt
from engine.tier0_kinematics_scalar.records import CODATA_2022, CODATA_2022_DEFINED
from engine.tier13b_relativity.lorentz import gamma_of_speed
from engine.tier13b_relativity.spacetime import C

MEV = decimal("1.602176634e-13", DIMENSIONLESS)  # joules in one MeV, exact since 2019


def electron_rest_energy_mev():
    """m_e c² in MeV, from CODATA 2022's electron mass and the exact c and e."""
    m = CODATA_2022["electron mass"].value
    return m * C * C / (MEV * decimal("1", METRE * METRE / (SECOND * SECOND)) * decimal("1", m.dimension))


def speeds_squared(kinetic_mev):
    """(Newton's (v/c)² = 2K/(m c²), Einstein's (v/c)² = 1 − 1/γ² with γ = 1 + K/(m c²)), for a
    kinetic energy given in MeV as a decimal text."""
    k = decimal(kinetic_mev, DIMENSIONLESS) / electron_rest_energy_mev()
    newton = 2.0 * k
    g = 1.0 + k
    return newton, 1.0 - 1.0 / (g * g)


def flight(kinetic_mev, path="8.4"):
    """The time over `path` metres at Einstein's and at Newton's speed, in seconds."""
    newton, einstein = speeds_squared(kinetic_mev)
    d = decimal(path, METRE)
    return d / (sqrt(einstein) * C), d / (sqrt(newton) * C)


def bertozzi_rows():
    """For each of Bertozzi's coasting runs (0.5, 1.0, 1.5 MeV): (K, Newton (v/c)², Einstein (v/c)²,
    Einstein's time, Newton's time, the measured time, its σ, the separations of each theory in σ)."""
    from simulation.datasets.relativity import RELATIVITY

    rows = []
    for k in ("0.5", "1.0", "1.5"):
        n2, e2 = speeds_squared(k)
        t_e, t_n = flight(k)
        m = RELATIVITY[f"Bertozzi flight time at {k} MeV"]
        sep_e = abs((t_e - m.value) / m.sigma).value
        sep_n = abs((t_n - m.value) / m.sigma).value
        rows.append((k, n2, e2, t_e, t_n, m.value, m.sigma, sep_e, sep_n))
    return rows


def bertozzi():
    """(v/c)² against the kinetic energy: Newton's straight line, Einstein's curve below 1, and
    Bertozzi's five printed points."""
    from simulation.datasets.relativity import BERTOZZI_ENERGIES_MEV, BERTOZZI_SPEEDS_SQUARED

    frame = Frame(70, 26, 440, 230, (0, 16), (0, 2.2))
    body = [frame.axes(ticks(0, 15, 5), ticks(0, 2, 0.5, digits=1), "kinetic energy, MeV", "(v/c)²")]
    rest = electron_rest_energy_mev().value
    newton = [(k / 10, 2 * (k / 10) / rest) for k in range(0, 161) if 2 * (k / 10) / rest <= 2.2]
    einstein = [(k / 10, 1 - 1 / (1 + (k / 10) / rest) ** 2) for k in range(0, 161)]
    body.append(line(frame, newton, "refuse", 1.8, "6 4"))
    body.append(line(frame, einstein, "range", 2.0))
    body.append(segment(frame.x(0), frame.y(1), frame.x(16), frame.y(1), "ink-3", 1.0, "2 3"))
    body.append(text(frame.x(15.8), frame.y(1) - 6, "the speed of light", "end", "ink-3", 10))
    pts = [(float(k), float(v)) for k, v in zip(BERTOZZI_ENERGIES_MEV, BERTOZZI_SPEEDS_SQUARED)]
    body.append(dots(frame, pts, "truth", 4.0))
    body.append(key(90, 300, [("refuse", "Newton: (v/c)² = 2K/(m c²)", "dash"),
                              ("range", "Einstein: (v/c)² = 1 − 1/(1 + K/(m c²))²"),
                              ("truth", "Bertozzi's (v/c)², as printed", "dot")]))  # fmt: skip
    return svg(540, 360, "Bertozzi's electrons against Newton's and Einstein's speeds", "".join(body))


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


# --- the numbers -----------------------------------------------------------------------------------


def megavolt():
    """An electron from rest through 1 MV: (γ, v/c)."""
    k = decimal("1", DIMENSIONLESS) / electron_rest_energy_mev()
    g = 1.0 + k
    return g, sqrt(1.0 - 1.0 / (g * g))


def stuck_balls():
    """Two 1 kg balls meeting head-on at 0.6 c and sticking: (γ, the pair's rest mass in kg, the
    kinetic energy turned to heat in joules)."""
    g = gamma_of_speed(decimal("0.6", DIMENSIONLESS) * C)
    mass = 2.0 * g
    heat = (mass - 2.0) * (C * C).value
    return g, mass, heat


def newton_threshold(share="1e-3"):
    """The speed over c at which γ − 1, Newton's share of error in the speed, reaches `share`."""
    g = 1.0 + decimal(share, DIMENSIONLESS)
    return sqrt(1.0 - 1.0 / (g * g))


def car_error():
    """γ − 1 for a car at 30 m/s."""
    from engine.tier13b_relativity.lorentz import gamma_minus_one, proper_velocity
    from engine.tier1_vectors.vector import Vector2

    v = Vector2(decimal("30", METRE / SECOND), 0.0 * C)
    return gamma_minus_one(proper_velocity(v))


def gps_loss():
    """A GPS clock's loss per day to its speed on a circular orbit of a = 26 561.75 km:
    (the orbital speed, v²/(2c²) × 86 400 s), with the Earth's TT-compatible G M."""
    from engine.tier5_gravitation.units import EARTH_GM

    a = decimal("26561750", METRE)
    v2 = EARTH_GM / a
    return sqrt(v2), v2 / (2.0 * C * C) * decimal("86400", SECOND)


def sun_news():
    """d/c for one astronomical unit, 149 597 870 700 m exactly: the time the news of the Sun's
    move takes to reach the Earth."""
    return decimal("149597870700", METRE) / C
