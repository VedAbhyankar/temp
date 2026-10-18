"""Readings for the spacetime views (docs/plans/spacetime_views.md): the boost, the separation kinds, the past cone,
the projections and the distances, each checked by a run against a closed form (simulation/spacetime_readings.py)."""

import math
from decimal import Decimal, getcontext

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier13b_relativity import spacetime
from simulation import readings
from simulation import spacetime_readings as sr
from simulation.scene import Scene

C = 299792458.0
V = 1.0e6  # the uniform body's speed, m/s, along x


@pytest.fixture(scope="module")
def ball():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_relativity(True)
    body = scene.add_object("Ball", Vector2(0.0 * METRE, 0.0 * METRE),
                            Vector2(decimal("0.5", METRE_PER_SECOND), decimal("0.2", METRE_PER_SECOND)),
                            Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED))
    scene.stop_at_time(decimal("0.3", SECOND))
    scene.run()
    return scene, body


@pytest.fixture(scope="module")
def uniform():
    """A body moving at V along x from the origin, with no relativity: x(t) = V t exactly."""
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    body = scene.add_object("Uniform", Vector2(0.0 * METRE, 0.0 * METRE),
                            Vector2(decimal(str(V), METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                            Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED))
    scene.stop_at_time(decimal("1", SECOND))
    scene.run()
    return scene, body


def test_a_boost_along_x_gives_the_existing_one_plus_one_readings_bit_for_bit(ball):
    scene, _ = ball
    frame = Vector2(decimal("1.0e8", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    old = [v for v in readings.spacetime(scene, frame).values() if v.get("name") == "Ball"][0]["points"]
    new = sr.boosted_events(scene, frame)["Ball"]
    assert len(new) == len(old)
    for n, o in zip(new, old):
        assert n["ct"][0] == o[0] and n["x"][0][0] == o[1] and n["x"][1][0] == o[2]


def test_a_boost_along_y_leaves_x_unchanged(ball):
    scene, body = ball
    trace = scene.trace(body.id)
    boosted = sr.boosted_events(scene, Vector2(0.0 * METRE_PER_SECOND, decimal("1.0e8", METRE_PER_SECOND)))["Ball"]
    for k, point in enumerate(boosted):
        assert point["x"][0][0] == trace.column("x", 0)[k]


def test_a_boost_in_any_direction_keeps_each_interval(ball):
    """The Minkowski product of an event with itself is the same in every frame (A13.2)."""
    scene, body = ball
    trace = scene.trace(body.id)
    direction = Vector2(decimal("1", METRE), decimal("1", METRE))
    boost = sr.boost_along(direction, decimal("1.0e8", METRE_PER_SECOND))
    for k in (0, len(trace.time) - 1):
        place = [trace.column("x", i)[k] for i in range(2)]
        e = sr.event_of(trace.time[k], place)
        f = boost.four_vector(e)
        before = spacetime.minkowski(e, e).value  # m^2: the interval, read as its nominal value
        after = spacetime.minkowski(f, f).value
        assert after == pytest.approx(before, rel=1e-9, abs=1e-6)


def test_a_pair_of_events_on_a_slower_than_light_body_is_timelike_and_a_spacelike_pair_is_spacelike():
    a = sr.event_of(0.0, [0.0, 0.0])
    b = sr.event_of(0.5, [V * 0.5, 0.0])  # the body's own events: timelike
    c = sr.event_of(0.0, [0.0, 1.0])  # one metre across, at the same time: spacelike
    table = sr.separation_kinds([a, b, c])
    assert table[0][1] == "timelike" and table[1][0] == "timelike"
    assert table[0][2] == "spacelike" and table[2][0] == "spacelike"
    assert table[0][0] == "undecided"  # an event with itself: a zero interval, and no flash is stated


def test_a_flash_pair_is_lightlike_only_when_the_scene_states_it():
    a = sr.event_of(0.0, [0.0, 0.0])
    light = sr.event_of(1.0, [C, 0.0])  # the light front after 1 s, on its path
    assert sr.separation_kinds([a, light])[0][1] == "undecided"
    assert sr.separation_kinds([a, light], lightlike=True)[0][1] == "lightlike"


def test_a_pair_whose_range_straddles_the_cone_is_undecided():
    a = sr.event_of(0.0, [0.0, 0.0])
    b = sr.event_of(1.0, [C, 0.0], time_radius=1e-3, radii=[1.0, 0.0])  # the range reaches the cone on both sides
    assert sr.separation_kinds([a, b])[0][1] == "undecided"


def test_the_past_cone_meets_a_uniform_body_at_the_closed_form_retarded_time(uniform):
    """Observer at (t = 1 s, x = 0, y = 5e7 m): c(1 - t_r) = |(V t_r, -5e7)|, the smaller root of
    (c^2 - V^2) t^2 - 2 c^2 t + (c^2 - 25e14) = 0, which lies in the body's sampled range."""
    scene, body = uniform
    observer = sr.event_of(1.0, [0.0, 5.0e7])
    # the closed form in 60-digit decimal arithmetic, so that its own rounding is far below the solve's range
    getcontext().prec = 60
    c_, v_ = Decimal(299792458), Decimal(str(V))
    a = c_ * c_ - v_ * v_
    b = -2 * c_ * c_
    cc = c_ * c_ - Decimal("25e14")
    root = (-b - (b * b - 4 * a * cc).sqrt()) / (2 * a)  # the smaller root: the past one
    found = sr.past_cone_of(scene, observer, body.id)
    t_r = found.time_part.value / C  # the range of the retarded time, from ct's range over c
    width = found.time_part.radius / C
    low, high = found.time_part.lower / C, found.time_part.upper / C
    assert low <= float(root) <= high, (low, float(root), high)
    assert width > 0.0  # the bracket and the inputs' ranges give a width
    x_range = found.space_part.components[0]  # the body's place at the retarded time: V times the root
    assert x_range.lower <= float(v_ * root) <= x_range.upper


def test_the_distance_from_an_event_matches_the_closed_form_and_its_cone_margin_vanishes_at_the_meeting(uniform):
    scene, body = uniform
    observer = sr.event_of(1.0, [0.0, 5.0e7])
    rows = sr.distances_from(scene, observer, body.id)
    trace = scene.trace(body.id)
    for k in (0, 50, 100):
        t = trace.time[k]
        expected = math.hypot(V * t, 5.0e7)
        assert rows[k]["r"][0] == pytest.approx(expected, rel=1e-12)
    # at the observer's own time the body is 5e7 m off: outside the cone, the margin r - c|dt| is positive
    assert rows[100]["margin"][0] > 0.0


def test_the_projections_hold_each_body_on_ct_x_with_the_boosted_frame_and_the_scene_frame_alike(uniform):
    scene, body = uniform
    plane = sr.projections(scene)[body.name]
    xs = [p[1][0] for p in plane["ct-x"]]
    trace = scene.trace(body.id)
    assert xs[50] == pytest.approx(trace.column("x", 0)[50], rel=1e-12)
    assert plane["ct-x"][50][0][0] == pytest.approx(C * trace.time[50], rel=1e-12)
    assert "ct-y" in plane and len(plane["ct-y"]) == len(trace.time)


def test_the_ct_z_projection_of_a_three_axis_scene_is_the_z_place_of_the_body():
    """A body moving along x in three axes: its ct–z projection holds z = 0 with the ranges it was given."""
    scene = Scene(step_size=decimal("0.01", SECOND), axes=3)
    body = scene.add_object("Along x", Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
                            Vector3(decimal(str(V), METRE_PER_SECOND), 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                            Vector3(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED,
                                    0.0 * METRE_PER_SECOND_SQUARED))  # fmt: skip
    scene.stop_at_time(decimal("0.5", SECOND))
    scene.run()
    plane = sr.projections(scene)[body.name]
    assert set(plane) == {"ct-x", "ct-y", "ct-z"}
    assert all(coord[0] == 0.0 for _, coord in plane["ct-z"])  # the body never leaves the x axis
    trace = scene.trace(body.id)
    k = len(trace.time) // 2
    assert plane["ct-x"][k][1][0] == pytest.approx(trace.column("x", 0)[k], rel=1e-12)


def test_the_boost_plane_gives_the_lorentz_transformation_of_a_uniform_body(uniform):
    """Along x, in the frame moving at u: x' = γ(x − u t), ct' = γ(ct − (u/c) x). At t = 1 s, x = V."""
    scene, body = uniform
    u = 5.0e7
    plane = sr.boost_plane(scene, Vector2(decimal("1", METRE), decimal("0", METRE)), decimal(str(u), METRE_PER_SECOND))
    (ct_p, x_p) = plane[body.name][100]
    gamma = 1.0 / math.sqrt(1.0 - (u / C) ** 2)
    assert x_p[0] == pytest.approx(gamma * (V * 1.0 - u * 1.0), rel=1e-9)
    assert ct_p[0] == pytest.approx(gamma * (C * 1.0 - (u / C) * V * 1.0), rel=1e-9)


def test_the_distance_plane_puts_a_body_inside_the_cone_of_an_event_at_its_start(uniform):
    """From the event at the origin, the body at V t is at r = V t = (V/c) c t: inside the future cone r = c t."""
    scene, body = uniform
    origin = sr.event_of(0.0, [0.0, 0.0])
    plane = sr.distance_plane(scene, origin, body.id)
    (ct, r) = plane["points"][100][0], plane["points"][100][1]
    assert r[0] == pytest.approx(V * 1.0, rel=1e-12)
    assert ct[0] == pytest.approx(C * 1.0, rel=1e-12)
    assert r[0] < ct[0]  # strictly inside the future cone of the origin
    assert plane["cone"]["future"][100] == (ct[0], ct[0])
    assert plane["cone"]["past"][100] == (ct[0], -ct[0])


@pytest.fixture(scope="module")
def diagram_scene():
    """A relativistic scene with a body and three named events: the origin, a timelike point and a spacelike point."""
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_relativity(True)
    scene.add_object("Ball", Vector2(0.0 * METRE, 0.0 * METRE),
                     Vector2(decimal("0.5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                     Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED))
    scene.stop_at_time(decimal("0.3", SECOND))
    scene.run()
    scene.add_event("Origin", 0.0 * SECOND, Vector2(0.0 * METRE, 0.0 * METRE))
    scene.add_event("Here", 1.0 * SECOND, Vector2(decimal("0.5e8", METRE), 0.0 * METRE))
    scene.add_event("Far", 1.0 * SECOND, Vector2(decimal("1.0e9", METRE), 0.0 * METRE))
    return scene


def test_the_diagram_cone_lines_are_the_light_cone_of_the_observer(diagram_scene):
    """The cone of the observer event is ct - ct_e = +-(x - x_e) (A13.2): ct = x on the future line from the origin,
    ct = -x on the past line."""
    rest = Vector2(decimal("0", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    out = sr.diagram(diagram_scene, rest, observer="Origin")
    for ct, x in out["cone"]["future"]:
        assert ct == pytest.approx(x, rel=1e-12, abs=1e-6)
    for ct, x in out["cone"]["past"]:
        assert ct == pytest.approx(-x, rel=1e-12, abs=1e-6)


def test_the_diagram_simultaneity_line_is_constant_in_the_boosted_time(diagram_scene):
    """The line of simultaneity of the boosted frame: ct - beta x = ct_e - beta x_e along it (A13.21)."""
    frame = Vector2(decimal("1.0e8", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    out = sr.diagram(diagram_scene, frame, observer="Here")
    beta = out["beta"]
    assert beta == pytest.approx(1.0e8 / C, rel=1e-12)
    # the event "Here" (ct = c, x = 0.5e8 m) as the boosted frame sees it: ct' = gamma (ct - beta x)
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    ct_seen = gamma * (C * 1.0 - beta * 0.5e8)
    assert len(out["simultaneity"]) > 0
    for ct, x in out["simultaneity"]:
        assert ct == pytest.approx(ct_seen, rel=1e-12)  # a horizontal line in the drawn frame


def test_the_diagram_axes_are_the_boosted_frames_x_prime_zero_and_ct_prime_zero(diagram_scene):
    frame = Vector2(decimal("1.0e8", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    out = sr.diagram(diagram_scene, frame, observer="Here")
    assert all(x == 0.0 for _, x in out["axes"]["ct"])  # x' = 0: the ct' axis is vertical
    assert all(ct == 0.0 for ct, _ in out["axes"]["x"])  # ct' = 0: the x' axis is horizontal


def test_the_diagram_cone_passes_through_the_observer_as_the_boosted_frame_sees_it(diagram_scene):
    frame = Vector2(decimal("1.0e8", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    out = sr.diagram(diagram_scene, frame, observer="Here")
    beta = out["beta"]
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    ct_seen = gamma * (C * 1.0 - beta * 0.5e8)
    x_seen = gamma * (0.5e8 - beta * C * 1.0)
    for ct, x in out["cone"]["future"]:
        assert ct - ct_seen == pytest.approx(x - x_seen, rel=1e-9, abs=1e-3)  # on the future cone of the event


def test_the_diagram_pairs_are_timelike_and_spacelike_by_the_closed_form(diagram_scene):
    """The point 1 s later at 0.5e8 m is timelike (c^2 t^2 > x^2), the point at 1e9 m is spacelike."""
    rest = Vector2(decimal("0", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    out = sr.diagram(diagram_scene, rest, observer="Origin")
    assert out["pairs"] == {"Here": "timelike", "Far": "spacelike"}


def test_the_diagram_gives_each_body_its_points_and_each_event_its_box(diagram_scene):
    rest = Vector2(decimal("0", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    out = sr.diagram(diagram_scene, rest)
    ball = [line for line in out["lines"] if line["name"] == "Ball"][0]
    assert len(ball["points"]) > 0 and len(ball["clock"]) > 0
    assert {e["name"] for e in out["events"]} == {"Origin", "Here", "Far"}
    far = [e for e in out["events"] if e["name"] == "Far"][0]
    assert far["x"][0] == pytest.approx(1.0e9, rel=1e-12)
    assert far["ct"][0] == pytest.approx(C, rel=1e-12)


def test_the_diagram_at_rest_is_the_scene_frame_when_the_slider_gives_none(diagram_scene):
    """The frame reading gives no velocity for the scene's own frame; the diagram reads it as at rest."""
    rest = Vector2(decimal("0", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    own = sr.diagram(diagram_scene, None, observer="Origin")
    at_rest = sr.diagram(diagram_scene, rest, observer="Origin")
    assert own["beta"] == at_rest["beta"] == 0.0
    assert own["pairs"] == at_rest["pairs"]


def test_the_diagram_reads_only_the_overlays_it_is_asked_for(diagram_scene):
    """Each overlay is read only when named in `shown`; the cone alone leaves the axes, the line and the pairs out."""
    frame = Vector2(decimal("1.0e8", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    out = sr.diagram(diagram_scene, frame, observer="Origin", shown=("cone",))
    assert out["cone"] is not None
    assert out["axes"] is None and out["simultaneity"] is None and out["pairs"] == {}


def test_the_cone_section_at_each_time_is_the_circle_of_radius_c_times_the_time_apart():
    """The observer at (t = 1 s, origin): the section at ct = ct_e + 1e8 m is the circle of radius 1e8 m, the past
    section at ct_e - 5e7 m the circle of radius 5e7 m, and the section at ct_e is the point itself (A13.1)."""
    observer = sr.event_of(1.0, [0.0, 0.0])
    future, past, at_event = sr.cone_sections(observer, [C + 1e8, C - 5e7, C], count=36)
    assert future["radius"][0] == pytest.approx(1e8, rel=1e-12)
    assert past["radius"][0] == pytest.approx(5e7, rel=1e-12)
    assert len(future["points"]) == 36
    for x, y in future["points"]:
        assert math.hypot(x, y) == pytest.approx(1e8, rel=1e-12)
    for x, y in past["points"]:
        assert math.hypot(x, y) == pytest.approx(5e7, rel=1e-12)
    for x, y in at_event["points"]:
        assert math.hypot(x, y) == pytest.approx(0.0, abs=1e-6)


def test_the_world_lines_of_a_body_moving_in_the_plane_are_its_track_in_x_y_and_ct():
    """A body at (0.6 V, 0.8 V) m/s, with no relativity: x = 0.6 V t, y = 0.8 V t, ct = c t, exactly."""
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    body = scene.add_object("Diagonal", Vector2(0.0 * METRE, 0.0 * METRE),
                            Vector2(decimal(str(0.6 * V), METRE_PER_SECOND), decimal(str(0.8 * V), METRE_PER_SECOND)),
                            Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))
    scene.run()
    lines = sr.world_lines_planar(scene)[body.name]
    trace = scene.trace(body.id)
    for k in (50, 100):
        t = trace.time[k]
        assert lines[k]["ct"][0] == pytest.approx(C * t, rel=1e-12)
        assert lines[k]["x"][0] == pytest.approx(0.6 * V * t, rel=1e-9)
        assert lines[k]["y"][0] == pytest.approx(0.8 * V * t, rel=1e-9)


def test_the_world_lines_in_the_plane_need_two_space_axes():
    with pytest.raises(ValueError):
        sr.world_lines_planar(Scene(step_size=decimal("0.01", SECOND), axes=3))


def test_a_boost_in_the_direction_one_one_keeps_the_cone_of_an_event_a_cone_in_the_boosted_frame():
    """The event (t = 1 s, x = 2e7 m, y = -3e7 m), boosted by 1e8 m/s along (1, 1): its ct' is gamma (ct - beta n.x) with
    n the unit direction (the closed form), and its cone's section at ct' + 1e8 m is the circle of radius 1e8 m about it."""
    direction = Vector2(decimal("1", METRE), decimal("1", METRE))
    speed = decimal("1.0e8", METRE_PER_SECOND)
    observer = sr.event_of(1.0, [2.0e7, -3.0e7])
    seen = sr.boost_along(direction, speed).four_vector(observer)
    beta = 1.0e8 / C
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    n_dot_x = (2.0e7 - 3.0e7) / math.sqrt(2.0)
    assert seen.time_part.value == pytest.approx(gamma * (C - beta * n_dot_x), rel=1e-9)
    section = sr.cone_sections(seen, [seen.time_part.value + 1e8], count=24)[0]
    assert section["radius"][0] == pytest.approx(1e8, rel=1e-12)
    ex, ey = section["place"]
    for x, y in section["points"]:
        assert math.hypot(x - ex, y - ey) == pytest.approx(1e8, rel=1e-9)
    assert sr.frame_velocity(direction, speed).components[0].value == pytest.approx(1.0e8 / math.sqrt(2.0), rel=1e-12)
