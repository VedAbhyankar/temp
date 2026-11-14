"""Chapter 21's figures, "Temperature and pressure": Boyle's table and its scatter, a molecule
striking a wall, the compressibility factor of hard discs read from runs, one speed becoming
Maxwell and Boltzmann's spread, Miller and Kusch's beam beside the v⁴ and v³ curves, and the
chronology.

Each function returns one SVG element as text, for {{svg:ch21.NAME}}. Every number drawn is
the engine's or a dataset's, worked out as the book is built: the presets IDEAL_GAS_LAW and
MAXWELL_BOLTZMANN_FROM_ONE_SPEED run and read through simulation.gas_readings; the curves from
engine/tier12_thermodynamics (distributions, equations_of_state); Boyle's rows from
simulation/datasets/thermal.py and Miller and Kusch's from simulation/datasets/miller_kusch.py.
"""

import functools
import math

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    arrow,
    bar,
    dots,
    key,
    line,
    segment,
    shade,
    svg,
    text,
    ticks,
    title,
)
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from engine.tier12_thermodynamics import distributions
from engine.tier12_thermodynamics import equations_of_state as states
from engine.tier12_thermodynamics.units import BOLTZMANN
from simulation import gas_readings, presets
from simulation.datasets.miller_kusch import POINTS, point
from simulation.datasets.thermal import BOYLE_ROWS, boyle_hypothesis_constant, boyle_row

GREEN, AMBER = SERIES[2], SERIES[3]

# --- Boyle's table ------------------------------------------------------------------------------


def boyle_rows():
    """(A, D, residual in per cent, sigma in per cent) for each of Boyle's 25 rows, about the
    hypothesis D A = K with K fitted (the dataset THERMAL)."""
    constant = boyle_hypothesis_constant()
    rows = []
    for spaces, _ in BOYLE_ROWS:
        found = boyle_row(spaces)
        value = found.value.value
        rows.append((spaces, value, 100 * math.log(value * spaces / constant),
                     100 * found.sigma.value / value))  # fmt: skip
    return rows


def boyle_table():
    """Left: Boyle's column D against column A with the hyperbola D = K/A. Right: each row's
    departure from it, ln(D A / K) in per cent, with the band of one sigma from the scatter."""
    rows = boyle_rows()
    constant = boyle_hypothesis_constant()
    sigma = rows[0][3]
    left = Frame(60, 36, 240, 200, (10, 50), (20, 125))
    body = [title(20, 16, "Boyle 1662: inches of mercury borne (D) against spaces of air (A)")]
    body.append(left.axes(ticks(10, 50, 10), ticks(20, 120, 20), "A, spaces", "D, inches"))
    curve = [(a / 4, constant / (a / 4)) for a in range(40, 201)]
    body.append(line(left, curve, "truth", 1.6))
    body.append(dots(left, [(a, d) for a, d, _, _ in rows], "range", 2.8))
    right = Frame(390, 36, 230, 200, (10, 50), (-1.2, 1.2))
    body.append(right.axes(ticks(10, 50, 10), ticks(-1.2, 1.2, 0.4, digits=1), "A, spaces",
                           "ln(DA/K), %"))  # fmt: skip
    body.append(shade(right, 10, 50, -sigma, sigma, "range", 0.14))
    body.append(segment(right.x(10), right.y(0), right.x(50), right.y(0), "truth", 1.4))
    for a, _, r, s in rows:
        body.append(bar(right, a, r - s, r + s, "range", 1.0, 2.0))
    body.append(dots(right, [(a, r) for a, _, r, _ in rows], "range", 2.6))
    body.append(key(70, 268, [("truth", f"D = K/A, K = {constant:.1f} inch·spaces"),
                              ("range", f"Boyle's rows, σ = {sigma:.2f} % from their scatter", "dot")]))  # fmt: skip
    return svg(640, 310, "Boyle's table of 1662 and its scatter about his hypothesis", "".join(body))


# --- momentum delivered to a wall ---------------------------------------------------------------


def wall():
    """A molecule striking a wall: the normal component reversed, the impulse 2 m v_x, and
    the slab of thickness v_x Δt holding every molecule of that velocity that strikes in Δt."""
    body = [segment(470, 30, 470, 250, "ink", 3.0)]
    for y in range(36, 250, 14):
        body.append(segment(470, y, 482, y - 10, "ink-3", 1.0))
    body.append('<rect x="330" y="70" width="140" height="140" '
                'style="fill:var(--range);fill-opacity:0.10"/>')
    body.append(segment(330, 70, 330, 210, "range", 1.0, "4 3"))
    body.append(text(400, 228, "slab v_x Δt deep, area A", "middle", "range", 11))
    body.append(arrow(250, 170, 210, -60, "ink", 2.0))
    body.append(text(300, 160, "v, before", "middle", "ink", 11))
    body.append(arrow(460, 110, -210, -60, GREEN, 2.0))
    body.append(text(330, 56, "v′, after", "middle", GREEN, 11))
    body.append(f'<circle cx="460" cy="110" r="6" style="fill:var(--ink-2)"/>')
    body.append(arrow(80, 270, 120, 0, "ink", 1.6))
    body.append(text(140, 290, "x, along the wall's normal", "middle", "ink-2", 10))
    body.append(text(560, 120, "the wall receives", "middle", "ink", 11))
    body.append(text(560, 138, "2 m v_x", "middle", "truth", 12))
    body.append(text(560, 156, "at each strike", "middle", "ink", 11))
    body.append(text(250, 40, "v′_x = −v_x,  v′_y = v_y,  v′_z = v_z", "middle", "ink-2", 11))
    return svg(640, 300, "A molecule striking a wall, and the slab of molecules that strike in a time Δt",
               "".join(body))  # fmt: skip


# --- the ideal gas law emerging -----------------------------------------------------------------


@functools.lru_cache(maxsize=1)
def ideal_runs():
    """The three gases of IDEAL_GAS_LAW run to their stop, 3 ns: (name, packing, Z, its error,
    the walls' pressure, its error, N k T / V)."""
    scene = presets.load(presets.find_preset("IDEAL_GAS_LAW"))
    scene.run()
    rows = []
    for name in ("Dilute", "Middling", "Dense"):
        found = gas_readings.pressure(scene, name)
        per = found["mean"] / found["z"]
        rows.append((name, found["packing"], found["z"], found["z_error"], found["mean"],
                     found["error"], per))  # fmt: skip
    return rows


def z_against_packing():
    """Z = P V / N k T read from the walls of three gases of 100 discs at 273.15 K, beside the
    ideal gas's 1, the second virial term 1 + 2η and Henderson's estimate for hard discs."""
    rows = ideal_runs()
    frame = Frame(70, 36, 520, 220, (0.0, 0.06), (0.94, 1.16))
    body = [title(20, 16, "Z = PV/NkT from the walls of three gases of hard discs, 273.15 K")]
    body.append(frame.axes(ticks(0, 0.06, 0.01, digits=2), ticks(0.94, 1.16, 0.04, digits=2),
                           "packing fraction η", "Z"))  # fmt: skip
    etas = [0.0006 * k for k in range(101)]
    body.append(line(frame, [(e, states.hard_disc_z(e)) for e in etas], "truth", 1.8))
    body.append(line(frame, [(e, states.second_virial_z(2, e)) for e in etas], AMBER, 1.4, "5 4"))
    body.append(segment(frame.x(0), frame.y(1), frame.x(0.06), frame.y(1), "ink-3", 1.4, "2 3"))
    for _, eta, z, error, *_ in rows:
        body.append(bar(frame, eta, z - error, z + error, "range", 1.6))
    body.append(dots(frame, [(eta, z) for _, eta, z, *_ in rows], "range", 3.6))
    body.append(key(90, 290, [("truth", "Henderson, (1 + η²/8)/(1 − η)²"),
                              (AMBER, "first correction, 1 + 2η", "dash"),
                              ("ink-3", "ideal gas, Z = 1", "dotted"),
                              ("range", "the runs, one standard error", "dot")]))  # fmt: skip
    return svg(640, 370, "The compressibility factor of hard discs read from runs", "".join(body))


# --- one speed becomes a spread ----------------------------------------------------------------


@functools.lru_cache(maxsize=1)
def one_speed_run():
    """MAXWELL_BOLTZMANN_FROM_ONE_SPEED run to 0.3 ns: the snapshots' speeds, the gas, and the
    chi-squared tests."""
    scene = presets.load(presets.find_preset("MAXWELL_BOLTZMANN_FROM_ONE_SPEED"))
    scene.stop_at_time(decimal("0.3e-9", SECOND))
    scene.run()
    gas = scene.gas("Argon")
    found = [math.sqrt(sum(c * c for c in v)) for _, vs in gas.snapshots for v in vs]
    return found, gas, gas_readings.speeds(scene, "Argon")


def one_speed():
    """The 2000 speeds of five snapshots after 0.3 ns, all of which started at 337.198 m/s, as a
    histogram of 20 bins with √n bars, beside Maxwell and Boltzmann's density in a plane."""
    found, gas, _ = one_speed_run()
    m, k = gas.mass.value, BOLTZMANN.value
    kelvin = 273.15
    cumulative = distributions.maxwell_boltzmann(2, m, kelvin, k)
    top, bins = 1000.0, 20
    width = top / bins
    counts = [0] * bins
    for speed in found:
        counts[min(int(speed / width), bins - 1)] += 1
    shares = distributions.bin_probabilities(cumulative, [width * i for i in range(bins + 1)])
    frame = Frame(70, 36, 520, 220, (0, top), (0, 260))
    body = [title(20, 16, f"{len(found)} speeds after 0.3 ns, every disc started at 337.198 m/s")]
    body.append(frame.axes(ticks(0, 1000, 200), ticks(0, 250, 50), "speed v, m/s",
                           "discs in 50 m/s"))  # fmt: skip
    for i, n in enumerate(counts):
        x0, x1 = width * i, width * (i + 1)
        body.append(shade(frame, x0 + 2, x1 - 2, 0, n, "range", 0.22))
        body.append(bar(frame, 0.5 * (x0 + x1), max(0, n - math.sqrt(n)), n + math.sqrt(n),
                        "range", 1.0, 2.0))  # fmt: skip
    body.append(line(frame, [(width * (i + 0.5), len(found) * s) for i, s in enumerate(shares)],
                     "truth", 1.8))  # fmt: skip
    body.append(segment(frame.x(337.198), frame.y(0), frame.x(337.198), frame.y(255), AMBER, 1.6,
                        "5 4"))  # fmt: skip
    body.append(text(frame.x(337.198) + 6, frame.y(245), "the start: one speed", "start", AMBER, 10))
    body.append(key(90, 290, [("range", "the run's histogram, √n bars", "band"),
                              ("truth", "Maxwell and Boltzmann in a plane, 273.15 K")]))  # fmt: skip
    return svg(640, 330, "One speed becomes Maxwell and Boltzmann's spread", "".join(body))


def one_speed_tests():
    """The chi-squared tests of the run of one_speed: {name: (chi2, degrees, tail)}."""
    _, _, tests = one_speed_run()
    return {name: (row["chi_squared"], row["degrees"], row["tail"])
            for name, row in tests["tests"].items()}  # fmt: skip


# --- Miller and Kusch ---------------------------------------------------------------------------

THALLIUM = 3.3938e-25  # kg, 204.38 u: the preset's mass; the shape in V does not depend on it


def beam_curve(selector):
    """The beam's density in units of its maximum's speed, placed at 20 where V = 1:
    20 V⁴ e^(2(1 − V²)) with the selector, 20 V³ e^(3(1 − V²)/2) without (A12.40)."""
    k, kelvin = BOLTZMANN.value, 870.0
    density = distributions.effusion_density(3, THALLIUM, kelvin, k, selector)
    peak = distributions.most_probable_speed(3, THALLIUM, kelvin, k, 2 if selector else 1)
    return lambda v: 20.0 * density(v * peak) / density(peak)


def miller_kusch():
    """The 51 digitised points of runs 97 and 99 with their sigmas, beside the beam behind a
    selector (v⁴) and the flux alone (v³)."""
    frame = Frame(70, 36, 520, 230, (0.3, 1.9), (0, 22))
    body = [title(20, 16, "Thallium beam, Miller and Kusch 1955: intensity against V")]
    body.append(frame.axes(ticks(0.4, 1.8, 0.2, digits=1), ticks(0, 20, 5), "reduced velocity V",
                           "intensity"))  # fmt: skip
    vs = [0.3 + 0.008 * i for i in range(201)]
    four, three = beam_curve(True), beam_curve(False)
    body.append(line(frame, [(v, three(v)) for v in vs], AMBER, 1.6, "5 4"))
    body.append(line(frame, [(v, four(v)) for v in vs], "truth", 1.8))
    for run, speed, _ in POINTS:
        found = point(run, speed)
        y, s = found.value.value, found.sigma.value
        body.append(bar(frame, float(speed), y - s, y + s, "range", 1.0, 2.0))
    body.append(dots(frame, [(float(v), float(i)) for r, v, i in POINTS if r == 99], "range", 3.0))
    body.append(dots(frame, [(float(v), float(i)) for r, v, i in POINTS if r == 97], "range", 3.0,
                     hollow=True))  # fmt: skip
    body.append(key(90, 300, [("truth", "slit and selector: 20 V⁴ e^(2(1 − V²))"),
                              (AMBER, "slit alone: 20 V³ e^(3(1 − V²)/2)", "dash"),
                              ("range", "run 99 (filled), run 97 (rings), 1σ bars", "dot")]))  # fmt: skip
    return svg(640, 360, "Miller and Kusch's thallium beam beside the v⁴ and v³ curves", "".join(body))


def miller_kusch_counts():
    """How many of the 51 points lie beyond 3σ of each curve, and the rms difference."""
    out = {}
    for name, curve in (("v4", beam_curve(True)), ("v3", beam_curve(False))):
        beyond, squares = 0, []
        for run, speed, _ in POINTS:
            found = point(run, speed)
            gap = found.value.value - curve(float(speed))
            beyond += abs(gap) > 3 * found.sigma.value
            squares.append(gap * gap)
        out[name] = (beyond, math.sqrt(math.fsum(squares) / len(squares)))
    return out


# --- the chronology -----------------------------------------------------------------------------

EVENTS = (
    (1662, "Boyle's table of the condensation of the air"),
    (1738, "Daniel Bernoulli: pressure from the strikes of corpuscles"),
    (1821, "Herapath's kinetic theory (as Waterston dates it)"),
    (1845, "Waterston's memoir received by the Royal Society"),
    (1857, "Clausius: p v = n m u²/3"),
    (1860, "Maxwell: the distribution of velocities"),
    (1872, "Boltzmann: any start tends to Maxwell's distribution"),
    (1892, "Waterston's memoir printed, with Rayleigh's introduction"),
    (1955, "Miller and Kusch measure the speeds in a beam"),
)


def chronology():
    """The people and the results the chapter treats, on one axis of years."""
    frame = Frame(40, 20, 560, 10, (1650, 1970), (0, 1))
    body = [segment(frame.x(1650), 40, frame.x(1970), 40, "ink-3", 1.2)]
    for year in range(1650, 1971, 50):
        body.append(segment(frame.x(year), 36, frame.x(year), 44, "ink-3", 1.0))
        body.append(text(frame.x(year), 30, str(year), "middle", "ink-2", 10))
    for k, (year, words) in enumerate(EVENTS):
        y = 64 + 20 * k
        body.append(segment(frame.x(year), 40, frame.x(year), y - 4, "ink-3", 0.8, "2 2"))
        body.append(f'<circle cx="{frame.x(year):.1f}" cy="40" r="3" style="fill:var(--range)"/>')
        anchor = "start" if year < 1850 else "end"
        dx = 5 if anchor == "start" else -5
        body.append(text(frame.x(year) + dx, y, f"{year}  {words}", anchor, "ink", 10))
    return svg(640, 64 + 20 * len(EVENTS), "The chapter's chronology, 1662 to 1955", "".join(body))
