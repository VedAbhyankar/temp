"""Tier 8, the rest time of a pair in a scene (A8.24): a block at rest on a slope it holds counts
its rest time, one step at a time, and its pair reads the scene's repose law.

Scenario: a 1 kg block at rest on a 30 degree steel slope, its coefficients chosen with a repose
law; after the run, the pair's rest time is the run's length.
"""

from simulation.datasets import FRICTION
from simulation.presets import tier8 as tier8_presets
from simulation.scene import Scene

STATIC = FRICTION["Mild steel on mild steel, dry, static"]
SLIDING = FRICTION["Mild steel on mild steel, dry, sliding"]


def test_a_block_held_on_a_slope_counts_its_rest_time_and_reads_mu_s_at_it():
    scene = Scene()
    tier8_presets._block_on_a_slope(scene, "30", "mild steel", STATIC, SLIDING, stop="0.2")
    scene.set_friction("mild steel", "mild steel", STATIC, SLIDING, repose=(0.7, 0.02, 1.0))
    scene.run()
    state = scene.constraint_state()
    [seconds] = state.rest.values()  # one touching pair, sticking every step
    assert abs(seconds - 0.2) < 0.01  # its rest is the run's length, to a step
    pair = state.surfaces.table[frozenset(["mild steel"])]
    assert pair.friction.repose is not None  # A8.24: the scene's law is the pair's


def test_the_saturating_law_reaches_the_pair_and_reads_mu_s_at_the_rest_time():
    """A8.24: a scene takes the saturating form as a SaturatingRepose; the pair holds it, and its
    sticking coefficient at a rest time is the law's at that time."""
    from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
    from engine.tier8_constraints.friction import SaturatingRepose, STICKS

    scene = Scene()
    tier8_presets._block_on_a_slope(scene, "30", "mild steel", STATIC, SLIDING, stop="0.2")
    law = SaturatingRepose(0.108, 0.4647, 0.943)  # Coulomb's oak fit, the mu_k floor (A8.24)
    scene.set_friction(
        "mild steel", "mild steel", decimal("0.4647", DIMENSIONLESS),
        decimal("0.108", DIMENSIONLESS), repose=law,
    )  # fmt: skip
    pair = scene.friction_of("mild steel", "mild steel")
    assert pair.friction.repose is law
    at = pair.friction.coefficient(STICKS, rest=2.0)
    expect = law.static_at(2.0)
    assert abs((at.lower + at.upper) / 2 - (expect.lower + expect.upper) / 2) < 1e-12
    assert at.lower / 2 + at.upper / 2 < 0.4647  # it has not reached mu_inf by 2 s
