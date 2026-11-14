"""Tier 0 re-opened for history: a clock register that chops, and a velocity given by place.

Written before the code (rule 4). The Patriot battery at Dhahran held 1/10 s in a register
cut after 23 binary places (GAO/IMTEC-92-26, Appendix II; Skeel, SIAM News 25, 1992), and
Sagredo's rule makes a falling body's speed proportional to the distance it has fallen
(Galileo, Two New Sciences, Third Day). Tier 0 could hold neither: its clock is exact, and
its particle is given an acceleration outright (A0.14).
"""

from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    IndeterminateError,
    Quantity,
    decimal,
)
from engine.tier0_kinematics_scalar.rate_law import RateParticle1D, exp, position_at
from engine.tier0_kinematics_scalar.register import chopped
from simulation.scene import Scene

PER_SECOND = DIMENSIONLESS / SECOND


def test_a_tenth_chopped_to_23_binary_places_is_a_tenth_less_one_part_in_2_to_the_20():
    held = chopped(decimal("0.1", SECOND), 23)
    assert held.radius == 0.0
    assert Fraction(held.value) == Fraction(838860, 2**23)
    assert Fraction(1, 10) - Fraction(held.value) == Fraction(1, 10) / 2**20


def test_a_chop_the_range_cannot_decide_is_refused():
    # 1/2**23 +- 2**-30 straddles a tick of the 23-place register: no one cut holds it (A0.44)
    with pytest.raises(IndeterminateError):
        chopped(Quantity(2.0**-23, SECOND, radius=2.0**-30), 23)


def test_the_patriot_clock_after_100_hours_lags_0_3433_seconds():
    scene = Scene()
    scene.set_step_size(decimal("360", SECOND))
    scene.set_clock_register(decimal("0.1", SECOND), 23)
    scene.stop_at_time(decimal("360000", SECOND))
    scene.run()
    lag = scene.register_lag()
    # 3.6e6 tenths x 0.1 x 2**-20 s = 5625/16384 s, held within the range of fl(0.1) x 3.6e6
    assert lag.lower <= float(Fraction(360000, 2**20)) <= lag.upper
    # decimal 0.1's ends lie on binary64's grid since F12b (tier 0 re-opening 16), one step
    # of 2**-56 s about fl(0.1); 3.6e6 of them give 3.6e6 x 2**-56 s = 4.996e-11 s (3e-11 before)
    assert lag.radius < 5.0e-11
    assert f"{lag.value:.4f}" == "0.3433"  # GAO, Appendix II, 100 hours


def test_a_register_refuses_a_time_that_is_no_whole_number_of_ticks():
    scene = Scene()
    scene.set_step_size(decimal("0.25", SECOND))
    scene.set_clock_register(decimal("0.1", SECOND), 23)
    scene.step()
    with pytest.raises(ValueError, match="A0.46"):
        scene.register_time()


def test_exp_of_one_holds_e():
    e = exp(Quantity(1.0, DIMENSIONLESS))
    assert e.lower <= 2.718281828459045 <= e.upper
    assert e.radius < 1e-12


def test_sagredos_body_at_rest_at_the_start_never_leaves_it():
    body = RateParticle1D(x=0.0 * METRE, rate=decimal("1", PER_SECOND))
    for _ in range(10_000):
        body.step(decimal("0.001", SECOND))
    assert body.x.value == 0.0 and body.x.radius == 0.0
    assert body.v.value == 0.0


def test_sagredos_body_from_one_metre_holds_the_exponential():
    body = RateParticle1D(x=decimal("1", METRE), rate=decimal("1", PER_SECOND))
    for _ in range(1000):
        body.step(decimal("0.001", SECOND))
    exact = position_at(decimal("1", METRE), decimal("1", PER_SECOND), decimal("1", SECOND))
    assert body.x.lower <= 2.718281828459045 <= body.x.upper
    assert exact.lower <= 2.718281828459045 <= exact.upper
    assert body.x.value < 2.718281828459045  # Euler runs behind the exponential


def test_a_rate_step_too_long_for_its_bound_is_refused():
    body = RateParticle1D(x=decimal("1", METRE), rate=decimal("1", PER_SECOND))
    with pytest.raises(ValueError, match="A0.45"):
        body.step(decimal("1", SECOND))


def test_a_scene_runs_sagredos_rule_and_checks_it_against_the_exponential():
    scene = Scene()
    scene.set_step_size(decimal("0.001", SECOND))
    rest = scene.add_rate_object("At rest", x=0.0 * METRE, rate=decimal("1", PER_SECOND))
    moved = scene.add_rate_object("Nudged", x=decimal("0.001", METRE), rate=decimal("1", PER_SECOND))
    scene.stop_at_time(decimal("2", SECOND))
    scene.run()
    assert rest.particle.x.value == 0.0
    assert moved.particle.x.lower <= 0.001 * 7.38905609893065 <= moved.particle.x.upper
    with pytest.raises(ValueError, match="A0.47"):
        scene.set_acceleration(moved.id, decimal("1", METRE / SECOND**2))
    with pytest.raises(ValueError, match="A0.47"):
        scene.watch_position(moved.id, decimal("1", METRE))
