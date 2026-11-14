"""Tier 7's ice spheres (A7.23): each impact's e read against Bridges, Hatzes and Lin's law, and
the constant e beside it. Each test runs its preset to the stop the preset sets; the explainers'
numbers are tools/run_preset.py's.
"""

import functools

from simulation import presets
from simulation.datasets import ice_restitution as ice

G = 9.82022  # m/s^2: the planet's pull at the floor, from the runs


@functools.lru_cache(maxsize=None)  # one run of each preset, shared by the tests (about a minute)
def _impacts(key):
    """Each approaching impact of the moving bodies, as (name, v_n, e read, speed after), in order."""
    scene = presets.load(presets.find_preset(key))
    assert scene.run(), f"{key} never reached its stop"  # run() stops at the stop, not step()
    names = {o.id: o.name for o in scene.objects()}
    found = []
    for record in scene.contacts():
        for body_id in record.moving_ids:
            before = record.velocities_before[body_id][0][1].value
            after = record.velocities_after[body_id][0][1].value
            if before < 0.0:
                found.append((names[body_id], -before, -after / before, after))
    return found


def _ball(impacts, name):
    return [(v, e, after) for n, v, e, after in impacts if n == name]


def test_each_impact_of_the_sphere_reads_the_law_at_its_own_normal_speed():
    law = ice.ice_law()
    ball = _ball(_impacts("ICE_SPHERES_AND_SATURNS_RINGS"), "Ice sphere")
    assert len(ball) == 4  # the impacts down to 0.05 cm/s, the law's stated range
    for v, e, _ in ball:
        assert v >= 0.05 * 0.01  # A7.23: every impact the run shows is in the stated range
        assert abs(e - law.value(v)) < 3e-4  # read at the impact's speed, to the step's rounding


def test_the_sphere_heights_follow_e_squared_at_each_bounce_and_are_not_geometric():
    ball = _ball(_impacts("ICE_SPHERES_AND_SATURNS_RINGS"), "Ice sphere")
    ratios = [after / v for v, _, after in ball]  # speed after over speed before
    heights = [(after * after) / (2 * G) for _, _, after in ball]
    assert abs(heights[0] / 1.27e-6 - ball[0][1] ** 2) < 0.01  # from the drop, 1.27 µm
    assert ratios[0] < ratios[1] < ratios[2] < ratios[3]  # e rises as the speed falls (A7.23): each bounce keeps more
    assert heights[2] / heights[1] > 0.3 and heights[1] / heights[0] < 0.25  # not a fixed ratio


def test_the_constant_sphere_bounces_geometrically_with_a_fixed_ratio_of_0_16():
    ball = _ball(_impacts("ICE_LAW_BESIDE_CONSTANT_E"), "Constant e = 0.4")
    assert len(ball) >= 3
    for v, e, after in ball:
        assert abs(e - 0.4) < 1e-9  # the pair's own restitution, at every impact (A7.14)
    heights = [(after * after) / (2 * G) for _, _, after in ball]
    for k in range(1, 3):
        assert abs(heights[k] / heights[k - 1] - 0.16) < 0.01


def test_the_law_sphere_beside_the_constant_one_bounces_differently():
    impacts = _impacts("ICE_LAW_BESIDE_CONSTANT_E")
    law_ball = _ball(impacts, "Speed-dependent e")
    constant = _ball(impacts, "Constant e = 0.4")
    assert law_ball[0][0] == constant[0][0]  # the same first impact, 0.50 cm/s
    assert abs(law_ball[0][1] - 0.3778) < 3e-4 and abs(law_ball[1][1] - 0.4780) < 3e-4
    assert abs(law_ball[1][1] - 0.4) > 0.05  # the second impact's e differs from the constant's
