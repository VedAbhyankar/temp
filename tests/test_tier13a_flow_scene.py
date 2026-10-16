"""Tier 13a.2's flows in the Scene: a Scene step is the engine's own step, to 1e-12, for both kinds; the Scene refuses
the calls the assumptions forbid (A13a.1.1, A13a.2.1, A13a.2.2); the readings give each place's velocity as a Vector
and the divergence after the step.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, SECOND, decimal
from engine.tier13a_continuum import cavity, projection
from simulation.scene import Scene


def _run_to(scene, seconds):
    while scene.time.value < seconds - 1e-9:
        scene.step()
    return scene


def _largest_difference(a, b):
    return max(abs(x - y) for row_a, row_b in zip(a, b) for x, y in zip(row_a, row_b))


def test_the_vortex_scene_step_is_the_engines_projected_step_to_1e12():
    scene = Scene()
    scene.add_flow("vortex", kind="taylor_green", n=8)
    flow = scene.system("vortex")
    _run_to(scene, 2.0)
    assert flow.ticks >= 4
    h, dt = flow.h, flow.dt.value
    u = projection.taylor_green(8, h)
    for _ in range(flow.ticks):  # the engine's own step: the self-advection, then the projection (A13a.2.1)
        u = projection.project(projection.advect_self(u, h, dt), h)
    assert _largest_difference(flow.state.u, u.u) <= 1e-12
    assert _largest_difference(flow.state.v, u.v) <= 1e-12


def test_the_cavity_scene_step_is_the_engines_step_to_1e12():
    scene = Scene()
    scene.add_flow("cavity", kind="cavity", n=8, Re=100.0)
    flow = scene.system("cavity")
    _run_to(scene, 0.2)
    assert flow.ticks >= 4
    state = cavity.start(8, 100.0, 1.0, 1.0)
    for _ in range(flow.ticks):  # the engine's own step: predictor, SOR pressure, corrector (A13a.2.2)
        state = cavity.step(state, flow.dt.value)
    assert _largest_difference(flow.state.u, state.u) <= 1e-12
    assert _largest_difference(flow.state.v, state.v) <= 1e-12
    assert _largest_difference(flow.state.phi, state.phi) <= 1e-12


def test_the_cavity_refuses_a_step_past_the_explicit_bound():
    with pytest.raises(ValueError, match=r"A13a\.2\.2"):
        Scene().add_flow("cavity", kind="cavity", n=8, Re=100.0, dt=decimal("0.1", SECOND))


def test_the_vortex_refuses_a_courant_number_past_one():
    with pytest.raises(ValueError, match=r"A13a\.1\.1"):
        Scene().add_flow("vortex", kind="taylor_green", n=8, dt=decimal("1", SECOND))


def test_the_refusals_name_their_assumption():
    scene = Scene()
    with pytest.raises(ValueError, match=r"A13a\.2\.1"):
        scene.add_flow("v", kind="taylor_green", n=8, Re=100.0)
    with pytest.raises(ValueError, match=r"A13a\.2\.1"):
        scene.add_flow("v", kind="taylor_green", n=8, lid=decimal("1", METRE_PER_SECOND))
    with pytest.raises(ValueError, match="Reynolds"):
        scene.add_flow("c", kind="cavity", n=8)
    with pytest.raises(ValueError, match=r"A13a\.2\.2"):
        scene.add_flow("c", kind="cavity", n=3, Re=100.0)
    with pytest.raises(ValueError, match=r"A13a\.2\b"):
        scene.add_flow("c", kind="channel", n=8)
    assert scene.flow_names() == []  # a refused call leaves no system behind


def test_the_readings_give_each_places_velocity_as_a_vector_and_the_divergence_after_projection():
    scene = Scene()
    scene.add_flow("vortex", kind="taylor_green", n=8)
    flow = scene.system("vortex")
    _run_to(scene, 1.0)
    reading = scene.flow_readings("vortex")
    assert len(reading["places"]) == 64
    x, y, velocity = reading["places"][8 * 3 + 5]  # the place (3, 5)
    assert x.value == pytest.approx(3 * flow.h) and y.value == pytest.approx(5 * flow.h)
    assert velocity[0].value == flow.state.u[3][5] and velocity[1].value == flow.state.v[3][5]
    assert velocity[0].dimension == METRE_PER_SECOND
    assert reading["max_divergence"].value < 1e-10  # the projection's tolerance, 1e-12 per second (A13a.2.1)
    assert reading["predicted_divergence"].value > 1e-6  # the self-advection's divergence before it (A13a.2.1)


def test_the_cavity_readings_give_the_lid_speed_and_the_steady_rate():
    scene = Scene()
    scene.add_flow("cavity", kind="cavity", n=8, Re=100.0)
    _run_to(scene, 0.2)
    reading = scene.flow_readings("cavity")
    assert reading["lid"].value == 1.0 and reading["re"] == 100.0
    assert reading["rate"].value > 0.0 and reading["steady"] is False
    assert reading["predicted_divergence"] is None


def test_reset_returns_a_vortex_to_its_start():
    scene = Scene()
    scene.add_flow("vortex", kind="taylor_green", n=8)
    flow = scene.system("vortex")
    start = [list(row) for row in flow.state.u]
    _run_to(scene, 1.0)
    assert flow.ticks > 0
    flow.reset()
    assert flow.ticks == 0 and flow.state.u == start
