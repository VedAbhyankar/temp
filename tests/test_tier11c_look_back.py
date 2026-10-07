"""Tier 11c's look-back: every force so far as the limit of one that travels."""

import math

import pytest

from engine.tier11c_fields_that_move import propagation, retarded


def test_laplaces_delayed_pull_spreads_a_binary_and_the_carried_pull_keeps_it():
    ratio = 100.0  # a pull at 100 times the orbital speed, a what if
    newton, _ = propagation.delayed_binary("instantaneous", ratio, 1.0, 2000)
    spread, _ = propagation.delayed_binary("retarded", ratio, 1.0, 2000)
    finer, _ = propagation.delayed_binary("retarded", ratio, 1.0, 4000)
    kept, _ = propagation.delayed_binary("carried forward", ratio, 1.0, 2000)
    assert abs(newton - 1.0) < 1e-6
    first_order = 4.0 * math.pi / ratio  # 12.6% of the separation an orbit
    assert round(first_order, 3) == 0.126
    assert abs(finer - spread) < 1e-3  # the step's share, estimated by halving it
    assert 0.12 < spread - 1.0 < 0.14  # 13.0%: the first order and the growth compounding
    assert abs(kept - 1.0) < 1e-4  # circular to first and second order


def test_the_carried_forward_pulls_drift_is_third_order_16_pi_over_3_v_over_c_cubed():
    # The carried-forward place lags the true one by R phi^3 / 3, phi = 2 v / c_g, so the
    # drift is (16 pi / 3)(v / c_g)^3 an orbit, an estimate: doubling c_g divides it by 8
    fifty, _ = propagation.delayed_binary("carried forward", 50.0, 1.0, 4000)
    hundred, _ = propagation.delayed_binary("carried forward", 100.0, 1.0, 4000)
    assert 7.9 < (fifty - 1.0) / (hundred - 1.0) < 8.1  # third order; second would give 4
    assert abs((hundred - 1.0) * 1e6 - 16.0 * math.pi / 3.0) < 0.05  # 16.78 against 16.76


def test_the_instantaneous_field_errs_within_its_bound_at_every_speed():
    q = 1e-6
    for beta in (0.1, 0.5, 0.9):
        v = beta * retarded.LIGHT
        bound = propagation.instantaneous_field_bound(beta)
        for place in ((0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.6, 0.8, 0.0)):
            E = retarded.heaviside_field(q, (0.0, 0.0, 0.0), (v, 0.0, 0.0), place)
            C = retarded.coulomb_field(q, (0.0, 0.0, 0.0), place)
            gap = math.hypot(*(a.value - b.value for a, b in zip(E, C)))
            assert gap <= bound * math.hypot(*(c.value for c in C)) * (1.0 + 1e-12)
    assert propagation.instantaneous_field_bound(0.5) == pytest.approx(1.0 / 3.0)


def test_a_push_down_a_steel_ball_and_a_light_crossing_a_scene():
    assert propagation.rigid_push_bound(0.1, 5.0, 5.0) == pytest.approx(0.1)  # Tier 9's chain
    assert propagation.rigid_push_bound(1.0, 0.025, 5900.0) == pytest.approx(4.24e-6, rel=1e-3)
    light = propagation.crossing_ratio(100.0, retarded.LIGHT, 1.0)  # 100 m against a second
    assert light == pytest.approx(3.336e-7, rel=1e-3)
