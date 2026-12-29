"""Chapter 15's figures and numbers, "Lagrange": the double pendulum's normal modes, the action
of a wiggled path against the span of the wiggle, the race of the cycloid and the wire, the
bead on a turning hoop and its pitchfork, Foucault's pendulum in the Panthéon, and the three
bodies of the Sun, Jupiter and a Trojan in axes that turn.

Each figure function returns one SVG element as text, for {{svg:ch15.NAME}}; the others give
the numbers the text reads by {{eval:...}}. Modes, equilibria and actions are the engine's
(physics/analytical: catalog, modes, action, integrators); the runs are the presets'
(simulation/presets/tier10.py), read through simulation.run_cache.
"""

import functools
import math

from book_figures.ch0_marks import Frame, dots, key, line, number, segment, svg, text, ticks, title
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS


def ground_g():
    """G M/R² at the Earth's surface, in m/s² (A5.27)."""
    return EARTH_GM.value / EARTH_RADIUS.value**2


# --- the double pendulum ---------------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def double_modes(upside_down=False):
    """The double pendulum's two normal modes about hanging straight down (or straight up):
    1 kg bobs on 1 m rods in the Earth's pull, each root of det(K − ω² M) = 0 proven."""
    from physics.analytical import catalog, modes

    at = [math.pi, math.pi] if upside_down else [0.0, 0.0]
    return tuple(modes.normal_modes(catalog.double_pendulum(), at))


def mode_frequency(k):
    """ω of the k-th mode hanging down, in rad/s."""
    return double_modes()[k].frequency.value


def mode_ratio(k):
    """θ₂/θ₁ in the k-th mode's shape."""
    shape = double_modes()[k].shape
    return shape[1] / shape[0]


def upside_down_roots():
    """The two roots λ = ω² upside down, in 1/s², both below zero."""
    return tuple(m.squared.value for m in double_modes(True))


def modes_figure():
    """The double pendulum's two normal modes drawn: the rods at their swing's extreme, the
    slow mode with θ₂ = √2 θ₁ and the fast with θ₂ = −√2 θ₁, an amplitude of 12° for the eye."""
    parts = [title(20, 18, "the two normal modes of a double pendulum, 1 kg bobs on 1 m rods")]
    for k, label in enumerate(("slow", "fast")):
        px, py, scale = 140 + 260 * k, 50, 100.0
        a1 = math.radians(12.0)
        a2 = mode_ratio(k) * a1
        for sign, ink, dash in ((1, "range", None), (-1, "truth", "5 3")):
            x1 = px + scale * math.sin(sign * a1)
            y1 = py + scale * math.cos(sign * a1)
            x2 = x1 + scale * math.sin(sign * a2)
            y2 = y1 + scale * math.cos(sign * a2)
            parts.append(segment(px, py, x1, y1, ink, 2.2, dash))
            parts.append(segment(x1, y1, x2, y2, ink, 2.2, dash))
            for x, y in ((x1, y1), (x2, y2)):
                parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" style="fill:{"var(--range)" if ink == "range" else "var(--truth)"}"/>')
        parts.append(segment(px, py, px, py + 2 * scale + 10, "ink-3", 1.0, "2 3"))
        parts.append(f'<circle cx="{px}" cy="{py}" r="3" style="fill:var(--ink)"/>')
        ratio = "√2" if mode_ratio(k) > 0 else "−√2"
        parts.append(text(px, py + 2 * scale + 32, f"{label}: ω = {number(mode_frequency(k), 6)} rad/s", "middle", "ink", 11))
        parts.append(text(px, py + 2 * scale + 48, f"θ₂ = {ratio} θ₁", "middle", "ink-2", 11))
    parts.append(key(30, 330, [("range", "the extreme on one side"), ("truth", "half a period later", "dash")]))
    return svg(540, 360, "The two normal modes of a double pendulum", "".join(parts))


# --- the action ------------------------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def thrown_ball_wiggle(size=0.1, span=1.0, nodes=200):
    """ΔS of a 1 kg ball thrown up at 4.9 m/s for `span` s, its true path (RK4, four substeps
    a node) wiggled by ε sin(π t/τ) of `size` m; (ΔS, Simpson's estimate), in J s."""
    from physics.analytical import catalog, integrators
    from physics.analytical.action import action, wiggled
    from physics.analytical.integrators import State

    system, h = catalog.thrown_ball(), span / nodes
    state = State([0.0], [4.9], 0.0)
    path_nodes = [state]
    for _ in range(nodes):
        for _ in range(4):
            state = integrators.rk4(system, state, h / 4)
        path_nodes.append(state)
    times = [k * h for k in range(nodes + 1)]

    def path(t):
        node = path_nodes[round(t / h)]
        return node.q, node.q_dot

    s0, e0 = action(system, times, path)
    s1, e1 = action(system, times, wiggled(path, 0, size, 0.0, span))
    return s1 - s0, e0 + e1


def ball_closed_form(size=0.1, span=1.0):
    """m π² ε²/(4τ) for a 1 kg ball: the uniform field's part of ΔS, in J s."""
    return math.pi**2 * size**2 / (4.0 * span)


@functools.lru_cache(maxsize=None)
def pendulum_wiggle(span, size=0.01, nodes=200):
    """ΔS of a 1 m, 1 kg pendulum at rest at the bottom, wiggled by `size` rad over `span` s,
    in J s."""
    from physics.analytical import catalog
    from physics.analytical.action import action, wiggled

    system = catalog.pendulum()
    times = [k * span / nodes for k in range(nodes + 1)]

    def rest(t):
        return [0.0], [0.0]

    s0, _ = action(system, times, rest)
    s1, _ = action(system, times, wiggled(rest, 0, size, 0.0, span))
    return s1 - s0


def pendulum_omega():
    """The 1 m pendulum's small-swing ω in the planet's pull, √(G M R/(R − L)³), in rad/s."""
    r = EARTH_RADIUS.value
    return math.sqrt(EARTH_GM.value * r / (r - 1.0) ** 3)


def action_figure():
    """ΔS of the wiggled pendulum against the span of the wiggle: above zero while the span is
    shorter than half a period, below it after."""
    spans = [0.2 + 0.05 * k for k in range(37)]
    values = [pendulum_wiggle(t) * 1e4 for t in spans]
    half = math.pi / pendulum_omega()
    frame = Frame(80, 36, 400, 220, (0.2, 2.0), (-6, 6))
    parts = [title(80, 18, "the action of a pendulum at rest, wiggled by 0.01 rad")]
    parts.append(frame.axes(ticks(0.4, 2.0, 0.4, " s"), ticks(-6, 6, 2), "span of the wiggle, τ", "ΔS, 10⁻⁴ J s"))
    parts.append(segment(frame.x(0.2), frame.y(0), frame.x(2.0), frame.y(0), "ink-3", 1.2))
    parts.append(line(frame, list(zip(spans, values)), "range", 2.4))
    parts.append(segment(frame.x(half), frame.top, frame.x(half), frame.top + frame.height, "truth", 1.4, "5 3"))
    parts.append(text(frame.x(half) + 6, frame.top + 14, f"half a period, π/ω = {number(half, 5)} s", "start", "truth", 11))
    parts.append(dots(frame, [(0.5, pendulum_wiggle(0.5) * 1e4), (1.5, pendulum_wiggle(1.5) * 1e4)], "range", 4.0))
    parts.append(text(frame.x(0.5) + 8, frame.y(pendulum_wiggle(0.5) * 1e4) - 6, "a minimum", "start", "ink-2", 11))
    parts.append(text(frame.x(1.5) + 8, frame.y(pendulum_wiggle(1.5) * 1e4) + 16, "a saddle", "start", "ink-2", 11))
    return svg(520, 300, "The action of a wiggled pendulum", "".join(parts))


# --- the cycloid and the wire ----------------------------------------------------------------

CYCLOID_R = 0.5  # m, the rolling circle of the catalog's cycloid


def tautochrone(radius=CYCLOID_R):
    """π √(R/g): the time from rest anywhere on a cycloid to its bottom, in s."""
    return math.pi * math.sqrt(radius / ground_g())


@functools.lru_cache(maxsize=None)
def _race():
    from simulation import presets, run_cache
    from simulation.observables import readings

    scene = run_cache.run_preset(presets.find_preset("BRACHISTOCHRONE_RACE"))
    return {name: readings.trajectory(scene, name) for name in ("Cycloid", "Wire", "Low on the cycloid")}


def _crossing(times, values, level):
    """The first time `values` passes `level`, by linear interpolation between samples."""
    for k in range(1, len(values)):
        a, b = values[k - 1] - level, values[k] - level
        if a == 0.0:
            return times[k - 1]
        if a * b < 0.0:
            return times[k - 1] + (times[k] - times[k - 1]) * a / (a - b)
    return None


def arrival(name):
    """When a racer reaches the bottom: θ = 0 on the cycloid, the wire's far end on the wire."""
    found = _race()[name]
    values = [q[0] for q in found["q"]]
    if name == "Wire":
        p = found["parameters"]
        return _crossing(found["times"], values, math.hypot(p["drop"], p["run"]))
    return _crossing(found["times"], values, 0.0)


def race_figure():
    """The cycloid from its cusp, 1 m up, to its bottom π/2 m along, and the straight wire
    between the same two points, each with its time of descent from the run."""
    r = CYCLOID_R
    frame = Frame(60, 40, 400, 260, (0, 1.65), (-0.05, 1.05))
    parts = [title(60, 18, "two wires from the same top to the same bottom")]
    parts.append(frame.axes(ticks(0, 1.5, 0.5, " m"), ticks(0, 1, 0.5, " m"), "across", "height"))
    curve = []
    for k in range(101):
        th = -math.pi + math.pi * k / 100
        curve.append((r * (th + math.sin(th)) + r * math.pi, r * (1 - math.cos(th))))
    parts.append(line(frame, curve, "range", 2.4))
    parts.append(line(frame, [(0.0, 1.0), (math.pi * r, 0.0)], "truth", 2.0, "6 4"))
    parts.append(text(frame.x(0.35), frame.y(0.3), f"cycloid: {number(arrival('Cycloid'), 5)} s", "start", "range", 11))
    parts.append(text(frame.x(0.75), frame.y(0.62), f"straight wire: {number(arrival('Wire'), 5)} s", "start", "truth", 11))
    return svg(500, 340, "The cycloid and the straight wire", "".join(parts))


# --- the hoop --------------------------------------------------------------------------------

HOOP_R = 0.5  # m


def hoop_critical(radius=HOOP_R):
    """√(g/R): the hoop's turning rate above which the bottom stops being stable, rad/s."""
    return math.sqrt(ground_g() / radius)


def hoop_figure():
    """The bead's places of rest against the hoop's rate: the bottom, stable below √(g/R) and
    unstable above it, and the two off-axis places cos θ₀ = g/(R Ω²) that appear there."""
    crit = hoop_critical()
    frame = Frame(70, 36, 400, 220, (0, 8), (-90, 90))
    parts = [title(70, 18, "where a bead rests on a turning hoop of 0.5 m")]
    parts.append(frame.axes(ticks(0, 8, 2, " rad/s"), ticks(-90, 90, 45, "°"), "the hoop's rate Ω", "θ from the bottom"))
    parts.append(line(frame, [(0, 0), (crit, 0)], "range", 2.4))
    parts.append(line(frame, [(crit, 0), (8, 0)], "fail", 2.0, "5 3"))
    for sign in (1, -1):
        branch = [(w, sign * math.degrees(math.acos(min(1.0, ground_g() / (HOOP_R * w * w)))))
                  for w in [crit + (8 - crit) * k / 80 for k in range(81)]]  # fmt: skip
        parts.append(line(frame, branch, "range", 2.4))
    rest6 = hoop_angle(6.0)
    parts.append(dots(frame, [(6.0, rest6), (6.0, -rest6)], "truth", 4.5))
    parts.append(text(frame.x(6.0) + 8, frame.y(rest6) + 4, f"{number(rest6, 5)}° at 6 rad/s", "start", "truth", 11))
    parts.append(text(frame.x(crit), frame.y(0) + 18, f"√(g/R) = {number(crit, 6)}", "middle", "ink-2", 11))
    parts.append(key(80, 300, [("range", "a stable rest"), ("fail", "an unstable rest", "dash"),
                               ("truth", "the proven equilibrium", "dot")]))  # fmt: skip
    return svg(520, 360, "Where a bead rests on a turning hoop", "".join(parts))


@functools.lru_cache(maxsize=None)
def _hoop(spin):
    from mathematics.core.quantity import Quantity
    from physics.analytical import catalog, modes

    system = catalog.bead_on_hoop(spin=Quantity(spin, catalog.bead_on_hoop().parameters["spin"].dimension))
    rest = modes.equilibrium(system, [1.0])
    return rest[0].value, modes.normal_modes(system, [rest[0]])[0].frequency.value


def hoop_angle(spin):
    """The engine's off-axis rest of the bead at `spin` rad/s, in degrees."""
    return math.degrees(_hoop(spin)[0])


def hoop_swing(spin):
    """The bead's ω about that rest, in rad/s."""
    return _hoop(spin)[1]


# --- Foucault --------------------------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def _foucault():
    from simulation import presets, run_cache
    from simulation.observables import readings

    scene = run_cache.run_preset(presets.find_preset("FOUCAULT_PANTHEON"))
    return readings.trajectory(scene, "Pantheon pendulum")


def foucault_parameters():
    """The run's length, mass, latitude (rad) and the Earth's rate (rad/s)."""
    return _foucault()["parameters"]


def sine_law():
    """Ω sin φ_a, in degrees an hour."""
    p = foucault_parameters()
    return math.degrees(p["spin"] * math.sin(p["latitude"])) * 3600.0


def foucault_rate():
    """The plane's turning read from the run: the angle, seen from below the pivot, of the
    bob's turning points on the side it was let go from, fitted by least squares against
    their times, in degrees an hour, clockwise seen from above counted positive. The swing's
    centre lies south of the point below the pivot, where the plumb line hangs, so the far
    side's points carry a constant offset and the near side's are used."""
    found = _foucault()
    times, q = found["times"], found["q"]
    radii = [math.hypot(x, z) for x, z in q]
    points = []
    for k in range(1, len(q) - 1):
        if radii[k] >= radii[k - 1] and radii[k] > radii[k + 1] and q[k][0] > 0.0:
            x, z = q[k]
            points.append((times[k], math.atan2(z, x)))
    n = len(points)
    mt = sum(t for t, _ in points) / n
    ma = sum(a for _, a in points) / n
    slope = sum((t - mt) * (a - ma) for t, a in points) / sum((t - mt) ** 2 for t, _ in points)
    return -math.degrees(slope) * 3600.0


def airy_rate(amplitude=3.0):
    """The sine law less the turning of the thin ellipse a bob let go from rest swings on,
    Ω sin φ_a (1 − 3a²/(8L²)), in degrees an hour."""
    return sine_law() * (1.0 - 3.0 * amplitude**2 / (8.0 * foucault_parameters()["length"] ** 2))


def foucault_turns():
    """How many of the bob's turning points on its starting side the run holds."""
    found = _foucault()
    q = found["q"]
    radii = [math.hypot(x, z) for x, z in q]
    return sum(1 for k in range(1, len(q) - 1) if radii[k] >= radii[k - 1] and radii[k] > radii[k + 1] and q[k][0] > 0)


def latitude_degrees():
    """The run's latitude, the plumb line's, in degrees."""
    return math.degrees(foucault_parameters()["latitude"])


def eastward_drop(height=20.0):
    """(2√2/3) Ω cos φ_a h^(3/2)/√g: the eastward landing of a body dropped from `height` m at
    the Panthéon's latitude, in mm."""
    p = foucault_parameters()
    return (2.0 * math.sqrt(2.0) / 3.0) * p["spin"] * math.cos(p["latitude"]) * height**1.5 / math.sqrt(ground_g()) * 1e3


def ground_speed():
    """Ω R cos φ: the ground's own speed eastward at the latitude, in m/s."""
    p = foucault_parameters()
    return p["spin"] * p["radius"] * math.cos(p["latitude"])


# --- the Sun, Jupiter and the Trojans --------------------------------------------------------


@functools.lru_cache(maxsize=None)
def _lagrange():
    from simulation import presets, run_cache
    from simulation.observables import readings
    from simulation.presets import tier10

    scene = run_cache.run_preset(presets.find_preset("LAGRANGE_POINTS"))
    names = ("At L4", "Tadpole, from 80 degrees", "Near L4, 2% farther out")
    found = {name: readings.trajectory(scene, name) for name in names}
    return scene, found, tier10.lagrange_evidence(scene)


def leads(name):
    """The body's lead over Jupiter at each logged step, in degrees."""
    from simulation.presets import tier10

    return tier10._lead(_lagrange()[1][name])


def run_years(name="At L4"):
    """The run's span in Julian years."""
    return _lagrange()[1][name]["times"][-1] / 31557600.0


@functools.lru_cache(maxsize=None)
def trojan_verdicts():
    """[(theory, prediction, separation in σ, verdict)] of the run beside the Trojans' data."""
    from simulation.epistemic.data import compare

    rows = []
    for theory, prediction, measurement in _lagrange()[2]:
        c = compare(theory, prediction, measurement)
        rows.append((theory, prediction.value, c.separation, c.verdict))
    return rows


def trojans(label):
    """A record of the TROJANS dataset: (value, σ)."""
    from simulation.datasets import find

    m = find("TROJANS")[label]
    return m.value.value, m.sigma.value


def lagrange_figure():
    """The three runs in axes turning with Jupiter: the body at L4, the tadpole from 80°, and
    the horseshoe from L4 2% farther out, the Sun and Jupiter marked."""
    _, found, _ = _lagrange()
    a = found["At L4"]["parameters"]["distance"]
    frame = Frame(60, 40, 340, 340, (-1.4, 1.4), (-1.4, 1.4))
    parts = [title(60, 18, "the Sun, Jupiter and three bodies, in axes turning with Jupiter")]
    parts.append(frame.axes(ticks(-1, 1, 1), ticks(-1, 1, 1), "x / a", "y / a"))
    for name, ink, width in (("Near L4, 2% farther out", "ink-3", 1.0), ("Tadpole, from 80 degrees", "range", 1.6),
                             ("At L4", "truth", 2.0)):  # fmt: skip
        points = [(q[0] / a, q[1] / a) for q in found[name]["q"]][::4]
        parts.append(line(frame, points, ink, width))
    parts.append(dots(frame, [(0.0, 0.0)], "fail", 6.0))
    parts.append(dots(frame, [(1.0, 0.0)], "ink", 4.0))
    parts.append(text(frame.x(0.0) + 8, frame.y(0.0) + 16, "Sun", "start", "ink", 11))
    parts.append(text(frame.x(1.0) + 8, frame.y(0.0) + 16, "Jupiter", "start", "ink", 11))
    parts.append(key(60, 420, [("truth", "let go at L4: it stays"), ("range", "let go 20° ahead of L4: a tadpole"),
                               ("ink-3", "let go at L4's angle 2% farther out: a horseshoe")]))  # fmt: skip
    return svg(460, 480, "The restricted three-body problem in turning axes", "".join(parts))


# --- the numbers the text reads beside the runs ---------------------------------------------------


def rod_share(length=1.0):
    """ℓ/R: the share by which the planet's pull weakens over a rod of `length` metres, to its
    first order, with the Earth's mean radius of physics/gravitation/units.py."""
    from physics.gravitation.units import EARTH_RADIUS

    return length / EARTH_RADIUS.value


def airy_share(amplitude=3.0):
    """3a²/(8L²): Airy's share of the sine law by which the thin ellipse turns the other way."""
    return 3.0 * amplitude**2 / (8.0 * foucault_parameters()["length"] ** 2)


def trojan_count():
    """How many numbered Trojans the catalogue file of simulation/datasets/trojans.py holds."""
    from simulation.datasets.trojans import leads as catalogue_leads

    return len(catalogue_leads())


def foucault_note(label):
    """A figure of Foucault's note of 1851, the record FOUCAULT_1851, as printed."""
    from simulation.datasets.foucault_1851 import FOUCAULT_1851

    return FOUCAULT_1851[label].value.value


def foucault_figure():
    """Foucault's cellar pendulum as his note describes it, and the plane of swing turning
    clockwise seen from above. Left: the pivot, the 2 m steel wire, the 5 kg brass bob held
    aside by a thread that is burned to let it go from rest. Right: the bob's line of swing at
    two moments, seen from above, the later turned clockwise."""
    from book_figures.ch0_marks import arrow

    wire, bob = foucault_note("The cave pendulum's wire"), foucault_note("The cave pendulum's bob")
    body = []
    px, py = 120, 40
    bx, by = 170, 230
    body.append(segment(60, py, 180, py, "ink", 2.0))
    for k in range(7):
        body.append(segment(64 + 18 * k, py, 56 + 18 * k, py - 8, "ink-3", 1.0))
    body.append(segment(px, py, bx, by, "ink", 1.2))
    body.append(segment(px, py, px, by + 30, "ink-3", 0.8, "3 3"))
    body.append(f'<circle cx="{bx}" cy="{by}" r="13" style="fill:var(--wash, #eef3fb);stroke:var(--ink)"/>')
    body.append(segment(bx + 13, by, 245, by, "refuse", 1.0, "2 2"))
    body.append(segment(245, by - 20, 245, by + 20, "ink", 2.0))
    body.append(text(250, by - 26, "the thread, burned", "start", "refuse", 10))
    body.append(text(250, by - 13, "to let the bob go", "start", "refuse", 10))
    body.append(text(px + 30, (py + by) / 2, f"steel wire, {number(wire, 2)} m", "start", "ink-2", 10))
    body.append(text(bx, by + 30, f"brass bob, {number(bob, 2)} kg", "middle", "ink-2", 10))
    body.append(text(px - 4, by + 44, "below the pivot", "end", "ink-3", 10))
    cx, cy, r = 470, 140, 90
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" style="fill:none;stroke:var(--ink-3);stroke-dasharray:2 3"/>')
    for angle, ink, words in ((0.0, "ink-2", "the first swings"), (25.0, "range", "later: turned clockwise")):
        a = math.radians(angle)
        dx, dy = r * math.cos(a), r * math.sin(a)
        body.append(segment(cx - dx, cy - dy, cx + dx, cy + dy, ink, 2.0))
    body.append(text(cx + r + 6, cy + 4, "the first swings", "start", "ink-2", 10))
    body.append(text(cx + r * 0.91 + 6, cy + r * 0.42 + 14, "later", "start", "range", 10))
    body.append(arrow(cx + r - 2, cy + 8, -6, 22, "range", 1.4, 6))
    body.append(text(cx, cy + r + 22, "seen from above", "middle", "ink-3", 10))
    return svg(640, 300, "Foucault's cellar pendulum and its turning plane", "".join(body))


# --- The rewritten Chapter 15, "Contact, impact and friction" (2026-12-27): its figures are drawn in part2_contact.py
# from the runs of its worlds in worlds/book/, reduced by part2_contact_runs.py, and from geometry.

from book_figures.part2_contact import (  # noqa: E402
    bounce,
    coulomb_apparatus,
    coulomb_repose,
    hertz,
    ladder,
    painleve,
    separating_axis,
    sled_run,
    tilting_plane,
)
