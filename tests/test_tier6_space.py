"""Tier 6 re-opened: a rigid body turning in three axes.

A tennis racket thrown up spinning about the axis across its strings, its intermediate
axis, comes down with its face turned over, and turns over again at every half period of
its polhode, while its angular momentum stays fixed in space and its energy is kept.
Tier 6's planar body has one angle and cannot hold this (A6.5); the body in space has a
quaternion, an inertia tensor and Euler's equations. A dumbbell moon on a circular orbit
swings about the line to its planet; an oblate planet tilted to the orbit of a moon has its
axis turned round the orbit's pole.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    agrees,
    between,
    decimal,
)
from engine.tier1_vectors.vector import Vector3
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import closed_form_space as calc
from engine.tier6_rotation.space import (
    Ellipsoid,
    InertiaTensor,
    Quaternion,
    SpinningBody,
    gravity_gradient_torque,
)
from engine.tier6_rotation.units import KILOGRAM_METRE_SQUARED, RADIAN_PER_SECOND

RPS = RADIAN_PER_SECOND


def racket():
    """A racket-shaped ellipsoid, 0.3 kg, semi-axes 0.34, 0.14 and 0.012 m (chosen figures),
    spun at 2 turns a second about its intermediate axis, with 1 % of the spin about its long
    axis as the hand's slip."""
    shape = Ellipsoid(decimal("0.34", METRE), decimal("0.14", METRE), decimal("0.012", METRE))
    spin = decimal("4", DIMENSIONLESS) * math.pi
    omega = Vector3(spin * 0.01 / SECOND, spin / SECOND, 0.0 / SECOND)
    return SpinningBody(decimal("0.3", KILOGRAM), shape, omega=omega)


def test_a_racket_spun_about_its_intermediate_axis_flips_at_every_half_polhode_period():
    body = racket()
    tensor, start_l = body.tensor, body.angular_momentum()
    period = calc.polhode_period(tensor, body.omega)
    dt = decimal("0.001", SECOND)
    crossings, before = [], body.omega[1]
    for _ in range(3000):
        body.step(dt)
        now = body.omega[1]
        if before.value * now.value < 0.0:  # the spin about the strings' axis changes sign
            crossings.append(between(body.time - dt, body.time))
        before = now
    assert len(crossings) >= 2
    half = crossings[1] - crossings[0]
    assert agrees(half.widened_by(dt), period * 0.5)  # the face turns over every half period
    assert vectors_agree(body.angular_momentum(), start_l)  # fixed in space
    assert agrees(body.energy(), body.start_energy)


def test_a_quaternion_turns_a_vector_as_a_rotation_and_is_kept_a_unit():
    quarter = Quaternion.about(Vector3(0.0 * DIMENSIONLESS, 0.0 * DIMENSIONLESS,
                                       1.0 * DIMENSIONLESS), Quantity(math.pi / 2))  # fmt: skip
    x = Vector3(decimal("1", METRE), 0.0 * METRE, 0.0 * METRE)
    turned = quarter.rotate(x)
    assert vectors_agree(turned, Vector3(0.0 * METRE, decimal("1", METRE), 0.0 * METRE))
    assert agrees(quarter.norm_squared(), Quantity(1.0))
    with pytest.raises(ValueError):
        Quaternion(Quantity(2.0), Vector3(*(0.0 * DIMENSIONLESS for _ in range(3)))).checked_unit()


def test_an_ellipsoid_has_the_principal_moments_of_a_fifth_m_times_the_other_two_squares():
    tensor = InertiaTensor.of(decimal("5", KILOGRAM), Ellipsoid(decimal("1", METRE),
                              decimal("2", METRE), decimal("3", METRE)))  # fmt: skip
    a, b, c = tensor.moments
    assert agrees(a, decimal("13", KILOGRAM_METRE_SQUARED))  # 5 (4 + 9) / 5
    assert agrees(b, decimal("10", KILOGRAM_METRE_SQUARED))
    assert agrees(c, decimal("5", KILOGRAM_METRE_SQUARED))
    with pytest.raises(ValueError):  # A6.15: no moment exceeds the sum of the other two
        InertiaTensor((decimal("1", KILOGRAM_METRE_SQUARED), decimal("1", KILOGRAM_METRE_SQUARED),
                       decimal("3", KILOGRAM_METRE_SQUARED)))  # fmt: skip


def test_a_free_body_keeps_its_angular_momentum_in_space_and_its_energy():
    body = racket()
    body.omega = Vector3(decimal("3", RPS), decimal("1", RPS), decimal("-2", RPS))
    start = body.angular_momentum()
    for _ in range(500):
        body.step(decimal("0.001", SECOND))
    assert vectors_agree(body.angular_momentum(), start)
    assert agrees(body.energy(), body.start_energy)


def test_a_three_moment_moon_swings_about_the_line_to_its_planet_at_root_three_gamma_n():
    # A moon of moments 0.4, 0.401, 0.402 (gamma = 2.5e-3, chosen) on a circular orbit of 1 day
    # about a planet; its long axis starts 5 degrees off the line. The small swing's period is
    # the orbit's over the root of 3 gamma: 11.547 days.
    gm = decimal("4e14", METRE**3 / SECOND**2)
    n = Quantity(2.0 * math.pi / 86400.0, RPS)
    i = decimal("1e10", KILOGRAM_METRE_SQUARED)
    tensor = InertiaTensor((i * 0.4, i * 0.401, i * 0.402))
    gamma = (tensor.moments[1] - tensor.moments[0]) / tensor.moments[2]
    period = calc.small_swing_period(n, gamma)
    assert agrees(period * 1.0, Quantity(86400.0 / math.sqrt(3 * gamma.value), SECOND).widened_by(
        Quantity(1e-6, SECOND)))  # fmt: skip
    torque = gravity_gradient_torque(
        gm, Vector3(decimal("1e7", METRE), 0.0 * METRE, 0.0 * METRE), tensor,
        Quaternion.about(Vector3(0.0 * DIMENSIONLESS, 0.0 * DIMENSIONLESS, 1.0 * DIMENSIONLESS),
                         Quantity(math.radians(5.0))))  # fmt: skip
    # tau_z = -(3 GM / r^3) (B - A) sin(phi) cos(phi), turning the long axis back to the line
    expected = -3.0 * 4e14 / 1e21 * (0.001e10) * math.sin(math.radians(5)) * math.cos(
        math.radians(5))  # fmt: skip
    assert math.isclose(torque[2].value, expected, rel_tol=1e-9)
    assert abs(torque[0].value) < 1e-12 and abs(torque[1].value) < 1e-12


def test_an_oblate_planet_tilted_to_a_ring_of_mass_precesses_at_the_averaged_rate():
    # A planet of J2 = 1e-3 and H = 3e-3 spins once in 1000 s, tilted 0.4 rad to the orbit of
    # a moon that circles it once in 20 000 s. The averaged torque turns the spin axis round
    # the orbit's pole at -(3/2) (GM/a^3) (H / omega) cos(tilt).
    planet = InertiaTensor.oblate(
        decimal("1e20", KILOGRAM),
        decimal("1e5", METRE),
        decimal("1e-3", DIMENSIONLESS),
        decimal("3e-3", DIMENSIONLESS),
    )
    omega = Quantity(2.0 * math.pi / 1000.0, RPS)
    n = Quantity(2.0 * math.pi / 20000.0, RPS)
    rate = calc.precession_rate(planet, omega, Quantity(0.4), [n * n])
    expected = -1.5 * n.value**2 * 3e-3 / omega.value * math.cos(0.4)
    assert math.isclose(rate.value, expected, rel_tol=1e-12)
    assert rate.radius < 1e-12 * abs(rate.value)


def test_every_tier_6_engine_assumption_names_code_that_cites_it_and_a_test_that_exists():
    from registry_checks import missing_tests, uncited_enforcers

    from engine.tier6_rotation.assumptions import ASSUMPTIONS

    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    # A6.22, the lumped rod (re-opening 7), is appended after the space assumptions
    assert [a.id for a in ASSUMPTIONS][-7:] == [f"A6.{k}" for k in range(15, 21)] + ["A6.22"]


def test_the_binary64_kernel_gives_eulers_rates_as_the_quantities_do():
    from engine.tier6_rotation.space import _rates, euler_rates

    tensor = InertiaTensor(tuple(decimal(k, KILOGRAM_METRE_SQUARED) for k in ("1", "2", "3")))
    omega = Vector3(decimal("0.3", RPS), decimal("-1.2", RPS), decimal("0.7", RPS))
    exact = euler_rates(tensor, omega, None)
    floats = _rates((1.0, 0.0, 0.0, 0.0, 0.3, -1.2, 0.7), 0.0, (1.0, 2.0, 3.0), None)
    for k in range(3):
        assert exact[k].lower <= floats[4 + k] <= exact[k].upper


def test_the_racket_preset_flips_at_the_calculators_half_period_and_keeps_its_angular_momentum():
    from simulation import bodies_in_space
    from simulation.presets import find_preset
    from simulation.scene import Scene

    scene = Scene(axes=3)
    find_preset("TENNIS_RACKET_FLIP").build(scene)
    for _ in range(300):
        scene.step()  # A6.21: a free body's L and energy are checked at every step
    racket = scene.system("Racket")
    period = bodies_in_space.calculator(racket)["polhode period"]
    value, spread = bodies_in_space.measured(racket)["polhode period"]
    assert abs(value - period.value) <= spread + period.radius
    scene.reset()
    assert racket.body.time.value == 0.0 and len(racket.record["time"]) == 1


def test_quaternion_about_refuses_a_non_unit_axis():
    # Sprint 4: Quaternion.about and checked_unit must refuse without a tolerance (D4, A6.17)
    # An axis of length 1 + 4e-10 should be refused
    axis_too_long = Vector3(
        Quantity(1.0 + 4e-10, DIMENSIONLESS),
        Quantity(0.0, DIMENSIONLESS),
        Quantity(0.0, DIMENSIONLESS)
    )
    with pytest.raises(ValueError, match="A6.17"):
        Quaternion.about(axis_too_long, Quantity(1.0))

    # Identity should pass (s=1, u=0)
    identity = Quaternion.identity()
    assert identity.checked_unit() is identity

    # Exact unit axis should pass
    exact_axis = Vector3(
        Quantity(1.0, DIMENSIONLESS),
        Quantity(0.0, DIMENSIONLESS),
        Quantity(0.0, DIMENSIONLESS)
    )
    q = Quaternion.about(exact_axis, Quantity(0.0))
    assert q.checked_unit() is q

    # Racket after 100 steps should have valid orientation
    body = racket()
    for _ in range(100):
        body.step(decimal("0.001", SECOND))
    # The orientation should be a valid unit quaternion
    assert body.orientation.checked_unit() is body.orientation


def test_agm_stops_at_its_narrowest():
    # Sprint 5: the mean stops at the first step whose hull is not narrower (D3, A6.20)
    from engine.tier6_rotation.closed_form_space import agm

    exact = 0.72839551552345343459  # M(1, 0.5), Abramowitz and Stegun's method to 20 digits
    for a, b in ((1.0, 0.5), (0.5, 1.0)):  # the mean is symmetric
        result = agm(Quantity(a), Quantity(b))
        # on main 2.75e-9 wide; the narrowest hull is 8.9e-16 and the midpoint-radius range
        # holding it costs a few units of rounding more (1.3e-15): the audit's 1e-15 waits for
        # rigour sprint F12d, where `between` keeps the ends with the value. Under F12b the ends lie
        # on the grid (1.1e-16 apart) and × and sqrt still build them from the value and the derived
        # radius, each end rounded outward a step or two per operation: measured 3.6e-15, a labelled
        # estimate until F12c and F12d build × and sqrt from the ends
        assert result.upper - result.lower < 4e-15
        assert result.lower <= exact <= result.upper


def test_the_racket_s_polhode_period_is_narrow():
    # Sprint 5: the period is below 1e-12 of itself wide (on main 3.7e-8)
    from simulation import bodies_in_space
    from simulation.presets import find_preset
    from simulation.scene import Scene

    scene = Scene(axes=3)
    find_preset("TENNIS_RACKET_FLIP").build(scene)
    racket = scene.system("Racket")
    period = bodies_in_space.calculator(racket)["polhode period"]
    assert period.radius < 1e-12 * period.value
