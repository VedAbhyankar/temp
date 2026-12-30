"""Chapter 12's figures and numbers, "Constraint and friction": a constraint as a plane in the
space of velocities, the stack with and without the memory of its pushes, the coefficients of
friction against Leonardo's quarter, the wedge of friction on a slope, Coulomb's oak sleds
against the law of one time scale, the cue ball that slides and then rolls, and the pendulum
on a joint.

Each figure function returns one SVG element as text, for {{svg:ch12.NAME}}; the other
functions give the numbers the text reads by {{eval:...}}. The runs are the presets' own
(simulation/presets/tier8.py, tier8_history.py), read through simulation.run_cache, so a run is
made once per change of the code it depends on; the closed forms are the engine's arithmetic
on quantities.
"""

import functools
import math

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
from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, decimal
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS

# --- the ground's pull ---------------------------------------------------------------------


def ground_g():
    """The planet's pull at its surface, G M / R², the field every scene of the chapter stands
    in (A5.27), in m/s²."""
    return EARTH_GM * (1.0 / (EARTH_RADIUS * EARTH_RADIUS))


def along_slope(degrees_):
    """g sin θ: the pull along a slope tilted θ, in m/s²."""
    return ground_g() * math.sin(math.radians(degrees_))


def across_slope(degrees_):
    """g cos θ: the press into a slope tilted θ per unit mass, in m/s²."""
    return ground_g() * math.cos(math.radians(degrees_))


# --- a condition and its row -----------------------------------------------------------------


def box_corner_k():
    """K = 1/m + (r × n)²/I for the stack's bottom box at a corner on the floor: 1 kg, 0.4 m by
    0.2 m, the corner 0.2 m to the side of the centre, n straight up; in 1/kg."""
    mass = decimal("1", KILOGRAM)
    width, height = decimal("0.4", METRE), decimal("0.2", METRE)
    inertia = mass * (width * width + height * height) * (1.0 / 12.0)
    arm = decimal("0.2", METRE)  # r × n for n = (0, 1) is the corner's sideways offset
    return 1.0 / mass + arm * arm * (1.0 / inertia), inertia


ROD_MASSES = ("1", "2")  # kg, the two bodies joined by a rod along their line
ROD_SPEEDS = ("2", "-0.5")  # m/s, their velocities before the rod acts


def rod_pair():
    """Two bodies on a line joined by a rod that keeps their distance: the condition
    v₂ − v₁ = 0, the row J = (−1, 1), K = 1/m₁ + 1/m₂, the impulse λ = (0 − J w)/K and the
    velocities after, each body changed by λ Jᵢ/mᵢ. Returns a dict of quantities."""
    m1, m2 = (decimal(m, KILOGRAM) for m in ROD_MASSES)
    v1, v2 = (decimal(v, METRE_PER_SECOND) for v in ROD_SPEEDS)
    rate = v2 - v1
    k = 1.0 / m1 + 1.0 / m2
    impulse = (0.0 * METRE_PER_SECOND - rate) * (1.0 / k)
    after1, after2 = v1 - impulse * (1.0 / m1), v2 + impulse * (1.0 / m2)
    common = (m1 * v1 + m2 * v2) * (1.0 / (m1 + m2))
    return {"m1": m1, "m2": m2, "v1": v1, "v2": v2, "rate": rate, "k": k, "impulse": impulse,
            "after1": after1, "after2": after2, "common": common}  # fmt: skip


def velocity_plane():
    """The two bodies' velocities as one point w = (v₁, v₂); the rod's condition, the line
    v₂ = v₁; the impulse's change of w along M⁻¹ Jᵀ, which lands on the line at the common
    velocity; and the plain perpendicular Jᵀ beside it."""
    found = rod_pair()
    v1, v2 = found["v1"].value, found["v2"].value
    a1, a2 = found["after1"].value, found["after2"].value
    frame = Frame(70, 34, 300, 300, (-1.5, 2.5), (-1.5, 2.5))
    body = [title(70, 16, "two velocities as one point, and the rod's condition")]
    body.append(frame.axes(ticks(-1, 2, 1, " m/s"), ticks(-1, 2, 1, " m/s"),
                           "v₁, the 1 kg body", "v₂, the 2 kg body"))  # fmt: skip
    body.append(line(frame, [(-1.5, -1.5), (2.5, 2.5)], "truth", 2.2))
    body.append(text(frame.x(1.55), frame.y(2.25), "v₂ = v₁: the motions", "end", "truth", 11))
    body.append(text(frame.x(1.55), frame.y(2.25) + 14, "the rod allows", "end", "truth", 11))
    x0, y0 = frame.x(v1), frame.y(v2)
    body.append(arrow(x0, y0, frame.x(a1) - x0, frame.y(a2) - y0, "range", 2.2))
    # the plain perpendicular, (−1, 1), from the same start, to the line
    mid = (v1 + v2) / 2.0
    body.append(segment(x0, y0, frame.x(mid), frame.y(mid), "ink-3", 1.4, "4 3"))
    body.append(dots(frame, [(v1, v2)], "ink", 4.0))
    body.append(dots(frame, [(a1, a2)], "range", 4.5))
    body.append(text(x0 + 8, y0 + 4, f"before, ({number(v1, 3)}, {number(v2, 3)})", "start", "ink", 11))
    body.append(text(frame.x(a1) - 8, frame.y(a2) - 10,
                     f"after, both at {number(a1, 4)}", "end", "range", 11))  # fmt: skip
    body.append(key(80, 380, [("range", "the rod's impulse: Δw = λ M⁻¹ Jᵀ, momentum kept"),
                              ("ink-3", "the plain perpendicular Jᵀ = (−1, 1)", "dash")]))  # fmt: skip
    return svg(440, 410, "Two velocities as one point and the rod's condition", "".join(body))


# --- the stack, with and without a memory ----------------------------------------------------


@functools.lru_cache(maxsize=None)
def _stack(key_):
    """(times, heights of the top box's centre, radii) from the preset's run."""
    from simulation import presets, run_cache

    scene = run_cache.run_preset(presets.find_preset(key_))
    top = next(o for o in scene.objects() if o.name == "Box 3")
    trace = scene.trace(top.id)
    return tuple(trace.time), tuple(trace.column("x", 1)), tuple(trace.radii("x", 1))


def stack_drop(key_, at):
    """How far the top box's centre stands below its start, 0.5 m, at the time `at`, in m."""
    times, heights, _ = _stack(key_)
    k = min(range(len(times)), key=lambda i: abs(times[i] - at))
    return 0.5 - heights[k]


def stack_radius(key_, at):
    """The range's radius of the top box's height at the time `at`, in m."""
    times, _, radii = _stack(key_)
    k = min(range(len(times)), key=lambda i: abs(times[i] - at))
    return radii[k]


def stack_memory():
    """The top box's sinking below its start against time, solved afresh each step and solved
    from the last step's pushes, in micrometres."""
    frame = Frame(70, 34, 430, 220, (0, 1.0), (0, 520))
    body = [title(70, 16, "how far the top box of three has sunk")]
    body.append(frame.axes(ticks(0, 1, 0.2, " s"), ticks(0, 500, 100), "time",
                           "sunk below its start, µm"))  # fmt: skip
    for key_, ink in (("STACK_WITHOUT_MEMORY", "fail"), ("STACK_RESTS", "range")):
        times, heights, _ = _stack(key_)
        points = [(t, (0.5 - y) * 1e6) for t, y in zip(times, heights)][::5]
        body.append(line(frame, points, ink, 2.2))
    last = stack_drop("STACK_WITHOUT_MEMORY", 0.2) * 1e6
    body.append(dots(frame, [(0.2, last)], "fail", 4.0))
    body.append(text(frame.x(0.2) + 8, frame.y(last) + 4, f"{number(last, 3)} µm at 0.2 s, and the run stops",
                     "start", "fail", 11))  # fmt: skip
    rests = stack_drop("STACK_RESTS", 1.0) * 1e6
    body.append(text(frame.x(1.0), frame.y(rests) - 8, f"{number(rests, 2)} µm at 1 s", "end", "range", 11))
    body.append(key(300, 90, [("fail", "each step's pushes found from nothing"),
                              ("range", "each step started from the last step's pushes")]))  # fmt: skip
    return svg(540, 300, "The top box of a stack, with and without a memory", "".join(body))


# --- the presets' runs -----------------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def run(key_):
    """The scene of the preset `key_` after its run, made once per change of the code."""
    from simulation import presets, run_cache

    return run_cache.run_preset(presets.find_preset(key_))


def body(key_, name):
    """The named body of a preset's run."""
    return next(o for o in run(key_).objects() if o.name == name)


def speed(key_, name):
    """The body's speed at the end of the run, |v|, in m/s."""
    trace = run(key_).trace(body(key_, name).id)
    return math.hypot(trace.column("v", 0)[-1], trace.column("v", 1)[-1])


def travelled(key_, name):
    """How far the body's centre moved from its first sample to its last, in m."""
    trace = run(key_).trace(body(key_, name).id)
    dx = trace.column("x", 0)[-1] - trace.column("x", 0)[0]
    dy = trace.column("x", 1)[-1] - trace.column("x", 1)[0]
    return math.hypot(dx, dy)


def end_time(key_):
    """The run's clock at its stop, in s."""
    trace = run(key_).trace(run(key_).objects()[-1].id)
    return trace.time[-1]


def friction_pairs(key_):
    """The friction readings of each touching pair at the run's end (readings.friction)."""
    from simulation.observables import readings

    return readings.friction(run(key_))["pairs"]


def pair_force(key_, which="friction_force"):
    """The first pair's friction or normal force at the run's end, in N."""
    return friction_pairs(key_)[0][which]["value"]


# --- the coefficients ------------------------------------------------------------------------


def coefficient(label):
    """A row of the FRICTION dataset (simulation/datasets/friction.py)."""
    from simulation.datasets.friction import FRICTION

    return FRICTION[label]


PITENIS_SHORT = (
    ("padauk, sanded and cleaned, flat", "Padauk on maple, sanded and cleaned, flat (about 420 cm2)"),
    ("padauk, sanded and cleaned, on end", "Padauk on maple, sanded and cleaned, on end (about 150 cm2)"),
    ("padauk, clean, as machined", "Padauk on maple, clean, as machined"),
    ("padauk, olive sawdust between", "Padauk on maple, sanded, olive sawdust between"),
    ("bubinga, rough and sullied", "Bubinga on maple, rough and sullied by hand, on end"),
    ("maple on steel, greased with tallow", "Maple on steel, greased with pork tallow, static"),
)


@functools.lru_cache(maxsize=None)
def quarter_verdicts():
    """Leonardo's quarter beside each measured coefficient: ((short label, value, sigma,
    separation in sigma, verdict), ...), from simulation.data.compare (A0.40)."""
    from simulation.epistemic.data import compare

    quarter = coefficient("Leonardo c. 1497-1515, sliding friction over weight").value
    rows = []
    for short, label in PITENIS_SHORT:
        found = coefficient(label)
        c = compare("a quarter of the weight", quarter, found)
        sigma = found.sigma.value if found.sigma is not None else None
        rows.append((short, found.value.value, sigma, c.separation, c.verdict))
    return tuple(rows)


def verdict_of(short):
    """(separation in sigma, verdict) of the quarter beside one row of quarter_verdicts."""
    row = next(r for r in quarter_verdicts() if r[0].startswith(short))
    return row[3], row[4]


def coefficients_against_quarter():
    """Each coefficient of the rebuilt table, with its sigma as a bar, against the quarter."""
    rows = quarter_verdicts()
    frame = Frame(250, 44, 280, 30 * len(rows), (0, 0.9), (len(rows), 0))
    parts = [title(20, 18, "static friction of wood, measured, against a quarter of the weight")]
    parts.append(frame.axes(ticks(0, 0.8, 0.2), [], "friction over weight", ""))
    parts.append(segment(frame.x(0.25), frame.top - 6, frame.x(0.25), frame.top + frame.height, "truth", 2.0, "5 3"))
    parts.append(text(frame.x(0.25) + 4, frame.top - 10, "Leonardo's quarter", "start", "truth", 11))
    for k, (short, value, sigma, sep, verdict) in enumerate(rows):
        y = frame.y(k + 0.5)
        parts.append(segment(frame.x(value - sigma), y, frame.x(value + sigma), y, "range", 2.0))
        parts.append(f'<circle cx="{frame.x(value):.1f}" cy="{y:.1f}" r="3.6" style="fill:var(--range)"/>')
        parts.append(text(frame.left - 8, y + 4, short, "end", "ink", 11))
        parts.append(text(frame.left + frame.width + 10, y + 4, f"{number(sep, 3)} σ: {verdict}", "start", "ink-2", 10))
    return svg(680, 30 * len(rows) + 100, "Coefficients of wood against Leonardo's quarter", "".join(parts))


def apparatus():
    """The apparatus of Leonardo's sketch and of the rebuilt table: a block of weight W on a
    level plane, a cord over a pulley to a hanging weight, and the four forces on the block."""
    parts = [title(20, 18, "a block on a level table, pulled over a pulley by a hanging weight")]
    table_y, left, right = 160, 40, 400
    parts.append(f'<rect x="{left}" y="{table_y}" width="{right - left}" height="14" '
                 'style="fill:var(--ink-3);fill-opacity:0.18;stroke:var(--ink-3)"/>')  # fmt: skip
    bx, bw, bh = 150, 110, 60
    parts.append(f'<rect x="{bx}" y="{table_y - bh}" width="{bw}" height="{bh}" '
                 'style="fill:var(--range);fill-opacity:0.15;stroke:var(--range);stroke-width:1.6"/>')  # fmt: skip
    parts.append(text(bx + bw / 2, table_y - bh / 2 + 6, "4", "middle", "ink", 18))
    px, py, pr = right + 16, table_y - 44, 16
    parts.append(f'<circle cx="{px}" cy="{py}" r="{pr}" style="fill:none;stroke:var(--ink-2);stroke-width:1.6"/>')
    parts.append(segment(bx + bw, py - pr, px, py - pr, "ink-2", 1.4))
    parts.append(segment(px + pr, py, px + pr, py + 120, "ink-2", 1.4))
    hx = px + pr
    parts.append(f'<rect x="{hx - 16}" y="{py + 120}" width="32" height="28" '
                 'style="fill:var(--truth);fill-opacity:0.15;stroke:var(--truth);stroke-width:1.6"/>')  # fmt: skip
    parts.append(text(hx, py + 140, "1", "middle", "ink", 18))
    parts.append(text(hx + 22, py + 138, "hanging weight", "start", "ink-2", 11))
    parts.append(arrow(bx + 80, table_y - bh / 2, 0, 76, "ink-2", 2.0))
    parts.append(text(bx + 86, table_y + 44, "weight W", "start", "ink-2", 11))
    parts.append(arrow(bx + 30, table_y, 0, -56, "range", 2.0))
    parts.append(text(bx + 24, table_y - 62, "push N", "end", "range", 11))
    parts.append(arrow(bx + bw, py - pr, 50, 0, "ink-2", 2.0))
    parts.append(text(bx + bw + 8, py - pr - 8, "cord's pull T", "start", "ink-2", 11))
    parts.append(arrow(bx, table_y - 6, -58, 0, "fail", 2.0))
    parts.append(text(bx - 62, table_y - 14, "friction F", "end", "fail", 11))
    return svg(500, 250, "A block on a table pulled by a hanging weight", "".join(parts))


# --- the slope -------------------------------------------------------------------------------


def slip_angle(label="Mild steel on mild steel, dry, static"):
    """atan μ_s, in degrees, for a coefficient of the FRICTION dataset."""
    return math.degrees(math.atan(coefficient(label).value.value))


def ceiling(degrees_, mu):
    """μ m g cos θ for a 1 kg block on a slope tilted θ, in N."""
    return mu * across_slope(degrees_).value


def sliding_speed(degrees_, mu_k, t):
    """g (sin θ − μ_k cos θ) t, the calculator's speed of a block sliding from rest, in m/s."""
    return (along_slope(degrees_).value - mu_k * across_slope(degrees_).value) * t


def euler_mu_k(key_="EULERS_SLOWLY_TILTED_PLANE", name="Steel block", degrees_=37.0):
    """Euler's reading of the sliding coefficient from a run: μ_k = tan α − 2 s/(g t² cos α),
    with s the distance run from rest in the time t."""
    s, t = travelled(key_, name), end_time(key_)
    g = ground_g().value
    a = math.radians(degrees_)
    return math.tan(a) - 2.0 * s / (g * t * t * math.cos(a))


def wedge():
    """A slope at 30° and at 40° with the wedge of forces Coulomb's law allows at a point,
    half-angle atan μ_s about the normal, and the push that would balance the weight."""
    parts = [title(20, 18, "the wedge of friction on a slope, mild steel, μ_s = 0.74")]
    half = math.radians(slip_angle())
    for k, theta in enumerate((30.0, 40.0)):
        ox, oy = 150 + 300 * k, 200
        t = math.radians(theta)
        ux, uy = math.cos(t), -math.sin(t)  # up the slope, in pixels (y downward)
        nx, ny = -math.sin(t), -math.cos(t)  # the slope's outward normal
        parts.append(segment(ox - 120 * ux, oy - 120 * uy, ox + 100 * ux, oy + 100 * uy, "ink", 2.0))
        for side in (-1, 1):
            a = side * half
            wx, wy = nx * math.cos(a) - ny * math.sin(a), nx * math.sin(a) + ny * math.cos(a)
            parts.append(segment(ox, oy, ox + 120 * wx, oy + 120 * wy, "range", 1.6, "5 3"))
        parts.append(segment(ox, oy, ox + 60 * nx, oy + 60 * ny, "ink-3", 1.0, "2 3"))
        parts.append(arrow(ox, oy, 0, -105, "truth", 2.2))
        holds = theta <= math.degrees(half)
        words = "inside the wedge: it holds" if holds else "outside the wedge: it slides"
        parts.append(text(ox, oy + 40, f"θ = {theta:g}°, {words}", "middle", "pass" if holds else "fail", 11))
    parts.append(key(30, 290, [("range", f"the wedge's edges, {number(math.degrees(half), 4)}° from the normal", "dash"),
                               ("truth", "the push that would balance the weight: straight up")]))  # fmt: skip
    return svg(600, 330, "The wedge of friction on a slope", "".join(parts))


# --- Coulomb's sleds -------------------------------------------------------------------------

COULOMB_POINTS = (  # (rest in s, dataset label, short label)
    (0.5, "III: 586 of 2474 livres, after 1/2 s", "2474 livres, ½ s"),
    (2.0, "III: 1106 of 2474 livres, after 2 s", "2474 livres, 2 s"),
    (60.0, "III: 1116 of 2474 livres, after 1 min and after 2 h", "2474 livres, 1 min"),
    (60.0, "II: 406 of 874 livres, after 1 min and after 1 h", "874 livres, 1 min"),
    (60.0, "I: 30 of 74 livres, after 1 min and after 10 min", "74 livres, 1 min"),
)


def coulomb_points():
    """[(rest, μ, σ, short label)] from the coulomb_repose dataset."""
    from simulation.datasets.coulomb_repose import COULOMB_REPOSE

    return [(t, COULOMB_REPOSE[label].value.value, COULOMB_REPOSE[label].sigma.value, short)
            for t, label, short in COULOMB_POINTS]  # fmt: skip


def mu_k_coulomb():
    """Coulomb's sliding coefficient, oak on oak, art. 44."""
    from simulation.datasets.coulomb_repose import KINETIC_MU_K

    return KINETIC_MU_K


def _repose(t, top, tau, start):
    return top - (top - start) * math.exp(-t / tau)


@functools.lru_cache(maxsize=None)
def repose_fit():
    """The law of one time scale, μ_s(t) = μ_∞ − (μ_∞ − μ_k) e^(−t/τ), fitted by weighted
    least squares to Coulomb's five starts: (μ_∞, τ, χ², residuals in σ). For each τ the best
    μ_∞ is linear in the data; τ is found by golden-section search on χ² over 0.05 to 50 s."""
    points, start = coulomb_points(), mu_k_coulomb()

    def best(tau):
        num = sum((m - start) * (1 - math.exp(-t / tau)) / s**2 for t, m, s, _ in points)
        den = sum((1 - math.exp(-t / tau)) ** 2 / s**2 for t, m, s, _ in points)
        top = start + num / den
        return sum(((m - _repose(t, top, tau, start)) / s) ** 2 for t, m, s, _ in points), top

    lo, hi = math.log(0.05), math.log(50.0)
    ratio = (math.sqrt(5) - 1) / 2
    for _ in range(200):
        a, b = hi - ratio * (hi - lo), lo + ratio * (hi - lo)
        if best(math.exp(a))[0] < best(math.exp(b))[0]:
            hi = b
        else:
            lo = a
    tau = math.exp((lo + hi) / 2)
    chi, top = best(tau)
    residuals = tuple((m - _repose(t, top, tau, start)) / s for t, m, s, _ in points)
    return top, tau, chi, residuals


def repose():
    """Coulomb's five starts against the time of rest, with the fitted law of one time scale."""
    top, tau, chi, residuals = repose_fit()
    frame = Frame(70, 40, 420, 220, (0.1, 1000), (0.0, 0.55), xlog=True)
    parts = [title(70, 18, "oak on oak: the start after a rest, Coulomb 1785")]
    parts.append(frame.axes([(0.1, "0.1 s"), (1, "1 s"), (10, "10 s"), (100, "100 s"), (1000, "1000 s")],
                            ticks(0, 0.5, 0.1), "time of rest", "friction over pressure"))  # fmt: skip
    curve = [(10 ** (k / 40), _repose(10 ** (k / 40), top, tau, mu_k_coulomb())) for k in range(-40, 121)]
    parts.append(line(frame, curve, "truth", 2.0))
    parts.append(segment(frame.x(0.1), frame.y(mu_k_coulomb()), frame.x(1000), frame.y(mu_k_coulomb()),
                         "ink-3", 1.2, "4 3"))  # fmt: skip
    parts.append(text(frame.x(200), frame.y(mu_k_coulomb()) - 6, f"sliding, {mu_k_coulomb():g}", "middle", "ink-2", 10))
    nudge = {"874 livres, 1 min": (1.0, -6), "2474 livres, 1 min": (1.0, 14), "74 livres, 1 min": (1.0, 26)}
    for (t, m, s, short), r in zip(coulomb_points(), residuals):
        parts.append(f'<circle cx="{frame.x(t):.1f}" cy="{frame.y(m):.1f}" r="3.6" style="fill:var(--range)"/>')
        dx, dy = nudge.get(short, (1.0, -8))
        parts.append(text(frame.x(t) + 8, frame.y(m) + dy, f"{short}: {number(r, 2)} σ", "start", "ink-2", 10))
    parts.append(key(80, 304, [("truth", f"one time scale, fitted: μ_∞ = {number(top, 4)}, τ = {number(tau, 3)} s"),
                               ("range", "Coulomb's starts; each σ from the last livre printed", "dot")]))  # fmt: skip
    return svg(560, 336, "Coulomb's oak sleds after a rest", "".join(parts))


# --- rolling ---------------------------------------------------------------------------------


def rolling_acceleration(k, degrees_=30.0):
    """g sin θ/(1 + k), in m/s², for a body of I = k m R² rolling without slipping."""
    return along_slope(degrees_).value / (1.0 + k)


def rolling_grip(k, degrees_=30.0):
    """The least μ_s that keeps it rolling: tan θ k/(1 + k)."""
    return math.tan(math.radians(degrees_)) * k / (1.0 + k)


def cue_numbers(mu=0.2, v0=2.0):
    """t₁ = 2 v₀/(7 μ g) and 5 v₀/7 for a solid ball struck level with its centre without spin
    on cloth of sliding coefficient μ."""
    g = ground_g().value
    return 2.0 * v0 / (7.0 * mu * g), 5.0 * v0 / 7.0


def cue_plot():
    """The cue ball's speed from the run, and the rim's speed R ω of the closed form, meeting
    at 5/7 of 2 m/s."""
    trace = run("CUE_BALL_SLIDES_THEN_ROLLS").trace(body("CUE_BALL_SLIDES_THEN_ROLLS", "Cue ball").id)
    times, speeds = tuple(trace.time), tuple(trace.column("v", 0))
    t1, roll = cue_numbers()
    g, mu = ground_g().value, 0.2
    frame = Frame(70, 36, 420, 200, (0, max(times)), (0, 2.1))
    parts = [title(70, 18, "a cue ball struck at 2 m/s without spin, on cloth of μ = 0.2")]
    parts.append(frame.axes(ticks(0, 0.4, 0.1, " s"), ticks(0, 2, 0.5), "time", "m/s"))
    parts.append(line(frame, list(zip(times, speeds))[::4], "range", 2.4))
    parts.append(line(frame, [(t, min(2.5 * mu * g * t, roll)) for t in times[::4]], "truth", 2.0, "6 4"))
    parts.append(segment(frame.x(t1), frame.top, frame.x(t1), frame.top + frame.height, "ink-3", 1.0, "3 3"))
    parts.append(text(frame.x(t1) + 6, frame.top + 14, f"t₁ = {number(t1, 4)} s", "start", "ink-2", 11))
    parts.append(key(250, 196, [("range", "the centre's speed v, from the run"),
                                ("truth", "the rim's speed R ω, (5/2) μ g t, then v", "dash")]))  # fmt: skip
    return svg(540, 280, "A cue ball slides, then rolls", "".join(parts))


def cue_roll():
    """The run's speed at its end, in m/s."""
    return speed("CUE_BALL_SLIDES_THEN_ROLLS", "Cue ball")


# --- joints ----------------------------------------------------------------------------------


def ladder_need(degrees_=40.0, length=3.0, thickness=0.05):
    """The friction over the push a ladder needs at its foot against a frictionless wall:
    1/(2 tan θ) − w/(2h), with h the half-length and w the half-thickness."""
    h, w = length / 2.0, thickness / 2.0
    return 1.0 / (2.0 * math.tan(math.radians(degrees_))) - w / (2.0 * h)


def ladder_slip(mu=0.74, length=3.0, thickness=0.05):
    """The angle at which the ladder slips: tan θ = 1/(2 (μ + w/(2h))), in degrees."""
    h, w = length / 2.0, thickness / 2.0
    return math.degrees(math.atan(1.0 / (2.0 * (mu + w / (2.0 * h)))))


def atwood(heavy=0.51, light=0.50, radius=0.05, thickness=0.01, density=8500.0):
    """Atwood's machine with a brass disc for a wheel: (a, T₁, T₂, I/R²), from
    a = g (m₁ − m₂)/(m₁ + m₂ + I/R²), T₁ = m₁ (g − a), T₂ = m₂ (g + a)."""
    g = ground_g().value
    share = density * math.pi * radius**2 * thickness / 2.0
    a = g * (heavy - light) / (heavy + light + share)
    return a, heavy * (g - a), light * (g + a), share


def pendulum_period(length=1.0, amplitude=90.0):
    """(T, T₀): T = 2π √(L/g)/M(1, cos(θ₀/2)) by the arithmetic-geometric mean, and the
    small-swing T₀ = 2π √(L/g), in s."""
    from mathematics.special import angles
    from mathematics.special.elliptic import arithmetic_geometric_mean

    g = ground_g().value
    t0 = 2.0 * math.pi * math.sqrt(length / g)
    half = angles.degrees(decimal(repr(amplitude / 2.0), DIMENSIONLESS))
    m = arithmetic_geometric_mean(decimal("1", DIMENSIONLESS), angles.cos(half))
    return t0 / m.value, t0


# --- The rewritten Chapter 12, "The equation of motion" (2026-12-26): its figures are drawn in part2_motion.py
# from the runs of worlds/book/PROJECTILE_WITH_DRAG and EULER_STEP_HALVING, reduced by part2_motion_runs.py.

from book_figures.part2_motion import (  # noqa: E402
    drag_paths,
    drag_speeds,
    euler_halving,
    moving_and_fixed_axes,
)


def resonance_amplitude_phase() -> str:
    """Plot linear driven damped harmonic resonance magnification A(ω)/A_0 across Q = 1.5, 3, 6 and phase lag δ(ω)."""
    from book_figures._late_plots import SERIES, plot_curves

    def amp(r: float, q: float) -> float:
        return 1.0 / math.sqrt((1.0 - r * r) ** 2 + (r / q) ** 2)

    pts_q15, pts_q3, pts_q6, pts_phase = [], [], [], []
    for i in range(180):
        r = 0.05 + 2.15 * i / 179.0
        pts_q15.append((r, amp(r, 1.5)))
        pts_q3.append((r, amp(r, 3.0)))
        pts_q6.append((r, amp(r, 6.0)))
        # Scale phase lag delta / (pi/2) * 3 so 90 deg at r=1 aligns cleanly on right visual reference
        delta = math.atan2(r / 3.0, 1.0 - r * r)
        pts_phase.append((r, 2.0 * delta / math.pi))
    return plot_curves(
        "ch12-resonance-q",
        "Driven damped oscillator magnification A(ω)/(F₀/k) and normalized phase lag 2δ/π",
        "frequency ratio ω / ω₀",
        "magnification A/A₀  or  2δ/π",
        [
            ("Q = 6.0 (sharp resonance, Δω = ω₀/6)", pts_q6, SERIES[0], None),
            ("Q = 3.0 (moderate damping)", pts_q3, SERIES[2], None),
            ("Q = 1.5 (heavy damping)", pts_q15, SERIES[6], "4 3"),
            ("Phase lag 2δ/π for Q = 3 (crosses 1 at ω = ω₀)", pts_phase, SERIES[1], "2 2"),
        ],
        x_bounds=(0.0, 2.2),
        y_bounds=(0.0, 6.4),
    )


def duffing_backbone() -> str:
    """Plot hardening Duffing oscillator frequency-response curve and backbone ω_res(A) via harmonic balance."""
    from book_figures._late_plots import SERIES, plot_curves

    # Harmonic balance: [(1 + 3/4 alpha A^2 - r^2)^2 + (r / Q)^2] A^2 = f^2
    # Solve for r^2 given amplitude A along the upper & lower frequency branches (alpha = 0.12, Q = 6.0, f = 0.35)
    alpha = 0.12
    q_val = 6.0
    f_amp = 0.35
    left_branch, right_branch, backbone, lin_pts = [], [], [], []
    a_max = f_amp * q_val * 1.02
    for i in range(1, 240):
        a = a_max * i / 240.0
        w_eff2 = 1.0 + 0.75 * alpha * a * a
        backbone.append((math.sqrt(w_eff2), a))
        # Quadratic in x = r^2: x^2 + (1/Q^2 - 2 w_eff2) x + (w_eff2^2 - (f/a)^2) = 0
        b_coef = 1.0 / (q_val * q_val) - 2.0 * w_eff2
        c_coef = w_eff2 * w_eff2 - (f_amp / a) ** 2
        disc = b_coef * b_coef - 4.0 * c_coef
        if disc >= 0.0:
            sq = math.sqrt(disc)
            r2_lo = 0.5 * (-b_coef - sq)
            r2_hi = 0.5 * (-b_coef + sq)
            if r2_lo > 0.04:
                left_branch.append((math.sqrt(r2_lo), a))
            if r2_hi > 0.04 and math.sqrt(r2_hi) <= 1.75:
                right_branch.append((math.sqrt(r2_hi), a))
    # Combine left_branch (ascending A) + reversed right_branch (descending A) into one continuous curve
    duff_curve = left_branch + list(reversed(right_branch))
    for i in range(180):
        r = 0.40 + 1.35 * i / 179.0
        a_lin = f_amp / math.sqrt((1.0 - r * r) ** 2 + (r / q_val) ** 2)
        lin_pts.append((r, a_lin))
    return plot_curves(
        "ch12-duffing-backbone",
        "Hardening Duffing resonance (α = 0.12, Q = 6, f = 0.35): bent fold vs linear Lorentzian",
        "drive frequency ratio ω / ω₀",
        "steady-state amplitude A",
        [
            ("Duffing response (overhanging hysteresis fold)", duff_curve, SERIES[0], None),
            ("Backbone curve ω_res(A) = ω₀ √(1 + ¾ α A²)", backbone, SERIES[1], "4 3"),
            ("Linear oscillator (α = 0)", lin_pts, SERIES[6], "2 2"),
        ],
        x_bounds=(0.4, 1.75),
        y_bounds=(0.0, 2.3),
    )
