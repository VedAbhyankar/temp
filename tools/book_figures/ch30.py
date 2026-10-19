"""Chapter 30's numbers and figures, "Flow": a drop of fluorescein carried by a stream on the upwind
grid; the domain of dependence and the Courant condition; the upwind step read as a walk, with its
numerical diffusion; the Taylor-Green vortex carried by itself, the divergence it makes and the
projection that removes it; the Helmholtz split drawn; the lid-driven cavity at Re = 100 on three
grids, its centreline beside Ghia, Ghia and Shin's least value, and Richardson's limit.

Each drawing function returns one SVG element as text, for {{svg:ch30.NAME}}; each number function
returns what the text reads with {{eval:ch30.NAME()}}. The schemes are engine/tier13a_continuum's
advection.py, projection.py and cavity.py; the cavity's three runs, the slow part, are kept by
simulation/run_cache.py under the hash of the code they ran on and recomputed when it changes.
"""

import functools
import math

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    arrow,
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
from engine.tier13a_continuum import advection, cavity, diffusion, projection
from simulation import run_cache
from simulation.datasets import cavity_ghia
from simulation.presets import tier13a_diffusion as dye

GREEN, AMBER, VIOLET = SERIES[2], SERIES[3], SERIES[4]

D = dye.D  # m²/s, fluorescein in water at 25 °C
DX = 2e-5  # m: the grid of Chapter 29
PLACES = 1000  # a periodic window of 20 mm
SPEED = 1e-3  # m/s: an illustrative stream, a millimetre a second
START = -2.5e-3  # m: the drop's centre at the start
SPAN = 3.0  # s: the stream carries the drop by 3 mm


# --- the drop in a stream --------------------------------------------------------------------------


def _drop(centre=START):
    """The drop of Chapter 29 fifty seconds after its release, centred at `centre`."""
    return [diffusion.gaussian(x - centre, D, dye.RELEASE) for x in diffusion.positions(PLACES, DX)]


def _centre(c):
    xs = diffusion.positions(PLACES, DX)
    return math.fsum(x * a for x, a in zip(xs, c)) / math.fsum(c)


def _variance(c):
    xs = diffusion.positions(PLACES, DX)
    m = _centre(c)
    return math.fsum((x - m) ** 2 * a for x, a in zip(xs, c)) / math.fsum(c)


@functools.lru_cache(maxsize=None)
def carried(courant=0.5, diffuse=False):
    """The drop carried for SPAN at the stream's speed, by the upwind step alone or split with
    Crank-Nicolson's diffusion: (centre error in places, mass error, variance growth in m²)."""
    dt = courant * DX / SPEED
    steps = round(SPAN / dt)
    c = _drop()
    start_variance, start_mass = _variance(c), diffusion.mass(c, DX)
    for _ in range(steps):
        c = advection.split_step(c, SPEED, D, DX, dt) if diffuse else advection.upwind_step(c, SPEED, DX, dt)
    error = (_centre(c) - (START + SPEED * SPAN)) / DX
    return error, diffusion.mass(c, DX) - start_mass, _variance(c) - start_variance, c


def numerical_diffusion(courant=0.5):
    """D_num = u Δx (1 − C)/2, the upwind step's own diffusion."""
    return SPEED * DX * (1 - courant) / 2


def measured_diffusion(courant=0.5):
    """The upwind step's diffusion read from the variance's growth, (growth)/(2T)."""
    return carried(courant)[2] / (2 * SPAN)


def courant_refusal():
    """The upwind step asked for C = 1.2: the engine's refusal, as its message."""
    try:
        advection.upwind_step([0.0, 1.0, 0.0, 0.0], 1.0, 1.0, 1.2)
    except ValueError as refusal:
        return str(refusal)
    return "no refusal"


def centred_growth(courant=0.5, theta=math.pi / 2):
    """|g| of the centred step for advection on the mode of phase θ: √(1 + C² sin²θ)."""
    return math.sqrt(1 + (courant * math.sin(theta)) ** 2)


# --- the vortex carried by itself -------------------------------------------------------------------

VORTEX_N = 32
VORTEX_H = 2 * math.pi / VORTEX_N
VORTEX_DT = VORTEX_H / 2  # a Courant number of one half at the peak speed 1


@functools.lru_cache(maxsize=None)
def vortex():
    """The Taylor-Green vortex on 32 × 32 places: its divergence painted, after one upwind step of
    itself, and after the projection, with the Gauss-Seidel sweeps the projection took."""
    field = projection.taylor_green(VORTEX_N, VORTEX_H)
    moved = projection.advect_self(field, VORTEX_H, VORTEX_DT)
    p, sweeps = projection.solve_poisson(projection.divergence(moved, VORTEX_H), VORTEX_H)
    projected = projection.project(moved, VORTEX_H)
    return {
        "painted": projection.max_divergence(field, VORTEX_H),
        "moved": projection.max_divergence(moved, VORTEX_H),
        "projected": projection.max_divergence(projected, VORTEX_H),
        "sweeps": sweeps,
        "field": field,
        "moved field": moved,
        "projected field": projected,
        "pressure": p,
    }


def trace_estimate():
    """dt × max |tr A²| for the vortex, tr A² = 2 cos²x cos²y − 2 sin²x sin²y, whose largest size is 2."""
    return VORTEX_DT * 2.0


def jacobi_rate(n=VORTEX_N):
    """ρ_J = (1 + cos(4π/n))/2, the slowest Jacobi factor on one parity class."""
    return (1 + math.cos(4 * math.pi / n)) / 2


def gauss_seidel_sweeps():
    """The sweeps the asymptotic factor ρ_J² would take from the moved divergence to 10⁻¹²."""
    rate = jacobi_rate() ** 2
    return math.log(projection.PROJECTION_TOLERANCE / vortex()["moved"]) / math.log(rate)


def pressure_error_bound(n=VORTEX_N):
    """‖e‖₂ ≤ n × tolerance / λ₁, λ₁ = sin²(2π/n)/h²."""
    least = math.sin(2 * math.pi / n) ** 2 / VORTEX_H**2
    return n * projection.PROJECTION_TOLERANCE / least


# --- the cavity ------------------------------------------------------------------------------------

SIDES = (16, 24, 32)
REYNOLDS = 100.0


def _cavity_run(n):
    state = cavity.run_to_steady(n, REYNOLDS)
    u_min, y_min = cavity.centreline_minimum(state)
    return {
        "n": n,
        "time": state.time,
        "steps": state.steps,
        "steady": state.steady,
        "u_min": u_min,
        "y_min": y_min,
        "divergence": cavity.max_divergence(state),
        "profile": cavity.centreline_profile(state),
        "dt": cavity.stable_time_step(n, 1.0, 1.0 / REYNOLDS),
        "u": state.u,
        "v": state.v,
    }


@functools.lru_cache(maxsize=None)
def cavity_run(n):
    """The cavity at Re = 100 on n × n places, run from rest to the steady criterion, kept by the run
    cache under the code's hash."""
    return run_cache.cached("book-ch30-cavity", {"n": n, "Re": REYNOLDS}, lambda: _cavity_run(n))


def richardson():
    """Richardson's observed order and limit from the three grids' least centreline u."""
    return cavity.richardson(SIDES, [cavity_run(n)["u_min"] for n in SIDES])


def first_order_limit():
    """The limit at order one from N = 24 and 32: f₃₂ − (f₂₄ − f₃₂) h₃₂/(h₂₄ − h₃₂)."""
    f24, f32 = cavity_run(24)["u_min"], cavity_run(32)["u_min"]
    h24, h32 = 1 / 24, 1 / 32
    return f32 - (f24 - f32) * h32 / (h24 - h32)


def limit_spread():
    """The labelled error estimate of the limit: the spread of the two limits."""
    return abs(richardson()[1] - first_order_limit())


def ghia():
    return cavity_ghia.least_u(), cavity_ghia.least_u_place()


def ratio_of_differences():
    f = [cavity_run(n)["u_min"] for n in SIDES]
    return (f[0] - f[1]) / (f[1] - f[2])


@functools.lru_cache(maxsize=None)
def vortex_preset():
    """TAYLOR_GREEN_PROJECTED run to its stop: the flow's clock, its ticks, and the largest divergence
    before and after the last tick's projection, in 1/s (the sandbox's readings)."""
    from simulation import presets

    scene = presets.load(presets.find_preset("TAYLOR_GREEN_PROJECTED"))
    scene.run()
    readings = scene.flow_readings("Taylor-Green vortex")
    ticks = round(readings["time"].value / VORTEX_DT)
    return {
        "time": readings["time"].value,
        "ticks": ticks,
        "before": readings["predicted_divergence"].value,
        "after": readings["max_divergence"].value,
    }


def stream_preset():
    """DYE_IN_A_STREAM's settings: the stream's speed in mm/s, its Courant number u dt/dx, the span in s."""
    speed = dye.STREAM_SPEED.value
    return speed * 1000.0, speed * dye.STREAM_TICK.value / dye.DX.value, dye.STREAM_SPAN.value


def numerical_viscosity(n=24, speed=1.0):
    """The upwind step's added viscosity |u| h/2 on n places at the speed."""
    return speed / n / 2


# --- drawings ----------------------------------------------------------------------------------------


def stream():
    """The drop at the start and after 3 s in a stream of 1 mm/s, upwind at C = 1 (an exact shift) and
    C = ½ (spread by the step's own diffusion), and split with diffusion at C = 1."""
    xs = [x * 1e3 for x in diffusion.positions(PLACES, DX)]
    frame = Frame(70, 56, 520, 230, (-4.5, 2.5), (0, 2000))
    body = [title(20, 18, "A drop carried 3 mm by a stream of 1 mm/s")]
    body.append(frame.axes(ticks(-4, 2, 1), ticks(0, 2000, 500), "place x, mm", "concentration, m⁻¹"))
    start = _drop()
    def keep(c):
        return [(x, a) for x, a in zip(xs, c) if -4.5 <= x <= 2.5]
    body.append(line(frame, keep(start), "ink-3", 1.6, "4 3"))
    body.append(line(frame, keep(carried(1.0)[3]), "range", 2.2))
    body.append(line(frame, keep(carried(0.5)[3]), AMBER, 2.0))
    body.append(line(frame, keep(carried(1.0, True)[3]), GREEN, 1.6, "2 2"))
    body.append(arrow(frame.x(-2.5), frame.y(2150), frame.x(0.5) - frame.x(-2.5), 0, "ink-2", 1.4))
    body.append(text(frame.x(-1.0), frame.y(2190), "u T = 3 mm", "middle", "ink-2", 10))
    body.append(key(80, 330, [("ink-3", "the drop at the start", "dash"), ("range", "upwind, C = 1"),
                              (AMBER, "upwind, C = ½"), (GREEN, "upwind and diffusion, C = 1", "dotted")]))  # fmt: skip
    return svg(640, 410, "a drop in a stream", "".join(body))


def dependence():
    """The domain of dependence of one place a step ahead: the exact value comes from the foot of the
    characteristic, x − u Δt; the upwind stencil reads the place and its upstream neighbour, and holds the
    foot when C ≤ 1. Two panels: C = 0.6 (held) and C = 1.4 (missed)."""
    body = [title(20, 18, "Where the value a step ahead comes from")]
    for k, courant in enumerate((0.6, 1.4)):
        x0 = 40 + 310 * k
        body.append(segment(x0, 200, x0 + 270, 200, "ink-3", 1.0))
        body.append(segment(x0, 90, x0 + 270, 90, "ink-3", 1.0))
        for i in range(5):
            px = x0 + 15 + 60 * i
            body.append(f'<circle cx="{px}" cy="200" r="3.5" style="fill:#5a6470"/>')
            body.append(f'<circle cx="{px}" cy="90" r="3.5" style="fill:#5a6470"/>')
        target = x0 + 15 + 60 * 3
        body.append(f'<circle cx="{target}" cy="90" r="6" style="fill:none;stroke:#1d5fc8;stroke-width:2"/>')
        body.append(segment(target, 90, target - 60, 200, "range", 1.6) + segment(target, 90, target, 200, "range", 1.6))
        foot = target - 60 * courant
        body.append(segment(target, 90, foot, 200, "truth", 2.0, "5 3"))
        ink = "pass" if courant <= 1 else "fail"
        body.append(f'<circle cx="{foot:.1f}" cy="200" r="5" style="fill:{"#17734a" if courant <= 1 else "#b3261e"}"/>')
        body.append(text(x0 + 135, 230, f"C = {courant}: foot {'inside' if courant <= 1 else 'outside'} the stencil",
                         "middle", ink, 10))  # fmt: skip
        body.append(text(x0, 82, "t + Δt", "start", "ink-2", 9))
        body.append(text(x0, 216, "t", "start", "ink-2", 9))
    body.append(key(60, 262, [("range", "the stencil: the place and its upstream neighbour"),
                              ("truth", "the characteristic back to its foot x − u Δt", "dash")]))  # fmt: skip
    return svg(640, 300, "domain of dependence", "".join(body))


def _quiver(field, n, frame, scale, ink, every=2):
    out = []
    for i in range(0, n, every):
        for j in range(0, n, every):
            x, y = i * VORTEX_H, j * VORTEX_H
            dx, dy = field.u[i][j] * scale, -field.v[i][j] * scale
            if math.hypot(dx, dy) > 1.0:
                out.append(arrow(frame.x(x), frame.y(y), dx, dy, ink, 1.1, 4.0))
    return "".join(out)


def vortex_field():
    """The Taylor-Green vortex on its 32 × 32 periodic places, every second place drawn, and the
    divergence after one step of carrying itself, shaded by its size."""
    v = vortex()
    frame = Frame(40, 40, 260, 260, (0, 2 * math.pi), (0, 2 * math.pi))
    frame2 = Frame(360, 40, 260, 260, (0, 2 * math.pi), (0, 2 * math.pi))
    body = [title(20, 18, "The Taylor–Green vortex, and the divergence one step of itself makes")]
    body.append(frame.axes([(0, "0"), (math.pi, "π"), (2 * math.pi, "2π")], [(0, "0"), (math.pi, "π"),
                                                                                (2 * math.pi, "2π")], "x", "y"))  # fmt: skip
    body.append(_quiver(v["field"], VORTEX_N, frame, 14.0, "range"))
    div = projection.divergence(v["moved field"], VORTEX_H)
    top = max(abs(a) for row in div for a in row)
    cell = 260 / VORTEX_N
    for i in range(VORTEX_N):
        for j in range(VORTEX_N):
            a = div[i][j] / top
            ink = "#c2185b" if a > 0 else "#1d5fc8"
            body.append(f'<rect x="{360 + i * cell:.1f}" y="{40 + 260 - (j + 1) * cell:.1f}" width="{cell:.2f}" '
                        f'height="{cell:.2f}" style="fill:{ink};fill-opacity:{abs(a) * 0.8:.3f}"/>')  # fmt: skip
    body.append(frame2.axes([(0, "0"), (math.pi, "π"), (2 * math.pi, "2π")], [(0, "0"), (math.pi, "π"),
                                                                                 (2 * math.pi, "2π")], "x", "y"))  # fmt: skip
    body.append(text(170, 352, "velocity, every second place", "middle", "ink-2", 10))
    body.append(text(490, 352, f"∇ · u after one step, largest {number(top, 3)} s⁻¹", "middle", "ink-2", 10))
    body.append(text(490, 368, "pink: a source; blue: a sink", "middle", "ink-2", 10))
    return svg(660, 380, "the vortex and its divergence", "".join(body))


def helmholtz():
    """A field split into a gradient and a part free of divergence: the vortex after one step (left)
    is the projected vortex (middle) plus the gradient of the pressure (right), drawn ten times larger."""
    v = vortex()
    g = projection.gradient(v["pressure"], VORTEX_H)
    body = [title(20, 18, "One field, split: w = P w + ∇p")]
    frames = [Frame(20 + 215 * k, 40, 190, 190, (0, 2 * math.pi), (0, 2 * math.pi)) for k in range(3)]
    fields = (v["moved field"], v["projected field"], g)
    scales = (10.0, 10.0, 10.0 * 10)
    names = ("w, the vortex after one step", "P w, free of divergence", "∇p, drawn 10 times larger")
    for frame, field, scale, words, ink in zip(frames, fields, scales, names, ("ink-2", "range", "truth")):
        body.append(f'<rect x="{frame.left}" y="{frame.top}" width="190" height="190" '
                    'style="fill:none;stroke:#999;stroke-width:0.8"/>')
        body.append(_quiver(field, VORTEX_N, frame, scale, ink, every=4))
        body.append(text(frame.left + 95, 250, words, "middle", "ink-2", 10))
    body.append(text(222, 140, "=", "middle", "ink", 16) + text(437, 140, "+", "middle", "ink", 16))
    return svg(680, 270, "Helmholtz split", "".join(body))


def stencils():
    """The central divergence after the central gradient couples places two apart: the stride-two
    five-point stencil, whose places fall into four parity classes."""
    body = [title(20, 18, "D G: the Laplacian of central differences reaches two places")]
    for i in range(7):
        for j in range(7):
            cls = (i % 2) + 2 * (j % 2)
            ink = ("#1d5fc8", "#c2185b", "#17734a", "#b06d00")[cls]
            body.append(f'<circle cx="{80 + 36 * i}" cy="{60 + 36 * j}" r="5" style="fill:{ink};fill-opacity:0.7"/>')
    cx, cy = 80 + 36 * 3, 60 + 36 * 3
    for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        body.append(segment(cx, cy, cx + 36 * dx, cy + 36 * dy, "ink", 1.6))
    body.append(f'<circle cx="{cx}" cy="{cy}" r="9" style="fill:none;stroke:#222;stroke-width:2"/>')
    body.append(text(420, 90, "weights: −4 at the centre,", "start", "ink-2", 11))
    body.append(text(420, 108, "1 at each place two away,", "start", "ink-2", 11))
    body.append(text(420, 126, "all over 4h²", "start", "ink-2", 11))
    body.append(text(420, 170, "the colours: the four classes", "start", "ink-2", 11))
    body.append(text(420, 188, "(i mod 2, j mod 2), each a grid", "start", "ink-2", 11))
    body.append(text(420, 206, "of spacing 2h that the stencil", "start", "ink-2", 11))
    body.append(text(420, 224, "never leaves", "start", "ink-2", 11))
    return svg(640, 310, "stride-two stencil", "".join(body))


def cavity_mac():
    """The staggered grid of the cavity: u on the vertical faces, v on the horizontal faces, the
    pressure at the cell centres; the lid moving at U along the top, the ghost row above it."""
    body = [title(20, 18, "The walled cavity on a staggered grid (4 × 4 cells shown)")]
    x0, y0, s = 120, 60, 60
    for k in range(5):
        body.append(segment(x0 + s * k, y0, x0 + s * k, y0 + 4 * s, "ink-3", 1.0))
        body.append(segment(x0, y0 + s * k, x0 + 4 * s, y0 + s * k, "ink-3", 1.0))
    body.append(segment(x0, y0, x0 + 4 * s, y0, "ink", 3.0))
    body.append(arrow(x0 + 70, y0 - 16, 100, 0, "truth", 2.0))
    body.append(text(x0 + 120, y0 - 24, "lid, u = U", "middle", "truth", 11))
    for i in range(4):
        for j in range(4):
            body.append(f'<circle cx="{x0 + s * i + s / 2}" cy="{y0 + s * j + s / 2}" r="3.5" style="fill:#5a6470"/>')
            if i > 0:  # u on the interior vertical faces; on the side walls it is zero
                body.append(arrow(x0 + s * i - 8, y0 + s * j + s / 2, 16, 0, "range", 1.4, 4))
            if j > 0:  # v on the interior horizontal faces; on the lid and the floor it is zero
                body.append(arrow(x0 + s * i + s / 2, y0 + s * j + 8, 0, -16, GREEN, 1.4, 4))
    body.append(text(x0 + 2 * s, y0 + 4 * s + 22, "walls at rest: no slip, no flow through", "middle", "ink-2", 10))
    body.append(key(420, 90, [("range", "u on a vertical face"), (GREEN, "v on a horizontal face"),
                              ("ink-3", "pressure at a centre", "dot")]))  # fmt: skip
    body.append(text(420, 170, "ghost above the lid: 2U − u", "start", "ink-2", 10))
    body.append(text(420, 186, "ghost beyond a wall: −u", "start", "ink-2", 10))
    return svg(640, 340, "staggered grid", "".join(body))


def cavity_centreline():
    """u along the vertical centreline x = ½ at Re = 100 on 16, 24 and 32 places, the extrapolated least
    value and Ghia, Ghia and Shin's least tabulated value."""
    frame = Frame(80, 40, 300, 280, (-0.3, 1.05), (0, 1))
    body = [title(20, 18, "Centreline u of the cavity at Re = 100")]
    body.append(frame.axes(ticks(-0.2, 1.0, 0.2, digits=1), ticks(0, 1, 0.2, digits=1), "u / U", "y / L"))
    for n, ink in zip(SIDES, ("ink-3", AMBER, "range")):
        prof = cavity_run(n)["profile"]
        pts = [(u, y) for y, u in prof] + [(1.0, 1.0)]
        body.append(line(frame, [(0.0, 0.0)] + pts, ink, 1.8))
    u0, y0 = ghia()
    body.append(dots(frame, [(u0, y0)], "truth", 4.5))
    p, f0 = richardson()
    body.append(segment(frame.x(f0), frame.y(0.38), frame.x(f0), frame.y(0.56), GREEN, 2.0))
    body.append(key(420, 90, [("ink-3", "16 × 16"), (AMBER, "24 × 24"), ("range", "32 × 32"),
                              ("truth", "Ghia et al., least tabulated u", "dot"),
                              (GREEN, f"Richardson's limit, p = {p:.3f}")]))  # fmt: skip
    # the minimum region magnified
    zoom = Frame(420, 210, 180, 110, (-0.225, -0.165), (0.42, 0.52))
    body.append(zoom.axes([(-0.22, "−0.22"), (-0.19, "−0.19"), (-0.17, "−0.17")], [(0.44, "0.44"), (0.5, "0.50")]))
    for n, ink in zip(SIDES, ("ink-3", AMBER, "range")):
        r = cavity_run(n)
        body.append(dots(zoom, [(r["u_min"], r["y_min"])], ink, 3.5))
    body.append(dots(zoom, [(u0, y0)], "truth", 4.0))
    body.append(segment(zoom.x(f0), zoom.y(0.43), zoom.x(f0), zoom.y(0.51), GREEN, 2.0))
    return svg(660, 370, "cavity centreline", "".join(body))


def gradient_share():
    """The largest |∇p| of the split over the largest speed of the field it is split from."""
    v = vortex()
    g = projection.gradient(v["pressure"], VORTEX_H)
    def largest(f):
        return max(math.hypot(a, b) for ra, rb in zip(f.u, f.v) for a, b in zip(ra, rb))
    return largest(g) / largest(v["moved field"])
