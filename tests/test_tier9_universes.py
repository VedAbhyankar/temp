"""Tier 9's alternate universes: a spring whose stiffness is below zero (A9.1 bent), and a
chain whose speed of sound outruns light (A9.26 bent). Each is refused in our universe by
the check that cites its id, and runs where the scene bends it (A0.43)."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier9_oscillation.units import LIGHT, STIFFNESS
from simulation import presets, readings
from simulation.scene import Scene

STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def _block(scene, stiffness):
    """1 kg nudged 1 mm off the rest length of a 1 m spring to the origin, on the x axis."""
    block = scene.add_body("Block", x=Vector2(decimal("1.001", METRE), 0.0 * METRE), v=STILL,
                           mass=decimal("1", KILOGRAM))  # fmt: skip
    scene.add_spring("Spring", block.id, decimal(stiffness, STIFFNESS),
                     anchor=Vector2(0.0 * METRE, 0.0 * METRE), rest_length=decimal("1", METRE))  # fmt: skip
    return block


def test_a_negative_stiffness_is_refused_in_our_universe_and_runs_away_as_cosh_in_one_that_bends_a9_1():
    scene = Scene()
    scene.set_axes(2)
    with pytest.raises(ValueError, match=r"A9\.1"):
        _block(scene, "-100")
    scene.bend("A9.1", "either sign")
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_integrator("velocity verlet")
    block = _block(scene, "-100")
    scene.stop_at_time(decimal("0.5", SECOND))
    scene.run()
    # The law: x - 1 m = 1 mm cosh(lambda t), lambda = sqrt(|k|/m) = 10 per second, 74.2099 mm
    # at t = 0.5 s. Velocity Verlet on x'' = lambda^2 x from rest gives exactly
    # x_n = x_0 cosh(n theta), cosh theta = 1 + (lambda h)^2 / 2, so theta = lambda h (1 -
    # (lambda h)^2 / 24 + ...) and the run falls short of the law by at most
    # x_0 sinh(lambda t) lambda t (lambda h)^2 / 24 = 0.0742 * 5 * 1e-6 / 24 = 1.5e-8 m.
    stretch = block.particle.x[0].value - 1.0
    # Each of the 5000 steps rounds a place near 1 m by at most 1.1e-16 m, which grows by at
    # most cosh 5 = 74.2 after it: 5000 * 1.1e-16 * 74.2 = 4.1e-11 m in all.
    theta = 2.0 * math.asinh(10.0 * 1e-4 / 2.0)  # cosh theta = 1 + 2 sinh^2(theta / 2)
    assert abs(stretch - 0.001 * math.cosh(5000 * theta)) < 4.1e-11
    assert abs(stretch - 0.001 * math.cosh(5.0)) < 0.001 * math.sinh(5.0) * 5.0 * 1e-6 / 24.0 * 1.01
    with pytest.raises(ValueError, match=r"A9\.1"):
        scene.unbend("A9.1")


def test_a_chain_whose_sound_outruns_light_is_refused_in_our_universe_and_runs_in_one_that_bends_a9_26():
    def chain(scene):
        # 5 beads of 1 kg over 4 m: a = 1 m, and a sqrt(k/m) = 10 c needs k = m (10 c / a)^2.
        bead, spacing = decimal("1", KILOGRAM), decimal("1", METRE)
        stiffness = bead * (LIGHT * 10.0 / spacing) * (LIGHT * 10.0 / spacing)
        end = Vector2(decimal("4", METRE), 0.0 * METRE)
        return scene.add_chain("Rod", 5, Vector2(0.0 * METRE, 0.0 * METRE), end, bead, stiffness)

    scene = Scene()
    scene.set_axes(2)
    with pytest.raises(ValueError, match=r"A9\.26"):
        chain(scene)
    scene = Scene()
    scene.set_axes(2)
    scene.bend("A9.26", "any speed")
    ids = chain(scene)
    assert len(ids) == 5
    with pytest.raises(ValueError, match=r"A9\.26"):
        scene.unbend("A9.26")


def test_the_rod_to_the_moon_moves_its_far_end_before_light_could_reach_it():
    scene = presets.load(presets.find_preset("SOUND_FASTER_THAN_LIGHT"))
    assert scene.bends() == {"A9.26": "any speed"}
    scene.run()
    (row,) = readings.event_rows(scene)
    window = row["window"]
    # L / (10 c) = 0.128222 s; a chain of 20 beads spreads the blow, so 1 m comes a little early.
    assert 0.1 < window["value"] - window["radius"]
    assert window["value"] + window["radius"] < 0.128222 + 0.001
    assert window["value"] + window["radius"] < 384400000.0 / LIGHT.value  # before light
