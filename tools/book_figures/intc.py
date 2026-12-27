"""Interlude C, "Solving many contacts at once": its figures.

Two kinds of figure. Those that show a run read intc_runs.json, which intc_runs.py writes from the worlds of
intc_worlds.py (the cradles and the dominoes through the general path, the stacks and the touching discs through the
sequential-impulse solver); they compute no physics. Those that show a geometry (the graphs of the contact laws, the
passes of projected Gauss-Seidel over one box) compute it here from the numbers in their captions.

Each function returns one SVG element as text, for {{svg:intc.NAME}}.
"""

import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    clipped,
    colour,
    decades,
    dots,
    key,
    line,
    segment,
    svg,
    text,
    ticks,
)

RUNS = Path(__file__).with_name("intc_runs.json")
BLUE, PINK, GREEN, AMBER, PURPLE, TEAL, GREY = SERIES


@functools.lru_cache(maxsize=None)
def runs():
    return json.loads(RUNS.read_text())


def cradles():
    return runs()["cradles"]


def dominoes():
    return runs()["dominoes"]


def rigid():
    return runs()["rigid"]


# --- the box on a floor, its matrix and its passes ------------------------------------------------------------------

MASS, WIDTH, HEIGHT = 1.0, 0.4, 0.2  # kg, m, m: the boxes of the stacks


def box_matrix(m=MASS, w=WIDTH, h=HEIGHT):
    """The 2 by 2 matrix A = J M^-1 J^T of a box on a floor at its two corners, in 1/kg: (diagonal, off-diagonal)."""
    inertia = m * (w * w + h * h) / 12
    d = w / 2
    return 1 / m + d * d / inertia, 1 / m - d * d / inertia


def box_passes(count=6):
    """The iterates of projected Gauss-Seidel on the box from no impulse, in units of m g dt, after each update."""
    a, c = box_matrix()
    lam = [0.0, 0.0]
    path = [tuple(lam)]
    for _ in range(count):
        for i in (0, 1):
            j = 1 - i
            u = a * lam[i] + c * lam[j] - 1.0  # closing speed in units of g dt, the step's pull -g dt at each corner
            lam[i] = max(lam[i] - u / a, 0.0)
            path.append(tuple(lam))
    return path


def contact_laws():
    """Three graphs side by side: Signorini's conditions (the push against the gap), the friction cone of mu = 0.3 in
    the plane of the normal and tangential impulse, and Coulomb's law (the friction against the sliding speed)."""
    parts = []
    # (a) Signorini
    f = Frame(40, 30, 150, 150, (-0.2, 1.0), (-0.2, 1.0))
    parts.append(segment(f.x(-0.2), f.y(0), f.x(1.0), f.y(0), "ink-3", 0.8))
    parts.append(segment(f.x(0), f.y(-0.2), f.x(0), f.y(1.0), "ink-3", 0.8))
    parts.append(line(f, [(0, 1.0), (0, 0), (1.0, 0)], BLUE, 2.6))
    parts.append(text(f.x(1.0), f.y(0) + 16, "gap g", "end", "ink-2", 11))
    parts.append(text(f.x(0) + 6, f.y(1.0) + 4, "push λ", "start", "ink-2", 11))
    parts.append(text(f.x(0.4), f.y(0.55), "g ≥ 0, λ ≥ 0,", "middle", "ink-2", 10))
    parts.append(text(f.x(0.4), f.y(0.42), "g λ = 0", "middle", "ink-2", 10))
    parts.append(text(115, 214, "Signorini's conditions", "middle", "ink-1", 11))
    # (b) the cone
    mu = 0.3
    g = Frame(230, 30, 150, 150, (-0.6, 0.6), (-0.1, 1.1))
    cone = [(-mu * 1.05, 1.05), (0, 0), (mu * 1.05, 1.05)]
    parts.append(f'<polygon points="{" ".join(f"{g.x(x):.1f},{g.y(y):.1f}" for x, y in cone)}" '
                 f'style="fill:{colour(BLUE)};fill-opacity:0.12;stroke:none"/>')
    parts.append(line(g, cone, BLUE, 2.2))
    parts.append(segment(g.x(-0.6), g.y(0), g.x(0.6), g.y(0), "ink-3", 0.8))
    parts.append(segment(g.x(0), g.y(-0.1), g.x(0), g.y(1.1), "ink-3", 0.8))
    parts.append(text(g.x(0.6), g.y(0) + 16, "tangential λ_t", "end", "ink-2", 11))
    parts.append(text(g.x(0) + 6, g.y(1.1) + 4, "normal λ_n", "start", "ink-2", 11))
    parts.append(text(g.x(0.36), g.y(0.62), "|λ_t| ≤ μ λ_n", "start", "ink-2", 10))
    parts.append(text(305, 214, "the friction cone, μ = 0.3", "middle", "ink-1", 11))
    # (c) Coulomb
    h = Frame(420, 30, 150, 150, (-1.0, 1.0), (-0.5, 0.5))
    parts.append(segment(h.x(-1.0), h.y(0), h.x(1.0), h.y(0), "ink-3", 0.8))
    parts.append(segment(h.x(0), h.y(-0.5), h.x(0), h.y(0.5), "ink-3", 0.8))
    parts.append(line(h, [(-1.0, mu), (0, mu), (0, -mu), (1.0, -mu)], BLUE, 2.6))
    parts.append(text(h.x(1.0), h.y(0) - 6, "sliding v_t", "end", "ink-2", 11))
    parts.append(text(h.x(0) + 6, h.y(0.5) + 4, "λ_t / λ_n", "start", "ink-2", 11))
    parts.append(text(h.x(-0.9), h.y(mu) - 6, "+μ", "start", "ink-2", 10))
    parts.append(text(h.x(0.9), h.y(-mu) + 14, "−μ", "end", "ink-2", 10))
    parts.append(text(495, 214, "Coulomb's law", "middle", "ink-1", 11))
    return svg(600, 230, "The graphs of the laws of contact: Signorini's, the friction cone and Coulomb's",
               "".join(parts))


def box_iterates():
    """The passes over the box's two corners in the plane of their impulses, with the level curves of the kinetic
    energy the impulses leave, f = 1/2 lambda.A lambda + b.lambda."""
    a, c = box_matrix()
    frame = Frame(70, 24, 300, 300, (0, 0.8), (0, 0.8))
    body = [frame.axes(ticks(0, 0.8, 0.2, digits=1), ticks(0, 0.8, 0.2, digits=1), "λ₁, in units of m g dt",
                       "λ₂, in units of m g dt")]
    # level curves of f(l1, l2) = 1/2 (a l1² + 2 c l1 l2 + a l2²) - (l1 + l2), about the minimum at (0.5, 0.5)
    fmin = 0.5 * (a * 0.25 * 2 + 2 * c * 0.25) - 1.0
    curves = ""
    # principal axes: along (1, 1) the eigenvalue a + c, along (1, -1) the eigenvalue a - c
    for level in (0.02, 0.06, 0.12, 0.2, 0.3):
        pts = []
        for k in range(181):
            s = 2 * math.pi * k / 180
            r1 = math.sqrt(2 * level / (a + c)) * math.cos(s)
            r2 = math.sqrt(2 * level / (a - c)) * math.sin(s)
            pts.append((0.5 + (r1 + r2) / math.sqrt(2), 0.5 + (r1 - r2) / math.sqrt(2)))
        curves += line(frame, pts, "ink-3", 0.8)
    body.append(clipped(frame, "intc-box-levels", curves))
    path = box_passes(5)
    body.append(line(frame, path, PINK, 1.8))
    body.append(dots(frame, path, PINK, 3.0))
    body.append(dots(frame, [(0.5, 0.5)], BLUE, 4.2))
    body.append(text(frame.x(0.52), frame.y(0.47), "solution (½, ½)", "start", "ink-2", 10))
    body.append(text(frame.x(0.02), frame.y(0.02) - 6, "start", "start", "ink-2", 10))
    _ = fmin
    return svg(420, 370, "Projected Gauss-Seidel on one box, in the plane of its two impulses", "".join(body))


# --- the stacks -------------------------------------------------------------------------------------------------------


def residuals_figure():
    """The largest residual after each pass, for the stacks solved from nothing and from the last step's impulses."""
    r = rigid()
    frame = Frame(84, 24, 440, 250, (0, 30), (1e-11, 1e-1), ylog=True)
    body = [frame.axes(ticks(0, 30, 5), decades(-11, -1, 2), "pass", "largest residual, m/s")]
    entries = []
    for name, step, ink, dash, words in (
        ("STACK_THREE_FROM_NOTHING", "200", AMBER, None, "three boxes, from nothing, step 200"),
        ("STACK_TEN_FROM_NOTHING", "30", AMBER, "5 3", "ten boxes, from nothing, step 30"),
        ("STACK_THREE_REMEMBERED", "1000", BLUE, None, "three boxes, remembered, step 1000"),
        ("STACK_TEN_REMEMBERED", "100", BLUE, "5 3", "ten boxes, remembered, step 100"),
    ):
        res = r[name]["steps"][step]["residuals"]
        pts = [(k + 1, x) for k, x in enumerate(res) if x > 0]
        body.append(line(frame, pts, ink, 1.8, dash))
        body.append(dots(frame, pts, ink, 2.2))
        entries.append((ink, words, "dash" if dash else "line"))
    body.append(key(300, 118, entries, size=10))
    return svg(600, 320, "The largest residual after each pass of the stacks' solves", "".join(body))


def sinking_figure():
    """The top box's vertical velocity over the run, three boxes solved from nothing and from the last step's
    impulses."""
    r = rigid()
    frame = Frame(84, 24, 440, 230, (0, 0.2), (-3.0, 0.5))
    body = [frame.axes(ticks(0, 0.2, 0.05, digits=2), ticks(-3.0, 0.5, 0.5, digits=1), "time, s",
                       "top box's vertical velocity, mm/s")]
    for name, ink in (("STACK_THREE_FROM_NOTHING", AMBER), ("STACK_THREE_REMEMBERED", BLUE)):
        tr = r[name]["top_vy"]
        pts = [(t, 1e3 * v) for t, v in zip(tr["t"], tr["v"]) if t <= 0.2]
        body.append(line(frame, pts, ink, 1.8))
    body.append(key(330, 210, [(AMBER, "from nothing"), (BLUE, "remembered")], size=10))
    return svg(600, 300, "The top box's velocity with and without a memory of the impulses", "".join(body))


# --- the cradles ------------------------------------------------------------------------------------------------------


def cradle_outcomes():
    """The balls' velocities after the blow, as a share of the striker's, for the touching balls with Hertz's law and
    with linear springs, and for balls 0.1 mm apart."""
    c = cradles()
    v0 = c["speed_in"]
    frame = Frame(84, 24, 420, 240, (0.5, 5.5), (-0.2, 1.05))
    body = [frame.axes([(k, f"ball {k}") for k in range(1, 6)], ticks(-0.2, 1.0, 0.2, digits=1), "",
                       "velocity after, over the striker's")]
    body.append(line(frame, [(0.5, 0), (5.5, 0)], "ink-3", 0.8))
    entries = []
    for name, ink, offset, words in (("gaps", GREY, -0.12, "0.1 mm apart (Hertz)"),
                                     ("hertz", BLUE, 0.0, "touching, Hertz's law"),
                                     ("linear", AMBER, 0.12, "touching, linear springs")):
        pts = [(k + 1 + offset, v / v0) for k, v in enumerate(c[name]["after"])]
        for x, y in pts:
            body.append(segment(frame.x(x), frame.y(0), frame.x(x), frame.y(y), ink, 3.0))
        body.append(dots(frame, pts, ink, 3.0))
        entries.append((ink, words))
    body.append(key(110, 60, entries, size=10))
    return svg(560, 310, "The cradle's balls after the blow, for three laws of contact", "".join(body))


def cradle_velocities():
    """The five balls' velocities through the blow: touching balls with Hertz's law (left) and linear springs
    (right)."""
    c = cradles()
    parts = []
    for left, name, t_max, label in ((70, "hertz_series", 0.4, "Hertz's law"), (380, "linear_series", 6.0,
                                                                                    "linear springs")):
        s = c[name]
        scale = 1e3 if name.startswith("hertz") else 1e3
        frame = Frame(left, 30, 250, 220, (0, t_max), (-0.1, 0.35))
        step = 0.1 if t_max < 1 else 1.0
        parts.append(frame.axes(ticks(0, t_max, step, digits=1), ticks(-0.1, 0.35, 0.05, digits=2),
                                "time, ms", "velocity, m/s"))
        for k in range(5):
            pts = [(t * scale, v[k]) for t, v in zip(s["t"], s["v"]) if t * scale <= t_max]
            parts.append(clipped(frame, f"intc-cradle-{name}-{k}", line(frame, pts, SERIES[k], 1.6)))
        parts.append(text(left + 250, 18, label, "end", "ink-1", 11))
    parts.append("".join(key(70 + 110 * k, 316, [(SERIES[k], f"ball {k + 1}")], size=10) for k in range(5)))
    return svg(660, 330, "The cradle's five velocities through the blow", "".join(parts))


def gap_sweep():
    """What the last ball lacks of the striker's speed, against the greatest compression of a blow over the gap, for
    Hertz's law stiffened from a hundredth to a million times the steel's at gaps of 2 micrometres."""
    c = cradles()
    rows = [(r["compression"] / r["gap"], 1 - r["after"][-1] / r["speed_in"]) for r in c["gap_sweep"]]
    floor = 1e-6  # the runs' error: their energies close to about 10^-6
    frame = Frame(84, 24, 440, 250, (0.01, 100), (1e-7, 1e-1), xlog=True, ylog=True)
    body = [frame.axes(decades(-2, 2), decades(-7, -1, 1), "greatest compression of one blow over the gap",
                       "1 − v₅/v₀")]
    seen = [(x, y) for x, y in rows if y > floor]
    below = [(x, floor) for x, y in rows if y <= floor]
    body.append(line(frame, seen, BLUE, 1.4))
    body.append(dots(frame, seen, BLUE, 3.2))
    body.append(dots(frame, below, BLUE, 3.2, hollow=True))
    body.append(line(frame, [(0.01, floor), (100, floor)], "ink-3", 0.8, "2 3"))
    body.append(text(frame.x(0.012), frame.y(floor) + 14, "below this, within the runs' error", "start", "ink-3", 10))
    touching = 1 - c["hertz"]["after"][-1] / c["speed_in"]
    body.append(line(frame, [(0.01, touching), (100, touching)], PINK, 1.2, "5 3"))
    body.append(text(frame.x(0.012), frame.y(touching) - 6, "touching balls, any stiffness", "start", "ink-2", 10))
    return svg(600, 320, "The last ball's shortfall against the compression over the gap", "".join(body))


def step_errors():
    """The error of the last ball's speed and of the energy against the step, for the touching Hertz cradle stepped
    by Stormer-Verlet, the finest step taken as the reference."""
    s = cradles()["step_sweep"]
    best = s[-1]["after"][-1]
    frame = Frame(84, 24, 440, 250, (5e-8, 3e-6), (1e-10, 1e-3), xlog=True, ylog=True)
    xt = [(1e-7, "10⁻⁷"), (1e-6, "10⁻⁶")]
    body = [frame.axes(xt, decades(-10, -3, 1), "step h, s", "error")]
    speed = [(r["h"], abs(r["after"][-1] - best) / best) for r in s[:-1]]
    energy = [(r["h"], abs(r["energy"] / r["energy_in"] - 1)) for r in s]
    body.append(line(frame, speed, BLUE, 1.4))
    body.append(dots(frame, speed, BLUE, 3.0))
    body.append(line(frame, energy, AMBER, 1.4))
    body.append(dots(frame, energy, AMBER, 3.0))
    h0, e0 = 2e-6, speed[0][1]
    body.append(clipped(frame, "intc-steps", line(frame, [(h0, e0 * 1.6), (6e-8, e0 * 1.6 * (6e-8 / h0) ** 2)],
                                                   "ink-3", 0.9, "3 3")))
    body.append(text(frame.x(1.0e-7), frame.y(1.6 * e0 * (1e-7 / h0) ** 2) - 8, "slope 2", "start", "ink-3", 10))
    body.append(key(100, 60, [(BLUE, "last ball's speed, against the finest step", "dot"),
                              (AMBER, "energy after, against before", "dot")], size=10))
    return svg(600, 320, "The cradle's errors against the step", "".join(body))


# --- the dominoes -----------------------------------------------------------------------------------------------------


def domino_speeds():
    """The speed of the wave from each domino to the next, over the square root of g h, for the row with stiff
    frictionless contacts, with its first stiffness, and with friction 0.2, beside van Leeuwen's asymptotic speeds."""
    d = dominoes()
    vl = d["van_leeuwen"]
    frame = Frame(84, 24, 440, 250, (0, 30), (0, 2.0))
    body = [frame.axes(ticks(0, 30, 5), ticks(0, 2.0, 0.5, digits=1), "domino struck", "speed over √(g h)")]
    for value, ink in ((vl["frictionless"], BLUE), (vl["mu_0.2"], AMBER)):
        body.append(line(frame, [(0, value), (30, value)], ink, 1.0, "5 3"))
    for name, ink, size in (("DOMINO_ROW", GREY, 2.2), ("DOMINO_ROW_STIFF", BLUE, 2.8),
                            ("DOMINO_ROW_FRICTION", AMBER, 2.8)):
        pts = [(i + 1, s) for i, s in d[name]["speeds"]]
        body.append(dots(frame, pts, ink, size))
    body.append(key(260, 210, [(BLUE, "frictionless, 2 × 10⁵ N/m", "dot"), (GREY, "frictionless, 2 × 10⁴ N/m", "dot"),
                               (AMBER, "μ = 0.2, 2 × 10⁴ N/m", "dot"),
                               ("ink-3", "van Leeuwen, frictionless and μ = 0.2", "dash")], size=10))
    return svg(600, 320, "The speed of the domino wave, domino by domino", "".join(body))


def domino_row():
    """The row of DOMINO_ROW_STIFF drawn from its run at three moments: each domino a rectangle turned about its front
    foot by its angle."""
    d = dominoes()
    s = d["DOMINO_ROW_STIFF"]["series"]
    h, th, pitch = d["height"], d["thick"], d["pitch"]
    scale = 560 / (30 * pitch + 0.05)
    parts = []
    for row, moment in enumerate((0.4, 0.7, 1.0)):
        k = min(range(len(s["t"])), key=lambda i: abs(s["t"][i] - moment))
        base = 70 + row * 80
        parts.append(segment(20, base, 600, base, "ink-3", 0.8))
        for i, angle in enumerate(s["angles"][k]):
            px = i * pitch + th  # the front foot
            corners = [(0.0, 0.0), (h, 0.0), (h, -th), (0.0, -th)]  # (along u, along n) from the foot, n forward
            pts = []
            for up, fwd in corners:
                x = px + up * math.sin(angle) + fwd * math.cos(angle)
                y = up * math.cos(angle) - fwd * math.sin(angle)
                pts.append((30 + x * scale, base - y * scale))
            parts.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" '
                         f'style="fill:{colour(BLUE)};fill-opacity:0.18;stroke:{colour(BLUE)};stroke-width:0.9"/>')
        parts.append(text(600, base - 50, f"t = {s['t'][k]:.1f} s", "end", "ink-2", 10))
    return svg(620, 270, "The row of dominoes at three moments of its run", "".join(parts))


# --- the rates of the passes ------------------------------------------------------------------------------------------


def column(n, corners=2, masses=None):
    """A = J M^-1 J^T for n upright boxes on a floor, in 1/kg: its rows the contacts from the floor up, each with the
    corners at x = -w/2 and +w/2 (corners=2) or one point under the centre (corners=1)."""
    masses = masses or [MASS] * n
    offsets = [-WIDTH / 2, WIDTH / 2] if corners == 2 else [0.0]
    rows = [(j, d) for j in range(1, n + 1) for d in offsets]

    def sign(box, j):
        return 1 if box == j else (-1 if box == j - 1 else 0)

    def entry(j, d, k, e):
        total = 0.0
        for box in range(1, n + 1):
            m = masses[box - 1]
            inertia = m * (WIDTH**2 + HEIGHT**2) / 12
            total += sign(box, j) * sign(box, k) * (1.0 / m + d * e / inertia)
        return total

    return [[entry(j, d, k, e) for (k, e) in rows] for (j, d) in rows]


def gs_rate(A, sweeps=3000):
    """The spectral radius of Gauss-Seidel's error map on A, by the power method."""
    n = len(A)
    x = [1.0 + 0.1 * i for i in range(n)]
    ratio = 0.0
    for _ in range(sweeps):
        old = math.sqrt(sum(v * v for v in x))
        for i in range(n):
            x[i] = -sum(A[i][j] * x[j] for j in range(n) if j != i) / A[i][i]
        new = math.sqrt(sum(v * v for v in x))
        ratio, x = new / old, [v / new for v in x]
    return ratio


def late_rate(name, step, last=5):
    """The geometric mean of the ratio of successive residuals over a logged step's last passes."""
    r = rigid()[name]["steps"][str(step)]["residuals"]
    return (r[-1] / r[-1 - last]) ** (1.0 / last)
