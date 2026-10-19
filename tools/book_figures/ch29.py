"""Chapter 29's numbers and figures, "Diffusion": a drop of fluorescein followed as walkers and
as a field; the walkers' histogram against its counting noise; Fick's tube and the slab whose
two faces give the conservation of the dye; the walk's master equation and its continuum limit;
the grid, the amplification factors of the explicit, implicit and Crank-Nicolson steps, the
spike that Crank-Nicolson turns negative, and the order of each scheme measured by halving.

Each drawing function returns one SVG element as text, for {{svg:ch29.NAME}}; each number
function returns what the text reads with {{eval:ch29.NAME()}}. The walkers and the grid are the
preset DYE_SPREADS run by the Scene (simulation/presets/tier13a_diffusion.py); the schemes are
engine/tier13a_continuum/diffusion.py's own steps; the closed form is its gaussian(). Nothing
here computes physics: it reads runs and places their numbers.
"""

import functools
import math

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    arrow,
    bar,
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
from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, decimal
from engine.tier12_thermodynamics import brownian
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN, PASCAL_SECOND
from engine.tier13a_continuum import diffusion
from simulation import presets
from simulation.presets import tier13a_diffusion as dye

GREEN, AMBER, VIOLET = SERIES[2], SERIES[3], SERIES[4]

D = dye.D  # m²/s: fluorescein in water at 25 °C, Culbertson, Jacobson and Ramsey (2002)
RELEASE = dye.RELEASE  # s: the grid starts from the closed form this long after a point release
WALKERS = "Fluorescein, 0.577 nm"
GRID = "Fluorescein grid"
TIMES = (250, 500, 1000)  # s: the preset's marks
BINS_PER_SPREAD = 4  # a bin a quarter of the spread wide
REACH = 4  # bins out to four spreads each side
TEMPERATURE = 298.15  # K
VISCOSITY = 0.89e-3  # Pa s: water at 25 °C, as the preset gives it


# --- the molecule and its constant ------------------------------------------------------------


def stokes_radius_nm():
    """The radius whose Einstein relation gives fluorescein's D in water at 25 °C, in nm:
    a = k T / (6 π η D), the preset's 0.577 nm."""
    return BOLTZMANN.value * TEMPERATURE / (6 * math.pi * VISCOSITY * D) * 1e9


def spread_mm(t):
    """√(2 D t) in mm: the closed form's spread at time t."""
    return math.sqrt(2 * D * t) * 1e3


def peak(t):
    """The closed form's peak height for unit mass at time t, in m⁻¹."""
    return diffusion.gaussian(0.0, D, t)


# --- the walkers --------------------------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def run():
    """DYE_SPREADS run by the Scene to each mark: the walkers' places (m) and the grid's profile
    (x in m, c in kg/m³, its total in kg/m²) at 250, 500 and 1000 s."""
    scene = presets.load(presets.find_preset("DYE_SPREADS"))
    walkers = scene.system(WALKERS)
    found = {}
    for t in TIMES:
        scene.run(decimal(str(t), SECOND))
        profile = scene.field_profile(GRID)
        found[t] = {
            "places": [p.components[0].value for p in walkers.places],
            "x": [x.value for x in profile["x"]],
            "c": [c.value for c in profile["c"]],
            "mass": profile["mass"].value,
        }
    return found


def _edges(sigma):
    return [sigma * (k / BINS_PER_SPREAD - REACH) for k in range(2 * REACH * BINS_PER_SPREAD + 1)]


def _probabilities(edges, sigma):
    """Each bin's share under the Gaussian of spread sigma, from the error function."""
    cdf = [0.5 * (1 + math.erf(e / (sigma * math.sqrt(2)))) for e in edges]
    return [b - a for a, b in zip(cdf, cdf[1:])]


def histogram(places, t):
    """The walkers counted in bins a quarter spread wide over four spreads each side: the edges,
    the counts, each bin's share under the closed form, and the worst relative error among the
    bins holding at least a tenth of the largest share."""
    sigma = math.sqrt(2 * D * t)
    edges = _edges(sigma)
    counts = [0] * (len(edges) - 1)
    width = edges[1] - edges[0]
    for x in places:
        k = math.floor((x - edges[0]) / width)
        if 0 <= k < len(counts):
            counts[k] += 1
    shares = _probabilities(edges, sigma)
    most = max(shares)
    n = len(places)
    errors = [(abs(c / n - p) / p, p) for c, p in zip(counts, shares) if p >= 0.1 * most]
    worst, at = max(errors)
    return {"edges": edges, "counts": counts, "shares": shares, "worst": worst, "worst share": at,
            "least share": min(p for _, p in errors), "count": n}  # fmt: skip


def worst_bin(t=1000):
    """The worst bin's relative error of the preset's 10 000 walkers at t, in per cent."""
    return 100 * histogram(run()[t]["places"], t)["worst"]


def walkers_mean_square(t):
    """The walkers' mean square place at t, in m², beside 2 D t."""
    places = run()[t]["places"]
    return math.fsum(x * x for x in places) / len(places)


def binomial_noise(count, share):
    """The relative standard deviation of a bin's count, √((1 − p)/(N p)), in per cent."""
    return 100 * math.sqrt((1 - share) / (count * share))


def noise_at_edge():
    """The binomial noise of the least-filled bin the worst-bin rule admits, at 10⁴ walkers, %."""
    h = histogram(run()[1000]["places"], 1000)
    return binomial_noise(h["count"], h["least share"])


def noise_at_centre():
    """The binomial noise of the fullest bin at 10⁴ walkers, in per cent."""
    h = histogram(run()[1000]["places"], 1000)
    return binomial_noise(h["count"], max(h["shares"]))


def walkers_for_one_percent():
    """The walkers the least-filled admitted bin needs for its noise alone to reach 1 %."""
    h = histogram(run()[1000]["places"], 1000)
    p = h["least share"]
    return (1 - p) / (p * 1e-4)


COUNTS = (30, 100, 300, 1000, 3000, 10000)  # the Scene holds at most 10⁴ grains (A12.89)


@functools.lru_cache(maxsize=None)
def worst_by_count():
    """For each count of walkers, the worst bin's error at 1000 s, each a seeded run of the
    Scene's Brownian grains (one interval of 1000 s, seed 29), in per cent."""
    rows = []
    for count in COUNTS:
        scene = presets.Scene()
        scene.set_axes(1)
        interval = decimal("1000", SECOND)
        scene.set_step_size(interval)
        scene.add_brownian_grains("walkers", count, decimal("0.577e-9", METRE),
                                  decimal("298.15", KELVIN), decimal("0.89e-3", PASCAL_SECOND),
                                  interval, axes=1, seed=29)  # fmt: skip
        scene.stop_at_time(interval)
        scene.run()
        places = [p.components[0].value for p in scene.system("walkers").places]
        h = histogram(places, 1000)
        rows.append((count, 100 * h["worst"], binomial_noise(count, h["least share"])))
    return rows


def brownian_ratio():
    """The walkers' D, from the Einstein relation at the 0.577 nm radius, over the field's D:
    the two pictures share one constant to the radius's three figures."""
    drag = brownian.drag_coefficient(VISCOSITY, 0.577e-9)
    return brownian.diffusion_constant(TEMPERATURE, drag, BOLTZMANN.value) / D


# --- the grid ------------------------------------------------------------------------------------


def grid_error(t):
    """The grid's largest difference from the closed form at its time t (the closed form at
    t + RELEASE), in units of the closed form's peak."""
    found = run()[t]
    exact = [diffusion.gaussian(x, D, t + RELEASE) for x in found["x"]]
    return diffusion.peak_relative_error(found["c"], exact)


def grid_mass_error():
    """The largest departure of the grid's total from 1 kg/m² over the three marks."""
    return max(abs(run()[t]["mass"] - 1.0) for t in TIMES)


def grid_peak(t):
    return max(run()[t]["c"])


def closed_peak(t):
    return diffusion.gaussian(0.0, D, t + RELEASE)


def grid_r():
    """The preset's diffusion number, D dt/dx² at dx = 20 µm and dt = 2.5 s."""
    return diffusion.diffusion_number(D, dye.GRID_STEP.value, dye.DX.value)


def explicit_bound_s(dx=2e-5):
    """The explicit scheme's largest step dx²/(2D), in s."""
    return diffusion.largest_stable_time_step(D, dx)


def explicit_refusal():
    """The explicit step asked for r = 0.6: the engine's refusal, as its message."""
    try:
        diffusion.explicit_step([0.0, 1.0, 0.0], 0.6)
    except ValueError as refusal:
        return str(refusal)
    return "no refusal"


def spike_after_one_step(r=5.0, scheme="crank_nicolson"):
    """One step from a single spike of height 1 on 21 places: the value at the spike's place."""
    c = [0.0] * 21
    c[10] = 1.0
    step = diffusion.STEPS[scheme]
    return step(c, r)[10]


def spike_profile(r=5.0):
    c = [0.0] * 21
    c[10] = 1.0
    return diffusion.crank_nicolson_step(c, r)


def amplification(scheme, r, theta):
    """The factor one step multiplies the mode of phase k dx = θ by, from its derivation."""
    s = math.sin(theta / 2) ** 2
    if scheme == "explicit":
        return 1 - 4 * r * s
    if scheme == "implicit":
        return 1 / (1 + 4 * r * s)
    return (1 - 2 * r * s) / (1 + 2 * r * s)


ORDER_T = 100.0  # s
ORDER_DT = 0.4  # s at dx = 20 µm, r = 0.425


@functools.lru_cache(maxsize=None)
def order(scheme):
    """The largest error at 100 s, in units of the peak, at dx = 20 µm (191 places) and at
    10 µm (381 places, dt quartered), and the order log₂ of their ratio."""
    found = []
    for places, dx, dt in ((191, 2e-5, ORDER_DT), (381, 1e-5, ORDER_DT / 4)):
        x = diffusion.positions(places, dx)
        c = [diffusion.gaussian(xi, D, RELEASE) for xi in x]
        steps = round(ORDER_T / dt)
        c = diffusion.run(c, D, dx, dt, steps, scheme)
        exact = [diffusion.gaussian(xi, D, RELEASE + ORDER_T) for xi in x]
        found.append(diffusion.peak_relative_error(c, exact))
    return found[0], found[1], diffusion.observed_order(found[0], found[1])


def order_r():
    return diffusion.diffusion_number(D, ORDER_DT, 2e-5)


# --- drawings -------------------------------------------------------------------------------------


def walkers_and_field():
    """At 1000 s: the 10 000 walkers counted in bins a quarter spread wide, each count with its
    binomial standard deviation, beside the closed form's share per bin and the grid's field."""
    t = 1000
    found = run()[t]
    h = histogram(found["places"], t)
    sigma = math.sqrt(2 * D * t)
    n = h["count"]
    width = h["edges"][1] - h["edges"][0]
    frame = Frame(70, 40, 540, 240, (-4.2, 4.2), (0, 520))
    body = [title(20, 18, "A drop of fluorescein after 1000 s: 10 000 walkers and a field")]
    body.append(frame.axes(ticks(-4, 4, 1), ticks(0, 500, 100), "place x, in spreads √(2Dt) = "
                           f"{spread_mm(t):.3f} mm", "concentration, m⁻¹"))  # fmt: skip
    for a, count, p in zip(h["edges"], h["counts"], h["shares"]):
        mid = (a + width / 2) / sigma
        height = count / (n * width)
        sd = math.sqrt(n * p * (1 - p)) / (n * width)
        body.append(shade(frame, a / sigma + 0.02, (a + width) / sigma - 0.02, 0, height, "range", 0.28))
        body.append(bar(frame, mid, height - sd, height + sd, "ink-2", 1.0, 2.5))
    xs = [x / sigma for x in found["x"]]
    body.append(line(frame, [(a, c) for a, c in zip(xs, found["c"]) if -4.2 <= a <= 4.2], GREEN, 2.0))
    exact = [(k / 20, diffusion.gaussian(k / 20 * sigma, D, t)) for k in range(-84, 85)]
    body.append(line(frame, exact, "truth", 1.4, "4 3"))
    later = [(k / 20, diffusion.gaussian(k / 20 * sigma, D, t + RELEASE)) for k in range(-84, 85)]
    body.append(line(frame, later, VIOLET, 1.2, "2 3"))
    body.append(key(440, 70, [("range", "walkers per bin", "band"), ("ink-2", "± one binomial σ"),
                              ("truth", "closed form at 1000 s", "dash"), (GREEN, "the field on the grid"),
                              (VIOLET, "closed form at 1050 s", "dotted")]))  # fmt: skip
    return svg(640, 320, "walkers against the field", "".join(body))


def worst_against_count():
    """The worst bin's error against the number of walkers, beside the binomial noise of the
    least-filled admitted bin, on logarithmic axes; the grid's error at 1000 s as a line."""
    rows = worst_by_count()
    frame = Frame(80, 50, 500, 230, (20, 2e4), (1e-3, 100), xlog=True, ylog=True)
    body = [title(20, 18, "Worst bin at 1000 s against the number of walkers")]
    body.append(frame.axes(decades(2, 4), decades(-3, 2), "walkers N", "error, per cent"))
    body.append(line(frame, [(c, s) for c, _, s in rows], "truth", 1.6, "4 3"))
    body.append(dots(frame, [(c, w) for c, w, _ in rows], "range", 4.0))
    g = 100 * grid_error(1000)
    body.append(segment(frame.x(20), frame.y(g), frame.x(2e4), frame.y(g), GREEN, 1.8))
    body.append(segment(frame.x(20), frame.y(1), frame.x(2e4), frame.y(1), "ink-3", 1.0, "2 3"))
    body.append(text(frame.x(24), frame.y(1) - 5, "1 per cent", "start", "ink-2", 10))
    body.append(key(100, 200, [("range", "worst bin of a run", "dot"),
                              ("truth", "√((1 − p)/(Np)), least-filled bin", "dash"),
                              (GREEN, "the field on 1000 places")]))  # fmt: skip
    return svg(640, 320, "worst bin against walkers", "".join(body))


def fick_tube():
    """Fick's arrangement, after his description (1855): a glass tube cemented on a reservoir of
    salt, the whole sunk in a large vessel of water; a glass bulb hung from a balance arm weighs
    the solution at a chosen depth. Beside it, the steady profile his law predicts: linear in a
    tube of constant section. Schematic: Fick's dimensions are not recorded here."""
    body = [title(20, 18, "Fick's tube in its vessel (schematic) and the steady profile")]
    # the vessel of water
    body.append(segment(40, 60, 40, 300, "ink", 1.6) + segment(40, 300, 370, 300, "ink", 1.6)
                + segment(370, 300, 370, 60, "ink", 1.6))  # fmt: skip
    body.append(shade(Frame(40, 70, 330, 230, (0, 1), (0, 1)), 0, 1, 0, 1, "range", 0.07))
    body.append(text(360, 90, "water", "end", "ink-2", 10))
    # the reservoir of salt
    body.append(f'<rect x="120" y="250" width="130" height="45" style="fill:#e8e2d0;stroke:#6b6455"/>')
    for k in range(9):
        body.append(f'<rect x="{128 + 13 * k}" y="{276 - (k % 3) * 6}" width="7" height="7" '
                    'style="fill:#fff;stroke:#8a8270;stroke-width:0.8"/>')  # fmt: skip
    body.append(text(185, 262, "salt", "middle", "ink-2", 9))
    # the tube, graded from saturated at the bottom to fresh at the top
    for k in range(20):
        y = 110 + k * 7
        body.append(f'<rect x="165" y="{y}" width="40" height="7" '
                    f'style="fill:#1d5fc8;fill-opacity:{0.04 + 0.03 * k:.2f}"/>')
    body.append(segment(165, 110, 165, 250, "ink", 1.6) + segment(205, 110, 205, 250, "ink", 1.6))
    body.append(text(214, 120, "top: c = 0", "start", "ink-2", 9))
    body.append(text(214, 240, "foot: saturated", "start", "ink-2", 9))
    # the balance and the bulb
    body.append(segment(130, 40, 300, 40, "ink", 2.0) + segment(225, 40, 225, 28, "ink", 1.4))
    body.append(segment(185, 40, 185, 172, "ink-2", 0.8))
    body.append(f'<circle cx="185" cy="178" r="6" style="fill:#fff;stroke:#333"/>')
    body.append(text(305, 44, "balance arm", "start", "ink-2", 9))
    body.append(text(214, 182, "glass bulb weighed", "start", "ink-2", 9))
    body.append(text(214, 194, "at a chosen depth", "start", "ink-2", 9))
    # the predicted profile
    frame = Frame(440, 70, 170, 180, (0, 1), (0, 1))
    body.append(frame.axes(ticks(0, 1, 0.5), ticks(0, 1, 0.5), "c / saturation", "height / length"))
    body.append(line(frame, [(1, 0), (0, 1)], "truth", 2.0))
    body.append(text(525, 312, "Fick: dc/dx constant in a tube", "middle", "ink-2", 10))
    return svg(640, 330, "Fick's tube", "".join(body))


def slab():
    """The dye in a slab between x and x + Δx of section A: what flows in at one face and out at
    the other changes what the slab holds. The counted picture (walkers in a bin) beside the
    field picture (a concentration and a flux through each face)."""
    body = [title(20, 18, "One slab, counted and as a field")]
    for k, (x0, words) in enumerate(((40, "walkers counted in a bin"), (350, "a concentration and its flux"))):
        body.append(segment(x0 + 60, 50, x0 + 60, 230, "ink", 1.6))
        body.append(segment(x0 + 190, 50, x0 + 190, 230, "ink", 1.6))
        body.append(text(x0 + 125, 266, words, "middle", "ink", 10))
        body.append(text(x0 + 60, 46, "x", "middle", "ink", 10, italic=True))
        body.append(text(x0 + 190, 46, "x + Δx", "middle", "ink", 10, italic=True))
    seeds = [(0.13, 0.8), (0.35, 0.2), (0.52, 0.55), (0.71, 0.33), (0.9, 0.7), (0.22, 0.45),
             (0.61, 0.9), (0.44, 0.1), (0.83, 0.15), (0.05, 0.3), (0.3, 0.65), (0.77, 0.52)]  # fmt: skip
    for a, b in seeds:
        body.append(f'<circle cx="{40 + 60 + a * 130:.1f}" cy="{60 + b * 160:.1f}" r="3" style="fill:#1d5fc8"/>')
    for a, b in ((0.1, 0.3), (0.4, 0.7), (0.2, 0.85)):
        body.append(f'<circle cx="{40 + 10 + a * 45:.1f}" cy="{60 + b * 160:.1f}" r="3" style="fill:#1d5fc8"/>')
    for a, b in ((0.3, 0.5), (0.7, 0.2)):
        body.append(f'<circle cx="{40 + 195 + a * 45:.1f}" cy="{60 + b * 160:.1f}" r="3" style="fill:#1d5fc8"/>')
    body.append(text(165, 244, "N walkers in the bin", "middle", "ink-2", 9))
    for k in range(13):
        body.append(f'<rect x="{410 + 10 * k}" y="60" width="10" height="160" '
                    f'style="fill:#1d5fc8;fill-opacity:{0.32 - 0.018 * k:.3f}"/>')
    body.append(arrow(370, 140, 40, 0, "truth", 2.4))
    body.append(arrow(540, 140, 50, 0, "truth", 1.6))
    body.append(text(372, 128, "J(x)", "start", "truth", 11, italic=True))
    body.append(text(545, 128, "J(x + Δx)", "start", "truth", 11, italic=True))
    body.append(text(475, 244, "c(x, t), mass per volume", "middle", "ink-2", 9))
    return svg(640, 280, "a slab of the dye", "".join(body))


def lattice_walk():
    """The walk on a lattice of spacing a, a step every τ to either side with chance ½: the
    probability at a place after one step is the mean of its two neighbours' before."""
    body = [title(20, 18, "The walk's master equation: p(x, t + τ) = ½ p(x − a, t) + ½ p(x + a, t)")]
    frame = Frame(60, 50, 520, 170, (-6.5, 6.5), (0, 0.42))
    body.append(frame.axes([(k, f"{k}a") if k else (0, "0") for k in range(-6, 7, 2)],
                           ticks(0, 0.4, 0.1, digits=1), "place on the lattice", "probability"))  # fmt: skip
    # the exact distribution of a walk of 8 steps, from the binomial count
    n = 8
    rows = [(2 * k - n, math.comb(n, k) / 2**n) for k in range(n + 1)]
    for x, p in rows:
        body.append(shade(frame, x - 0.35, x + 0.35, 0, p, "range", 0.35))
    gauss = [(x / 10, 2 / math.sqrt(2 * math.pi * n) * math.exp(-((x / 10) ** 2) / (2 * n)))
             for x in range(-65, 66)]  # fmt: skip
    body.append(line(frame, gauss, "truth", 1.6, "4 3"))
    body.append(key(400, 74, [("range", "8 steps, counted exactly", "band"),
                              ("truth", "2 × Gaussian of variance 8a²", "dash")]))  # fmt: skip
    return svg(640, 260, "the lattice walk", "".join(body))


def amplification_factors():
    """The factor one step multiplies each mode by, against its phase k Δx, for the explicit
    step at r = 0.4, 0.5 and 0.6, the implicit step and Crank-Nicolson at the preset's r = 2.66."""
    frame = Frame(70, 40, 500, 240, (0, math.pi), (-1.5, 1.05))
    body = [title(20, 18, "Amplification factor of one step, by mode")]
    body.append(frame.axes([(0, "0"), (math.pi / 4, "π/4"), (math.pi / 2, "π/2"),
                            (3 * math.pi / 4, "3π/4"), (math.pi, "π")],
                           ticks(-1.5, 1, 0.5, digits=1), "phase k Δx of the mode", "g"))  # fmt: skip
    body.append(shade(frame, 0, math.pi, -1.5, -1, "fail", 0.08))
    thetas = [math.pi * k / 120 for k in range(121)]
    r = grid_r()
    for scheme, rr, ink, dash in (("explicit", 0.4, "range", None), ("explicit", 0.5, "range", "5 3"),
                                  ("explicit", 0.6, "fail", None), ("implicit", r, GREEN, None),
                                  ("crank_nicolson", r, AMBER, None)):  # fmt: skip
        body.append(line(frame, [(t, amplification(scheme, rr, t)) for t in thetas], ink, 2.0, dash))
    body.append(text(frame.x(0.1), frame.y(-1.25), "|g| > 1: the mode grows", "start", "fail", 10))
    body.append(key(80, 335, [("range", "explicit, r = 0.4"), ("range", "explicit, r = 0.5", "dash"),
                              ("fail", "explicit, r = 0.6")]))  # fmt: skip
    body.append(key(330, 335, [(GREEN, f"implicit, r = {r:.2f}"), (AMBER, f"Crank–Nicolson, r = {r:.2f}")]))
    return svg(640, 390, "amplification factors", "".join(body))


def order_by_halving():
    """The largest error at 100 s against the spacing, for the explicit step and Crank-Nicolson,
    on logarithmic axes, with a line of slope two through each pair."""
    frame = Frame(90, 40, 440, 220, (7e-6, 3e-5), (5e-5, 2e-3), xlog=True, ylog=True)
    body = [title(20, 18, "Error at 100 s against the spacing, r held at 0.425")]
    body.append(frame.axes([(1e-5, "10 µm"), (2e-5, "20 µm")], decades(-4, -3), "spacing Δx",
                           "largest error / peak"))  # fmt: skip
    for scheme, ink in (("explicit", "range"), ("crank_nicolson", AMBER)):
        coarse, fine, _ = order(scheme)
        body.append(dots(frame, [(2e-5, coarse), (1e-5, fine)], ink, 4.0))
        slope = [(x, coarse * (x / 2e-5) ** 2) for x in (8e-6, 2.6e-5)]
        body.append(line(frame, slope, ink, 1.2, "4 3"))
    body.append(key(110, 70, [("range", "explicit", "dot"), (AMBER, "Crank–Nicolson", "dot"),
                               ("ink-2", "slope 2", "dash")]))  # fmt: skip
    return svg(640, 300, "order by halving", "".join(body))


# --- numbers the text reads ----------------------------------------------------------------------


def drop_molecules(volume_m3=1e-9, molar=1.0):
    """The molecules in a drop of `volume_m3` at `molar` mol/m³ (1 µL of a millimolar solution)."""
    from engine.tier12_thermodynamics.units import AVOGADRO

    return volume_m3 * molar * AVOGADRO.value


def memory_s():
    """Ornstein's τ = m/ζ for the preset's walkers: a sphere of the Stokes radius at the Scene's
    default grain density, 1200 kg/m³."""
    scene = presets.load(presets.find_preset("DYE_SPREADS"))
    return scene.system(WALKERS).memory


def walk_departure():
    """The Scene's bound on the walk's departure from 2Dt over one 250 s interval (A12.87)."""
    scene = presets.load(presets.find_preset("DYE_SPREADS"))
    return scene.system(WALKERS).departure


def explicit_growth(r=0.6, steps=100):
    """|g|ⁿ for the highest mode of the explicit step at r: what n steps make of a rounding."""
    return abs(amplification("explicit", r, math.pi)) ** steps


def steps_to(t=1000.0, dt=None):
    """Steps of dt to reach t; dt the explicit bound at 20 µm unless given."""
    dt = explicit_bound_s() if dt is None else dt
    return math.ceil(t / dt - 1e-9)


def walkers_over_grid():
    """The walkers' worst bin over the grid's largest error, both at 1000 s."""
    return (worst_bin() / 100) / grid_error(1000)


def fullest_share():
    """The closed form's share in the fullest bin, the one at the centre."""
    return max(histogram(run()[1000]["places"], 1000)["shares"])
