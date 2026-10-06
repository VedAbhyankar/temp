"""Tier 10 - twins, the Lyapunov exponent and the horizon: the spec's second scenario.

Two double pendulums, 1 kg bobs on 1 m links in the Earth's pull, released at 120 degrees
and 120 degrees, the twin's first angle 10^-9 rad more. They move as one for seconds (at
2 s the separation is 1.2 x 10^-8), then part: theta_2 is 1 rad apart near 15 to 17 s
and the pair's range of theta_2 spans a full turn soon after, the horizon. Benettin's
method reads lambda = 1.27 s^-1 over 30 s at 5 ms, positive beyond twice the spread of its
windows; the horizon it predicts, ln(10^9) / lambda = 20.723 / lambda, is the 1 rad moment
within a few seconds. Released at 10 degrees, the motion is regular and lambda tends to
zero as ln(t) / t: below a tenth of the chaotic one.

Equal starts give equal runs (A0.4): a twin with no offset never parts, and Benettin's
method refuses it (A10.11).
"""

import math

import pytest

from engine.tier10_analytical import chaos, integrators
from engine.tier10_analytical.coordinates import State

from test_tier10_lagrangian import double_pendulum

DT = 0.005


def released(system, degrees):
    return system.to_phase(State([math.radians(degrees)] * 2, [0.0, 0.0], 0.0))


def test_twins_released_at_120_degrees_move_as_one_then_part_by_a_full_turn():
    system = double_pendulum()
    step = integrators.phase_step(system, "rk4", DT)
    start = released(system, 120.0)
    history = chaos.twin_run(step, start, chaos.offset(start, 0, 1e-9), round(22.0 / DT), 4)
    at_2_s = [chaos.separation(a, b) for t, a, b in history if abs(t - 2.0) < 1e-9][0]
    assert 1e-9 < at_2_s < 1e-7
    spans = [(t, min(a.q[1], b.q[1]), max(a.q[1], b.q[1])) for t, a, b in history]
    apart, turn = chaos.horizon(spans, 1.0), chaos.horizon(spans)
    assert 12.0 < apart < turn < 22.0


def test_benettins_lambda_is_positive_at_120_degrees_and_near_zero_at_10():
    system = double_pendulum()
    step = integrators.phase_step(system, "rk4", DT)
    renormalizations = round(30.0 / (20 * DT))
    wild = chaos.lyapunov_estimate(step, released(system, 120.0), 1e-9, DT, 20, renormalizations, 5)
    assert 1.0 < wild.value < 1.6 and wild.value > 2.0 * wild.spread
    assert 12.0 < chaos.predicted_horizon(1e-9, wild.value) < 21.0
    calm = chaos.lyapunov_estimate(step, released(system, 10.0), 1e-9, DT, 20, renormalizations, 5)
    assert abs(calm.value) < 0.1 * wild.value


def test_a_twin_with_no_offset_never_parts_and_benettin_refuses_it():
    system = double_pendulum()
    step = integrators.phase_step(system, "rk4", DT)
    start = released(system, 120.0)
    history = chaos.twin_run(step, start, chaos.offset(start, 0, 0.0), 400)
    assert all(chaos.separation(a, b) == 0.0 for _, a, b in history)  # A0.4
    with pytest.raises(ValueError, match="A10.11"):
        chaos.benettin(step, start, 0.0, 20, 2)
