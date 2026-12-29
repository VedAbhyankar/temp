"""Chapter 13's figures, "Oscillators": the swing of a spring and mass with its two energies,
three dashpots against one spring, the steady swing of a driven oscillator against its drive,
growth by resonance against growth by a damping below zero (the Millennium Bridge's crowds and
the Tacoma Narrows twist), three integrators' energy on one oscillator, and the period of a
pendulum against its amplitude beside Gauss's table of 1799.

Each function returns one SVG element as text, for {{svg:ch13.NAME}}. Every motion drawn is
the engine's closed form (physics/oscillation/closed_form.py), every step its integrator
on a line (linear.scheme), every period its arithmetic-geometric mean (elliptic.py), each
worked as the book is built. Gauss's figures are his table as printed (Werke III, 1876, 403).
"""

import math

from book_figures.ch0_marks import Frame, SERIES, dots, key, line, segment, svg, text, ticks, title
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from physics.oscillation import closed_form, linear
from mathematics.core.units_oscillation import PER_SECOND

OMEGA = decimal("10", PER_SECOND)  # 1 kg on 100 N/m
START = decimal("-0.1", METRE)  # pulled 0.1 m below the balance
REST = Quantity(0.0, METRE_PER_SECOND)

# Gauss's table, "Media arithmetico-geometrica inter unitatem et sinus singulorum semigraduum"
# (Werke III, 1876, 403): M(1, sin phi) as printed, for the amplitudes theta_0 = 180 - 2 phi.
GAUSS = ((80.0, 0.8791266), (30.0, 0.9828890), (90.0, 0.8472131), (45.0, 0.9615631))


def _seconds(t):
    return Quantity(t, SECOND)


def swing_and_energy():
    """Left: x(t) of 1 kg on 100 N/m let go 0.1 m from its balance, over two periods.
    Right: its kinetic and potential energies, which trade and keep their sum, 0.5 J."""
    period = 2.0 * math.pi / 10.0
    times = [period * 2.0 * k / 240 for k in range(241)]
    states = [closed_form.harmonic(START, REST, OMEGA, _seconds(t)) for t in times]
    xs = [(t, s[0].value) for t, s in zip(times, states)]
    kinetic = [(t, 0.5 * s[1].value ** 2) for t, s in zip(times, states)]
    potential = [(t, 0.5 * 100.0 * s[0].value ** 2) for t, s in zip(times, states)]
    left = Frame(62, 46, 250, 190, (0, 2 * period), (-0.12, 0.12))
    body = [title(20, 16, "displacement from the balance")]
    body.append(left.axes(ticks(0, 1.25, 0.25, digits=2), ticks(-0.1, 0.1, 0.05, digits=2), "t, s", "x, m"))
    body.append(line(left, xs, "truth", 2.2))
    body.append(segment(left.x(period), left.y(-0.12), left.x(period), left.y(0.12), "ink-3", 1.0, "3 3"))
    body.append(text(left.x(period) + 4, left.y(0.105), f"T = {period:.5f} s", "start", "ink-2", 10))
    right = Frame(400, 46, 220, 190, (0, 2 * period), (0, 0.55))
    body.append(title(360, 16, "kinetic and potential energy"))
    body.append(right.axes(ticks(0, 1.25, 0.25, digits=2), ticks(0, 0.5, 0.1, digits=1), "t, s", "J"))
    body.append(line(right, kinetic, SERIES[0], 2.0))
    body.append(line(right, potential, SERIES[1], 2.0, "6 3"))
    body.append(line(right, [(t, 0.5) for t in (0, 2 * period)], "ink-2", 1.2))
    body.append(key(right.left + 6, right.top + right.height + 46, [
        (SERIES[0], "½ m v²"), (SERIES[1], "½ k x²", "dash"), ("ink-2", "their sum, 0.5 J")], size=10))  # fmt: skip
    return svg(640, 330, "a spring and mass swinging, and its two energies", "".join(body))


DAMPINGS = (("γ = 2 /s, under", "2", SERIES[0]), ("γ = 10 /s, critical", "10", SERIES[1]),
            ("γ = 25 /s, over", "25", SERIES[2]))  # fmt: skip


def damped_three_ways():
    """x(t) for one spring and mass, ω₀ = 10 rad/s, with dashpots of 4, 20 and 50 kg/s, and the
    under-damped swing's envelope ±0.1 e^(−2t) m."""
    times = [1.5 * k / 300 for k in range(301)]
    frame = Frame(62, 40, 540, 220, (0, 1.5), (-0.105, 0.105))
    body = [frame.axes(ticks(0, 1.5, 0.25, digits=2), ticks(-0.1, 0.1, 0.05, digits=2), "t, s", "x, m")]
    body.append(line(frame, [(0, 0), (1.5, 0)], "ink-3", 1.0))
    for _, gamma, ink in DAMPINGS:
        g = decimal(gamma, PER_SECOND)
        path = [(t, closed_form.damped(START, REST, OMEGA, g, _seconds(t))[0].value) for t in times]
        body.append(line(frame, path, ink, 2.0))
    for sign in (1.0, -1.0):
        body.append(line(frame, [(t, sign * 0.1 * math.exp(-2.0 * t)) for t in times], SERIES[0], 1.0, "4 3"))
    body.append(key(frame.left + 300, frame.top + 150, [(ink, words) for words, _, ink in DAMPINGS], size=10))
    return svg(640, 310, "one spring and mass under three dashpots", "".join(body))


def driven_response():
    """The steady swing's amplitude, over the static stretch F₀/k, against Ω/ω₀ for four
    damping ratios, from the engine's (P, Q) of the steady motion."""
    ratios = [0.02 + 2.48 * k / 400 for k in range(401)]
    frame = Frame(66, 40, 520, 230, (0, 2.5), (0, 10.5))
    body = [frame.axes(ticks(0, 2.5, 0.5, digits=1), ticks(0, 10, 2), "Ω / ω₀", "amplitude ÷ (F₀/k)")]
    force = Quantity(100.0, METRE / (SECOND * SECOND))  # f = omega_0^2 x 1 m: F_0/k = 1 m
    entries = []
    for zeta, ink in ((0.05, SERIES[0]), (0.1, SERIES[1]), (0.25, SERIES[2]), (0.5, SERIES[3])):
        gamma = Quantity(zeta * 10.0, PER_SECOND)
        path = []
        for r in ratios:
            p, q = closed_form.driven_response(force, Quantity(10.0 * r, PER_SECOND), OMEGA, gamma)
            path.append((r, math.hypot(p.value, q.value) / 1.0))
        body.append(line(frame, [(r, min(a, 10.4)) for r, a in path], ink, 2.0))
        entries.append((ink, f"ζ = {zeta:g}: peak {max(a for _, a in path):.2f}"))
    body.append(key(frame.left + 330, frame.top + 40, entries, size=10))
    return svg(640, 320, "the steady swing of a driven oscillator against the drive's frequency", "".join(body))


def two_growths():
    """Left: one mode, ω₀ = 10 rad/s, driven at its own frequency with no damping (growth in
    a line, 0.05 m a second) beside the same mode with a damping below zero, γ = −0.5 /s
    (growth by a factor e every 2 s). Right: the Millennium Bridge model's 0.77 Hz mode, M =
    500,000 kg, 1 % damping, with 120 and 200 walkers of −300 N s/m each, from 10 mm."""
    times = [4.0 * k / 400 for k in range(401)]
    left = Frame(56, 46, 240, 200, (0, 4), (-0.32, 0.32))
    body = [title(20, 16, "a drive in step, and a damping below zero")]
    body.append(left.axes(ticks(0, 4, 1), ticks(-0.3, 0.3, 0.1, digits=1), "t, s", "x, m"))
    accel = Quantity(1.0, METRE / (SECOND * SECOND))
    small = decimal("0.01", METRE)
    zero = Quantity(0.0, PER_SECOND)
    forced = [(t, closed_form.driven(Quantity(0.0, METRE), REST, OMEGA, zero, accel, OMEGA,
                                     Quantity(0.0, DIMENSIONLESS), _seconds(t))[0].value) for t in times]  # fmt: skip
    fed = [(t, closed_form.damped(small, REST, OMEGA, Quantity(-0.5, PER_SECOND), _seconds(t))[0].value) for t in times]
    body.append(line(left, forced, SERIES[0], 1.4))
    body.append(line(left, fed, SERIES[1], 1.4))
    body.append(key(left.left + 4, left.top + left.height + 46, [
        (SERIES[0], "drive at ω₀: x = (F₀/2mω₀) t sin ω₀t"), (SERIES[1], "γ = −0.5 /s: e^(0.5t)")], size=10))  # fmt: skip
    omega = math.sqrt(11703400.0 / 500000.0)
    right = Frame(400, 46, 220, 200, (0, 60), (-0.03, 0.03))
    body.append(title(360, 16, "the bridge model, 60 s"))
    body.append(right.axes(ticks(0, 60, 20), ticks(-0.03, 0.03, 0.01, digits=2), "t, s", "sway, m"))
    w0 = Quantity(omega, PER_SECOND)
    spans = [60.0 * k / 900 for k in range(901)]
    for crowd, ink in ((120, SERIES[2]), (200, SERIES[3])):
        gamma = Quantity((48381.0 - 300.0 * crowd) / (2.0 * 500000.0), PER_SECOND)
        path = [(t, closed_form.damped(small, REST, w0, gamma, _seconds(t))[0].value) for t in spans]
        body.append(line(right, path, ink, 0.9))
    body.append(key(right.left + 4, right.top + right.height + 46, [
        (SERIES[2], "120 walkers"), (SERIES[3], "200 walkers")], size=10))  # fmt: skip
    return svg(640, 340, "growth in a line by resonance, and growth by a factor by a damping below zero", "".join(body))


def energy_band():
    """The energy of 1 kg on 100 N/m over 20 periods at ω dt = 0.2, stepped by forward Euler,
    symplectic Euler and velocity Verlet (linear.scheme, the engine's step on a line), as a
    share of its true 0.5 J."""
    h, steps = Quantity(0.02, SECOND), 628
    stiffness = Quantity(100.0, PER_SECOND * PER_SECOND)
    accelerate = lambda u, w, t: -(stiffness * u)  # noqa: E731
    frame = Frame(66, 40, 520, 230, (0, steps * 0.02), (0.9, 1.5))
    body = [frame.axes(ticks(0, 12, 2), ticks(0.9, 1.5, 0.1, digits=1), "t, s", "E ÷ 0.5 J")]
    entries = []
    for method, ink in (("explicit euler", SERIES[3]), ("symplectic euler", SERIES[0]),
                        ("velocity verlet", SERIES[1])):  # fmt: skip
        u, w = START, REST
        path = [(0.0, 1.0)]
        for n in range(steps):
            u, w = linear.scheme(method, accelerate, u, w, Quantity(n * 0.02, SECOND), h)
            path.append(((n + 1) * 0.02, (0.5 * w.value**2 + 50.0 * u.value**2) / 0.5))
        body.append(line(frame, [(t, min(e, 1.5)) for t, e in path], ink, 1.6))
        low, high = min(e for _, e in path), max(e for _, e in path)
        reach = f"{high:.4f}" if high < 2.0 else f"{high:.3g}".replace("e+10", " × 10¹⁰")
        entries.append((ink, f"{method}: {low:.4f} to {reach}"))
    body.append(key(frame.left + 10, frame.top + frame.height + 52, entries, size=10))
    return svg(640, 380, "three integrators' energy on one spring and mass", "".join(body))


def pendulum_period():
    """T/T₀ = 1/M(1, cos(θ₀/2)) against the amplitude θ₀, the engine's mean with its range,
    beside the series 1 + θ₀²/16 and Gauss's table, read as T/T₀ = 1/M(1, sin φ), φ = 90° − θ₀/2."""
    amplitudes = [k * 0.5 for k in range(1, 341)]
    exact = []
    for deg in amplitudes:
        ratio = closed_form.pendulum_period_ratio(Quantity(math.radians(deg), DIMENSIONLESS))
        exact.append((deg, ratio.value))
    frame = Frame(66, 40, 520, 230, (0, 170), (1.0, 2.6))
    body = [frame.axes(ticks(0, 160, 20), ticks(1.0, 2.6, 0.2, digits=1), "amplitude θ₀, degrees", "T / T₀")]
    body.append(line(frame, exact, "truth", 2.2))
    body.append(line(frame, [(d, 1.0 + math.radians(d) ** 2 / 16.0) for d in amplitudes], "ink-2", 1.4, "6 4"))
    body.append(dots(frame, [(theta, 1.0 / m) for theta, m in GAUSS], "range", 3.8))
    for theta, m in GAUSS[:2]:
        body.append(text(frame.x(theta) - 6, frame.y(1.0 / m) - 10, f"{theta:g}°: 1/{m}", "end", "range", 10))
    body.append(key(frame.left + 14, frame.top + 30, [
        ("truth", "1 / M(1, cos(θ₀/2)), exact"), ("ink-2", "1 + θ₀²/16", "dash"),
        ("range", "Gauss's table (1799), Werke III, 403", "dot")], size=10))  # fmt: skip
    return svg(640, 320, "a pendulum's period against its amplitude", "".join(body))


# --- The rewritten Chapter 13, "Vis viva and work" (2026-12-27): its figures are drawn in part2_energy.py from the
# runs of worlds/book/GRAVESANDE_CLAY, EQUAL_MOMENTUM_CLAY, TWO_WIRES_WORK and LEIBNIZ_POUND_AND_FOOT, reduced by
# part2_energy_runs.py.

from book_figures.part2_energy import (  # noqa: E402,F401
    clay_dents,
    clay_drop,
    fields,
    leibniz_bodies,
    two_measures,
    two_wires,
)
