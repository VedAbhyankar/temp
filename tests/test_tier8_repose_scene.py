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
