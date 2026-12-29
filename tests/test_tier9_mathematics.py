"""Tier 9's mathematics: exp and log, the arithmetic-geometric mean, the oscillator's closed
forms, each with a range that holds the exact value.

e^x and ln x hold their exact values, worked to fifty digits, at two thousand random points.
A pendulum swinging to 2, 10, 30 and 80 degrees takes 1.000076, 1.001907, 1.017409 and
1.137493 times its small-swing period, 2 K(sin(theta_0 / 2)) / pi by the
arithmetic-geometric mean. A clock whose spring pulls as the cube of its stretch, 1 kg on
c = 10^6 N/m^3, ticks at 0.741630 s wound to 1 cm and at 0.370815 s wound to 2 cm. A spring
of 0.1 kg carrying 1 kg on 100 N/m swings at 0.638772 s, beside Rayleigh's 0.638705 s. An
ideal slinky of 0.25 kg and 1 N/m keeps its bottom still for sqrt(M / (3 k)) = 0.288675 s.
A damped 1 kg on 100 N/m is under-damped at b = 4 kg/s, critical at b = 20 and over-damped at
b = 50, each regime decided on the range of gamma - omega_0; where that range holds zero, the
series in mu^2 t^2 that holds on both sides gives the motion, and it agrees with both
neighbours. Driven at its own 10 rad/s by 1 N, the swing grows by F_0 / (2 m omega_0) =
0.05 m a second.
"""

import math
import random
from decimal import Decimal, getcontext

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.special import angles
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.oscillation import closed_form
from mathematics.special import elliptic_period as elliptic, functions
from mathematics.core.units_oscillation import CUBIC_STIFFNESS, PER_SECOND, STIFFNESS

KG = decimal("1", KILOGRAM)
STILL = Quantity(0.0, METRE_PER_SECOND)


def holds(found, exact):
    return Decimal(found.lower) <= exact <= Decimal(found.upper)


def test_e_to_the_x_and_ln_x_hold_their_exact_values_at_two_thousand_points():
    getcontext().prec = 50
    chance = random.Random(9)
    for _ in range(1000):
        x = chance.uniform(-60.0, 60.0)
        assert holds(functions.exp(Quantity(x)), Decimal(x).exp())
        y = math.exp(chance.uniform(-20.0, 20.0))
        assert holds(functions.log(Quantity(y)), Decimal(y).ln())
    assert functions.exp(Quantity(-6.0)).radius < 2e-15 * math.exp(-6.0)  # a few ulps
    with pytest.raises(ValueError, match="A9.5"):
        functions.log(Quantity(0.0, DIMENSIONLESS, 1e-3))
    with pytest.raises(OverflowError, match="A9.5"):
        functions.exp(Quantity(800.0))


def test_a_pendulums_period_grows_with_its_swing_as_the_arithmetic_geometric_mean_gives_it():
    for degrees, ratio in (("2", 1.000076), ("10", 1.001907), ("30", 1.017409), ("80", 1.137493)):
        found = closed_form.pendulum_period_ratio(angles.degrees(decimal(degrees, DIMENSIONLESS)))
        assert abs(found.value - ratio) < 6e-7 and found.radius < 1e-12
    # K(1/sqrt 2) = Gamma(1/4)^2 / (4 sqrt(pi)) = 1.85407467730137191843...
    k = elliptic.complete_elliptic_k(Quantity(math.sqrt(0.5), DIMENSIONLESS, 1e-16))
    assert k.lower <= 1.8540746773013719 <= k.upper


def test_a_cubic_clock_ticks_twice_as_fast_wound_twice_as_far():
    cube = decimal("1e6", CUBIC_STIFFNESS)
    none = Quantity(0.0, STIFFNESS)
    one = closed_form.cubic_period(KG, none, cube, decimal("0.01", METRE))
    two = closed_form.cubic_period(KG, none, cube, decimal("0.02", METRE))
    assert abs(one.value - 0.741630) < 1e-6 and abs(two.value - 0.370815) < 1e-6
    mixed = closed_form.cubic_period(KG, decimal("100", STIFFNESS), decimal("1e4", CUBIC_STIFFNESS),
                                     decimal("0.1", METRE))  # fmt: skip
    assert abs(mixed.value - 0.476802) < 1e-6  # 24.1 % shorter than the harmonic 0.628319 s


def test_a_spring_with_mass_swings_slower_by_about_a_third_of_its_mass():
    spring_mass, k = decimal("0.1", KILOGRAM), decimal("100", STIFFNESS)
    exact = closed_form.spring_with_mass(KG, spring_mass, k)
    rayleigh = closed_form.rayleigh_frequency(KG, spring_mass, k)
    assert abs(2 * math.pi / exact.value - 0.638772) < 1e-6 and exact.radius < 1e-12
    assert abs(2 * math.pi / rayleigh.value - 0.638705) < 1e-6
    mu = 0.1  # Rayleigh's omega^2 errs by mu^2 / 45 to leading order: 2.1e-4 here
    assert abs((rayleigh.value / exact.value) ** 2 - 1 - mu * mu / 45) < 2e-5


def test_an_ideal_slinkys_bottom_waits_sqrt_m_over_3k():
    wait = closed_form.slinky_collapse_time(decimal("0.25", KILOGRAM), decimal("1", STIFFNESS))
    assert wait.lower <= math.sqrt(0.25 / 3) <= wait.upper and abs(wait.value - 0.288675) < 1e-6


def test_damping_is_decided_on_ranges_and_the_series_joins_the_three_regimes():
    omega0 = decimal("10", PER_SECOND)
    regimes = [closed_form.regime(omega0, decimal(b, PER_SECOND) * 0.5) for b in ("4", "20", "50")]
    assert regimes == ["under", "critical", "over"]
    assert closed_form.regime(omega0, Quantity(10.0, PER_SECOND, 1e-9)) == "undecided"
    t, x0 = decimal("0.3", SECOND), decimal("0.1", METRE)
    x, _ = closed_form.damped(x0, STILL, omega0, decimal("10", PER_SECOND), t)
    assert abs(x.value - math.exp(-3) * (0.1 + 1.0 * 0.3)) < 1e-15  # e^(-gamma t)(x0 + gamma x0 t)
    x, v = closed_form.damped(x0, STILL, omega0, decimal("2", PER_SECOND), t)
    omega_d = math.sqrt(96)
    exact = math.exp(-0.6) * (
        0.1 * math.cos(omega_d * 0.3) + 0.2 / omega_d * math.sin(omega_d * 0.3)
    )
    assert x.lower - 1e-15 <= exact <= x.upper + 1e-15
    t = decimal("2", SECOND)
    sides = [closed_form.damped(x0, STILL, omega0, Quantity(g, PER_SECOND), t)[0]
             for g in (10 - 1e-7, 10 + 1e-7)]  # fmt: skip
    middle, _ = closed_form.damped(x0, STILL, omega0, Quantity(10.0, PER_SECOND, 1e-9), t)
    assert all(abs(side.value - middle.value) < 1e-14 for side in sides)


def test_driven_at_its_own_frequency_an_undamped_swing_grows_by_005_m_a_second():
    omega0, force = decimal("10", PER_SECOND), decimal("1", NEWTON)
    assert closed_form.resonant_growth(force, KG, omega0).value == pytest.approx(0.05)
    zero = Quantity(0.0, METRE)
    for seconds in ("1", "2", "3"):
        t = decimal(seconds, SECOND)
        x, _ = closed_form.driven(zero, STILL, omega0, Quantity(0.0, PER_SECOND),
                                  force / KG, omega0, Quantity(0.0), t)  # fmt: skip
        assert abs(x.value - 0.05 * float(seconds) * math.sin(10 * float(seconds))) < 1e-13
    beats = closed_form.beat_bound(force, KG, omega0, decimal("8", PER_SECOND))
    assert abs(beats.value - 1 / 18) < 1e-15  # 2 F_0 / (m |omega_0^2 - Omega^2|)
