"""Tier 5, re-opened: the long run, the World's law and integrator in binary64 floats (A5.29).

Its accelerations are gravity.acceleration's, component by component; a circle about a fixed
Sun returns to its start after Kepler's period, the miss falling as h^2 and the half-step
estimate holding it; what it refuses, it refuses by A5.29.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, Quantity, decimal
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier5_gravitation import gravity
from engine.tier5_gravitation.long_run import (
    GM,
    LongRun,
    closest_approaches,
    richardson,
    whole_steps,
)
from engine.tier5_gravitation.units import G
from engine.tier2_dynamics.units import KILOGRAM

SUN_GM = decimal("1.32712440041279419e20", GM)  # Park et al. (2021), Table 2, in m^3/s^2
AU = 1.495978707e11  # m, exact (IAU 2012 B2)


def place(x, y, z):
    return Vector3(decimal(x, METRE), decimal(y, METRE), decimal(z, METRE))


def speed(x, y, z):
    return Vector3(*(decimal(c, METRE_PER_SECOND) for c in (x, y, z)))


def circle(radius=AU):
    """A massless body on a circle about a Sun held at rest by its own momentum's absence."""
    v = math.sqrt(SUN_GM.value / radius)
    return LongRun(
        ["Sun", "Body"],
        [SUN_GM, decimal("0", GM)],
        [place("0", "0", "0"), place(repr(radius), "0", "0")],
        [speed("0", "0", "0"), speed("0", repr(v), "0")],
    )


def test_the_float_pull_is_gravity_accelerations_law_axis_by_axis():
    masses_kg = ("5.972e24", "7.342e22", "1000")
    places = (place("0", "0", "0"), place("3.844e8", "1.2e7", "-4e6"), place("7e6", "-2e6", "5e5"))
    gms = [decimal(m, KILOGRAM) * G for m in masses_kg]
    run = LongRun(["Earth", "Moon", "Probe"], [Quantity(Gm.value, GM) for Gm in gms], places,
                  [speed("0", "0", "0")] * 3)  # fmt: skip
    floats = run.accelerations()
    for i, x in enumerate(places):
        exact = None
        for j, source in enumerate(places):
            if j != i:
                a = gravity.acceleration(decimal(masses_kg[j], KILOGRAM), source, x)
                exact = a if exact is None else exact + a
        for k in range(3):
            assert exact[k].lower - 1e-12 * abs(exact[k].value) <= floats[i][k]
            assert floats[i][k] <= exact[k].upper + 1e-12 * abs(exact[k].value)


def test_a_circle_returns_after_keplers_period_its_miss_falling_as_h_squared():
    period = 2 * math.pi * math.sqrt(AU**3 / SUN_GM.value)  # Kepler's third law, A5.3
    misses = []
    for steps in (2000, 4000):
        run = circle()
        run.run(period / steps, period)
        x, _ = run.relative("Body", "Sun")
        misses.append(math.hypot(x[0] - AU, x[1]))
    assert 3.6 < misses[0] / misses[1] < 4.4  # second order: half the step, a quarter the miss
    # Richardson's estimate of the finer run's miss stays within a factor of two of it.
    assert misses[1] / 2 < richardson(misses[0], misses[1]) < misses[1] * 2


def test_a_closest_approach_is_found_inside_its_step():
    # An ellipse with its perihelion at the start, 0.5 AU, aphelion 1.5 AU: a = 1 AU.
    r_p, a = 0.5 * AU, AU
    v_p = math.sqrt(SUN_GM.value * (2 / r_p - 1 / a))
    run = LongRun(["Sun", "Body"], [SUN_GM, decimal("0", GM)],
                  [place("0", "0", "0"), place(repr(r_p), "0", "0")],
                  [speed("0", "0", "0"), speed("0", repr(v_p), "0")])  # fmt: skip
    period = 2 * math.pi * math.sqrt(a**3 / SUN_GM.value)
    h = period / 20000
    found = closest_approaches(run, "Body", "Sun", h, 30000 * h)
    assert len(found) == 1
    assert abs(found[0] - period) < 1e-4 * period


def test_a_long_run_refuses_what_a5_29_rules_out():
    with pytest.raises(ValueError, match="zero or above"):
        LongRun(["A"], [decimal("-1", GM)], [place("0", "0", "0")], [speed("0", "0", "0")])
    flat = Vector2(decimal("0", METRE), decimal("0", METRE))
    with pytest.raises(ValueError, match="three axes"):
        LongRun(["A"], [SUN_GM], [flat], [Vector2(*speed("0", "0", "0").components[:2])])
    with pytest.raises(ValueError, match="whole number of steps"):
        circle().run(10.0, 25.0)
    with pytest.raises(ValueError, match="steps forward"):
        circle().step(-1.0)
    with pytest.raises(ValueError, match="met"):
        LongRun(["A", "B"], [SUN_GM, SUN_GM], [place("1", "0", "0")] * 2,
                [speed("0", "0", "0")] * 2).accelerations()  # fmt: skip


def test_a_long_run_tolerance_for_whole_steps_is_rigorous():
    """Whole steps within (ulp(duration) + n ulp(h)) / 2, exact (A5.29); 1e-9 accepted the first."""
    with pytest.raises(ValueError, match="whole number of steps"):
        circle().run(0.001, 1.0 * (1.0 + 1e-10))  # 10^-10 of the duration off: refused
    # Pairs typed as decimals whose float product misses the duration: accepted.
    assert whole_steps(0.001, 1.0) == 1000  # 1000 h = 1 + 2.1e-17
    assert whole_steps(0.1, 0.3) == 3  # 3 h rounds to 0.30000000000000004
    assert whole_steps(1e-6, 1.0) == 10**6
    period = 2 * math.pi * math.sqrt(AU**3 / SUN_GM.value)
    assert whole_steps(period / 2000, period) == 2000  # h a rounded quotient
    # One ulp above 1 s is within reach of 0.001 s rounded; two are not, the decimals ruled out.
    assert whole_steps(0.001, 1.0 + 2.0**-52) == 1000
    with pytest.raises(ValueError, match="A5.29"):
        whole_steps(0.001, 1.0 + 2.0**-51)
    with pytest.raises(ValueError, match="steps forward"):
        whole_steps(0.001, -1.0)
