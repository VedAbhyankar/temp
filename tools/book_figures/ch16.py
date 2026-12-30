"""Chapter 16's figures and numbers, "Hamilton, phase space and chaos": the pendulum's phase
portrait, Noether's quantities on the turning hoop and in a bent law, a cloud of states that
keeps its area, three integrators on one pendulum, the Earth's orbit in Hamilton's form, the
double pendulum's twins and its Poincaré sections, and Shinbrot's measured exponent.

Each figure function returns one SVG element as text, for {{svg:ch16.NAME}}; the others give
the numbers the text reads by {{eval:...}}. The runs are the presets of
simulation/presets/tier10.py, read through simulation.run_cache and simulation.readings; the
engine's own pieces are physics/analytical (bands, central).
"""

import functools
import math
from pathlib import Path

from book_figures.ch0_marks import Frame, dots, key, line, number, segment, svg, text, ticks


@functools.lru_cache(maxsize=None)
def _run(key_):
    from simulation import presets, run_cache

    return run_cache.run_preset(presets.find_preset(key_))


def _rows(key_, reading):
    from simulation.observables import readings

    return getattr(readings, reading)(_run(key_))


def _system(key_, name):
    return next(r for r in _rows(key_, "lagrangian_systems") if r["name"] == name)


def _symmetry(key_, system, symmetry):
    return next(
        r for r in _rows(key_, "symmetries") if r["system"] == system and r["symmetry"] == symmetry
    )


def _trajectory(key_, name):
    from simulation.observables import readings

    return readings.trajectory(_run(key_), name)


def ground_g():
    """G M/R² at the Earth's surface, in m/s², as the pendulum presets use it (A5.27)."""
    p = _trajectory("HAMILTONIAN_KEPT", "Verlet")["parameters"]
    return p["gm"] / p["radius"] ** 2


# --- the pendulum in phase space --------------------------------------------------------------------


def separatrix_momentum():
    """The largest momentum on the separatrix, at the bottom: 2 √(g ℓ) m ℓ for m = 1 kg, ℓ = 1 m,
    in kg m²/s."""
    return 2.0 * math.sqrt(ground_g())


def phase_portrait():
    """The pendulum's phase portrait: level curves of H = p²/(2 m ℓ²) − m g ℓ cos θ for a 1 kg bob
    on 1 m, the separatrix through the upright place, and the run from 60° as one closed curve."""
    g = ground_g()
    frame = Frame(70, 20, 440, 260, (-math.pi, math.pi), (-8.0, 8.0))
    body = [frame.axes([(-math.pi, "−π"), (-math.pi / 2, "−π/2"), (0, "0"), (math.pi / 2, "π/2"), (math.pi, "π")],
                       ticks(-8, 8, 4), "angle θ, rad", "momentum p, kg m²/s")]  # fmt: skip
    for level in (-0.9, -0.6, -0.3, 0.4, 0.9):
        energy = level * g
        top = math.acos(-energy / g)
        pts = []
        for k in range(0, 201):
            th = top * math.cos(2 * math.pi * k / 200)
            mom = math.sqrt(max(0.0, 2.0 * (energy + g * math.cos(th))))
            pts.append((th, mom if k <= 100 else -mom))
        body.append(line(frame, pts, "ink-3", 1.0))
    for level in (1.6, 2.6):
        energy = level * g
        for sign in (1.0, -1.0):
            pts = [(-math.pi + 2 * math.pi * k / 200, sign * math.sqrt(2.0 * (energy + g * math.cos(-math.pi + 2 * math.pi * k / 200)))) for k in range(201)]
            body.append(line(frame, pts, "ink-3", 1.0))
    for sign in (1.0, -1.0):
        pts = [(-math.pi + 2 * math.pi * k / 400, sign * math.sqrt(max(0.0, 2.0 * g * (1 + math.cos(-math.pi + 2 * math.pi * k / 400))))) for k in range(401)]
        body.append(line(frame, pts, "truth", 1.8, "6 3"))
    run = _trajectory("HAMILTONIAN_KEPT", "Verlet")
    body.append(line(frame, [(q[0], p[0]) for q, p in zip(run["q"][:200], run["p"][:200])], "range", 2.0))
    body.append(key(90, 335, [("ink-3", "level curves of H: swings inside, whole turns outside"),
                              ("truth", "the separatrix, H = m g ℓ, through the upright place", "dash"),
                              ("range", "the run from 60° at rest, one closed curve")]))  # fmt: skip
    return svg(540, 390, "The pendulum's phase portrait", "".join(body))


# --- Noether's quantities -------------------------------------------------------------------------


def hoop_jacobi():
    """The fast hoop's Jacobi integral over its 5 s run: (start, now, the run's estimate), J."""
    r = _symmetry("BEAD_ON_A_SPINNING_HOOP", "Fast hoop", "a shift in time")
    return r["start"], r["now"], r["estimate"]


def hoop_energy_change():
    """How far the fast hoop's bead's energy T + U moves over the run, J. Its H is Jacobi's
    integral T₂ − T₀ + U, so T + U = H + 2 T₀ = H + m R² Ω² sin²θ along the trajectory."""
    tr = _trajectory("BEAD_ON_A_SPINNING_HOOP", "Fast hoop")
    p = tr["parameters"]
    m, r, w = p["mass"], p["hoop"], p["spin"]
    energies = [h + m * r * r * (w * math.sin(q[0])) ** 2 for q, h in zip(tr["q"], tr["hamiltonian"])]
    return max(energies) - min(energies)


def bent_law():
    """The orbit in a pull bent to the inverse cube, over 15 s: (the energy function's start and
    its change, p_φ's start and its change, the eccentricity vector's size at the start, its size
    and angle at the end)."""
    h = _symmetry("NOETHER_WITH_A_BENT_LAW", "Orbit", "a shift in time")
    pp = _symmetry("NOETHER_WITH_A_BENT_LAW", "Orbit", "a shift of phi")
    tr = _trajectory("NOETHER_WITH_A_BENT_LAW", "Orbit")
    r0, v_phi = tr["q"][0][0], tr["p"][0][1] / tr["q"][0][0]  # p_φ = m r² φ̇, so r φ̇ = p_φ/(m r)
    k = tr["parameters"]["pull"] * tr["parameters"]["scale"] ** 2
    e0 = r0 * v_phi * v_phi / k - 1.0  # at an apse: |v × L|/(m k) − 1
    end = _system("NOETHER_WITH_A_BENT_LAW", "Orbit")["eccentricity"]
    return h["start"], h["now"] - h["start"], pp["start"], pp["now"] - pp["start"], e0, end["size"], end["angle"]


def apse_turn(exponent=2.1):
    """The turn of a nearly circular orbit's perihelion per orbit in a pull r^−n, degrees:
    360°/√(3 − n) − 360°."""
    return 360.0 / math.sqrt(3.0 - exponent) - 360.0


# --- a cloud keeps its area ------------------------------------------------------------------------


def clouds():
    """The two clouds of LIOUVILLE_BLOB: {name: (start area, end area, end estimate)}, J s."""
    return {r["cloud"]: (r["start_area"], r["area"], r["estimate"]) for r in _rows("LIOUVILLE_BLOB", "clouds")}


def cloud_figure():
    """The cloud of 64 pendulum states about the release at 60°, at the start and after 100
    steps of 0.0319 s under Störmer–Verlet and under forward Euler, in (θ, p)."""
    found = {r["cloud"]: r["points"] for r in _rows("LIOUVILLE_BLOB", "clouds")}
    frame = Frame(70, 20, 440, 260, (-2.0, 1.6), (-3.8, 1.2))
    body = [frame.axes(ticks(-2, 1.5, 0.5, digits=1), ticks(-3, 1, 1), "angle θ, rad", "momentum p, kg m²/s")]
    start = [(math.pi / 3 + 0.2 * math.cos(2 * math.pi * k / 64), 0.6 * math.sin(2 * math.pi * k / 64)) for k in range(65)]
    body.append(line(frame, start, "ink-3", 1.4, "4 3"))
    for name, ink in (("Verlet's cloud", "range"), ("Euler's cloud", "refuse")):
        pts = list(found[name]) + [found[name][0]]
        body.append(line(frame, pts, ink, 2.0))
    body.append(key(90, 345, [("ink-3", "the cloud at the start, about the release at 60°", "dash"),
                              ("range", "after 100 steps of Störmer–Verlet: the same area"),
                              ("refuse", "after 100 steps of forward Euler: the area grown")]))  # fmt: skip
    return svg(540, 400, "A cloud of pendulum states under two integrators", "".join(body))


# --- three integrators, one pendulum --------------------------------------------------------------


def kept():
    """HAMILTONIAN_KEPT at 100 s: {method: (H at the start, H now, the run's largest |H − H₀|/|H₀|)}."""
    out = {}
    for name in ("Euler", "RK4", "Verlet"):
        tr = _trajectory("HAMILTONIAN_KEPT", name)
        h = tr["hamiltonian"]
        out[name] = (h[0], h[-1], max(abs(x - h[0]) for x in h) / abs(h[0]))
    return out


def euler_over_the_top():
    """The first time forward Euler's H passes m g ℓ, the upright place's energy, in s."""
    tr = _trajectory("HAMILTONIAN_KEPT", "Euler")
    top = ground_g()
    return next(t for t, h in zip(tr["times"], tr["hamiltonian"]) if h > top)


def verlet_band():
    """The proven band of a linear oscillator under Verlet at the pendulum's small-swing ω and
    the run's step, (ω h, (ω h)²/(4 − (ω h)²)), from physics/analytical/bands.py."""
    from physics.analytical.bands import band

    omega = math.sqrt(ground_g())
    return omega * 0.05, band(omega, 0.05)


def integrators_figure():
    """The largest departure of H from H₀ so far, as a share of |H₀|, against time, for the three
    integrators on one pendulum let go at 60°, on a logarithmic axis."""
    from book_figures.ch0_marks import clipped, decades

    frame = Frame(80, 20, 430, 250, (0, 100), (1e-6, 100.0), ylog=True)
    body = [frame.axes(ticks(0, 100, 20), decades(-6, 2, 2), "time, s", "largest |H − H₀|/|H₀| so far")]
    marks = []
    for name, ink, dash in (("Euler", "refuse", None), ("RK4", "truth", "6 3"), ("Verlet", "range", None)):
        tr = _trajectory("HAMILTONIAN_KEPT", name)
        h0 = tr["hamiltonian"][0]
        worst, pts = 0.0, []
        for t, h in zip(tr["times"], tr["hamiltonian"]):
            worst = max(worst, abs(h - h0) / abs(h0))
            if worst > 0:
                pts.append((t, worst))
        marks.append(line(frame, pts, ink, 2.0, dash))
    body.append(clipped(frame, "ch16-integrators", "".join(marks)))
    body.append(key(100, 320, [("refuse", "forward Euler: grows without bound, past the top"),
                               ("truth", "RK4: grows in proportion to the time", "dash"),
                               ("range", "Störmer–Verlet: reaches its band in the first swing and stays")]))  # fmt: skip
    return svg(540, 380, "Three integrators on one pendulum: the energy's worst departure", "".join(body))


# --- the Earth's orbit in Hamilton's form ----------------------------------------------------------


def kepler():
    """KEPLER_IN_HAMILTONS_FORM over 50 years at 4 days a step: {method: (H₀, H's drift, the
    perihelion's turn over the run in degrees)}."""
    out = {}
    for name in ("Earth, implicit midpoint", "Earth, RK4"):
        r = _system("KEPLER_IN_HAMILTONS_FORM", name)
        out[name] = (r["hamiltonian_start"], r["hamiltonian_drift"], r["eccentricity"]["angle"])
    return out


def earth_perihelion_rate():
    """The Earth-Moon barycentre's longitude of perihelion, its rate in degrees a Julian century,
    from JPL's 'Approximate Positions of the Planets', Table 1, as the repository holds it
    (simulation/datasets/files/jpl_approx_pos.txt)."""
    path = Path(__file__).resolve().parents[2] / "simulation" / "datasets" / "files" / "jpl_approx_pos.txt"
    lines = path.read_text(encoding="utf-8").splitlines()
    k = next(i for i, l in enumerate(lines) if l.startswith("EM Bary") and "Table" not in l)
    return float(lines[k + 1].split()[4])


# --- chaos --------------------------------------------------------------------------------------------


def twins():
    """DOUBLE_PENDULUM_TWINS: (the separation at 2, 10 and 15 s, the exponent fitted between 2
    and 10 s in 1/s, the horizon ln(10⁹)/λ in s, the time the separation first reaches 1)."""
    rows = _rows("DOUBLE_PENDULUM_TWINS", "twins")[0]["history"]

    def at(t):
        return min(rows, key=lambda r: abs(r[0] - t))[1]

    lam = math.log(at(10.0) / at(2.0)) / 8.0
    reach = next(t for t, s in rows if s >= 1.0)
    return at(2.0), at(10.0), at(15.0), lam, math.log(1e9) / lam, reach


def twins_figure():
    """The twins' separation against time on a logarithmic axis, with the line of slope λ."""
    rows = _rows("DOUBLE_PENDULUM_TWINS", "twins")[0]["history"]
    frame = Frame(80, 20, 430, 250, (0, 18), (1e-10, 100.0), ylog=True)
    from book_figures.ch0_marks import decades

    body = [frame.axes(ticks(0, 18, 3), decades(-10, 2, 2), "time, s", "separation, rad")]
    body.append(line(frame, [(t, s) for t, s in rows if s > 0][::5], "range", 1.8))
    a2, _, _, lam, _, _ = twins()
    body.append(line(frame, [(t, a2 * math.exp(lam * (t - 2.0))) for t in (0.5, 16.0)], "truth", 1.4, "6 3"))
    body.append(key(100, 320, [("range", "the twins' separation, the run's"),
                               ("truth", f"e^(λ t) with λ = {number(lam, 3)} 1/s, fitted from 2 to 10 s", "dash")]))  # fmt: skip
    return svg(540, 360, "Two double pendulums 10⁻⁹ rad apart", "".join(body))


def sections():
    """DOUBLE_PENDULUM_SECTIONS over 40 s: for the regular and the chaotic run, (the count of
    marks, the least and greatest θ₂, the least and greatest p₂)."""
    out = {}
    for name in ("Section, regular", "Section, chaotic"):
        pts = _rows_section(name)
        th = [math.remainder(p["q"][1], 2 * math.pi) for p in pts]
        mom = [p["p"][1] for p in pts]
        out[name] = (len(pts), min(th), max(th), min(mom), max(mom))
    return out


def _rows_section(name):
    from simulation.observables import readings

    return readings.section(_run("DOUBLE_PENDULUM_SECTIONS"), name)["points"]


def section_twin_gaps():
    """The twins' separation at 40 s in the regular and the chaotic run."""
    rows = {r["of"]: r["separation"] for r in _rows("DOUBLE_PENDULUM_SECTIONS", "twins")}
    return rows["Regular, from 10 degrees"], rows["Chaotic, from 120 degrees"]


def sections_figure():
    """Poincaré's section of the double pendulum: the lower rod's (θ₂, p₂) each time the upper
    rod passes straight down moving to the right. Left, magnified, the release at 10°; right, the
    release at 120° on the whole circle."""
    left = Frame(70, 20, 190, 240, (-0.1, 0.1), (0.75, 0.95))
    right = Frame(340, 20, 230, 240, (-math.pi, math.pi), (-8.0, 10.0))
    body = [left.axes(ticks(-0.1, 0.1, 0.1, digits=1), ticks(0.75, 0.95, 0.05, digits=2), "θ₂, rad", "p₂, kg m²/s"),
            right.axes([(-math.pi, "−π"), (0, "0"), (math.pi, "π")], ticks(-8, 10, 4), "θ₂, rad", "")]  # fmt: skip
    for name, ink, frame in (("Section, regular", "range", left), ("Section, chaotic", "refuse", right)):
        pts = [(math.remainder(p["q"][1], 2 * math.pi), p["p"][1]) for p in _rows_section(name)]
        body.append(dots(frame, pts, ink, 3.2))
    body.append(key(90, 330, [("range", "released at 10°: the marks on one small loop (left, magnified)", "dot"),
                              ("refuse", "released at 120°: the marks over the whole circle (right)", "dot")]))  # fmt: skip
    return svg(600, 370, "Poincaré's section of the double pendulum", "".join(body))


def shinbrot():
    """Shinbrot's measured exponent and its σ, his model's, and the model's separation in the
    measured σ and the model's printed ± combined in quadrature (item 72, A0.40); last, the
    model's ± and the combined σ."""
    from mathematics.core.quantity import decimal
    from simulation.epistemic.data import ModelError, compare
    from simulation.datasets.chaos import CHAOS, PER_SECOND, SHINBROT_MODEL_SPREAD

    m = CHAOS["Shinbrot's double pendulum, lambda"]
    s = CHAOS["Shinbrot's simulation, lambda"]
    spread = ModelError(decimal(SHINBROT_MODEL_SPREAD, PER_SECOND), "sourced estimate",
                        "Shinbrot et al. 1992, section V: the model printed as 7.9 +- 0.4 1/s")  # fmt: skip
    verdict = compare("Shinbrot's model", s.value, m, model_error=spread)
    return (m.value.value, m.sigma.value, s.value.value, verdict.separation,
            spread.size.value, verdict.combined.value, verdict.verdict)  # fmt: skip


# --- the chronology --------------------------------------------------------------------------------

EVENTS = (
    (1834, "Hamilton's general method in dynamics"),
    (1838, "Liouville: the volume of a set of solutions kept"),
    (1890, "Poincaré's memoir on three bodies, with its sections"),
    (1918, "Noether: every symmetry of the action, a conserved quantity"),
    (1967, "Verlet steps a liquid of argon"),
    (1980, "Benettin et al.: all the Lyapunov exponents computed"),
    (1992, "Shinbrot et al. measure a double pendulum's exponent"),
)


def chronology():
    """The people and the results the stretch treats, on one axis of years."""
    frame = Frame(40, 20, 560, 10, (1825, 2000), (0, 1))
    body = [segment(frame.x(1825), 40, frame.x(2000), 40, "ink-3", 1.2)]
    for year in range(1825, 2001, 25):
        body.append(segment(frame.x(year), 36, frame.x(year), 44, "ink-3", 1.0))
        body.append(text(frame.x(year), 30, str(year), "middle", "ink-2", 10))
    for k, (year, words) in enumerate(EVENTS):
        y = 64 + 20 * k
        body.append(segment(frame.x(year), 40, frame.x(year), y - 4, "ink-3", 0.8, "2 2"))
        body.append(f'<circle cx="{frame.x(year):.1f}" cy="40" r="3" style="fill:var(--range)"/>')
        anchor = "start" if year < 1850 else "end"
        dx = 5 if anchor == "start" else -5
        body.append(text(frame.x(year) + dx, y, f"{year}  {words}", anchor, "ink", 10))
    return svg(640, 64 + 20 * len(EVENTS), "The stretch's chronology, 1834 to 1992", "".join(body))


# --- The rewritten Chapter 16, "Fluids" (2026-12-27): its figures are drawn in part2_fluids.py from the runs of the
# worlds in worlds/book/ (TORRICELLI_TANK, BERNOULLI_TUBE_1738, DALEMBERT_CYLINDER, DALEMBERT_EGG, SILL_IN_A_STREAM,
# POISEUILLE_TUBE_1846, UPWIND_PULSE, CENTRED_PULSE), reduced by part2_fluids_runs.py.

from book_figures.part2_fluids import (  # noqa: E402
    fluids_bernoulli_apparatus,
    fluids_bernoulli_runs,
    fluids_courant,
    fluids_euler_block,
    fluids_poiseuille,
    fluids_ring_pressure,
    fluids_sill,
    fluids_streamlines,
    fluids_tank_drain,
    fluids_tank_jets,
    fluids_upwind_pulses,
)


@functools.lru_cache(maxsize=None)
def smagorinsky_les_cascade() -> str:
    """Plot Kolmogorov k^(-5/3) inertial cascade vs molecular viscous and Smagorinsky-Lilly LES dissipation."""
    from book_figures._late_plots import SERIES, plot_curves

    # Dimensionless log10(k / k_0) from 0 to 3.2; Kolmogorov k_eta = 10^2.8, LES grid cutoff k_Delta = 10^1.8
    k_eta = 10.0 ** 2.8
    k_les = 10.0 ** 1.8
    pts_kolm, pts_dns, pts_les = [], [], []
    for i in range(160):
        lk = 3.2 * i / 159.0
        k = 10.0 ** lk
        e_kolm = k ** (-5.0 / 3.0)
        # Pao exponential dissipation spectrum for DNS and Smagorinsky-filtered LES
        e_dns = e_kolm * math.exp(-1.5 * ((k / k_eta) ** (4.0 / 3.0)))
        e_les = e_kolm * math.exp(-1.5 * ((k / k_les) ** (4.0 / 3.0)))
        if e_dns > 1e-9:
            pts_dns.append((lk, math.log10(e_dns)))
        if e_les > 1e-9:
            pts_les.append((lk, math.log10(e_les)))
        pts_kolm.append((lk, math.log10(e_kolm)))
    return plot_curves(
        "ch16-smagorinsky-les",
        "Kolmogorov k^(−5/3) cascade: DNS molecular cutoff vs Smagorinsky–Lilly LES cutoff",
        "log₁₀(wavenumber k / k₀)",
        "log₁₀ E(k) (arb. units)",
        [
            ("Inertial scaling E(k) ∝ k^(−5/3)", pts_kolm, SERIES[6], "4 3"),
            ("Resolved DNS (molecular ν, k_η = 630)", pts_dns, SERIES[0], None),
            ("Smagorinsky LES (ν_eff = ν + (C_s Δ)²|S|, k_Δ = 63)", pts_les, SERIES[1], None),
        ],
        x_bounds=(0.0, 3.2),
        y_bounds=(-7.5, 0.5),
    )
