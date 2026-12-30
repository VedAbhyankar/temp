"""Tier 5, re-opened - how far a World's run can be from the run its true inputs make.

A World under forces that depend on position makes one run from the middle of every
range. The run its true inputs make, stepped in exact arithmetic, is somewhere else,
and the World declares how far: the first order along each measured input wide
enough to seed (A5.23), the second order along each pair and a third-order remainder
(A5.24), and the rounding of both arithmetics (A5.25). Each bound is checked here
against runs worked in 50-digit decimal arithmetic, which stands in for exact
arithmetic: its own error, about 1e-48 of each number, is far below every bound.
"""

import decimal as decimals
import importlib.util
import itertools
import math
import random
from pathlib import Path

import pytest

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.geometry.vector import agrees as vectors_agree
from physics.dynamics.particle import Particle
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation import gravity, laws as integrators
from mathematics.analysis import sensitivity
from physics.gravitation.units import G
from simulation import world as world_module

MS = METRE_PER_SECOND
ORIGIN = Vector2(0.0 * METRE, 0.0 * METRE)
CENTRE_MASS = decimal("1e12", KILOGRAM)
SEMI_MAJOR = decimal("10", METRE)  # ellipse_world's orbits
DIGITS = decimals.Context(prec=50)


def exact(number):
    """A float as the decimal it is, every digit kept."""
    return decimals.Decimal(number)


def verlet_in_decimals(x, v, gm, h, steps):
    """Velocity Verlet about a mass at the origin, in 50 digits: the places and
    velocities after each step, as (x, y, vx, vy)."""
    with decimals.localcontext(DIGITS):

        def pull(p):
            r2 = p[0] * p[0] + p[1] * p[1]
            scale = -gm / (r2 * r2.sqrt())
            return [scale * p[0], scale * p[1]]

        found, a = [], pull(x)
        for _ in range(steps):
            x = [p + w * h + c * (h * h / 2) for p, w, c in zip(x, v, a)]
            a1 = pull(x)
            v = [w + (c + c1) * (h / 2) for w, c, c1 in zip(v, a, a1)]
            a = a1
            found.append(x + v)
        return found


def nominal(world):
    """The World's nominal run, its m numbers: places, then velocities."""
    xs, vs = world._main
    return [c.value for x in xs for c in x] + [c.value for v in vs for c in v]


def test_with_every_input_exact_the_declared_rest_holds_the_exact_arithmetic_run():
    # A5.25: G taken as the exact number 6.6743e-11, the start and the step exact
    # binary numbers: nothing is seeded, the first and second order are zero, and the
    # rest holds the rounding of the nominal run alone. It holds the 50-digit run at
    # every step of an orbit, and stays below a nanometre.
    constant = Quantity(6.6743e-11, G.dimension)

    def accelerations(masses, positions, given=None):
        return [gravity.acceleration(CENTRE_MASS, ORIGIN, x, constant) for x in positions]

    law = integrators.Law(accelerations, lambda masses, positions: None, uniform=False)
    moon = Particle(
        x=Vector2(decimal("10", METRE), 0.0 * METRE),
        v=Vector2(0.0 * MS, decimal("2.5", MS)),
        mass=decimal("1", KILOGRAM),
    )
    world = world_module.World([moon], law, "velocity verlet")
    h = decimal("0.125", SECOND)
    gm = exact(constant.value) * exact(CENTRE_MASS.value)
    truth = verlet_in_decimals([exact(10.0), exact(0.0)], [exact(0.0), exact(2.5)], gm,
                               exact(h.value), 200)  # fmt: skip
    worst = 0.0
    for state in truth:
        world.step(h)
        bound = world.sensitivity.declared()
        assert world.sensitivity.inputs == [] and max(world.sensitivity.first_order()) == 0.0
        for made, true, reach in zip(nominal(world), state, bound):
            assert abs(exact(made) - true) <= exact(reach)
        worst = max(worst, max(bound))
    assert 0.0 < worst < 1e-9


def circling(steps_per_orbit=200):
    """A 1 kg body circling 1e12 kg fixed at the origin, 10 m out, its speed and its
    step carrying G's range, as tests/test_tier5_gravitation.py's circle."""
    speed = gravity.circular_speed(CENTRE_MASS, decimal("10", METRE))
    moon = Particle(
        x=Vector2(decimal("10", METRE), 0.0 * METRE),
        v=Vector2(0.0 * MS, speed),
        mass=decimal("1", KILOGRAM),
    )
    law = integrators.fixed_masses([(CENTRE_MASS, ORIGIN)])
    world = world_module.World([moon], law, "velocity verlet")
    dt = gravity.period(CENTRE_MASS, decimal("10", METRE)) * (1.0 / steps_per_orbit)
    return world, speed, dt


def corner_runs(speed, dt, steps, signs=None):
    """{(sG, sv, sh): the 50-digit run from G, the speed and the step each at the
    middle plus its sign times its radius}."""
    runs = {}
    for sG, sv, sh in signs or itertools.product((-1, 1), repeat=3):
        gm = (exact(G.value) + sG * exact(G.radius)) * exact(CENTRE_MASS.value)
        v0 = exact(speed.value) + sv * exact(speed.radius)
        h = exact(dt.value) + sh * exact(dt.radius)
        runs[(sG, sv, sh)] = verlet_in_decimals([exact(10.0), exact(0.0)], [exact(0.0), v0],
                                                gm, h, steps)  # fmt: skip
    return runs


def test_the_first_and_second_order_hold_the_runs_from_every_corner_of_the_inputs_ranges():
    # A5.23, A5.24: G, the start's speed and the step each lie somewhere in their
    # ranges. The run from each of the eight corners, in 50 digits, lies within the
    # declared first order, second order and rest of the nominal run, at every step.
    world, speed, dt = circling()
    runs = corner_runs(speed, dt, 200)
    seeded = {made.kind for _, made in world.sensitivity.inputs}
    for k in range(200):
        world.step(dt)
        if k == 0:
            seeded = {made.kind for _, made in world.sensitivity.inputs}
        bound, made = world.sensitivity.declared(), nominal(world)
        for run in runs.values():
            for value, true, reach in zip(made, run[k], bound):
                assert abs(exact(value) - true) <= exact(reach)
    assert seeded == {"start", "parameter", "step"}  # the speed, G and the step


def test_the_second_order_column_is_the_runs_curvature_along_g():
    # A5.24: along G alone, the run is the nominal run plus u e + 1/2 w e^2 + r(e),
    # |e| <= 1. Half the sum of the runs at e = +1 and e = -1 is 1/2 w + (r+ + r-) / 2,
    # and half their difference u + (r+ - r-) / 2: the columns the World carries match
    # the runs to within the declared rest, and w is the curvature, to 1 %.
    world, speed, dt = circling()
    runs = corner_runs(speed, dt, 200, signs=[(1, 0, 0), (-1, 0, 0)])
    for _ in range(200):
        world.step(dt)
    carried = world.sensitivity
    u, w = carried.first[id(G)], carried.second[(id(G), id(G))]
    rest = carried.rest.hull()
    made = nominal(world)
    high, low = runs[(1, 0, 0)][-1], runs[(-1, 0, 0)][-1]
    for i in range(4):
        middle = exact(made[i])
        even = ((high[i] - middle) + (low[i] - middle)) / 2
        odd = ((high[i] - middle) - (low[i] - middle)) / 2
        assert abs(even - exact(w[i]) / 2) <= exact(rest[i])
        assert abs(odd - exact(u[i])) <= exact(rest[i])
    across = 1  # the place across the track, at the end of the orbit
    assert abs(float(even_of(runs, made, across)) - w[across] / 2) < 0.01 * abs(w[across] / 2)


def even_of(runs, made, i):
    middle = exact(made[i])
    high, low = runs[(1, 0, 0)][-1], runs[(-1, 0, 0)][-1]
    return ((high[i] - middle) + (low[i] - middle)) / 2


def test_a_range_narrower_than_two_to_the_minus_40_of_its_number_is_carried_in_the_rounding():
    # A5.23: G's range is 6.7e-5 of it, the Earth's G M's 6e-9: each is seeded. A
    # decimal's gap, 2^-53 of it at most, is carried in each step's rounding, so a
    # start of 2.58 m/s opens no column and its gap begins the rest.
    from physics.gravitation.units import EARTH_GM

    assert sensitivity.significant(G) and sensitivity.significant(EARTH_GM)
    assert not sensitivity.significant(decimal("2.58", MS))
    assert sensitivity.significant(Quantity(0.0, METRE, 1e-300))  # any range of a zero
    moon = Particle(
        x=Vector2(decimal("10", METRE), 0.0 * METRE),
        v=Vector2(0.0 * MS, decimal("2.58", MS)),
        mass=decimal("1", KILOGRAM),
    )
    world = world_module.World([moon], integrators.fixed_masses([(CENTRE_MASS, ORIGIN)]),
                              "velocity verlet")  # fmt: skip
    assert world.sensitivity.inputs == []
    assert world.sensitivity.rest.hull()[3] >= decimal("2.58", MS).radius > 0.0
    assert [id(n) for n in world.seeded(decimal("0.1", SECOND))] == [id(G)]


def test_where_the_pull_has_no_slope_in_the_box_the_remainder_is_counted_an_estimate():
    # A5.24: a start 10 m from the mass with a range of 11 m may be at the mass itself,
    # where the pull has no slope. The remainder there is estimated from the slopes at
    # the nominal places, and the World counts each step it estimated.
    moon = Particle(
        x=Vector2(Quantity(10.0, METRE, 11.0), 0.0 * METRE),
        v=Vector2(0.0 * MS, decimal("2.5", MS)),
        mass=decimal("1", KILOGRAM),
    )
    world = world_module.World([moon], integrators.fixed_masses([(CENTRE_MASS, ORIGIN)]),
                              "velocity verlet")  # fmt: skip
    assert world.sensitivity.estimated == 0
    for _ in range(3):
        world.step(decimal("0.125", SECOND))
    assert world.sensitivity.estimated == 3
    world, _, dt = circling()
    for _ in range(20):
        world.step(dt)
    assert world.sensitivity.estimated == 0  # the circle's box keeps clear of the mass


@pytest.mark.parametrize("method", sorted(integrators.METHODS))
def test_with_every_input_exact_the_estimate_alone_holds_the_circle_at_every_step(method):
    # A5.6: G taken as its middle, exact; the speed and the step exact floats. Nothing is
    # seeded, and the declared range is the truncation's estimate and the rounding. The
    # half-step comparison alone fell short: for Verlet at 100 steps an orbit it gave
    # 0.08253 m on y where the run is 0.08256 m from the circle, and for forward Euler 0
    # on y at the first step where the run is 4.1e-4 m from it. Richardson's table to
    # its second column, with that column as the margin, holds the circle at every step.
    constant = Quantity(G.value, G.dimension)

    def accelerations(masses, positions, given=None):
        return [gravity.acceleration(CENTRE_MASS, ORIGIN, x, constant) for x in positions]

    law = integrators.Law(accelerations, lambda masses, positions: None, uniform=False)
    gm = constant.value * CENTRE_MASS.value
    speed, period = math.sqrt(gm / 10.0), 2.0 * math.pi * math.sqrt(1000.0 / gm)
    for steps in (100, 200):
        moon = Particle(
            x=Vector2(decimal("10", METRE), 0.0 * METRE),
            v=Vector2(0.0 * MS, Quantity(speed, MS, math.ulp(speed))),
            mass=decimal("1", KILOGRAM),
        )
        world = world_module.World([moon], law, method)
        h = Quantity(period / steps, SECOND)
        for k in range(1, steps + 1):
            world.step(h)
            turned = math.sqrt(gm / 1000.0) * k * h.value
            circle = Vector2(Quantity(10.0 * math.cos(turned), METRE, 1e-12),
                             Quantity(10.0 * math.sin(turned), METRE, 1e-12))  # fmt: skip
            assert vectors_agree(moon.x, circle), (steps, k)
        assert world.sensitivity.inputs == []


def eccentric_anomaly(e, turned):
    """E with E - e sin E = `turned`, by Newton's method begun at pi on the mean anomaly
    reduced to one turn, which converges for every e < 1 (Danby, Fundamentals of Celestial
    Mechanics, 6.6)."""
    mean = math.fmod(turned, 2.0 * math.pi)
    anomaly = math.pi
    for _ in range(100):
        anomaly -= (anomaly - e * math.sin(anomaly) - mean) / (1.0 - e * math.cos(anomaly))
    return anomaly + (turned - mean)


def kepler_place(semi_major, eccentricity, turned):
    """The closed-form place on an ellipse about the origin, periapsis on +x, after the mean
    anomaly `turned`: Kepler's equation E - e sin E = M by Newton's method, then
    (a (cos E - e), a sqrt(1 - e^2) sin E), each with 1e-12 m for the float sines."""
    e, anomaly = eccentricity, eccentric_anomaly(eccentricity, turned)
    x = semi_major * (math.cos(anomaly) - e)
    y = semi_major * math.sqrt(1.0 - e * e) * math.sin(anomaly)
    return Vector2(Quantity(x, METRE, 1e-12), Quantity(y, METRE, 1e-12))


def steps_outside(method, eccentricity, steps, periods=1):
    """The steps at which the World's declared place misses the closed-form ellipse.

    A 1 kg body starts at periapsis, 10 (1 - e) m from 1e12 kg, at sqrt(G M (1 + e) / r),
    and is stepped `steps` times a period, each a period's share: the start's speed, the
    step and the period all carry G's range. For every G in it, the true body has turned
    a mean anomaly of 2 pi k / steps after k steps, so the closed form holds for each.
    """
    world, moon, dt = ellipse_world(method, eccentricity, steps)
    missed = []
    for k in range(1, periods * steps + 1):
        world.step(dt)
        truth = kepler_place(SEMI_MAJOR.value, eccentricity, 2.0 * math.pi * k / steps)
        if not vectors_agree(moon.x, truth):
            missed.append(k)
    return missed


@pytest.mark.parametrize("method", sorted(integrators.METHODS))
def test_every_integrators_declared_place_holds_the_circle_at_every_step(method):
    # A5.6: on the 10 m circle at 100 steps a period, forward Euler's first step leaves
    # y = v h for the full step and for two half steps alike, so their gap across the
    # track is zero while the true place is r (theta - sin theta) = 4.1e-4 m short of it.
    # The declared place holds the circle at every step, for each integrator.
    assert steps_outside(method, 0.0, 100) == []


@pytest.mark.parametrize("method", sorted(integrators.METHODS))
def test_every_integrators_declared_place_holds_the_ellipse_at_every_step(method):
    # A5.6: an ellipse of eccentricity 0.5, periapsis 5 m, at 400 steps a period.
    assert steps_outside(method, 0.5, 400) == []


def kepler_velocity(semi_major, eccentricity, turned):
    """The closed-form velocity on kepler_place's ellipse after the mean anomaly `turned`, G
    at its middle: sqrt(G M / a) / (1 - e cos E) (-sin E, sqrt(1 - e^2) cos E), each with
    1e-12 m/s for the float sines."""
    e, anomaly = eccentricity, eccentric_anomaly(eccentricity, turned)
    rate = math.sqrt(G.value * CENTRE_MASS.value / semi_major) / (1.0 - e * math.cos(anomaly))
    vx, vy = -rate * math.sin(anomaly), rate * math.sqrt(1.0 - e * e) * math.cos(anomaly)
    return Vector2(Quantity(vx, MS, 1e-12), Quantity(vy, MS, 1e-12))


def ellipse_world(method, eccentricity, steps):
    """(World, body, dt): steps_outside's body at periapsis of the ellipse of semi-major axis
    10 m about 1e12 kg, stepped by `method` at `steps` steps a period."""
    periapsis = SEMI_MAJOR * (1.0 - eccentricity)
    speed = gravity.circular_speed(CENTRE_MASS, periapsis) * math.sqrt(1.0 + eccentricity)
    moon = Particle(x=Vector2(periapsis, 0.0 * METRE), v=Vector2(0.0 * MS, speed),
                    mass=decimal("1", KILOGRAM))  # fmt: skip
    world = world_module.World([moon], integrators.fixed_masses([(CENTRE_MASS, ORIGIN)]), method)
    return world, moon, gravity.period(CENTRE_MASS, SEMI_MAJOR) * (1.0 / steps)


def miss_and_flag(method, eccentricity, steps, periods=1, to_flag=False):
    """(the first step whose declared place or velocity misses the closed-form ellipse, the
    step the World's estimate_left names), each None where it does not come within `periods`.

    The body and its start are steps_outside's. The run stops at the first miss, and with
    `to_flag` at the step the flag rises.
    """
    world, moon, dt = ellipse_world(method, eccentricity, steps)
    for k in range(1, periods * steps + 1):
        world.step(dt)
        turned = 2.0 * math.pi * k / steps
        place = kepler_place(SEMI_MAJOR.value, eccentricity, turned)
        velocity = kepler_velocity(SEMI_MAJOR.value, eccentricity, turned)
        if not (vectors_agree(moon.x, place) and vectors_agree(moon.v, velocity)):
            return k, world.estimate_left
        if to_flag and world.estimate_left is not None:
            return None, world.estimate_left
    return None, world.estimate_left


@pytest.mark.parametrize(
    "eccentricity, steps, periods, missed",
    [(0.0, 50, 9, 402), (0.8, 300, 2, 226), (0.8, 200, 1, 130), (0.9, 1000, 1, 698)],
    ids=["circle at 50 steps", "e 0.8 at 300 steps", "e 0.8 at 200 steps", "e 0.9 at 1000 steps"],
)
def test_the_flag_rises_on_forward_eulers_escapes_before_the_range_misses(
    eccentricity, steps, periods, missed
):
    # A5.6: forward Euler's run leaves the orbit and its declared range misses the truth:
    # the place at step 402 on the circle at 50 steps a period, the velocity at 226 on
    # e = 0.8 at 300 steps (the place at 296), at 130 on e = 0.8 at 200 (the place at 183)
    # and at 698 on e = 0.9 at 1000 (the place at 964). The third column's remainder passes
    # half the margin first: at steps 40, 189, 99 and 585, each on the velocity.
    found, left = miss_and_flag("explicit euler", eccentricity, steps, periods)
    assert found == missed
    assert left is not None and left < missed, (left, missed)


@pytest.mark.parametrize("method", sorted(integrators.METHODS))
def test_the_flag_stays_down_on_the_circle_where_the_range_holds(method):
    # A5.6: at 100 steps a period the range holds the circle's place and velocity through a
    # period, and the remainder stays under half the margin: forward Euler's largest share
    # is 0.30 on the place and 0.38 on the velocity, the others' under 0.08.
    assert miss_and_flag(method, 0.0, 100) == (None, None)


@pytest.mark.parametrize("method", ["symplectic euler", "velocity verlet"])
def test_the_flag_stays_down_on_the_ellipse_of_eccentricity_half_where_the_range_holds(method):
    # A5.6: at 400 steps a period the largest share is 0.028 under symplectic Euler and
    # 0.005 under Verlet.
    assert miss_and_flag(method, 0.5, 400) == (None, None)


@pytest.mark.parametrize(
    "eccentricity, steps, periods, rises",
    [(0.5, 400, 1, 372), (0.0, 200, 2, 389)],
    ids=["e 0.5 at 400 steps", "circle at 200 steps for two periods"],
)
def test_the_flag_rises_falsely_on_two_forward_euler_runs_whose_range_holds(
    eccentricity, steps, periods, rises
):
    # A5.6: the velocity's share passes half the margin (0.82 at its largest on e = 0.5 and
    # 0.53 on the circle) while the place's stays under it (0.45, 0.44), and the declared
    # place and velocity hold the closed form at every step. The flag says the premise
    # failed; these ranges hold by the width of their margins.
    assert miss_and_flag("explicit euler", eccentricity, steps, periods) == (None, rises)


def test_a_restart_trusts_the_estimate_again_and_a_uniform_field_needs_no_trust():
    # A5.6: the flag names the step it rose at and holds from then until the World starts
    # its estimate again; under a uniform field the truncation is proven and nothing is read.
    radius = decimal("10", METRE)
    moon = Particle(x=Vector2(radius, 0.0 * METRE),
                    v=Vector2(0.0 * MS, gravity.circular_speed(CENTRE_MASS, radius)),
                    mass=decimal("1", KILOGRAM))  # fmt: skip
    world = world_module.World([moon], integrators.fixed_masses([(CENTRE_MASS, ORIGIN)]),
                              "explicit euler")  # fmt: skip
    dt = gravity.period(CENTRE_MASS, radius) * (1.0 / 25)
    for _ in range(30):
        world.step(dt)
    risen = world.estimate_left
    assert risen is not None and world.worst_remainder_share > integrators.REMAINDER_SHARE
    world.step(dt)
    assert world.estimate_left == risen
    world.restart()
    assert world.estimate_left is None and world.steps == 0
    falling = Particle(x=Vector2(0.0 * METRE, 0.0 * METRE), v=Vector2(0.0 * MS, 0.0 * MS),
                       mass=decimal("1", KILOGRAM))  # fmt: skip
    field = Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    ground = world_module.World([falling], integrators.uniform_field(field), "explicit euler")
    for _ in range(10):
        ground.step(decimal("0.1", SECOND))
    assert ground.remainder_share is None and ground.estimate_left is None


def test_the_pull_rate_reads_the_frequency_and_the_crossing_rate_of_one_point_mass():
    # A5.32: under 1e12 kg, G M = 66.743 m^3/s^2. At 1 m, omega = sqrt(G M / r^3) = 8.170 /s
    # and |J|_F = sqrt(5) G M / r^3 in the plane, so sqrt(|J|_F / 2) = 1.0574 omega. A body
    # moving across the line at 4 m/s reads |J v| / |a| = |v| / r = 4 /s; along it, 2 |v| / r.
    at = [Vector2(1.0 * METRE, 0.0 * METRE)]
    law = integrators.fixed_masses([(CENTRE_MASS, ORIGIN)])
    omega = math.sqrt(G.value * CENTRE_MASS.value)
    one = [decimal("1", KILOGRAM)]
    across = integrators.pull_rate(law, one, at, [Vector2(0.0 * MS, 4.0 * MS)])
    along = integrators.pull_rate(law, one, at, [Vector2(-20.0 * MS, 0.0 * MS)])
    still = integrators.pull_rate(law, one, at, [Vector2(0.0 * MS, 0.0 * MS)])
    assert still == pytest.approx(1.25**0.25 * omega, rel=1e-6)
    assert across == pytest.approx(1.25**0.25 * omega, rel=1e-6)  # 4 /s is under the frequency
    assert along == pytest.approx(40.0, rel=1e-6)


def test_pulls_that_cancel_on_a_body_leave_its_turn_to_its_pairs():
    # A5.32: the Earth at rest between two 1000 kg probes 6371 km out on either side, one
    # leaving at 11 186 m/s, the other at 10 000 m/s (Escape speed). The probes' pulls on the
    # Earth cancel, so |(J v)_E| / |a_E| reads infinite. Each pair is read by its own crossing
    # rate, sqrt(u^2 + 3 u_r^2) / r = 2 |u| / r on a radial pair, 2 x 11 186 / 6.371e6 =
    # 3.51e-3 /s, and the Earth's own term by the sizes of its pulls' parts, which do not cancel.
    earth, probe = decimal("5.972e24", KILOGRAM), decimal("1000", KILOGRAM)
    r = 6.371e6
    places = [ORIGIN, Vector2(0.0 * METRE, Quantity(r, METRE)),
              Vector2(0.0 * METRE, Quantity(-r, METRE))]  # fmt: skip
    speeds = [Vector2(0.0 * MS, 0.0 * MS), Vector2(0.0 * MS, Quantity(11185.978, MS)),
              Vector2(0.0 * MS, Quantity(-10000.0, MS))]  # fmt: skip
    law = integrators.mutual_gravitation()
    kappa = integrators.pull_rate(law, [earth, probe, probe], places, speeds)
    assert kappa == pytest.approx(2.0 * 11185.978 / r, rel=1e-9)
    pair = integrators.pair_pull([[1.0, 0.0], [0.0, -2.0]], [0.0, -2.0])
    assert pair == pytest.approx([0.0, 2.0])  # a_ij = -lambda_perp d, lambda_perp = 1


@pytest.mark.parametrize(
    "method, eccentricity, steps, missed",
    [
        ("velocity verlet", 0.95, 200, 196),
        ("velocity verlet", 0.9, 50, 49),
        ("explicit euler", 0.95, 100, 1),
    ],
    ids=["Verlet e 0.95 at 200 steps", "Verlet e 0.9 at 50 steps", "Euler e 0.95 at 100 steps"],
)
def test_the_turn_flags_the_close_passes_the_remainder_does_not_see(
    method, eccentricity, steps, missed
):
    # A5.32: the first step starts at periapsis and turns the body h kappa = 3.92, 5.48 and
    # 7.85 rad: 2.9, 4.0 and 5.8 times the radius within which the motion's series in powers
    # of h converges. All four runs pass the centre together, the remainder's share stays at
    # 0.34 and 0.38 under Verlet, and the range misses at steps 196, 49 and 1. The turn
    # passes its limit of 0.379 at the first step.
    world_missed, left = miss_and_flag(method, eccentricity, steps)
    assert world_missed == missed
    assert left == 1


def test_each_step_whose_turn_passes_the_limit_carries_its_own_flag():
    # A5.32: Verlet on the ellipse of eccentricity 0.95 at 200 steps a period. Each step's
    # flag reads its own turn against TURN_LIMIT, strictly, and its orbit against the proof's;
    # the World's record keeps the first, step 1, and counts every step flagged. The first step
    # throws the run out past the centre at 16 m/s: its turns read 3.92, 2.18, 1.03, 0.67, 0.50
    # and 0.40 at steps 1 to 6 and 0.33 at step 7, the crossing rate |v| / r falling as it
    # leaves. From step 2 its orbit is a hyperbola (1/a = -6.58 /m), proven at every place, so
    # the six steps are the ones flagged. On the circle at 200 steps no step is.
    world, _, dt = ellipse_world("velocity verlet", 0.95, 200)
    passed, turns = [], []
    for _ in range(200):
        world.step(dt)
        assert world.turn_passed == (
            world.turn >= integrators.TURN_LIMIT or world.unproven is not None
        )
        passed.append(world.turn_passed)
        turns.append(world.turn)
    assert passed[0] and world.estimate_left == 1 and world.left_by == "turn"
    assert [t >= integrators.TURN_LIMIT for t in turns[:7]] == [True] * 6 + [False]
    assert world.unproven is None and world.steps_past_turn == sum(passed) == 6
    circle, _, dt = ellipse_world("velocity verlet", 0.0, 200)
    for _ in range(200):
        circle.step(dt)
        assert not circle.turn_passed
    assert circle.steps_past_turn == 0 and circle.estimate_left is None


@pytest.mark.slow
@pytest.mark.parametrize("method", sorted(integrators.METHODS))
@pytest.mark.parametrize("eccentricity", [0.0, 0.25, 0.5, 0.7, 0.8, 0.9, 0.95])
def test_the_flag_rises_at_or_before_every_miss_on_the_ellipses(method, eccentricity):
    # A5.6, A5.32: for each integrator, at 25 to 2000 steps a period over one period, no
    # declared place or velocity misses the closed form before the flag rises. The World
    # lowers its flag only on a restart, so a flag at or before the first miss is up at
    # every later one: every miss is flagged. The 147 runs: docs/notes/tier_notes/tier5.md, "The
    # step's turn" (tools/bench/trust_sweep.py prints them).
    for steps in (25, 50, 100, 200, 400, 1000, 2000):
        missed, left = miss_and_flag(method, eccentricity, steps, to_flag=True)
        if missed is not None:
            assert left is not None and left <= missed, (steps, missed, left)


def turn_radius_tool():
    """tools/figures_cli/turn_radius.py, loaded by its path: tools/ is not a package."""
    path = Path(__file__).resolve().parent.parent / "tools" / "figures_cli" / "turn_radius.py"
    spec = importlib.util.spec_from_file_location("turn_radius", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_turn_bound_is_proven_on_every_served_ellipse_and_the_limit_sits_under_half_of_it():
    # A5.32: tools/figures_cli/turn_radius.py covers e in [0, 1] and E in [0, pi], less the corner
    # e > 1 - 1e-8, E < 0.001, with boxes worked in outward-rounded interval arithmetic: every
    # box clears kappa rho >= 0.7591, 70 795 of them. TURN_LIMIT = 0.379 sits 0.00055 under half
    # of it, 0.37955; the corner the World flags holds the one the proof leaves out. 0.7592
    # cannot be proven: kappa rho falls to 0.75913 as e -> 1 at E = 2.419.
    tool = turn_radius_tool()
    boxes, _, least = tool.prove()
    assert boxes == tool.RUN_RECORD["boxes"] == 70795 and least >= tool.BOUND == 0.7591
    assert integrators.TURN_LIMIT < tool.BOUND / 2.0
    assert integrators.UNPROVEN_ECCENTRICITY <= tool.E_MAX
    assert integrators.UNPROVEN_ANOMALY >= tool.E_CUT
    with pytest.raises(ArithmeticError):
        tool.prove(bound=0.7592)


def test_the_box_bound_lies_under_every_place_of_its_box():
    # A5.32: on 2000 boxes drawn at random, of widths 1e-5 to 0.1 in e and 1e-3 to 1 in E,
    # each box's bound is under kappa rho read in floats at its corners and 50 places inside.
    tool, draw = turn_radius_tool(), random.Random(5)
    for _ in range(2000):
        e1 = draw.random()
        e2 = min(1.0, e1 + draw.choice([0.1, 1e-2, 1e-3, 1e-5]) * draw.random())
        a1 = draw.uniform(0.001, math.pi)
        a2 = min(math.pi, a1 + draw.choice([1.0, 0.1, 1e-3]) * draw.random())
        places = [(draw.uniform(e1, e2), draw.uniform(a1, a2)) for _ in range(50)]
        places += [(e, a) for e in (e1, e2) for a in (a1, a2)]
        assert tool.box_low(e1, e2, a1, a2) <= min(kappa_rho(e, a) for e, a in places)


def kappa_rho(e, anomaly):
    """kappa rho in floats at eccentric anomaly `anomaly` of the ellipse e (tools/turn_radius)."""
    s = math.inf if e == 0.0 else math.acosh(1.0 / e) - math.sqrt(1.0 - e * e)
    r = 1.0 - e * math.cos(anomaly)
    rate = e * math.sin(anomaly) / r
    kappa = max(r**-1.5, math.sqrt(max(0.0, 2.0 / r - 1.0 + 3.0 * rate * rate)) / r)
    return kappa * math.hypot(anomaly - e * math.sin(anomaly), s)


def test_the_turn_bound_is_proven_on_every_hyperbola():
    # A5.32: tools/figures_cli/turn_radius.py, prove_hyperbolas: e in [1, 12], F in [0, 4] by 479 boxes in
    # outward-rounded interval arithmetic, less the corner e < 1.1, F < 0.5; the corner lemma
    # gives 0.7830, the tail lemma (F >= 4, every e >= 1) 1.7048, the large-e lemma (e >= 12,
    # every F) 0.7858. Every hyperbola, radial escapes (e = 1) included, clears 0.7591.
    tool = turn_radius_tool()
    boxes, _, least, corner, tail, large = tool.prove_hyperbolas()
    assert boxes == tool.HYPERBOLA_RECORD["boxes"] == 479 and least >= tool.BOUND
    assert min(corner, tail, large) >= tool.BOUND
    assert corner == pytest.approx(tool.HYPERBOLA_RECORD["corner"], abs=1e-4)


def hyperbola_kappa_rho(e, anomaly):
    """kappa rho in floats at hyperbolic anomaly `anomaly` of the hyperbola e (|a| = G M = 1)."""
    r = e * math.cosh(anomaly) - 1.0
    rate = e * math.sinh(anomaly) / r
    kappa = max(r**-1.5, math.sqrt(2.0 / r + 1.0 + 3.0 * rate * rate) / r)
    c = math.sqrt(e * e - 1.0) - math.acos(1.0 / e)
    return kappa * math.hypot(e * math.sinh(anomaly) - anomaly, c)


def test_the_hyperbola_box_and_corner_bounds_lie_under_every_place_they_cover():
    # A5.32: on 2000 boxes drawn at random in e in [1.0001, 12], F in [0, 4], each box's bound is
    # under kappa rho read in floats at its corners and 20 places inside; the corner lemma's
    # bound is under kappa rho at 2000 places of e in [1.0001, 1.1], F in [0, 0.5]. (Below
    # e = 1.0001 arccos(1 / e) loses the digits c needs in floats; the proof's c is bounded.)
    tool, draw = turn_radius_tool(), random.Random(7)
    for _ in range(2000):
        e1 = draw.uniform(1.0001, 12.0)
        e2 = min(12.0, e1 + draw.choice([1.0, 0.1, 1e-3]) * draw.random())
        f1 = draw.uniform(0.0, 4.0)
        f2 = min(4.0, f1 + draw.choice([1.0, 0.1, 1e-3]) * draw.random())
        places = [(draw.uniform(e1, e2), draw.uniform(f1, f2)) for _ in range(20)]
        places += [(e, f) for e in (e1, e2) for f in (f1, f2)]
        low = tool.hyperbola_box_low(e1, e2, f1, f2)
        assert low <= min(hyperbola_kappa_rho(e, f) for e, f in places)
    corner = tool.corner_low()
    for _ in range(2000):
        e, f = draw.uniform(1.0001, 1.1), draw.uniform(0.0, 0.5)
        assert corner <= hyperbola_kappa_rho(e, f)


def series_radius(e, anomaly, terms=240):
    """The root test's radius |f_k|^(-1/k), least and largest over the nonzero terms among the
    last 20 (at periapsis F(M) is odd), of the hyperbolic anomaly F(M) about M(anomaly) on the
    hyperbola e: F' = 1 / (e cosh F - 1)."""
    f, cosh, sinh = [anomaly], [math.cosh(anomaly)], [math.sinh(anomaly)]
    for k in range(terms):
        total = (1.0 if k == 0 else 0.0) - sum(
            (k - j + 1) * f[k - j + 1] * e * cosh[j] for j in range(1, k + 1)
        )
        f.append(total / ((k + 1) * (e * cosh[0] - 1.0)))
        slope = [(m + 1) * f[m + 1] for m in range(k + 1)]
        cosh.append(sum(sinh[j] * slope[k - j] for j in range(k + 1)) / (k + 1))
        sinh.append(sum(cosh[j] * slope[k - j] for j in range(k + 1)) / (k + 1))
    found = [abs(f[k]) ** (-1.0 / k) for k in range(terms - 20, terms + 1) if f[k] != 0.0]
    return min(found), max(found)


def test_only_the_nearest_collision_pair_lies_on_the_hyperbola_s_branch():
    # A5.32: at periapsis of the hyperbola e = 10, the collision values are i(+-c - 2 pi k),
    # c = sqrt(99) - arccos(0.1) = 8.479; k = 1 gives i(c - 2 pi), 2.196 from the real axis.
    # The series of F(M) converges out to 8.48: the root test reads 8.79 to 8.81 at terms 220
    # to 240, 3.5 % above, as the factor k^(-3/2) of a square-root branch point predicts
    # (8.479 x 240^(3 / 480) = 8.77). So the k = 1 value lies on another branch.
    c = math.sqrt(99.0) - math.acos(0.1)
    low, high = series_radius(10.0, 0.0)
    assert c == pytest.approx(8.4792, abs=1e-4) and abs(c - 2.0 * math.pi) < 2.2
    assert c < low < high < 1.05 * c


def test_a_step_is_flagged_at_the_limit_itself():
    # A5.32: the check is strict. A World whose limit is set to the turn its first step takes,
    # on the ellipse of eccentricity 0.5 at 400 steps a period, flags that step.
    world, _, dt = ellipse_world("velocity verlet", 0.5, 400)
    world.step(dt)
    assert not world.turn_passed
    again, _, dt = ellipse_world("velocity verlet", 0.5, 400)
    limit = integrators.TURN_LIMIT
    try:
        integrators.TURN_LIMIT = world.turn
        again.step(dt)
    finally:
        integrators.TURN_LIMIT = limit
    assert again.turn == world.turn and again.turn_passed and again.estimate_left == 1


@pytest.mark.parametrize(
    "start, speed, flagged",
    [(10.0, 1.5, None), (10.0, 1.0, None), (10.0, 0.0, None), (5e-6, -1.0, "collision")],
    ids=["hyperbola", "circle", "radial fall from rest", "radial fall near the collision"],
)
def test_an_orbit_outside_the_proof_is_flagged_from_its_first_step_and_runs_on(
    start, speed, flagged
):
    # A5.32: a body 10 m from 1e12 kg held still, across the line at 1.5 times the circular
    # speed (e = 1.25, a hyperbola, proven at every place), at the circular speed, and at rest
    # (a radial fall, e = 1, at its apoapsis, E = pi, inside the proof): none is flagged. A
    # radial fall 5e-6 m from the centre at sqrt(G M (2 / r - 1 / a)), a = 5 m, lies at
    # E = 0.0014 rad, in the corner the proof leaves out: flagged, and it runs on, its ranges
    # declared untrusted from the first step.
    gm = G.value * CENTRE_MASS.value
    if speed >= 0.0:
        across = gravity.circular_speed(CENTRE_MASS, Quantity(start, METRE)) * speed
        velocity = Vector2(0.0 * MS, across)
    else:
        velocity = Vector2(Quantity(-math.sqrt(gm * (2.0 / start - 0.2)), MS), 0.0 * MS)
    moon = Particle(x=Vector2(Quantity(start, METRE), 0.0 * METRE), v=velocity,
                    mass=decimal("1", KILOGRAM))  # fmt: skip
    world = world_module.World([moon], integrators.fixed_masses([(CENTRE_MASS, ORIGIN)]),
                              "velocity verlet")  # fmt: skip
    dt = Quantity(0.01 if speed >= 0.0 else 1e-11, SECOND)
    world.step(dt)
    if flagged is None:
        assert world.unproven is None and not world.turn_passed
    else:
        assert flagged in world.unproven and world.turn_passed and world.left_by == "turn"
        before = moon.x.nominal()
        world.step(dt)
        moved = (moon.x.nominal() - before).magnitude().value
        assert world.steps == 2 and moved > 0.0 and world.estimate_left == 1


def test_a_near_radial_orbit_near_its_collision_is_flagged():
    # A5.32: a radial orbit (e = 1) of semi-major axis 5 m about 1e12 kg held still. At rest
    # 10 m out it is at its apoapsis, E = pi, inside the proof. Falling inward 5e-6 m from the
    # centre at sqrt(G M (2 / r - 1 / a)), 1 - cos E = r / a = 1e-6 and E = 0.0014 rad, under
    # UNPROVEN_ANOMALY = 0.002: flagged.
    law, one = integrators.fixed_masses([(CENTRE_MASS, ORIGIN)]), [decimal("1", KILOGRAM)]
    still = [Vector2(0.0 * MS, 0.0 * MS)]
    assert integrators.unproven_orbit(law, one, [Vector2(10.0 * METRE, 0.0 * METRE)], still) is None
    gm, r = G.value * CENTRE_MASS.value, 5e-6
    falling = [Vector2(Quantity(-math.sqrt(gm * (2.0 / r - 1.0 / 5.0)), MS), 0.0 * MS)]
    place = [Vector2(Quantity(r, METRE), 0.0 * METRE)]
    assert "collision" in integrators.unproven_orbit(law, one, place, falling)


def test_a_coarse_step_on_a_hyperbola_is_flagged_by_the_turn_and_a_fine_one_is_not():
    # A5.32: a body 10 m from 1e12 kg at 1.5 times the circular speed, a hyperbola of eccentricity
    # 1.25, proven at every place, under Verlet. Its velocity is across the line to the mass, so
    # the crossing rate v / r = 0.387 /s is the largest term of kappa (the frequency term is
    # 0.273 /s): the first step's turn is 0.387 h. At h = 2 s it is 0.77, past 0.379, and the step
    # is flagged by the turn, the orbit's flag down (unproven is None); at h = 0.01 s it is 0.0039.
    speed = gravity.circular_speed(CENTRE_MASS, Quantity(10.0, METRE)) * 1.5

    def moon_world():
        moon = Particle(x=Vector2(10.0 * METRE, 0.0 * METRE), v=Vector2(0.0 * MS, speed),
                        mass=decimal("1", KILOGRAM))  # fmt: skip
        law = integrators.fixed_masses([(CENTRE_MASS, ORIGIN)])
        return world_module.World([moon], law, "velocity verlet")

    coarse = moon_world()
    coarse.step(Quantity(2.0, SECOND))
    assert coarse.unproven is None and coarse.turn >= integrators.TURN_LIMIT
    assert coarse.turn_passed and coarse.estimate_left == 1 and coarse.left_by == "turn"
    fine = moon_world()
    fine.step(Quantity(0.01, SECOND))
    assert fine.unproven is None and fine.turn < integrators.TURN_LIMIT
    assert not fine.turn_passed and fine.estimate_left is None


def test_the_angular_bound_on_a_hyperbola_lies_under_half_its_radius():
    # A5.32: on a hyperbola of eccentricity e > 1 (|a| = G M = 1, n = 1) the angular momentum is
    # l = sqrt(e^2 - 1), the least radius r_p = e - 1, and the bound T = dt l / r_p^2 =
    # dt sqrt(e^2 - 1) / (e - 1)^2. The radius of convergence is at least c = sqrt(e^2 - 1) -
    # arccos(1 / e) (docs/notes/tier_notes/tier5.md, "The angular bound"), and 0.379 (e - 1)^2 /
    # sqrt(e^2 - 1) lies under c / 2 for every e > 1: so T < 0.379 gives dt < c / 2 <= rho / 2.
    # Checked here on a log grid from e = 1.001 to 1e4; the inequality is proved in the notes.
    limit = integrators.TURN_LIMIT
    for k in range(400):
        e = 1.001 * (1e4 / 1.001) ** (k / 399)
        c = math.sqrt(e * e - 1.0) - math.acos(1.0 / e)
        bound = limit * (e - 1.0) ** 2 / math.sqrt(e * e - 1.0)
        assert c > 0.0 and bound <= c / 2.0, e
