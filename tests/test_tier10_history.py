"""Tier 10's historical presets: Foucault's cellar, Kamerlingh Onnes's pendulum, Shinbrot's
double pendulum and Reich's fall, each at the sizes its source prints, each figure of the
record read back from its dataset and each run checked against its closed form.
"""

import math

from engine.tier0_kinematics_scalar import quantity
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from engine.tier10_analytical import catalog, integrators
from engine.tier10_analytical.coordinates import State
from simulation import presets, readings
from simulation.datasets import find
from simulation.presets import tier10_history as history

OMEGA = 7.292115e-5  # rad/s, IERS 2010
G = 3.986004418e14 / 6371008.8**2


def _trajectory(system, start, dt, span):
    """The run the way the scene logs it: times and [x, z] places, each step."""
    times, places, state = [], [], start
    for _ in range(int(span / dt) + 1):
        times.append(state.t)
        places.append(list(state.q))
        state = integrators.rk4(system, state, dt)
    return {"times": times, "q": places}


def _pendulum(length, latitude, amplitude, velocity=(0.0, 0.0), span=40.0):
    phi_a = math.radians(latitude)
    system = catalog.foucault_pendulum(
        length=decimal(str(length), quantity.METRE), latitude=decimal(repr(phi_a), quantity.DIMENSIONLESS)
    )
    return history.plane_rate(_trajectory(system, State([amplitude, 0.0], list(velocity), 0.0), 0.02, span))


def test_the_cellars_figures_are_the_notes_and_the_plane_turns_at_the_sine_law_less_airys_share():
    note = find("FOUCAULT_1851")
    assert float(note["The cave pendulum's wire"].value.value) == 2.0
    assert float(note["The cave pendulum's bob"].value.value) == 5.0
    latitude = float(note["The Observatoire's latitude, degrees north"].value.value)
    rate = _pendulum(2.0, latitude, 0.6)
    expected = -OMEGA * math.sin(math.radians(latitude)) * (1.0 - 0.375 * (0.6 / 2.0) ** 2)
    assert abs(rate / expected - 1.0) < 5e-4  # the next order in a/L is (a/L)^4 = 0.8%
    bound = -2.0 * math.pi / 86400.0  # one full turn in 24 hours
    assert abs(bound) > abs(rate)  # allowed by the cave's statement


def test_let_go_at_the_stars_rest_the_plane_turns_at_the_sine_law_with_no_airy_share():
    latitude, a = 53.2189, 0.3
    sine_law = -OMEGA * math.sin(math.radians(latitude))
    from_rest = _pendulum(1.5, latitude, a)
    among_stars = _pendulum(1.5, latitude, a, velocity=(0.0, -1.7521e-5))
    assert abs(from_rest / (sine_law * (1.0 - 0.375 * (a / 1.5) ** 2)) - 1.0) < 2e-4
    assert abs(among_stars / sine_law - 1.0) < 2e-4
    assert abs(from_rest / among_stars - 0.985) < 2e-4  # Airy's 1.5% of 0.3 m on 1.5 m


def test_a_ball_lands_east_of_the_plumb_line_by_the_closed_form_at_reichs_and_halls_depths():
    for latitude, depth in ((50.92, 158.5), (42.38, 23.0)):
        system = catalog.eastward_fall(latitude=decimal(repr(math.radians(latitude)), quantity.DIMENSIONLESS))
        state, dt = State([0.0, depth, 0.0], [0.0, 0.0, 0.0], 0.0), 0.005
        while True:
            after = integrators.rk4(system, state, dt)
            if after.q[1] <= 0.0:
                break
            state = after
        u = state.q[1] / (state.q[1] - after.q[1])
        east = state.q[0] + u * (after.q[0] - state.q[0])
        closed = 2.0 * math.sqrt(2.0) / 3.0 * OMEGA * math.cos(math.radians(latitude)) * depth**1.5 / math.sqrt(G)
        assert 0.0 < east / closed - 1.0 < 2e-3  # the plumb line's pull is smaller by the centrifugal share


def test_the_falls_figures_name_their_sources_and_stay_statements():
    for measurement in find("EASTWARD_FALL").measurements.values():
        assert measurement.source.citation and measurement.source.where and measurement.source.url
        assert measurement.sigma is None and measurement.basis == "unknown"
    assert float(find("EASTWARD_FALL")["Reich's shaft, depth"].value.value) == 158.5
    assert float(find("EASTWARD_FALL")["Hall's tower, height"].value.value) == 23.0


def test_shinbrots_twins_part_and_the_row_sets_lambda_beside_the_measurement():
    preset = presets.find_preset("SHINBROTS_DOUBLE_PENDULUM")
    scene = presets.load(preset)
    scene.run(decimal("2", SECOND))
    [row] = readings.twins(scene)
    at_two = min(row["history"], key=lambda point: abs(point[0] - 2.0))[1]
    assert 1.8e-7 < at_two < 2.0e-7  # 1.9163e-7 at 2 s, from 1e-9 at 0
    chaos = find("CHAOS")
    assert chaos["Shinbrot's double pendulum, lambda"].basis == "standard"
    lam = history.growth_rate(scene, 1e-9, 1e-6)
    assert 2.0 < lam < 3.5  # the engine's equal point bobs, not Shinbrot's bars (7.5 +- 1.5)


def test_the_four_presets_are_registered_at_tier_10_and_all_but_onnes_set_a_record_beside_the_run():
    for key in ("FOUCAULTS_CELLAR", "SHINBROTS_DOUBLE_PENDULUM", "REICH_MINE_SHAFT"):
        preset = presets.find_preset(key)
        assert preset.tier == 10 and preset.evidence is not None
    assert presets.find_preset("KAMERLINGH_ONNES_1879").tier == 10
