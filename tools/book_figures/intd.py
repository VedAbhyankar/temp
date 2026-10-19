"""Interlude D's figures and numbers, "Geometry of numerical integration": Newton's polygon of
equal triangles, the energy a Verlet step keeps beside the energy it does not, the order of each
departure as the step is halved, a fourth-order step built from three Verlet steps, and the
drift that returns when the step is changed with the state.

The pendulum is the catalogue's (engine/tier10_analytical/catalog.py), a 1 kg bob on a 1 m rod
in the Earth's pull at the ground, let go at rest from 60 degrees: Chapter 16's
HAMILTONIAN_KEPT. Each run is stepped by engine/tier10_analytical/integrators.py in floats, and
the modified Hamiltonian is bands.verlet_shadow (A10.10). Newton's polygon is stepped by Tier
5's World, symplectic Euler, about a fixed mass (engine/tier5_gravitation/integrators.py).
Each drawing returns one SVG element as text, for {{svg:intd.NAME}}; the other functions return
the numbers the text reads through {{eval}}.
"""

import functools
import math
from types import SimpleNamespace

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    clipped,
    decades,
    dots,
    key,
    line,
    number,
    segment,
    svg,
    text,
    ticks,
)
from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation import gravity
from engine.tier5_gravitation import integrators as world_steps
from engine.tier10_analytical import bands, catalog, integrators
from engine.tier10_analytical.coordinates import PhaseState

RELEASE = 60.0  # degrees: Chapter 16's pendulum
SPAN = 100.0  # s: Chapter 16's run
STEP = 0.05  # s: Chapter 16's step
STEPS = (0.1, 0.05, 0.025, 0.0125)  # s: the sweep of the order figure
GREEN, AMBER = SERIES[2], SERIES[3]

# Yoshida's weights (1990): 2 w1 + w0 = 1 and 2 w1^3 + w0^3 = 0, the real root
W1 = 1.0 / (2.0 - 2.0 ** (1.0 / 3.0))
W0 = 1.0 - 2.0 * W1


@functools.lru_cache(maxsize=None)
def pendulum():
    """The catalogue's pendulum, its start (60 degrees, at rest) and its constant mass matrix."""
    system = catalog.build("pendulum")
    start = PhaseState([math.radians(RELEASE)], [0.0], 0.0)
    mass = integrators.separable_mass(system, list(start.q), 0.0)  # A10.9
    return system, start, mass


def energy(phase):
    system, _, _ = pendulum()
    return system.hamiltonian(list(phase.q), list(phase.p), phase.t)


def verlet(phase, h):
    system, _, mass = pendulum()
    return integrators.stormer_verlet(system, phase, h, mass)


def yoshida(phase, h):
    """Three Verlet steps of w1 h, w0 h and w1 h: a symmetric step of order four."""
    return verlet(verlet(verlet(phase, W1 * h), W0 * h), W1 * h)


def rk4(phase, h):
    system, _, _ = pendulum()
    return integrators.phase_step(system, "rk4", h)(phase)


def shadow(phase, h):
    system, _, mass = pendulum()
    return bands.verlet_shadow(system, phase, h, mass)[0]


STEPPERS = {"verlet": verlet, "yoshida": yoshida, "rk4": rk4}


@functools.lru_cache(maxsize=None)
def run(method, h, span=SPAN, varying=False):
    """[(t, (H − H₀)/|H₀|, (H̃ − H̃₀)/|H₀| or None)] at every step. varying: the step set at each
    step to h (1 + ½ cos q) from the state, the breakdown of the shadow."""
    _, phase, _ = pendulum()
    step = STEPPERS[method]
    h0 = energy(phase)
    s0 = shadow(phase, h) if method == "verlet" and not varying else None
    rows, t = [(0.0, 0.0, 0.0 if s0 is not None else None)], 0.0
    while t < span - 1e-9:
        dt = h * (1.0 + 0.5 * math.cos(phase.q[0])) if varying else h
        phase = step(phase, dt)
        t += dt
        kept = None if s0 is None else (shadow(phase, h) - s0) / abs(h0)
        rows.append((t, (energy(phase) - h0) / abs(h0), kept))
    return tuple(rows)


def worst(method, h, varying=False, which=1, start=0.0, end=SPAN):
    """The largest |departure| between `start` and `end`: which 1 for H, 2 for H̃."""
    return max(abs(r[which]) for r in run(method, h, SPAN, varying) if start <= r[0] <= end)


def h0():
    return energy(pendulum()[1])


def ratios():
    """How much halving the step from 0.05 s to 0.025 s divides each departure: H and H̃ under
    Verlet, H under Yoshida's composition."""
    return (worst("verlet", STEP) / worst("verlet", STEP / 2),
            worst("verlet", STEP, which=2) / worst("verlet", STEP / 2, which=2),
            worst("yoshida", STEP) / worst("yoshida", STEP / 2))  # fmt: skip


def first_and_last():
    """H̃'s largest departure in the first 10 s and in the last 10 s of the 100 s at 0.05 s."""
    return worst("verlet", STEP, which=2, end=10.0), worst("verlet", STEP, which=2, start=SPAN - 10.0)


def equal_cost():
    """At three force evaluations per Yoshida step: Verlet's departure at h/3 beside Yoshida's at h."""
    return worst("verlet", STEP / 3), worst("yoshida", STEP)


def rk4_end():
    """RK4's departure at 50 s and at 100 s, a share of |H₀|: a drift with one sign."""
    rows = run("rk4", STEP)
    at = lambda time: min(rows, key=lambda r: abs(r[0] - time))[1]  # noqa: E731
    return at(50.0), at(SPAN)


def varying():
    """The departure at the end of 100 s with the step set by the state, at 0.05 s and 0.025 s."""
    return run("verlet", STEP, varying=True)[-1][1], run("verlet", STEP / 2, varying=True)[-1][1]


def area_ratios():
    """det of one step's Jacobian from the start, for Verlet and RK4 at 0.05 s (A10.7)."""
    system, start, mass = pendulum()
    out = {}
    for name, step in (("verlet", lambda z: integrators.stormer_verlet(system, z, STEP, mass)),
                       ("rk4", integrators.phase_step(system, "rk4", STEP))):  # fmt: skip
        out[name] = integrators.area_ratio(integrators.step_jacobian(step, start))
    return out


def ground_omega():
    """√(g/ℓ) for the 1 m pendulum at the ground: its small-swing frequency, rad/s."""
    system, start, _ = pendulum()
    pull = -integrators.forces(system, [1e-6], 0.0)[0] / 1e-6  # V''(0) = m g ℓ for small q
    return math.sqrt(pull)


def linear_shadow(h=STEP):
    """For the linear oscillator at the pendulum's ω: x = ω h, the frequency ω̃ of the oscillator
    whose exact flow the step is, (2/h) arcsin(x/2), and ω̃/ω − 1 beside x²/24."""
    omega = ground_omega()
    x = omega * h
    tilde = 2.0 / h * math.asin(x / 2.0)
    return x, tilde, tilde / omega - 1.0, x * x / 24.0


def stability_limit():
    """The step at which ω h = 2 for the pendulum's small swings, s."""
    return 2.0 / ground_omega()


# --- Newton's polygon -------------------------------------------------------------------------

SOURCE = decimal("1.5e12", KILOGRAM)  # a mass that pulls a body 10 m off round in about 24 s
RADIUS = decimal("10", METRE)
SIDES = 12  # steps in about one turn


@functools.lru_cache(maxsize=None)
def polygon():
    """Symplectic Euler about a fixed mass at the origin: a kick at each vertex, a drift along
    each side. [(x, y)] of the vertices, in m, and the area of each triangle swept from the
    centre, in m², from a start at 0.8 of the circular speed."""
    speed = 0.8 * gravity.circular_speed(SOURCE, RADIUS)
    law = world_steps.fixed_masses([(SOURCE, Vector2(0.0 * METRE, 0.0 * METRE))])
    body = SimpleNamespace(x=Vector2(RADIUS, 0.0 * METRE), v=Vector2(0.0 * METRE_PER_SECOND, speed),
                           mass=decimal("1", KILOGRAM))  # fmt: skip
    world = world_steps.World([body], law, "symplectic euler")
    dt = gravity.period(SOURCE, RADIUS) / SIDES
    places = [(body.x[0].value, body.x[1].value)]
    for _ in range(SIDES + 2):
        world.step(dt)
        places.append((body.x[0].value, body.x[1].value))
    areas = [0.5 * abs(a[0] * b[1] - a[1] * b[0]) for a, b in zip(places, places[1:])]
    return tuple(places), tuple(areas), dt.value


def area_spread():
    """The largest and least triangle, and their difference over the mean."""
    areas = polygon()[1]
    mean = sum(areas) / len(areas)
    return max(areas), min(areas), (max(areas) - min(areas)) / mean


def newton_polygon():
    """The stepped places joined: a polygon whose triangles from the centre S have equal areas."""
    places, _, _ = polygon()
    frame = Frame(150, 20, 300, 300, (-11.0, 11.0), (-11.0, 11.0))
    body = []
    shades = []
    for k, (a, b) in enumerate(zip(places[:6], places[1:7])):
        pts = f"{frame.x(0):.1f},{frame.y(0):.1f} {frame.x(a[0]):.1f},{frame.y(a[1]):.1f} {frame.x(b[0]):.1f},{frame.y(b[1]):.1f}"
        tint = SERIES[k % 2]
        shades.append(f'<polygon points="{pts}" style="fill:{tint};fill-opacity:0.14;stroke:none"/>')
    body.append("".join(shades))
    body.append(line(frame, list(places[:7]), "range", 1.8))
    body.append(dots(frame, list(places[:7]), "range", 3.2))
    for a, b in zip(places, places[1:]):  # the drift that a kick turned: the side carried on
        ex = 2 * b[0] - a[0], 2 * b[1] - a[1]
        body.append(segment(frame.x(b[0]), frame.y(b[1]), frame.x(ex[0]), frame.y(ex[1]), "ink-3", 0.8, "3 3"))
        break
    body.append(dots(frame, [(0.0, 0.0)], "ink", 4.0))
    body.append(text(frame.x(0) + 8, frame.y(0) + 4, "S", ink="ink", size=12))
    names = "ABCDEFG"
    for name, (x, y) in zip(names, places[:7]):
        r = math.hypot(x, y)
        body.append(text(frame.x(x * (1 + 1.1 / r)), frame.y(y * (1 + 1.1 / r)) + 4, name,
                         anchor="middle", ink="ink", size=12))  # fmt: skip
    a, b = places[0], places[1]
    body.append(text(frame.x(2 * b[0] - a[0]) + 4, frame.y(2 * b[1] - a[1]), "c", ink="ink-3", size=12))
    return svg(600, 340, "Newton's polygon: kicks toward S at each vertex, equal triangles from S", "".join(body))


# --- the energies -----------------------------------------------------------------------------


def shadow_figure():
    """H's departure and H̃'s over the first 10 s at 0.05 s, as shares of |H₀|, side by side."""
    rows = [r for r in run("verlet", STEP) if r[0] <= 10.0]
    left = Frame(70, 30, 230, 200, (0, 10), (-0.007, 0.001))
    right = Frame(390, 30, 230, 200, (0, 10), (-3e-5, 3e-5))
    body = [
        left.axes(ticks(0, 10, 2), [(-0.006, "−0.006"), (-0.004, "−0.004"), (-0.002, "−0.002"), (0.0, "0")],
                  "time, s", "(H − H₀)/|H₀|"),  # fmt: skip
        right.axes(ticks(0, 10, 2), [(-2e-5, "−2 × 10⁻⁵"), (0.0, "0"), (2e-5, "2 × 10⁻⁵")],
                   "time, s", "(H̃ − H̃₀)/|H₀|"),  # fmt: skip
        clipped(left, "intd-h", line(left, [(r[0], r[1]) for r in rows], "range", 1.6)),
        clipped(right, "intd-shadow", line(right, [(r[0], r[2]) for r in rows], GREEN, 1.6)),
    ]
    body.append(key(90, 270, [("range", "H, the pendulum's energy: a band of order h²"),
                              (GREEN, "H̃ = H + h² H₂, the step's own energy: of order h⁴")]))  # fmt: skip
    return svg(660, 320, "The pendulum's energy under Verlet, and the modified energy beside it", "".join(body))


def order_figure():
    """The largest departure over 100 s against the step, on logarithmic scales: H and H̃ under
    Verlet, H under Yoshida's composition, with slopes two and four."""
    frame = Frame(90, 20, 400, 260, (0.01, 0.12), (1e-9, 1e-1), xlog=True, ylog=True)
    body = [frame.axes([(0.0125, "0.0125"), (0.025, "0.025"), (0.05, "0.05"), (0.1, "0.1")], decades(-9, -1, 2),
                       "step h, s", "largest departure / |H₀|")]  # fmt: skip
    series = (
        ("range", [(h, worst("verlet", h)) for h in STEPS]),
        (GREEN, [(h, worst("verlet", h, which=2)) for h in STEPS]),
        (AMBER, [(h, worst("yoshida", h)) for h in STEPS]),
    )
    for ink, pts in series:
        body.append(line(frame, pts, ink, 1.6))
        body.append(dots(frame, pts, ink, 3.2))
    body.append(key(110, 320, [("range", "H under Verlet: slope two"),
                               (GREEN, "H̃ = H + h² H₂ under Verlet: slope four"),
                               (AMBER, "H under three Verlet steps of Yoshida's weights: slope four")]))  # fmt: skip
    return svg(560, 380, "The energy's departure against the step for three kept quantities", "".join(body))


def drift_figure():
    """H's departure over 100 s at 0.05 s with the step fixed and with the step set by the state."""
    fixed = run("verlet", STEP)
    moved = run("verlet", STEP, varying=True)
    frame = Frame(80, 20, 430, 230, (0, 100), (-0.02, 0.07))
    body = [frame.axes(ticks(0, 100, 20), [(-0.02, "−0.02"), (0.0, "0"), (0.02, "0.02"), (0.04, "0.04"), (0.06, "0.06")],
                       "time, s", "(H − H₀)/|H₀|")]  # fmt: skip
    body.append(clipped(frame, "intd-drift", line(frame, [(r[0], r[1]) for r in fixed[::4]], "range", 1.4)
                        + line(frame, [(r[0], r[1]) for r in moved[::4]], AMBER, 1.6)))  # fmt: skip
    body.append(key(100, 300, [("range", "Verlet at a fixed step of 0.05 s: a band"),
                               (AMBER, "Verlet at 0.05 s (1 + ½ cos q), set by the state: a drift")]))  # fmt: skip
    return svg(560, 350, "A step set by the state loses the band", "".join(body))


# --- numbers for the text ---------------------------------------------------------------------


def release_correction():
    """h² H₂ at the release, at 0.05 s, in J and as a share of |H₀|: the shadow's offset from H."""
    system, start, mass = pendulum()
    correction = bands.verlet_shadow(system, start, STEP, mass)[1]
    return correction, correction / abs(h0())


def linear_phase(span=SPAN):
    """How far ahead of the true oscillator, in radians, the step's oscillator runs after `span`
    seconds at 0.05 s: (ω̃ − ω) t."""
    _, tilde, _, _ = linear_shadow()
    return (tilde - ground_omega()) * span


def yoshida_weights():
    return W1, W0


def varying_mid(h=STEP, at=SPAN / 2):
    """(H − H₀)/|H₀| at the last step at or before the time `at`, the step set by the state."""
    return [r for r in run("verlet", h, varying=True) if r[0] <= at + 1e-9][-1][1]


def rk4_area_loss(h=STEP):
    """1 − det of one RK4 step's Jacobian from the release: the share of area it loses (A10.7)."""
    system, start, _ = pendulum()
    step = integrators.phase_step(system, "rk4", h)
    return 1.0 - integrators.area_ratio(integrators.step_jacobian(step, start))


def rk4_orders():
    """Halving RK4's step from 0.05 s: the factor on the area lost in one step, and on the
    energy's departure at the end of 100 s."""
    return (rk4_area_loss(STEP) / rk4_area_loss(STEP / 2),
            run("rk4", STEP)[-1][1] / run("rk4", STEP / 2)[-1][1])  # fmt: skip


def yoshida6_weights():
    """The weights v₁, v₀ that compose three fourth-order steps into one of order six:
    2v₁ + v₀ = 1 and 2v₁⁵ + v₀⁵ = 0."""
    root = 2.0 ** 0.2
    return 1.0 / (2.0 - root), -root / (2.0 - root)


def radian_time(h):
    """The time, s, in which the linear oscillator at the pendulum's ω, stepped by Verlet at h,
    gains one radian of phase on the true one: 1/(ω̃ − ω)."""
    omega = ground_omega()
    return 1.0 / (2.0 / h * math.asin(omega * h / 2.0) - omega)
