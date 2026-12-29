"""Tier 13b: the barn and the pole. Doors that shut together in the barn's frame shut 57.7750 ns
apart in the pole's, at the pole's two ends, 20 m apart; the pair's order depends on the frame,
and the spacetime diagram carries the two events into any frame (A13.21, A13.22)."""

import pytest

from simulation import presets
from simulation.observables import readings


def test_the_doors_shut_together_in_the_barn_and_fifty_eight_ns_apart_on_the_pole():
    scene = presets.load(presets.find_preset("BARN_AND_POLE"))
    scene.run()
    assert all(o.validated for o in scene.occurrences()) and len(scene.occurrences()) == 2
    v = scene.objects()[2].particle.v
    seen = scene.events(v)
    (t_near, x_near), (t_far, x_far) = seen["Near door shuts"], seen["Far door shuts"]
    gap = t_near - t_far
    assert abs(gap.value - 2 * 0.8660254037844386 * 10 / 299792458) < 1e-17  # 57.7750 ns
    assert abs((x_far - x_near)[0].value - 20.0) < 1e-9
    assert scene.order("Near door shuts", "Far door shuts") == ("depends on the frame", "spacelike")
    lines = readings.spacetime(scene, v)
    dot = lines["event: Far door shuts"]
    assert dot["event"] and abs(dot["points"][0][0] - 299792458 * t_far.value) < 1e-6


def test_a_rigid_pole_is_refused_and_its_rear_cannot_learn_of_the_stop_before_light_could_tell_it():
    from mathematics.core.quantity import METRE, decimal
    from mathematics.geometry.vector import Vector2
    from mathematics.core.units_dynamics import KILOGRAM
    from physics.rotation.shapes import Box
    from simulation.spacetime.relativity import RelativityError

    scene = presets.load(presets.find_preset("BARN_AND_POLE"))
    still = scene.objects()[0].start[1]
    pole = Box(decimal("20", METRE), decimal("0.1", METRE))
    with pytest.raises(RelativityError, match="A13.14"):
        scene.add_rigid_body("Rigid pole", Vector2(0.0 * METRE, 0.0 * METRE), still,
                             decimal("1", KILOGRAM), pole)  # fmt: skip
    seen = scene.events()
    (t_stop, x_stop), (t_heard, x_heard) = seen["Far door shuts"], seen["Rear first hears"]
    beta = 0.8660254037844386
    assert abs((t_heard - t_stop).value - 10 / (299792458 * (1 + beta))) < 1e-17  # 17.8756 ns
    assert abs(x_heard[0].value - 10 * beta / (1 + beta)) < 1e-9  # 4.64102 m: the rear runs on
    assert scene.order("Far door shuts", "Rear first hears")[1] == "undecided"  # on light's cone
