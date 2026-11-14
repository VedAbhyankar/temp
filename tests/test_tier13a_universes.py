"""Tier 13a's alternate universes: each switch's refusal in our universe and its run in the bent one (A0.43).

One test per switch (A13a.0.2, A13a.2.1, A13a.2.2). Each states the refusal that stands in our universe and the
bent universe's run, in the vocabulary of the tier: a diffusivity, a divergence, a Reynolds number.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, decimal
from engine.tier13a_continuum import projection
from simulation.grid_field import SQUARE_METRE_PER_SECOND
from simulation.presets.tier13a_diffusion import DX, drop
from simulation.scene import Scene

NEGATIVE_D = decimal("-4.25e-10", SQUARE_METRE_PER_SECOND)
TICK = decimal("0.375", SECOND)  # r = -0.398: the explicit step is taken at |r| <= 1/2


def _grid(scene, scheme="explicit"):
    scene.add_field("grid", drop(0.0, cells=200), DX, TICK, NEGATIVE_D, scheme=scheme)


def test_a_diffusivity_below_zero_is_refused_in_our_universe_and_blows_up_in_a_bent_one():
    with pytest.raises(ValueError, match="A13a.0.2"):
        _grid(Scene())  # our universe: D above zero
    scene = Scene()
    scene.bend("A13a.0.2", "either")
    with pytest.raises(ValueError, match="A13a.0.4"):  # Crank-Nicolson keeps r above zero in every universe
        _grid(scene, "crank_nicolson")
    _grid(scene)
    start = max(q.value for q in scene.field_profile("grid")["c"])
    scene.stop_at_time(decimal("22.5", SECOND))
    scene.run()
    values = [abs(q.value) for q in scene.field_profile("grid")["c"]]
    assert max(values) > 1e6 * start  # the run has blown up: the highest mode grew at 1 + 4 |r| sin^2 a step
    with pytest.raises(ValueError, match="A13a.0.2"):  # unbending with the grid held is refused
        scene.unbend("A13a.0.2")


def test_a_vortex_without_the_projection_keeps_the_divergence_the_step_leaves():
    ours = Scene()
    ours.add_flow("v", kind="taylor_green", n=32)
    bent = Scene()
    bent.bend("A13a.2.1", False)
    bent.add_flow("v", kind="taylor_green", n=32)
    for scene in (ours, bent):
        scene.stop_at_time(decimal("1", SECOND))
        scene.run()
    assert ours.flow_readings("v")["max_divergence"].upper < 1e-10  # the projection removes it (A13a.2.1)
    assert bent.flow_readings("v")["max_divergence"].lower > 1.0  # past the vortex's own gradient of 1 per second
    with pytest.raises(ValueError, match="A13a.2.1"):  # the walled flows keep their pressure
        bent.add_flow("c", kind="cavity", n=8, Re=100.0, lid=Quantity(1.0, METRE_PER_SECOND))
    with pytest.raises(TypeError, match="A13a.2.1"):  # the engine's own check names a setting that is no rule
        projection.project(projection.taylor_green(8, 1.0), 1.0, projected="no")


def test_a_reynolds_number_below_zero_is_refused_in_our_universe_and_grows_in_a_bent_one():
    lid = Quantity(1.0, METRE_PER_SECOND)
    with pytest.raises(ValueError, match="A13a.2.2"):
        Scene().add_flow("c", kind="cavity", n=8, Re=-100.0, lid=lid)  # our universe: nu above zero
    scene = Scene()
    scene.bend("A13a.2.2", "either")
    scene.add_flow("c", kind="cavity", n=24, Re=-100.0, lid=lid)
    scene.stop_at_time(decimal("0.2", SECOND))
    scene.run()
    assert max(abs(p[2][0].value) for p in scene.flow_readings("c")["places"]) > 5.0  # beyond five times the lid's speed
