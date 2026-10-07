"""Tier 13b: the barn and the pole. Doors that shut together in the barn's frame shut 57.7750 ns
apart in the pole's, at the pole's two ends, 20 m apart; the pair's order depends on the frame,
and the spacetime diagram carries the two events into any frame (A13.21, A13.22)."""

from simulation import presets, readings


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
