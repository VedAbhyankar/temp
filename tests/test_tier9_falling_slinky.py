"""Tier 9: a slinky with a weight at its end, let go at its top (A9.28 to A9.30).

The collapse time sqrt(m (m + 3M) / (3k (m + M))) comes from the momentum balance in
engine/tier9_oscillation/falling_slinky.py; the weight's landing and the instant twin's are
sqrt(t_c^2 + 2h/g) and sqrt(2h/g) with g the planet record's pull.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier9_oscillation import closed_form, falling_slinky
from engine.tier9_oscillation.units import STIFFNESS
from simulation.scene import Scene


def _released_chain(count, mass):
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    ids = scene.add_slinky("Slinky", mass, decimal("1", STIFFNESS), count,
                           Vector2(0.0 * METRE, decimal("2", METRE)))
    scene.remove_spring("Slinky top")
    return scene, ids


def test_a_chain_released_at_its_top_moves_its_bottom_later_than_a_rigid_body():
    # the trigger: a chain of masses and springs, released at its top, whose bottom is still at
    # 0.1 s while a rigid body released beside it has fallen about 49 mm
    mass = decimal("0.25", KILOGRAM)
    scene, ids = _released_chain(20, mass)
    bottom = scene.get_object(ids[-1])
    hung = bottom.particle.x[1].value
    scene.stop_at_time(decimal("0.1", SECOND))
    scene.run()
    still = bottom.particle.x[1].value - hung
    assert abs(still) < 1e-4  # the news of the release has not reached the bottom
    # beside it, one body of the same mass released at the same height falls at once
    rigid_scene = Scene()
    rigid_scene.set_axes(2)
    rigid_scene.set_step_size(decimal("0.001", SECOND))
    rigid_scene.set_integrator("velocity verlet")
    rigid_scene.set_planet("earth")
    rigid = rigid_scene.add_body("Rigid", x=Vector2(0.0 * METRE, decimal("2", METRE)),
                                 v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND), mass=mass)
    rigid_scene.stop_at_time(decimal("0.1", SECOND))
    rigid_scene.run()
    fallen = rigid_scene.get_object(rigid.id).particle.x[1].value - 2.0
    g = falling_slinky.pull("earth").value
    assert abs(fallen + 0.5 * g * 0.01) < 1e-4  # about 49 mm in 0.1 s
    assert abs(still) < abs(fallen)  # the bottom is later than the rigid body, by a whole collapse


def test_the_collapse_time_is_the_closed_form_and_its_zero_end_mass_limit():
    m, k = decimal("0.215", KILOGRAM), decimal("1", STIFFNESS)
    t_c = falling_slinky.collapse_time(m, decimal("0.1", KILOGRAM), k)
    assert abs(t_c.value - 0.34230) < 1e-4  # the formula's value, 0.3423 s
    exact = math.sqrt(0.215 * (0.215 + 0.3) / (3.0 * 1.0 * 0.315))
    assert abs(t_c.value - exact) <= t_c.radius + 1e-12
    free = falling_slinky.collapse_time(decimal("0.25", KILOGRAM), decimal("0", KILOGRAM),
                                        decimal("1", STIFFNESS))
    assert abs(free.value - math.sqrt(0.25 / 3.0)) <= free.radius + 1e-12  # sqrt(m / 3k)
    assert abs(free.value - closed_form.slinky_collapse_time(decimal("0.25", KILOGRAM),
                                                             decimal("1", STIFFNESS)).value) < 1e-12


def test_the_momentum_balance_integral_gives_the_closed_form_by_quadrature():
    # (m g / k) int_0^1 xi (m (1 - xi) + M) d xi = (m + M) g t_c^2 / 2, checked by Simpson's rule
    m, M, k, g = 0.215, 0.1, 1.0, 9.8
    n = 2000
    h = 1.0 / n
    total = 0.0
    for j in range(n + 1):
        xi = j * h
        weight = 1.0 if j in (0, n) else (4.0 if j % 2 else 2.0)
        total += weight * xi * (m * (1.0 - xi) + M)
    left = (m * g / k) * total * h / 3.0
    t_c = falling_slinky.collapse_time(decimal("0.215", KILOGRAM), decimal("0.1", KILOGRAM),
                                       decimal("1", STIFFNESS)).value
    assert abs(left - (m + M) * g * t_c * t_c / 2.0) < 1e-9


def test_the_weight_lands_after_the_twin_by_the_collapse_time_and_both_use_the_planets_pull():
    t_c = decimal("0.3423", SECOND)
    h = decimal("1", METRE)
    g = falling_slinky.pull("earth")
    assert abs(g.value - 9.8202) < 1e-3  # GM / R^2 from the planet record, not 9.80665
    weight = falling_slinky.landing_time(t_c, h)
    twin = falling_slinky.instant_landing_time(h)
    assert abs(weight.value - math.sqrt(0.3423 ** 2 + 2.0 / g.value)) < 1e-12
    assert abs(twin.value - math.sqrt(2.0 / g.value)) < 1e-12
    assert weight.value > twin.value  # the news travels: the weight lands later


def test_a_negative_end_mass_or_a_massless_spring_is_refused():
    k = decimal("1", STIFFNESS)
    with pytest.raises(ValueError, match="A9.29"):
        falling_slinky.collapse_time(decimal("0.2", KILOGRAM), decimal("-0.1", KILOGRAM), k)
    with pytest.raises(ValueError, match="A9.28"):
        falling_slinky.collapse_time(decimal("0", KILOGRAM), decimal("0.1", KILOGRAM), k)


def test_the_chain_s_collapse_and_landing_are_the_derived_chain_s_within_the_runs_windows():  # A9.28
    m, M, k = decimal("0.215", KILOGRAM), decimal("0.1", KILOGRAM), decimal("1", STIFFNESS)
    h = decimal("1", METRE)
    lag = falling_slinky.watch_lag(m, M, k).value  # about 0.30 ms: the 1 mm watch (est.)
    for n, runs in falling_slinky.CHAIN_RUNS.items():
        t_n = falling_slinky.chain_collapse_time(m, M, k, n).value
        landing = falling_slinky.landing_time(falling_slinky.chain_collapse_time(m, M, k, n), h).value
        assert runs["collapse"].lower <= t_n + lag <= runs["collapse"].upper, n
        assert runs["landing"].lower <= landing <= runs["landing"].upper, n


def test_the_chain_s_error_is_one_over_n_with_the_end_mass_and_one_over_n_squared_without():  # A9.28
    m, k = decimal("0.215", KILOGRAM), decimal("1", STIFFNESS)
    h = decimal("1", METRE)
    for M, power in ((decimal("0.1", KILOGRAM), 1), (decimal("0", KILOGRAM), 2)):
        e = [falling_slinky.chain_model_error(m, M, k, n, h)[0].value for n in (100, 200)]
        assert abs(e[0] / e[1] - 2**power) < 0.05 * 2**power, (M, e)
    error, _ = falling_slinky.chain_model_error(m, decimal("0.1", KILOGRAM), k, 20, h)
    assert abs(error.value + 0.005203) < 1e-6


def test_a_chain_whose_correction_reaches_the_collapse_time_is_refused():  # A9.28
    with pytest.raises(ValueError, match="A9.28"):
        falling_slinky.chain_collapse_time(decimal("0.215", KILOGRAM), decimal("100", KILOGRAM),
                                           decimal("1", STIFFNESS), 1)
