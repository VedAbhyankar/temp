"""Chapter 26's figures and numbers, "Orbits in curved spacetime": the budget of Mercury's
perihelion as Clemence reduced it, a ball's throw as the path of greatest proper time, Newton's
closed ellipse beside an orbit that turns, the effective potential of the Schwarzschild metric
with its two special radii, an orbit at four Schwarzschild radii of a black hole, and a plunge
seen in proper time and in the time of the coordinates.

Each drawing function returns one SVG element as text, for {{svg:ch26.NAME}}; the other functions
return the numbers the text reads through {{eval}}. The orbits are the engine's
(engine/tier15b_geodesics), stepped by its Runge-Kutta step; the residual and the planets' shares
are Clemence's (simulation/datasets/mercury_perihelion.py and Berche and Medina's Table 2).
"""

import math
from functools import lru_cache

from book_figures.ch0_marks import (
    Frame,
    arrow,
    bar,
    dots,
    key,
    line,
    number,
    segment,
    shade,
    svg,
    text,
    ticks,
)
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier15b_geodesics import orbit, perihelion, plunge, radii
from simulation.data import compare
from simulation.datasets.mercury_perihelion import MERCURY_PERIHELION
from simulation.presets import tier15b as preset

C = orbit.C_SPEED
GM, A, E = preset.GM, preset.A, preset.E

# Clemence's Table 2 (1947), as Berche and Medina print it (arXiv:2402.04643, Table 2), in arcseconds
# a century: each planet's share of the advance, the Sun's asphericity, the precession, the observed.
PLANET_SHARES = (
    ("Venus", 277.856, 0.68),
    ("Jupiter", 153.584, 0.00),
    ("Earth", 90.038, 0.08),
    ("Saturn", 7.302, 0.01),
    ("Mars", 2.536, 0.00),
    ("Uranus", 0.141, 0.00),
    ("Neptune", 0.042, 0.00),
)
PRECESSION = (5025.645, 0.50)
OBSERVED = (5599.74, 0.41)
TABLE_TOTAL = (5557.18, 0.85)  # the table's printed sum of the precession, the planets and the Sun


def explained():
    """The precession, the planets' shares and the Sun's asphericity added from the rows as listed,
    with their σ in quadrature: (sum, σ). The table prints its own sum, TABLE_TOTAL."""
    sun, sun_sigma = perihelion.SUN_ASPHERICITY_ARCSECONDS
    total = PRECESSION[0] + sum(share for _, share, _ in PLANET_SHARES) + sun
    sigma = math.sqrt(PRECESSION[1] ** 2 + sum(s * s for _, _, s in PLANET_SHARES) + sun_sigma**2)
    return total, sigma


# --- Mercury ------------------------------------------------------------------------------------


def residual():
    """Clemence's residual after the planets, the record's measurement."""
    return MERCURY_PERIHELION["Mercury's perihelion advance not explained by the planets"]


def planets_total():
    return sum(share for _, share, _ in PLANET_SHARES)


def semi_latus_ratio():
    """G M/(c² p) for Mercury, p = a(1 − e²): the small number the advance is first order in."""
    return GM / (C * C * A * (1.0 - E * E))


def closed_form():
    """6πGM/(c² a(1 − e²)) per revolution, in arcseconds, and per century."""
    per_orbit = perihelion.closed_form_per_orbit(GM, A, E)
    return (per_orbit * perihelion.ARCSECONDS_PER_RADIAN,
            perihelion.per_century_arcseconds(per_orbit, GM, A))  # fmt: skip


def second_order():
    """The first omitted term for a nearly circular orbit, 27π x² per revolution with x = GM/(c²p),
    as arcseconds a century: the model error of the first-order formula."""
    x = semi_latus_ratio()
    return perihelion.per_century_arcseconds(27.0 * math.pi * x * x, GM, A)


def orbits_a_century():
    return perihelion.orbits_per_century(GM, A)


@lru_cache(maxsize=None)
def century_run():
    """The preset's run: the Schwarzschild orbit's advance a century at 4000 steps a revolution, its
    width (the step-doubling estimate and the twin's floor, A15b.4), and the twin's floor."""
    return preset._advances()


def verdict_run():
    run, width, _ = century_run()
    from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity

    return compare("Schwarzschild", Quantity(run, DIMENSIONLESS, radius=width), residual())


def verdict_newton():
    from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity

    return compare("Newton", Quantity(0.0, DIMENSIONLESS), residual())


def einstein_form():
    """Einstein's ε = 24π³a²/(T²c²(1 − e²)) with Kepler's T for Mercury, in arcseconds a revolution:
    equal to 6πGM/(c²a(1 − e²)) by T² = 4π²a³/GM."""
    period = 2.0 * math.pi * math.sqrt(A**3 / GM)
    eps = 24.0 * math.pi**3 * A * A / (period * period * C * C * (1.0 - E * E))
    return eps * perihelion.ARCSECONDS_PER_RADIAN, period / 86400.0


# --- the throw as the path of greatest proper time ------------------------------------------------


def surface_g():
    return EARTH_GM.value / EARTH_RADIUS.value**2


def throw_gain(height, duration=2.0):
    """c² (τ − T) for a clock thrown up and caught after T, on the path z = 4h t(T − t)/T²:
    (2/3) g h T − 8h²/(3T), in m²/s (first order in g z/c² and v²/c²)."""
    g = surface_g()
    return (2.0 / 3.0) * g * height * duration - 8.0 * height * height / (3.0 * duration)


def throw_best(duration=2.0):
    """The height of the greatest proper time, g T²/8, and the gain there, (τ − T) in seconds."""
    h = surface_g() * duration * duration / 8.0
    return h, throw_gain(h, duration) / (C * C)


# --- strong field ------------------------------------------------------------------------------


def black_hole():
    """The preset's black hole: its r_s in km, the orbit's periapsis advance per revolution in degrees
    from the run at 2000 and 4000 steps, and the first-order formula's."""
    gm, a, e = preset.BLACK_HOLE_GM, preset.BH_SEMI_MAJOR_AXIS, preset.BH_ECCENTRICITY
    runs = []
    for steps in (2000, 4000):
        angles, _ = perihelion.run(gm, a, e, 3, steps)
        runs.append(math.degrees(perihelion.advance_per_orbit(angles)))
    first = math.degrees(perihelion.closed_form_per_orbit(gm, a, e))
    return preset.SCHWARZSCHILD_RADIUS / 1000.0, runs, first


def _orbit_points(gm, a, e, turns, steps=2000, relativistic=True, scale=1.0):
    """(x, y) of an orbit from its perihelion, by the engine's RK4 step in φ, in units of `scale`."""
    u, l_squared, _ = orbit.perihelion_state(gm, a, e)
    k, eps, _, _ = orbit.coefficients(gm, l_squared)
    if not relativistic:
        eps = 0.0
    h = 2.0 * math.pi / steps
    w, phi, out = 0.0, 0.0, []
    for _ in range(int(turns * steps) + 1):
        r = 1.0 / u
        out.append((r * math.cos(phi) / scale, r * math.sin(phi) / scale))
        u, w = orbit.rk4_step(u, w, h, k, eps)
        phi += h
    return out


@lru_cache(maxsize=None)
def plunge_points():
    """(x, proper time σ, coordinate time t̂) at a run of stopping radii, released at 2.9 rₛ with
    λ = 2.99, RK4 in σ at the step 10⁻³ (the explainer's 10⁻⁴ moves σ in its seventh digit)."""
    out = [(2.9, 0.0, 0.0)]
    for stop in (2.88, 2.85, 2.8, 2.7, 2.6, 2.5, 2.4, 2.2, 2.0, 1.8, 1.6, 1.4, 1.3, 1.2, 1.15, 1.1, 1.08, 1.06, 1.04, 1.03, 1.02, 1.01, 1.005, 1.002, 1.001):
        run = plunge.plunge(2.9, 2.99, x_stop=stop, h=1e-3)
        out.append((stop, run["sigma"], run["t"]))
    return tuple(out)


def mercury_ratio():
    """Mercury's G M over the Sun's: the share of the advance its own mass would change."""
    return preset.MERCURY_GM / GM


def black_hole_swing():
    """The black-hole orbit's λ, its energy Ê² = V(4), and its far turning point, the second
    root of V(x) = Ê², found by bisection between 4.5 and 20 rₛ."""
    lam = preset.BH_SEMI_MAJOR_AXIS * (1.0 - preset.BH_ECCENTRICITY**2) / (2.0 * preset.SCHWARZSCHILD_RADIUS)
    level = radii.effective_potential(4.0, lam)
    lo, hi = 4.5, 20.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if radii.effective_potential(mid, lam) < level:
            lo = mid
        else:
            hi = mid
    return lam, level, 0.5 * (lo + hi)


def plunge_release():
    """Ê² = V(2.9) at λ = 2.99, and the horizon time in milliseconds for the ten-solar-mass hole."""
    seconds = plunge_horizon()[0] * preset.SCHWARZSCHILD_RADIUS / C
    return radii.effective_potential(2.9, 2.99), seconds * 1000.0


def plunge_horizon():
    """The proper time to the horizon by Simpson's rule after x = x₀ − s², and its estimate."""
    return plunge.horizon_proper_time(2.9, 2.99)


def plunge_turns():
    return plunge.plunge(2.9, 2.99, x_stop=1.01, h=1e-3)["turns"]


@lru_cache(maxsize=None)
def plunge_at_explainer_step():
    """(σ, t̂) at 1.01 rₛ at the explainer's step of 10⁻⁴ in σ, and at the figure's 10⁻³."""
    fine = plunge.plunge(2.9, 2.99, x_stop=1.01, h=1e-4)
    coarse = plunge.plunge(2.9, 2.99, x_stop=1.01, h=1e-3)
    return (fine["sigma"], fine["t"]), (coarse["sigma"], coarse["t"])


def tenfold_approach():
    """What each tenfold approach to the horizon adds to the far clock's t̂ near x = 1: the integral
    of dt̂ ≈ Ê dx/((x − 1) √(Ê² − V)) with Ê² − V → Ê² there, ln 10 in units of rₛ/c."""
    return math.log(10.0)


# --- the scales of the text --------------------------------------------------------------------


def mercury_speed():
    """Mercury's circular speed √(G M/a) at its mean distance, in km/s."""
    return math.sqrt(GM / A) / 1000.0


def sun_lengths():
    """G M/c² for the Sun in km (half its Schwarzschild radius), and Mercury's semi-latus rectum
    p = a(1 − e²) in millions of km."""
    return GM / (C * C) / 1000.0, A * (1.0 - E * E) / 1e9


def precession_period():
    """The years the equinox takes to go once round the ecliptic at the general precession of
    Clemence's table: 1 296 000 arcseconds over the rate a century, times a hundred."""
    return 1296000.0 / PRECESSION[0] * 100.0


def relativistic_share():
    """The largest (p u)², (1 + e)², and the term 3 G M u²/c² over G M/L² at the perihelion,
    3 (G M/(c² p)) (1 + e)², for Mercury."""
    peak = (1.0 + E) ** 2
    return peak, 3.0 * semi_latus_ratio() * peak


def newton_apoapsis():
    """The far turning point of Newton's ellipse through the black-hole orbit's starting state,
    a(1 + e), in Schwarzschild radii."""
    return preset.BH_SEMI_MAJOR_AXIS * (1.0 + preset.BH_ECCENTRICITY) / preset.SCHWARZSCHILD_RADIUS


def limb_in_schwarzschild_radii():
    """The Sun's radius in Schwarzschild radii of the Sun."""
    from engine.tier19_stars.units import SOLAR_RADIUS

    return SOLAR_RADIUS / (2.0 * GM / (C * C))


# --- drawings ---------------------------------------------------------------------------------


def budget():
    """Mercury's perihelion advance after the precession: each planet's share as Clemence computed it,
    the residual, and Einstein's 42.98, arcseconds a century, on one axis."""
    rows = list(PLANET_SHARES[:5]) + [("residual", residual().value.value, residual().sigma.value)]
    frame = Frame(150, 20, 440, 250, (0.0, 300.0), (-0.7, float(len(rows))))
    body = [frame.axes(ticks(0, 300, 50), [], xlabel="arcseconds a century")]
    for k, (name, value, sigma) in enumerate(rows):
        y0, y1 = len(rows) - k - 0.2, len(rows) - k - 0.8
        ink = "#c2185b" if name == "residual" else "#1d5fc8"
        body.append(shade(frame, 0.0, value, y0, y1, ink, 0.5))
        body.append(text(frame.left - 8, frame.y((y0 + y1) / 2) + 4, name, "end", "ink", 11))
        shown = f"{value:.3f}" if name != "residual" else f"{value:.2f} ± {sigma:.2f}"
        body.append(text(frame.x(value) + 6, frame.y((y0 + y1) / 2) + 4, shown, "start", ink, 10))
    run = century_run()[0]
    body.append(segment(frame.x(run), frame.y(0.85), frame.x(run), frame.y(-0.3), "#17734a", 2.2))
    body.append(text(frame.x(run) + 6, frame.y(-0.35), f"Schwarzschild orbit, {run:.2f}", "start", "#17734a", 10))
    return svg(640, 320, "Mercury's perihelion advance a century: the planets' shares and the residual",
               "".join(body))


def throw():
    """c²(τ − T) for a clock thrown up and caught 2 s later, against the height of its path, with
    the free throw's height g T²/8 at the maximum; the path drawn in the inset as z against t."""
    g = surface_g()
    best, _ = throw_best()
    hs = [k * 0.1 for k in range(0, 121)]
    frame = Frame(80, 30, 400, 230, (0.0, 12.0), (-150.0, 70.0))
    body = [frame.axes(ticks(0, 12, 2), ticks(-150, 50, 50), xlabel="height of the path h, m",
                       ylabel="c² (τ − T), m²/s")]  # fmt: skip
    body.append(line(frame, [(h, throw_gain(h)) for h in hs], "#1d5fc8", 2.2))
    body.append(segment(frame.x(best), frame.y(-150), frame.x(best), frame.y(throw_gain(best)), "#c2185b", 1.2, "4 3"))
    body.append(dots(frame, [(best, throw_gain(best))], "#c2185b", 4.0))
    body.append(text(frame.x(best) + 8, frame.y(throw_gain(best)) - 8,
                     f"free throw: h = gT²/8 = {best:.2f} m", "start", "#c2185b", 10))
    body.append(text(frame.x(0.3), frame.y(-8), "held still: τ = T", "start", "ink-3", 10))
    inset = Frame(530, 60, 150, 150, (0.0, 2.0), (0.0, 10.0))
    body.append(inset.axes(ticks(0, 2, 1), ticks(0, 10, 5), xlabel="t, s", ylabel="z, m"))
    for h, ink, dash in ((2.0, "ink-3", "3 3"), (best, "#c2185b", None), (9.0, "ink-3", "3 3")):
        body.append(line(inset, [(t / 20, 4 * h * (t / 20) * (2 - t / 20) / 4.0) for t in range(41)], ink, 1.6, dash))
    return svg(700, 300, "The proper time of a thrown clock against the height of its path: greatest "
               "for the free throw", "".join(body))


def turning():
    """Newton's ellipse, which closes, beside an orbit whose perihelion turns, drawn from the orbit
    equation with 3GM/c² enlarged so that G M/(c² p) = 0.01; the perihelia marked."""
    a, e = 1.0, 0.5
    gm_newton = 1.0
    body = []
    for k, (title_words, rel) in enumerate((("Newton: the ellipse closes", False),
                                            ("with the term 3GMu²/c²", True))):  # fmt: skip
        frame = Frame(40 + k * 330, 40, 260, 260, (-2.0, 1.2), (-1.6, 1.6))
        p = a * (1 - e * e)
        u, w = (1 + e) / p, 0.0
        kk = gm_newton / (gm_newton * p)
        eps = 3.0 * 0.01 * p if rel else 0.0  # 3GM/c² with GM/(c² p) = 0.01
        steps, turns = 2000, 3
        h = 2 * math.pi / steps
        pts, peri, phi = [], [], 0.0
        for i in range(steps * turns + 1):
            r = 1.0 / u
            pts.append((r * math.cos(phi), r * math.sin(phi)))
            un, wn = orbit.rk4_step(u, w, h, kk, eps)
            if w > 0.0 >= wn:
                peri.append((1 / un * math.cos(phi + h), 1 / un * math.sin(phi + h)))
            u, w, phi = un, wn, phi + h
        body.append(line(frame, pts[::8], "#1d5fc8", 1.4))
        body.append(dots(frame, [(0.0, 0.0)], "#b06d00", 5.0))
        body.append(dots(frame, [pts[0]] + peri, "#c2185b", 3.5))
        body.append(text(frame.x(-0.4), 24, title_words, "middle", "ink", 11))
    body.append(text(370, 330, "drawn with G M/(c² p) = 0.01; for Mercury it is 2.7 × 10⁻⁸", "middle", "ink-3", 10))
    return svg(700, 345, "A closed Newtonian ellipse beside an orbit whose perihelion turns",
               "".join(body))


def potential():
    """The effective potential V(x) = (1 − 1/x)(1 + λ/x²) for four angular momenta, with the
    circular orbits (its stationary points), the ISCO at 3 rₛ and the photon sphere at 1.5 rₛ."""
    frame = Frame(80, 30, 480, 260, (1.0, 12.0), (0.80, 1.05))
    body = [frame.axes(ticks(1, 12, 1), ticks(0.8, 1.05, 0.05, digits=2), xlabel="r / rₛ",
                       ylabel="V(x)")]  # fmt: skip
    xs = [1.0 + k * 0.02 for k in range(551)]
    for lam, ink in ((2.99, "#b06d00"), (3.0, "#17734a"), (3.4, "#1d5fc8"), (4.0, "#6b33a6")):
        pts = [(x, radii.effective_potential(x, lam)) for x in xs]
        body.append(line(frame, [(x, v) for x, v in pts if 0.8 <= v <= 1.05], ink, 1.8))
    for x in (3.0,):
        body.append(dots(frame, [(x, radii.effective_potential(x, 3.0))], "#17734a", 4.0))
    lam = 4.0  # circular orbits of λ = 4: x = λ ± √(λ² − 3λ)
    for x in (lam - math.sqrt(lam * lam - 3 * lam), lam + math.sqrt(lam * lam - 3 * lam)):
        body.append(dots(frame, [(x, radii.effective_potential(x, lam))], "#6b33a6", 4.0, hollow=x < 3))
    body.append(segment(frame.x(1.5), frame.top, frame.x(1.5), frame.top + frame.height, "ink-3", 1, "3 3"))
    body.append(text(frame.x(1.5) + 4, frame.top + 12, "photon sphere 1.5 rₛ", "start", "ink-3", 10))
    body.append(segment(frame.x(3.0), frame.top + 20, frame.x(3.0), frame.top + frame.height, "#17734a", 1, "3 3"))
    body.append(text(frame.x(3.0) + 4, frame.top + 32, "ISCO 3 rₛ", "start", "#17734a", 10))
    body.append(key(590, 60, [("#b06d00", "λ = 2.99"), ("#17734a", "λ = 3"), ("#1d5fc8", "λ = 3.4"),
                              ("#6b33a6", "λ = 4")]))  # fmt: skip
    return svg(700, 330, "The Schwarzschild effective potential for four angular momenta, with the ISCO "
               "and the photon sphere", "".join(body))


def rosette():
    """The preset's orbit about a 10 solar-mass black hole from periapsis at 4 rₛ, three revolutions
    of the Schwarzschild orbit beside Newton's ellipse through the same state, in units of rₛ."""
    rs = preset.SCHWARZSCHILD_RADIUS
    gm, a, e = preset.BLACK_HOLE_GM, preset.BH_SEMI_MAJOR_AXIS, preset.BH_ECCENTRICITY
    rel = _orbit_points(gm, a, e, 3.0, scale=rs)
    newton = _orbit_points(gm, a, e, 1.0, relativistic=False, scale=rs)
    frame = Frame(60, 30, 300, 300, (-24.0, 8.0), (-16.0, 16.0))
    body = [frame.axes(ticks(-20, 5, 5), ticks(-15, 15, 5), xlabel="x / rₛ", ylabel="y / rₛ")]
    body.append(line(frame, newton[::5], "ink-3", 1.4, "5 3"))
    body.append(line(frame, rel[::5], "#1d5fc8", 1.6))
    circle = [(math.cos(2 * math.pi * k / 60), math.sin(2 * math.pi * k / 60)) for k in range(61)]
    body.append(line(frame, circle, "ink", 2.0))
    body.append(line(frame, [(3 * x, 3 * y) for x, y in circle], "#17734a", 1.0, "3 3"))
    body.append(key(390, 80, [("#1d5fc8", "Schwarzschild orbit, three turns"),
                              ("ink-3", "Newton's ellipse, same start", "dash"),
                              ("ink", "the horizon, r = rₛ"),
                              ("#17734a", "the ISCO, r = 3 rₛ", "dotted")]))  # fmt: skip
    return svg(680, 370, "An orbit about a black hole from 4 Schwarzschild radii: it turns by 259 degrees "
               "a revolution", "".join(body))


def plunge_figure():
    """The plunge from 2.9 rₛ: the radius against the proper time σ = cτ/rₛ and against the
    coordinate time t̂ = ct/rₛ."""
    pts = plunge_points()
    frame = Frame(80, 30, 480, 240, (0.0, 95.0), (1.0, 3.0))
    body = [frame.axes(ticks(0, 90, 15), ticks(1, 3, 0.5), xlabel="time, in rₛ/c",
                       ylabel="r / rₛ")]  # fmt: skip
    body.append(line(frame, [(s, x) for x, s, _ in pts], "#1d5fc8", 2.0))
    body.append(dots(frame, [(s, x) for x, s, _ in pts], "#1d5fc8", 2.6))
    body.append(line(frame, [(t, x) for x, _, t in pts], "#c2185b", 2.0))
    body.append(dots(frame, [(t, x) for x, _, t in pts], "#c2185b", 2.6))
    tau_h = plunge_horizon()[0]
    body.append(segment(frame.x(tau_h), frame.y(1.0), frame.x(tau_h), frame.y(1.3), "#1d5fc8", 1.2, "3 3"))
    body.append(text(frame.x(tau_h) - 4, frame.y(1.33), f"horizon at σ = {tau_h:.2f}", "end", "#1d5fc8", 10))
    body.append(key(100, 300, [("#1d5fc8", "against proper time σ = cτ/rₛ", "dot"),
                               ("#c2185b", "against coordinate time ct/rₛ", "dot")]))  # fmt: skip
    return svg(640, 340, "A plunge into a black hole in proper time and in coordinate time", "".join(body))
