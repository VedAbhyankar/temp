"""Chapter 19's figures, "Maxwell's equations and light": Weber and Kohlrausch's five
readings and the speeds of light measured beside c, the chronology of the chapter, the
field round a charging capacitor by Ampere's law with Maxwell's current, a sheet's field
reaching 1 m at the speed of light on the Yee grid, the kink in the field of a charge that
stops, the dipole's pattern of radiation, the forces between two charges at c/2 and the
field that pays for their sum, a binary pulled at a finite speed, and a struck rod's far end
beside a rigid rod's.

Each function returns one SVG element as text, for {{svg:ch19.NAME}}. Every field, force,
rate and verdict is the engine's (physics/electromagnetism/fields_that_move: retarded, radiation,
propagation, units; simulation.mixins.fields_that_move; simulation.data.compare on the dataset
LIGHT_SPEED), worked as the book is built. Weber and Kohlrausch's five readings are copied
from their memoir of 1857, p. 260; their mean and the standard uncertainty of the mean are
worked here from those five figures (docs/guides/data.md, rule 2).
"""

import math
import statistics

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    arrow,
    bar,
    clipped,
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
from mathematics.core.quantity import METRE_PER_SECOND, SECOND, decimal
from mathematics.core.quantity import sqrt as root
from mathematics.special.angles import PI
from physics.electromagnetism.fields_that_move import propagation, radiation, retarded, units
from simulation import presets
from simulation.epistemic.data import Measurement, Source, compare
from simulation.datasets import find

# --- Weber and Kohlrausch's ratio, and light ---------------------------------------------------

WEBER_KOHLRAUSCH_1857 = Source(
    "R. Kohlrausch and W. Weber, 'Elektrodynamische Maassbestimmungen insbesondere "
    "Zurückführung der Stromintensitäts-Messungen auf mechanisches Maass', Abhandlungen der "
    "mathematisch-physischen Classe der Königlich Sächsischen Gesellschaft der Wissenschaften "
    "3 (1857), 219-292",
    where="art. 14, p. 260: the five values of E/(2 tau), 151000, 161300, 158500, 149800 and "
    "156250 times 10^6, their mean 155370 x 10^6 (millimetre and second)",
    url="https://archive.org/details/bub_gb_oRIWAAAAYAAJ",
)
# E/(2 tau) of the five discharges, in units of 10^6 mm/s, as printed (p. 260)
FIVE_READINGS = (151000, 161300, 158500, 149800, 156250)
HERTZ_1888 = 320_000.0  # km/s, his estimate, "scarcely" more than 3/2 or less than 2/3 of it


def maxwell_c():
    """The engine's 1/sqrt(mu0 eps0), with the range interval arithmetic gives it."""
    return 1.0 / root(units.MU0 * units.EPSILON0)


def weber_kohlrausch():
    """Maxwell's E = 2 x the mean of the five readings, in m/s, with the standard
    uncertainty of the mean from their scatter, s / sqrt(5) (docs/guides/data.md, rule 2), as a
    Measurement; and the five readings as Maxwell's E in km/s."""
    five = [2.0 * r * 1e6 * 1e-3 * 1e-3 for r in FIVE_READINGS]  # 2 x 10^6 mm/s -> km/s
    mean, sd = statistics.mean(five), statistics.stdev(five)
    sigma = sd / math.sqrt(len(five))
    value = decimal(f"{mean * 1000:.0f}", METRE_PER_SECOND)
    spread = decimal(f"{sigma * 1000:.0f}", METRE_PER_SECOND)
    found = Measurement(
        "Weber and Kohlrausch, the mean of five discharges", value, spread,
        WEBER_KOHLRAUSCH_1857, "sigma of the mean from the five readings' scatter", "scatter",
    )  # fmt: skip
    return found, five


def weber_kohlrausch_comparison():
    """Maxwell's 1/sqrt(mu0 eps0) beside the bench's ratio, by simulation.data.compare."""
    found, _ = weber_kohlrausch()
    return compare("Maxwell: 1 / sqrt(mu0 eps0)", maxwell_c(), found)


def light_rows():
    """(year, label, km/s, sigma in km/s or None) for the speeds Maxwell set beside the ratio
    and the last before the metre's definition, from the dataset LIGHT_SPEED."""
    found = find("LIGHT_SPEED").measurements
    rows = []
    for year, label, short in (
        (1849, "Fizeau 1849, as Maxwell quoted it", "Fizeau, 1849"),
        (1862, "Foucault's speed of light in vacuum, 1862", "Foucault, 1862"),
        (1972, "Evenson 1972, the methane laser", "Evenson, 1972"),
    ):
        m = found[label]
        sigma = None if m.sigma is None else m.sigma.value / 1000.0
        rows.append((year, short, m.value.value / 1000.0, sigma))
    return rows


def ratio_and_light():
    """Left: the five readings as Maxwell's E, their mean with one and three standard
    uncertainties of the mean, beside c. Right: the departures from c of the speeds measured,
    in per cent, by year."""
    found, five = weber_kohlrausch()
    verdict = weber_kohlrausch_comparison()
    c = maxwell_c().value / 1000.0
    mean, sigma = found.value.value / 1000.0, found.sigma.value / 1000.0
    frame = Frame(70, 44, 230, 220, (0.4, 5.6), (290_000, 330_000))
    body = [title(20, 16, "the five discharges, as Maxwell's E")]
    body.append(frame.axes([(k, str(k)) for k in range(1, 6)],
                           [(v, f"{v // 1000:g}") for v in range(290_000, 330_001, 10_000)],
                           "discharge", "km/s, thousands"))  # fmt: skip
    body.append(shade(frame, 0.4, 5.6, mean - 3 * sigma, mean + 3 * sigma, "range", 0.10))
    body.append(shade(frame, 0.4, 5.6, mean - sigma, mean + sigma, "range", 0.20))
    body.append(segment(frame.x(0.4), frame.y(mean), frame.x(5.6), frame.y(mean), "range", 1.4))
    body.append(segment(frame.x(0.4), frame.y(c), frame.x(5.6), frame.y(c), "truth", 2.0))
    body.append(dots(frame, [(k + 1, v) for k, v in enumerate(five)], "range", 3.8))
    body.append(text(frame.x(0.5), frame.y(mean) - 6, f"mean {mean:,.0f}".replace(",", " "), "start", "range", 10))
    body.append(text(frame.x(5.6) - 4, frame.y(c) + 14, f"c = {c:,.3f}".replace(",", " "), "end", "truth", 10))
    body.append(text(frame.left + 4, frame.top + frame.height + 50,
                     f"σ of the mean {sigma:,.0f} km/s: {verdict.separation:.2f}σ from c, {verdict.verdict}".replace(",", " "),
                     "start", "ink-2", 10))  # fmt: skip
    years = Frame(420, 44, 200, 220, (1840, 1980), (-2.0, 7.0))
    body.append(title(380, 16, "speeds measured, departure from c"))
    body.append(years.axes(ticks(1850, 1975, 25), ticks(-2, 6, 2), "year", "per cent"))
    body.append(segment(years.x(1840), years.y(0), years.x(1980), years.y(0), "truth", 1.6))
    marks = []
    for year, short, speed, s in light_rows():
        dev = 100.0 * (speed - c) / c
        if s is None:
            marks.append(dots(years, [(year, dev)], "ink-2", 3.6, hollow=True))
        else:
            marks.append(bar(years, year, dev - 100 * s / c, dev + 100 * s / c, "range", 1.4))
            marks.append(dots(years, [(year, dev)], "range", 3.4))
        anchor, dx, dy = ("end", -7, -8) if year > 1950 else (("start", -4, -10) if s is None else ("start", 7, 4))
        marks.append(text(years.x(year) + dx, years.y(dev) + dy, short, anchor, "ink-2", 9.5))
    dev = 100.0 * (mean - c) / c
    marks.append(bar(years, 1856, dev - 100 * sigma / c, dev + 100 * sigma / c, "range", 1.4))
    marks.append(dots(years, [(1856, dev)], "range", 3.4))
    marks.append(text(years.x(1856) + 7, years.y(dev) - 6, "the ratio, 1856", "start", "range", 9.5))
    body.append(clipped(years, "ch19-years", "".join(marks)))
    hertz = 100.0 * (HERTZ_1888 - c) / c
    body.append(text(years.x(1902), years.y(-1.25), f"Hertz, 1888: {hertz:+.1f} %", "start", "ink-2", 9.5))
    body.append(text(years.x(1902), years.y(-1.25) + 13, "(above the scale)", "start", "ink-2", 9.5))
    return svg(640, 330, "Weber and Kohlrausch's five readings and the speeds of light measured, beside c", "".join(body))


# --- the chronology ----------------------------------------------------------------------------

EVENTS = (  # (year, words): drawing; every date is the dossier's
    (1849, "Fizeau's toothed wheel"),
    (1856, "Weber and Kohlrausch's ratio of units"),
    (1862, "Maxwell, Physical Lines, Part III: light"),
    (1862, "Foucault's rotating mirror"),
    (1865, "Maxwell, A Dynamical Theory"),
    (1884, "Poynting: the flow of energy"),
    (1888, "Hertz: waves in air at a finite speed"),
    (1889, "Heaviside: the field of a moving charge"),
    (1897, "Larmor: the power radiated"),
    (1898, "Liénard: the retarded field"),
    (1900, "Wiechert: the same, independently"),
)


def chronology():
    """The people and papers of the chapter on one line of years, 1845 to 1905, each on a row
    of its own."""
    rows = len(EVENTS)
    frame = Frame(30, 20, 580, 18 * rows + 10, (1845, 1905), (0, rows + 0.5))
    body = [frame.axes(ticks(1845, 1905, 10), [], "year", "")]
    for k, (year, words) in enumerate(EVENTS):
        level = rows - k
        y = frame.y(level)
        body.append(segment(frame.x(year), frame.y(0), frame.x(year), y, "ink-3", 0.8, "2 3"))
        body.append(dots(frame, [(year, level)], SERIES[k % len(SERIES)], 3.4))
        anchor, dx = ("end", -6) if year > 1880 else ("start", 6)
        body.append(text(frame.x(year) + dx, y + 4, f"{year} {words}", anchor, "ink", 10))
    return svg(640, 18 * rows + 80, "The chronology of the chapter, 1849 to 1900", "".join(body))


# --- Maxwell's current in a capacitor ----------------------------------------------------------

PLATE_RADIUS = 0.05  # m
CURRENT = 1.0  # A


def capacitor_rows(radii):
    """B at the distance r from the axis between the plates of a capacitor of radius a charged
    at the current I, by Ampere's law with Maxwell's current: mu0 I r / (2 pi a^2) inside,
    mu0 I / (2 pi r) outside; the second is the wire's at every r. In tesla, with mu0's range."""
    rows = []
    for r in radii:
        inside = units.MU0 * CURRENT * r / (2.0 * PI * PLATE_RADIUS**2)
        wire = units.MU0 * CURRENT / (2.0 * PI * r)
        rows.append((r, (inside if r < PLATE_RADIUS else wire).value, wire.value))
    return rows


def capacitor():
    """Left: a wire charging a capacitor, a loop round the wire, and two surfaces it bounds.
    Right: B against the distance from the axis, in the gap and round the wire."""
    ink = "ink-2"
    body = [title(20, 16, "one loop, two surfaces")]
    body.append(segment(20, 140, 140, 140, "ink", 3.0))
    body.append(segment(180, 140, 300, 140, "ink", 3.0))
    body.append(segment(140, 80, 140, 200, "ink", 4.0))
    body.append(segment(180, 80, 180, 200, "ink", 4.0))
    for y in (95, 115, 135, 155, 175):  # E across the gap, growing
        body.append(arrow(144, y, 30, 0, "range", 1.3, 5))
    body.append(text(160, 220, "E grows: ε₀ ∂E/∂t", "middle", "range", 10))
    body.append(arrow(30, 128, 50, 0, "truth", 1.8, 6))
    body.append(text(55, 120, "I", "middle", "truth", 11))
    body.append('<ellipse cx="100" cy="140" rx="10" ry="40" style="fill:none;stroke:var(--ink-2, #555);stroke-width:1.4"/>')
    body.append(text(100, 96, "loop", "middle", ink, 10))
    body.append(segment(100, 100, 100, 180, "pass", 1.0, "3 3"))
    body.append(text(84, 262, "S₁ cut by the wire: μ₀ I", "start", "pass", 10))
    body.append('<path d="M100,100 C200,60 200,220 100,180" style="fill:none;stroke:var(--refuse, #b06d00);stroke-width:1.2;stroke-dasharray:3 3"/>')
    body.append(text(84, 280, "S₂ through the gap: μ₀ ε₀ dΦ_E/dt", "start", "refuse", 10))
    radii = [0.002 * k for k in range(1, 76)]
    rows = capacitor_rows(radii)
    frame = Frame(400, 44, 220, 200, (0, 0.15), (0, 4.4e-6))
    body.append(title(360, 16, "B round the axis, I = 1 A, a = 5 cm"))
    body.append(frame.axes(ticks(0, 0.15, 0.05, digits=2), [(v * 1e-6, f"{v:g}") for v in range(0, 5)],
                           "r, m", "B, μT"))  # fmt: skip
    marks = [line(frame, [(r, b) for r, b, _ in rows], "range", 2.2)]
    marks.append(line(frame, [(r, w) for r, _, w in rows if w < 4.4e-6], "truth", 1.4, "5 4"))
    body.append(clipped(frame, "ch19-capacitor", "".join(marks)))
    edge = capacitor_rows([PLATE_RADIUS])[0][1]
    body.append(dots(frame, [(PLATE_RADIUS, edge)], "range", 3.4))
    body.append(text(frame.x(PLATE_RADIUS) + 6, frame.y(edge) - 6, f"{edge * 1e6:.4f} μT at the rim", "start", "range", 10))
    body.append(key(frame.left + 100, frame.top + 120, [("range", "in the gap"), ("truth", "round the wire", "dash")], size=10))
    return svg(640, 300, "The field round a charging capacitor by Ampère's law with Maxwell's current", "".join(body))


# --- the sheet on the grid --------------------------------------------------------------------


def sheet_profiles(counts=(126, 130)):
    """SHEETS_IN_ONE_DIMENSION stepped to each count of steps, as the sandbox reaches 3.3 and
    3.4 ns: E_y along the line from -0.5 m to 2 m,
    the grid's own values on its nodes, and the probe's reading at 1 m. A line at S = 1 is
    exact on its nodes (A11.37)."""
    scene = presets.load(presets.find_preset("SHEETS_IN_ONE_DIMENSION"))
    grid = scene.moving_fields.grids["line"]
    out = []
    for count in counts:
        while grid.steps < count:
            scene.moving_fields.step_grid("line")
        points = []
        for i in range(grid.counts[0]):
            x = grid.place("E", 1, (i, 0, 0))[0]
            if -0.5 <= x <= 2.0:
                points.append((x, grid.value("E", 1, (i, 0, 0))))
        out.append((grid.time, grid.steps, points, grid.at("E", 1, (1.0,)), grid.rounding.radius()))
    return out


def sheet_front():
    """E_y along the line at 126 and 130 steps: the front leaves the sheet at 0 at c, and the
    far sheet at 1 m reads zero, then the full field."""
    frame = Frame(70, 40, 540, 200, (-0.5, 2.0), (-210, 20))
    body = [frame.axes(ticks(-0.5, 2.0, 0.5, digits=1), ticks(-200, 0, 50), "x, m", "E_y, V/m")]
    marks = []
    for (t, steps, points, probe, _), ink, dash in zip(sheet_profiles(), ("ink-2", "range"), ("5 4", None)):
        marks.append(line(frame, points, ink, 2.0, dash))
        label = f"{t * 1e9:.4f} ns, {steps} steps: {number(probe, 6)} V/m at 1 m"
        marks.append(text(frame.x(-0.45), frame.y(-120 - (40 if dash else 60)), label, "start", ink, 10))
    body.append(clipped(frame, "ch19-sheet", "".join(marks)))
    body.append(segment(frame.x(1.0), frame.y(-210), frame.x(1.0), frame.y(20), "truth", 1.2, "2 3"))
    body.append(text(frame.x(1.0) + 4, frame.y(10), "far sheet, 1 m", "start", "truth", 10))
    body.append(text(frame.x(0.0) + 4, frame.y(10), "sheet, K = 1 A/m", "start", "ink-2", 10))
    return svg(640, 290, "A sheet's field reaches 1 m at the speed of light on the grid", "".join(body))


# --- the kink -----------------------------------------------------------------------------------

KINK_BETA, KINK_STOP, KINK_T, KINK_Q = 0.5, 1e-9, 4e-9, 1e-9  # c/2, stopped in 1 ns, read at 4 ns


def kink_field(x, t=KINK_T):
    """E (V/m, floats) at x = (x, y) metres and time t from a charge of 1 nC moving at c/2
    along x that slows to rest in 1 ns from the origin at t = 0: Lienard and Wiechert's field
    from its past (A11.43)."""
    path = retarded.Stopping((0.0, 0.0, 0.0), (KINK_BETA * retarded.LIGHT, 0.0, 0.0), KINK_STOP)
    E, _ = retarded.lienard_wiechert(KINK_Q, path, (x[0], x[1], 0.0), t)
    return E


def kink_probe():
    """The field 1 m across the line of motion from the start, at 2, 4 and 5 ns, beside
    Heaviside's from where the charge would be had it kept moving and Coulomb's from where
    it stopped: each a pair of E components with ranges."""
    c = retarded.LIGHT
    rest = 0.5 * KINK_BETA * c * KINK_STOP  # where it stops
    rows = []
    for t in (2e-9, 4e-9, 5e-9):
        x = (0.0, 1.0, 0.0)
        lw = kink_field(x, t)
        moving = retarded.heaviside_field(KINK_Q, (KINK_BETA * c * t, 0.0, 0.0), (KINK_BETA * c, 0.0, 0.0), x)
        still = retarded.coulomb_field(KINK_Q, (rest, 0.0, 0.0), x)
        rows.append((t, lw[:2], moving[:2], still[:2]))
    return rows


def kink():
    """Unit arrows of E round a charge that stopped, at 4 ns: outside the sphere light has
    crossed since the stop began, the field points from where the charge would be; inside the
    inner sphere, from where it is; between, the kink."""
    c = retarded.LIGHT
    rest = 0.5 * KINK_BETA * c * KINK_STOP
    frame = Frame(150, 20, 340, 340, (-1.6, 1.8), (-1.7, 1.7))
    body = [frame.axes(ticks(-1.5, 1.5, 0.5, digits=1), ticks(-1.5, 1.5, 0.5, digits=1), "x, m", "y, m")]
    marks = []
    outer, inner = c * KINK_T, c * (KINK_T - KINK_STOP)
    for radius, ink in ((outer, "ink-3"), (inner, "ink-3")):
        cx, cy = frame.x(0.0), frame.y(0.0)
        marks.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{frame.x(radius) - cx:.1f}" style="fill:none;stroke:var(--{ink}, #888);stroke-dasharray:4 3"/>')
    for i in range(-8, 10):
        for j in range(-8, 9):
            x, y = 0.2 * i, 0.2 * j
            if math.hypot(x - rest, y) < 0.12:
                continue
            E = kink_field((x, y))
            ex, ey = E[0].value, E[1].value
            size = math.hypot(ex, ey)
            r = math.hypot(x, y)
            ink = "truth" if inner < r < outer else ("range" if r >= outer else "ink-2")
            marks.append(arrow(frame.x(x) - 7 * ex / size, frame.y(y) + 7 * ey / size, 14 * ex / size, -14 * ey / size, ink, 1.2, 4))
    marks.append(dots(frame, [(rest, 0.0)], "ink", 3.8))
    marks.append(dots(frame, [(KINK_BETA * c * KINK_T, 0.0)], "range", 3.8, hollow=True))
    body.append(clipped(frame, "ch19-kink", "".join(marks)))
    body.append(text(500, 60, "charge: 1 nC at c/2,", "start", "ink-2", 10))
    body.append(text(500, 74, "stopped in 1 ns at t = 0;", "start", "ink-2", 10))
    body.append(text(500, 88, "read at t = 4 ns", "start", "ink-2", 10))
    body.append(text(500, 120, f"outer circle c t = {outer:.3f} m", "start", "ink-3", 10))
    body.append(text(500, 134, f"inner c (t − 1 ns) = {inner:.3f} m", "start", "ink-3", 10))
    body.append(key(500, 170, [("range", "from the moving place"), ("truth", "the kink"), ("ink-2", "from the rest place")], size=10))
    return svg(640, 400, "The field of a charge that stopped, read 4 ns later", "".join(body))


# --- the dipole's pattern -----------------------------------------------------------------------

DIPOLE_P0, DIPOLE_OMEGA, DIPOLE_R = "1e-9", "628318530.7179586", "10"  # C m, rad/s (100 MHz), m


def dipole_numbers():
    """(mean power in W, broadside flux at 10 m in W/m^2, the far zone c/omega in m) of a dipole
    of 1 nC m at 100 MHz, by the engine's radiation module, each a quantity."""
    p0 = decimal(DIPOLE_P0, units.COULOMB_METRE)
    omega = decimal(DIPOLE_OMEGA, units.METRE_PER_SECOND / units.METRE)
    one = decimal("1", omega.dimension / omega.dimension)
    R = decimal(DIPOLE_R, units.METRE)
    return (radiation.dipole_power(p0, omega), radiation.dipole_intensity(p0, omega, R, one),
            radiation.far_zone(omega))  # fmt: skip


def dipole_pattern():
    """The mean flux at 10 m against the angle to the dipole, drawn as a polar curve: zero
    along the dipole, largest across it."""
    power, broadside, far = dipole_numbers()
    peak = broadside.value
    frame = Frame(170, 20, 300, 300, (-1.15, 1.15), (-1.15, 1.15))
    marks = []
    curve = [(math.sin(a) ** 2 * math.sin(a), math.sin(a) ** 2 * math.cos(a))
             for a in [2 * math.pi * k / 360 for k in range(361)]]  # fmt: skip
    marks.append(line(frame, curve, "range", 2.2))
    marks.append(segment(frame.x(0), frame.y(-1.1), frame.x(0), frame.y(1.1), "truth", 2.0))
    marks.append(text(frame.x(0) + 6, frame.y(1.05), "dipole axis", "start", "truth", 10))
    body = [clipped(frame, "ch19-dipole", "".join(marks))]
    body.append(text(480, 80, "1 nC m at 100 MHz:", "start", "ink-2", 10))
    body.append(text(480, 96, f"mean power {number(power.value, 5)} W", "start", "range", 10))
    body.append(text(480, 112, f"at 10 m across: {number(peak * 1000, 5)} mW/m²", "start", "range", 10))
    body.append(text(480, 128, f"far zone beyond c/ω = {number(far.value, 4)} m", "start", "ink-2", 10))
    body.append(text(480, 160, "flux ∝ sin²θ / R²", "start", "ink-2", 10))
    return svg(640, 340, "The dipole radiates across its axis and nothing along it", "".join(body))


# --- the third law and the field's momentum -----------------------------------------------------


def third_law_account(t=0.0):
    """THIRD_LAW_FAILS_AND_THE_FIELD_PAYS at time t: the forces on the two charges, their sum,
    and the field's rate with its quadrature's estimate (A11.45), from the scene."""
    scene = presets.load(presets.find_preset("THIRD_LAW_FAILS_AND_THE_FIELD_PAYS"))
    return scene.moving_fields.momentum_account(t)


def third_law():
    """The two charges at t = 0, the forces on each, their sum, and the field's rate."""
    row = third_law_account()
    one, two = row["forces"]["one"], row["forces"]["two"]
    frame = Frame(40, 30, 320, 260, (-1.5, 0.6), (-0.9, 0.9))
    body = [frame.axes(ticks(-1.5, 0.5, 0.5, digits=1), ticks(-0.5, 0.5, 0.5, digits=1), "x, m", "y, m")]
    scale = 9.0  # pixels per mN
    for place, force, velocity, name in (((-1.0, 0.0), one, (1, 0), "one"), ((0.0, 0.0), two, (0, 1), "two")):
        x, y = frame.x(place[0]), frame.y(place[1])
        body.append(arrow(x, y, 26 * velocity[0], -26 * velocity[1], "ink-3", 1.4, 5))
        fx, fy = force[0].value * 1e3, force[1].value * 1e3
        body.append(arrow(x, y, scale * fx, -scale * fy, "truth", 2.2, 7))
        body.append(dots(frame, [place], "range", 5.0))
        body.append(text(x + 8, y + 22, f"q {name}", "start", "range", 10))
    body.append(text(frame.x(-1.0), frame.y(0.75), "grey: velocity, c/2; pink: force", "start", "ink-2", 10))
    lines = [
        f"on one: ({one[0].value * 1e3:.5f}, {one[1].value * 1e3:.5f}) mN",
        f"on two: ({two[0].value * 1e3:.5f}, {two[1].value * 1e3:.5f}) mN",
        f"sum: ({row['sum'][0].value * 1e3:.5f}, {row['sum'][1].value * 1e3:.5f}) mN",
        f"field: ({row['field_rate'][0] * 1e3:.5f}, {row['field_rate'][1] * 1e3:.5f}) mN",
        f"estimated within {row['estimate'] * 1e3:.5f} mN",
    ]
    for k, words in enumerate(lines):
        body.append(text(400, 80 + 18 * k, words, "start", "ink" if k < 3 else "range", 10))
    body.append(text(400, 80 + 18 * 5 + 8, "holds: " + str(row["holds"]).lower(), "start", "pass", 10))
    return svg(640, 330, "Two charges at c/2: the forces do not cancel, and the field's momentum pays", "".join(body))


# --- a binary pulled at a finite speed -----------------------------------------------------------

ORBITS = (0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0)


def binary_rows(steps_per_orbit=1000):
    """The separation of the binary after each share of an orbit, for each pull at c_g = 100 v
    (propagation.delayed_binary, a what if, A11.51)."""
    return {pull: [(n, propagation.delayed_binary(pull, 100.0, n, steps_per_orbit)[0]) for n in ORBITS]
            for pull in propagation.PULLS}  # fmt: skip


def look_back():
    """The separation of two equal masses against the orbits run, pulled toward the other's
    present place, its retarded place, and its retarded place carried on by its velocity."""
    rows = binary_rows()
    frame = Frame(70, 30, 400, 230, (0, 1), (0.98, 1.15))
    body = [frame.axes(ticks(0, 1, 0.25, digits=2), ticks(1.0, 1.15, 0.05, digits=2), "orbits", "separation")]
    inks = {"instantaneous": "ink-2", "retarded": "truth", "carried forward": "range"}
    for pull, points in rows.items():
        body.append(line(frame, [(0.0, 1.0)] + points, inks[pull], 2.0, "5 4" if pull == "instantaneous" else None))
        end = points[-1][1]
        row = list(rows).index(pull)
        body.append(text(482, frame.y(1.06) + 16 * row, f"{pull}: {end:.7f}", "start", inks[pull], 10))
    body.append(text(frame.x(0.02), frame.top + 14, "c_g = 100 v, 1000 steps an orbit", "start", "ink-2", 10))
    return svg(640, 300, "A binary pulled at a finite speed spreads unless the pull is carried forward", "".join(body))


# --- the push down a long rod -------------------------------------------------------------------

ROD_STEP = "0.01"  # s: the coarsest step the figure's lines allow (the preset's own is 0.002 s)


def rod_history():
    """PUSH_A_LONG_ROD stepped at ROD_STEP to 1.2 s: (t, the far mass's x − 5 m, the rigid
    rod's far end − 5 m) in metres at every step; the rigid rod's far end is 2.5 m ahead of
    its centre."""
    scene = presets.load(presets.find_preset("PUSH_A_LONG_ROD"))
    scene.set_step_size(decimal(ROD_STEP, SECOND))
    bodies = {o.name: o for o in scene.objects()}
    far, rigid = bodies["Rod of springs 50"], bodies["Rigid rod"]
    rows = []
    for count in range(round(1.2 / float(ROD_STEP)) + 1):
        if count:
            scene.step()
        rows.append((scene.time.value, far.particle.x[0].value - 5.0, rigid.particle.x[0].value - 2.5))
    return rows


def long_rod():
    """The far end of the chain and of the rigid rod against time, and the bound Δv L/c_s on
    their gap while the news is on its way (propagation.rigid_push_bound)."""
    rows = rod_history()
    frame = Frame(70, 30, 400, 220, (0, 1.2), (-0.5, 3.0))
    body = [frame.axes(ticks(0, 1.2, 0.2, digits=1), ticks(0, 3.0, 0.5, digits=1), "t, s", "far end − 5 m, mm")]
    marks = [
        shade(frame, 0.0, 1.0, 0.0, 1.0, "truth", 0.10),
        line(frame, [(t, 1e3 * r) for t, _, r in rows], "ink-2", 2.0, "5 4"),
        line(frame, [(t, 1e3 * f) for t, f, _ in rows], "range", 2.2),
    ]
    body.append(clipped(frame, "ch19-rod", "".join(marks)))
    bound = propagation.rigid_push_bound(0.001, 5.0, 5.0)
    body.append(segment(frame.x(1.0), frame.y(-0.5), frame.x(1.0), frame.y(3.0), "truth", 1.2, "2 3"))
    body.append(text(frame.x(1.0) - 4, frame.y(2.8), "L/c_s = 1 s", "end", "truth", 10))
    body.append(text(frame.x(0.05), frame.y(1.0) - 6, f"bound Δv L/c_s = {bound * 1e3:.3g} mm", "start", "truth", 10))
    body.append(key(486, 70, [("ink-2", "rigid rod", "dash"), ("range", "chain's far mass")]))
    far_at = {round(t, 2): f for t, f, _ in rows}
    for row, moment in enumerate((0.9, 1.0, 1.1)):
        body.append(text(486, 124 + 16 * row, f"{moment} s: {1e3 * far_at[moment]:.4f} mm", "start", "ink-2", 10))
    body.append(text(486, 176, f"step {float(ROD_STEP) * 1e3:g} ms", "start", "ink-2", 10))
    return svg(640, 290, "The far end of a struck rod waits for the push", "".join(body))
