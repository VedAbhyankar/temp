"""A scene's universe: the assumptions it bends, bent where they are enforced (A0.43).

Each tier registers the assumptions a scene may bend, once each, with our universe's rule,
the parameter that bends it and its allowed range. A scene bends one by a value within that
range, before a run unless its registration says otherwise, and the check that enforces it
reads the bent rule: restitution above 1, refused in our universe, is taken in a universe
that bends A7.6, and refused again beyond the bent range with words that name the bend. A
law a bend withdraws is no longer promised, and the Laws table names the bend.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier6_rotation import shapes
from simulation import readings, universe
from simulation.scene import Scene


def plain(text):
    return decimal(text, DIMENSIONLESS)


def bounce(e="1.5", bent=("-1", "2")):
    """A ball over a floor in contact mode, in a universe whose A7.6 is bent to `bent`."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_collisions("contact")
    if bent is not None:
        scene.bend("A7.6", (plain(bent[0]), plain(bent[1])))
    scene.set_restitution(plain(e))
    scene.add_static_body("Floor", x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
                          shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)))  # fmt: skip
    scene.add_rigid_body("Ball", x=Vector2(0.0 * METRE, decimal("0.3", METRE)),
                         v=Vector2(0.0 * METRE / SECOND, decimal("-1", METRE / SECOND)),
                         mass=decimal("0.5", KILOGRAM),
                         shape=shapes.Disc(decimal("0.1", METRE)))  # fmt: skip
    return scene


def test_a_bend_is_registered_once_and_a_scene_bends_only_what_is_registered():
    assert {"A1.3", "A7.6"} <= set(universe.BENDS)
    found = universe.BENDS["A7.6"]
    with pytest.raises(ValueError, match="already bendable"):
        universe.register_bend(
            "A7.6", "again", tier=7, ours="", parameter="", kind="number",
            ours_value=plain("1"), allowed="", meaning="", checked=lambda v: v, rule=str,
        )  # fmt: skip
    assert universe.BENDS["A7.6"] is found
    scene = Scene(axes=2)
    with pytest.raises(ValueError, match="no assumption a scene may bend") as refusal:
        scene.bend("A0.22", True)
    assert readings.assumptions_behind(refusal.value) == ["A0.43"]


def test_a_bend_lies_within_its_allowed_range_and_is_chosen_before_a_run():
    scene = Scene(axes=2)
    for low, high in (("-2", "2"), ("0.5", "2"), ("0", "0.5"), ("0", "11")):
        with pytest.raises(ValueError, match="A7.6") as refusal:
            scene.bend("A7.6", (plain(low), plain(high)))
        assert readings.assumptions_behind(refusal.value) == ["A0.43"]
    assert scene.bends() == {}
    scene.bend("A7.6", (plain("-1"), plain("10")))
    assert list(scene.bends()) == ["A7.6"]
    scene.unbend("A7.6")
    assert scene.bends() == {} and scene.rule("A7.6")[1].value == 1.0
    scene = bounce()
    scene.step()
    with pytest.raises(ValueError, match="before a run") as refusal:
        scene.unbend("A7.6")
    assert readings.assumptions_behind(refusal.value) == ["A0.43"]
    scene.reset()
    with pytest.raises(ValueError, match="outside 0 to 1"):
        scene.unbend("A7.6")  # the scene's e = 1.5 would lie outside ours
    scene.set_restitution(plain("1"))
    scene.unbend("A7.6")
    assert scene.bends() == {}


def test_a_bent_check_names_the_assumption_and_the_bend_when_it_refuses():
    with pytest.raises(ValueError, match="within 0 to 1, not") as refusal:
        bounce(bent=None)  # our universe: e = 1.5 is refused
    assert readings.assumptions_behind(refusal.value) == ["A7.6"]
    scene = bounce()  # bent to -1 to 2: e = 1.5 is taken
    assert scene.restitution.value == 1.5
    with pytest.raises(ValueError, match="which bends A7.6: e lies within -1 and 2") as refusal:
        scene.set_restitution(plain("3"))
    assert readings.assumptions_behind(refusal.value) == ["A7.6"]
    with pytest.raises(ValueError, match="which bends A7.6"):
        scene.set_pair_restitution(*[o.id for o in scene.objects()], plain("-1.5"))


def test_a_law_a_bend_withdraws_is_not_promised_and_names_the_bend():
    scene = bounce()
    for _ in range(250):
        scene.step()
    [contact] = scene.contacts()[:1]
    before, after = contact.velocities_before, contact.velocities_after
    ball = [o for o in scene.objects() if o.name == "Ball"][0]
    assert after[ball.id][0][1].value == pytest.approx(-1.5 * before[ball.id][0][1].value, 1e-9)
    [energy] = [row for row in readings.laws(scene) if row["law"] == "energy"]
    assert not energy["expected"] and energy["bent"] == ["A7.6"]
    assert "above 1" in energy["reason"] and "(A7.6 bent)" in energy["reason"]
    assert readings.snapshot(scene)["universe"] == {"A7.6": "-1 to 2"}
    ours = bounce(e="1", bent=None)
    assert all(row["bent"] == [] for row in readings.laws(ours))


def test_the_universe_reads_every_bendable_assumption_with_ours_and_this_universes_rule():
    scene = bounce()
    rows = {row["id"]: row for row in readings.universe(scene)}
    assert rows["A7.6"]["bent"] and rows["A7.6"]["value"] == "-1 to 2"
    assert rows["A7.6"]["ours_value"] == "0 to 1" and "above 1" in rows["A7.6"]["rule"]
    assert not rows["A1.3"]["bent"] and rows["A1.3"]["rule"] == rows["A1.3"]["ours"]
    for row in rows.values():
        assert row["ours"] and row["parameter"] and row["allowed"] and row["meaning"]
        assert row["kind"] in universe.KINDS
    found = universe.BENDS["A7.6"]
    assert universe.same(found.parse("-0.5 to 3"), (plain("-0.5"), plain("3")))


def test_a_metric_other_than_euclids_bends_a1_3_and_set_metric_is_the_same_call():
    scene = Scene(axes=2)
    scene.set_metric("manhattan")
    assert scene.bends() == {"A1.3": "manhattan"} and scene.metric.name == "manhattan"
    scene.unbend("A1.3")
    assert scene.metric.name == "euclidean" and scene.bends() == {}
    scene.bend("A1.3", "chebyshev")
    assert scene.metric.name == "chebyshev"
    scene.set_metric("euclidean")
    assert scene.bends() == {}


def test_the_third_law_is_a_bend_of_a2_19_and_its_scene_call_the_same():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    still = Vector2(0.0 * METRE / SECOND, 0.0 * METRE / SECOND)
    light = scene.add_body("Light", x=Vector2(0.0 * METRE, 0.0 * METRE), v=still,
                           mass=decimal("50", KILOGRAM))  # fmt: skip
    heavy = scene.add_body("Heavy", x=Vector2(decimal("1", METRE), 0.0 * METRE), v=still,
                           mass=decimal("100", KILOGRAM))  # fmt: skip
    scene.set_force_pair(heavy.id, light.id, "push", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))
    scene.bend("A2.19", False)  # the same as set_third_law(False)
    assert scene.third_law is False and scene.bends() == {"A2.19": False}
    assert "push" not in scene.forces(light.id)
    [momentum] = [row for row in readings.laws(scene) if row["law"] == "momentum"]
    assert not momentum["expected"] and momentum["bent"] == ["A2.19"]
    assert momentum["reason"].startswith("the third law is off")
    assert "(A2.19 bent)" in momentum["reason"]
    assert {row["id"]: row for row in readings.universe(scene)}["A2.19"]["value"] == "off"
    scene.set_third_law(True)  # the thin alias unbends it, and the reaction is made again
    assert scene.bends() == {} and "push" in scene.forces(light.id)


def test_pushes_on_two_lines_keep_momentum_and_energy_and_turn_the_pair():
    """A7.5 bent to s = 0.05 m: two 1 kg discs, r = 0.1 m, meet head on at 1 m/s and e = 1.
    K = 2 + 2 s^2 / I = 3 per kg, j = 2/3 N s; each spin -j s / I = -6.667 rad/s; the couple
    2 s j changes the angular momentum by -1/15 kg m^2/s."""
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("contact")
    with pytest.raises(ValueError, match="A7.5"):
        scene.bend("A7.5", decimal("0.2", METRE))  # beyond 0.1 m
    scene.bend("A7.5", decimal("0.05", METRE))
    on_tier8 = Scene()
    on_tier8.set_collisions("contact")
    on_tier8.set_solver("tier 8")
    with pytest.raises(ValueError, match="A7.5"):  # Tier 8's rows keep one line
        on_tier8.bend("A7.5", decimal("0.05", METRE))
    for name, x, speed in (("A", "-0.3", "1"), ("B", "0", "0")):
        scene.add_rigid_body(
            name, x=Vector2(decimal(x, METRE), 0.0 * METRE),
            v=Vector2(decimal(speed, METRE / SECOND), 0.0 * METRE / SECOND),
            mass=decimal("1", KILOGRAM), shape=shapes.Disc(decimal("0.1", METRE)),
        )  # fmt: skip
    assert "angular momentum" in scene.law_bends()
    scene.stop_at_time(decimal("0.15", SECOND))
    assert scene.run()
    [record] = [c for c in scene.contacts() if c.points and c.points[0].impulse.value > 0.0]
    assert abs(record.points[0].impulse.value - 2.0 / 3.0) < 1e-9
    assert record.kept["momentum"] and record.kept["energy"]
    assert not record.expected["angular momentum"] and not record.kept["angular momentum"]
    assert abs(record.after["angular momentum"].value + 1.0 / 15.0) < 1e-9
