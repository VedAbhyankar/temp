"""Tier 10 - Poincare's sections and the action of a path.

A small triangle of double-pendulum states on the section theta_1 = 0, crossed upward, at
the energy of a release from 60 and 60 degrees, is carried round once: its area in (theta_2,
p_2) is kept, as Liouville's theorem on the energy surface promises the section map. The
action of a ball thrown up for 1 s rises by m pi^2 eps^2 / (4 tau) when its path is
wiggled; a pendulum's falls when the wiggle lasts past half a period.

Derivations: docs/tier_notes/tier10.md, "Poincare's sections" and "The action of a path".
"""

import math

from engine.tier10_analytical import catalog, integrators
from engine.tier10_analytical.action import action, wiggled
from engine.tier10_analytical.coordinates import State
from engine.tier10_analytical.section import PoincareSection, on_energy, triangle_area

from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS  # the engine's figures (items 107, P6)

GM, R = EARTH_GM.value, EARTH_RADIUS.value


def _first_return(system, section, start, dt):
    state = start
    while True:
        after = integrators.rk4(system, state, dt)
        hit = section.crossing(system, state, after)
        if hit is not None:
            return hit
        state = after


def test_a_triangle_of_section_points_keeps_its_area_after_one_return_within_its_estimate():
    """The section map is linear to first order in the triangle's size s, so the area ratio
    minus one is c1 s + c2 s^2 + ...: run at s, s/2 and s/4 and extrapolated twice (Richardson,
    A10.10), it is zero within the difference of the two extrapolations. RK4 at 1 ms moves the
    ratio by under 1e-7 (the run at 2 ms differs from it by 1e-6); each crossing lies within
    its window, under 1e-11 s here (A10.14)."""
    system = catalog.double_pendulum()
    energy = float(system.energy_function([math.pi / 3, math.pi / 3], [0.0, 0.0], 0.0))
    section = PoincareSection(0, 0.0, upward=True)
    ratios = []
    for size in (1e-3, 5e-4, 2.5e-4):
        starts = [
            on_energy(system, [0.0, 0.3 + dq], [0.0, dv], 0, energy)
            for dq, dv in ((0.0, 0.0), (size, 0.0), (0.0, size))
        ]
        before = [(s.q[1], float(system.momenta(s.q, s.q_dot, 0.0)[1])) for s in starts]
        hits = [_first_return(system, section, s, 1e-3) for s in starts]
        assert all(hit.window < 1e-10 for hit in hits)
        assert all(abs(hit.q[0]) < 1e-12 and hit.q_dot[0] > 0 for hit in hits)
        after = [(hit.q[1], hit.p[1]) for hit in hits]
        ratios.append(triangle_area(after) / triangle_area(before) - 1.0)
    assert ratios[0] < -3e-4  # the curvature of the map at s = 1e-3 is seen
    first = [2.0 * b - a for a, b in zip(ratios, ratios[1:])]
    second = (4.0 * first[1] - first[0]) / 3.0
    estimate = abs(first[1] - second)
    assert abs(second) <= estimate < 1e-5


def test_the_crossing_window_is_the_cubics_distance_from_the_quintics_root():
    """A pendulum from 30 degrees crosses theta = 0 at its quarter period. With 50 ms steps
    the crossing is placed on the step's quintic; the same step, redone from its start in a
    hundred steps of 0.5 ms, places it on a run whose own error is 1e-8 of the coarse one's
    interpolant error: the coarse crossing lies within its window of it (A10.14)."""
    system = catalog.pendulum()
    section = PoincareSection(0, 0.0, upward=False)
    dt, state, hit = 0.05, State([math.pi / 6], [0.0], 0.0), None
    while hit is None:
        before, state = state, integrators.rk4(system, state, dt)
        hit = section.crossing(system, before, state)
    fine, refined = before, None
    while refined is None:
        prior, fine = fine, integrators.rk4(system, fine, dt / 100)
        refined = section.crossing(system, prior, fine)
    assert 0.0 < hit.window < 1e-6
    assert abs(hit.t - refined.t) <= hit.window


def test_a_wiggled_throw_raises_the_action_by_m_pi_squared_eps_squared_over_four_tau():
    """1 kg thrown up at 4.9 m/s for 1 s, wiggled by 10 cm: 0.0246740 J s more. The planet's
    pull weakens with height, U'' = -2 G M m / r^3, which adds -U'' eps^2 tau / 4 = 7.7e-9 J s;
    the rest, of order U''' eps^3, is below 1e-12. Simpson's estimate bounds the remainder."""
    system, n, tau = catalog.thrown_ball(), 200, 1.0
    h = tau / n
    state, nodes = State([0.0], [4.9], 0.0), [State([0.0], [4.9], 0.0)]
    for _ in range(n):
        for _ in range(4):
            state = integrators.rk4(system, state, h / 4)
        nodes.append(state)
    times = [k * h for k in range(n + 1)]

    def path(t):
        node = nodes[round(t / h)]
        return node.q, node.q_dot

    s0, e0 = action(system, times, path)
    s1, e1 = action(system, times, wiggled(path, 0, 0.1, 0.0, tau))
    expected = math.pi**2 * 0.01 / (4.0 * tau) + (GM / R**3) * 0.01 * tau / 2.0
    assert abs((s1 - s0) - expected) <= e0 + e1 + 1e-12
    assert abs((s1 - s0) - 0.024674) < 1e-6


def test_a_pendulums_action_falls_once_the_wiggle_lasts_past_half_a_period():
    """At rest at the bottom, a 1 m pendulum wiggled by 0.01 rad: S changes by (m l^2 eps^2 tau
    / 4)(pi^2 / tau^2 - omega^2) + m g l eps^4 tau / 64, the last from the cosine's quartic
    term. In the planet's pull, U = -G M m / r with r^2 = l^2 + R^2 - 2 R l cos theta, so
    m l^2 omega^2 = U''(0) = G M m R l / (R - l)^3: the pull's slant across the swing adds
    l / R to omega^2, 1.9e-11 J s here. Half a period is pi / omega = 1.0025 s: over 0.5 s S
    rises (a minimum), over 1.5 s it falls (a saddle). Neglected: eps^6 terms, below 1e-13
    J s, and the quartic's own l / R share, below 1e-15 J s."""
    system = catalog.pendulum()
    g = GM * R / (R - 1.0) ** 3  # omega^2 for l = 1 m, the bob 1 m below the pivot
    for tau, sign in ((0.5, 1.0), (1.5, -1.0)):
        times = [k * tau / 200 for k in range(201)]

        def rest(t):
            return [0.0], [0.0]

        s0, e0 = action(system, times, rest)
        s1, e1 = action(system, times, wiggled(rest, 0, 0.01, 0.0, tau))
        expected = 1e-4 * tau / 4.0 * (math.pi**2 / tau**2 - g) + g * 1e-8 * tau / 64.0
        assert abs((s1 - s0) - expected) <= e0 + e1 + 1e-12
        assert (s1 - s0) * sign > 0.0
