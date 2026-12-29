"""A scene's universe: the assumptions it bends, bent where they are enforced (A0.43).

Each tier registers the assumptions a scene may bend, once each, with our universe's rule,
the parameter that bends it and its allowed range. A scene bends one by a value within that
range, before a run unless its registration says otherwise, and the check that enforces it
reads the bent rule: restitution above 1, refused in our universe, is taken in a universe
that bends A7.6, and refused again beyond the bent range with words that name the bend. A
law a bend withdraws is no longer promised, and the Laws table names the bend.
"""

import pytest

from mathematics.core.enforcement import IndeterminateError
from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.rotation import shapes
from simulation.observables import readings
from simulation.epistemic import universe
from simulation.scene import Scene
from simulation import world as world_module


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


def test_a4_3_bent_reaches_tier_7s_contact_points_between_moving_shapes_and_not_a_static_floor():
    def discs(reaction):
        scene = Scene(step_size=decimal("0.0001", SECOND), axes=2)
        scene.set_collisions("contact")
        if reaction is not None:
            scene.bend("A4.3", plain(reaction))
        speed = METRE / SECOND
        for name, x, v in (("Cue", "-0.5", "2"), ("Object", "0", "0")):
            scene.add_rigid_body(name, x=Vector2(decimal(x, METRE), 0.0 * METRE),
                                 v=Vector2(decimal(v, speed), 0.0 * speed),
                                 mass=decimal("0.17", KILOGRAM),
                                 shape=shapes.Disc(decimal("0.0285", METRE)))  # fmt: skip
        scene.stop_at_time(decimal("0.5", SECOND))
        assert scene.run()
        return scene, {o.name: scene.reading(o.id).v for o in scene.objects()}

    scene, v = discs("0.5")  # j = 4 m/s / (1/m + λ/m): the cue keeps 2 - λ j / m
    assert v["Cue"][0].value == pytest.approx(2 / 3, 1e-9)
    assert v["Object"][0].value == pytest.approx(8 / 3, 1e-9)
    [contact] = scene.contacts()
    assert contact.reaction.value == 0.5 and contact.reaction_kept
    assert not any(contact.expected.values())
    [momentum] = [row for row in readings.laws(scene) if row["law"] == "momentum"]
    assert momentum["bent"] == ["A4.3"] and "contact point" in momentum["reason"]
    ours, v = discs(None)
    assert v["Object"][0].value == pytest.approx(2.0, 1e-9) and ours.contacts()[0].reaction is None
    floor = bounce(e="1", bent=None)  # a static floor takes no impulse: λ stays 1 there
    floor.bend("A4.3", plain("0.5"))
    for _ in range(250):
        floor.step()
    [hit] = floor.contacts()[:1]
    assert hit.reaction is None and all(p.reaction.value == 1.0 for p in hit.points)


def _discs_with_reaction(reaction):
    """Two 0.17 kg discs in contact mode, the cue at 2 m/s on the object at rest, λ = reaction."""
    scene = Scene(step_size=decimal("0.0001", SECOND), axes=2)
    scene.set_collisions("contact")
    scene.bend("A4.3", reaction)
    speed = METRE / SECOND
    for name, x, v in (("Cue", "-0.5", "2"), ("Object", "0", "0")):
        scene.add_rigid_body(name, x=Vector2(decimal(x, METRE), 0.0 * METRE),
                             v=Vector2(decimal(v, speed), 0.0 * speed),
                             mass=decimal("0.17", KILOGRAM),
                             shape=shapes.Disc(decimal("0.0285", METRE)))  # fmt: skip
    scene.stop_at_time(decimal("0.5", SECOND))
    assert scene.run()
    return {o.name: scene.reading(o.id).v[0] for o in scene.objects()}


def test_an_uncertain_reaction_widens_both_discs_velocities_to_the_ends_of_its_range():
    # j' = 4 m/s m / (1 + λ'): the object leaves at 4 / (1 + λ'), the cue at 2 - 4 λ' / (1 + λ')
    from mathematics.core.quantity import Quantity

    v = _discs_with_reaction(Quantity(0.5, DIMENSIONLESS, 0.1))
    for name, at in (("Object", lambda r: 4 / (1 + r)), ("Cue", lambda r: 2 - 4 * r / (1 + r))):
        for end in (0.4, 0.6):  # A4.3: each end of λ's range lies within the declared range
            assert v[name].lower <= at(end) <= v[name].upper, (name, end, v[name])
        assert v[name].upper - v[name].lower < 0.5  # and the range stays tight


def test_friction_and_joints_refuse_a_bent_reaction_rather_than_keep_it_as_ours():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_collisions("contact")
    scene.bend("A4.3", plain("0.5"))
    scene.set_planet("earth")
    scene.add_static_body("Floor", x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
                          shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)))  # fmt: skip
    box = scene.add_rigid_body("Box", x=Vector2(0.0 * METRE, decimal("0.1", METRE)),
                               v=Vector2(0.0 * METRE / SECOND, 0.0 * METRE / SECOND),
                               mass=decimal("1", KILOGRAM),
                               shape=shapes.Box(decimal("0.2", METRE), decimal("0.2", METRE)))  # fmt: skip
    scene.set_solver("tier 8")  # Tier 8 solves its rows as pairs
    with pytest.raises(Exception, match="A4.3"):
        for _ in range(50):
            scene.step()
    assert box is not None


def _pair(signs="either", radius=None):
    """-10¹⁰ kg at the origin and +10¹⁰ kg 1 m along x, at rest, under mutual gravitation."""
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.bend("A2.2", signs)
    still = Vector2(0.0 * METRE / SECOND, 0.0 * METRE / SECOND)
    scene.add_body("Negative mass", x=Vector2(0.0 * METRE, 0.0 * METRE), v=still,
                   mass=decimal("-1e10", KILOGRAM), radius=radius)  # fmt: skip
    scene.add_body("Positive mass", x=Vector2(decimal("1", METRE), 0.0 * METRE), v=still,
                   mass=decimal("1e10", KILOGRAM))  # fmt: skip
    return scene


def test_a_negative_mass_is_refused_in_our_universe_and_zero_in_every_universe():
    from mathematics.core.quantity import Quantity
    from physics.dynamics.closed_form import checked_mass

    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    still = Vector2(0.0 * METRE / SECOND, 0.0 * METRE / SECOND)
    with pytest.raises(ValueError, match="surely positive") as refused:
        scene.add_body("Negative", x=Vector2(0.0 * METRE, 0.0 * METRE), v=still,
                       mass=decimal("-1", KILOGRAM))  # fmt: skip
    assert readings.assumptions_behind(refused.value) == ["A2.2"]
    assert checked_mass(decimal("-1", KILOGRAM), "either").value == -1.0  # A2.2 bent
    with pytest.raises(IndeterminateError, match="surely nonzero") as open_range:  # A0.11: 0 +- 0.5 holds zero
        checked_mass(Quantity(0.0, KILOGRAM, 0.5), "either")  # 1/m must exist in every universe
    assert open_range.value.assumption_ids == ("A2.2", "A0.11")
    with pytest.raises(ValueError, match="either"):
        scene.bend("A2.2", "negative")


def test_a_negative_and_a_positive_mass_run_away_together_keeping_momentum_and_energy():
    # a = G |m| / r² = 6.6743e-11 × 1e10 / 1 = 0.66743 m/s² for both, along +x: the negative
    # mass is pulled after the positive one, which is pushed away (Bondi 1957)
    scene = _pair()
    rows = {row["law"]: row for row in readings.laws(scene)}
    assert all(row["expected"] and row["bent"] == [] for row in rows.values())
    for _ in range(100):
        scene.step()
    v = {o.name: scene.reading(o.id).v for o in scene.objects()}
    x = {o.name: scene.reading(o.id).x for o in scene.objects()}
    for name in v:
        assert v[name][0].lower <= 0.66743 <= v[name][0].upper, (name, v[name])
    gap = (x["Positive mass"] - x["Negative mass"])[0]
    assert gap.lower <= 1.0 <= gap.upper and gap.radius < 1e-4  # they keep 1 m apart
    p = scene.total_momentum()[0]
    assert p.lower <= 0.0 <= p.upper  # Σ m v = (-m + m) v = 0
    assert all(row["verdict"] == "kept" for row in readings.laws(scene))


def test_a_negative_mass_is_refused_where_its_code_keeps_masses_positive_and_ours_unbends_none():
    scene = _pair()  # a shape's contacts divide by an effective mass a negative one may zero
    with pytest.raises(ValueError, match="effective mass") as refused:
        scene.add_rigid_body("Disc", x=Vector2(decimal("3", METRE), 0.0 * METRE),
                             v=Vector2(0.0 * METRE / SECOND, 0.0 * METRE / SECOND),
                             mass=decimal("-1", KILOGRAM),
                             shape=shapes.Disc(decimal("0.1", METRE)))  # fmt: skip
    assert readings.assumptions_behind(refused.value) == ["A2.2"]
    scene = _pair()
    with pytest.raises(ValueError, match="Negative mass"):
        scene.bend("A2.2", "positive")
    assert scene.rule("A2.2") == "either"


def test_a_negative_mass_on_the_earth_falls_at_g_its_weight_upward_over_a_negative_inertia():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_planet("earth")
    scene.bend("A2.2", "either")
    still = Vector2(0.0 * METRE / SECOND, 0.0 * METRE / SECOND)
    body = scene.add_body("Negative", x=Vector2(0.0 * METRE, decimal("10", METRE)), v=still,
                          mass=decimal("-1", KILOGRAM))  # fmt: skip
    assert scene.weight(body.id)[1].value > 0.0  # m g points up for m < 0
    for _ in range(50):
        scene.step()
    v = scene.reading(body.id).v[1]
    assert v.value == pytest.approx(-4.9101, abs=1e-3)  # g t at 0.5 s, downward (A2.7)
    assert readings.work_done(scene, body.id)["agrees"]


def _line_pair(negative, positive="2", kind="elastic"):
    """A negative mass at 1 m/s, 0.5 m left of a positive one at rest, radii 0.1 m (A2.2 bent)."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_collisions(kind)
    scene.bend("A2.2", "either")
    scene.add_body("Negative", x=Vector2(decimal("-0.5", METRE), 0.0 * METRE),
                   v=Vector2(decimal("1", METRE / SECOND), 0.0 * METRE / SECOND),
                   mass=decimal(negative, KILOGRAM), radius=decimal("0.1", METRE))  # fmt: skip
    scene.add_body("Positive", x=Vector2(0.0 * METRE, 0.0 * METRE),
                   v=Vector2(0.0 * METRE / SECOND, 0.0 * METRE / SECOND),
                   mass=decimal(positive, KILOGRAM), radius=decimal("0.1", METRE))  # fmt: skip
    return scene


def test_a_negative_mass_strikes_a_positive_one_and_both_recoil_its_way():
    # m1 = -1 kg at u1 = 1 m/s, m2 = 2 kg at rest; m1 + m2 = 1 kg:
    # v1 = ((m1 - m2) u1 + 2 m2 u2) / (m1 + m2) = -3 m/s, v2 = 2 m1 u1 / (m1 + m2) = -2 m/s
    scene = _line_pair("-1")
    for _ in range(400):
        scene.step()
    v = {o.name: scene.reading(o.id).v[0] for o in scene.objects()}
    assert v["Negative"].value == pytest.approx(-3.0, abs=1e-9)
    assert v["Positive"].value == pytest.approx(-2.0, abs=1e-9)
    assert len(scene.collisions()) == 1


def test_a_pair_whose_masses_may_sum_to_zero_cannot_collide():
    scene = _line_pair("-2")  # m1 + m2 = 0: v = p / (m1 + m2) has no value
    with pytest.raises(ValueError, match="sum to") as refused:
        for _ in range(400):
            scene.step()
    assert readings.assumptions_behind(refused.value) == ["A2.2"]


def test_a_negative_mass_on_a_spring_runs_away_from_its_rest():
    # m x'' = -k x with m = -1 kg, k = 100 N/m: x'' = 100 x, x = 1 mm cosh 10 t, 74.2 mm at 0.5 s
    scene = Scene(step_size=decimal("0.0005", SECOND), axes=2)
    scene.set_integrator("velocity verlet")
    scene.bend("A2.2", "either")
    block = scene.add_body("Block", x=Vector2(decimal("1.001", METRE), 0.0 * METRE),
                           v=Vector2(0.0 * METRE / SECOND, 0.0 * METRE / SECOND),
                           mass=decimal("-1", KILOGRAM))  # fmt: skip
    scene.add_spring(
        "Spring",
        block.id,
        decimal("100", NEWTON / METRE),
        anchor=Vector2(0.0 * METRE, 0.0 * METRE),
        rest_length=decimal("1", METRE),
    )
    for _ in range(1000):
        scene.step()
    stretch = scene.reading(block.id).x[0].value - 1.0
    assert stretch == pytest.approx(0.001 * 74.20994852, rel=1e-4)
    assert all(row["verdict"] == "kept" for row in readings.laws(scene) if row["expected"])


def test_the_engine_reads_the_bend_where_it_takes_a_mass_and_names_what_has_no_meaning():
    from physics.momentum import collisions
    from physics.gravitation import gravity

    still = Vector2(0.0 * METRE / SECOND, 0.0 * METRE / SECOND)
    moving = Vector2(decimal("1", METRE / SECOND), 0.0 * METRE / SECOND)
    left, right = Vector2(decimal("-0.2", METRE), 0.0 * METRE), Vector2(0.0 * METRE, 0.0 * METRE)
    negative, positive = decimal("-1", KILOGRAM), decimal("2", KILOGRAM)
    with pytest.raises(ValueError, match="surely positive"):  # our universe, as before
        collisions.elastic(negative, left, moving, positive, right, still)
    after = collisions.stuck(negative, moving, positive, still, signs="either")
    assert after[0].value == pytest.approx(-1.0)  # (m1 u1 + m2 u2) / (m1 + m2) = -1 / 1
    pull = gravity.acceleration(negative, right, Vector2(decimal("1", METRE), 0.0 * METRE),
                                signs="either")  # fmt: skip
    assert pull[0].value > 0.0  # a negative mass pushes every body away
    with pytest.raises(ValueError, match="circular orbit needs a pull") as refused:
        gravity.circular_speed(decimal("-1e10", KILOGRAM), decimal("1", METRE), signs="either")
    assert readings.assumptions_behind(refused.value) == ["A2.2"]
    from physics.rotation.space import Ellipsoid, SpinningBody

    egg = Ellipsoid(decimal("1", METRE), decimal("2", METRE), decimal("3", METRE))
    with pytest.raises(ValueError, match="surely positive"):  # our universe, as before
        SpinningBody(negative, egg)
    with pytest.raises(ValueError, match="principal moments") as refused:  # I = m (b² + c²) / 5 < 0
        SpinningBody(negative, egg, signs="either")
    assert readings.assumptions_behind(refused.value) == ["A2.2"]


def test_the_worlds_energy_and_a_lump_of_springs_read_the_bend():
    from physics.dynamics.particle import Particle
    from physics.gravitation import laws as integrators
    from physics.oscillation import system as systems

    # the runaway pair's energy is all potential: -G m₋ m₊ / r = +G 10²⁰ kg² / 1 m = 6.6743e9 J
    scene = _pair()
    assert readings.system_energy(scene)["value"] == pytest.approx(6.6743e9, rel=1e-4)
    still = Vector2(0.0 * METRE / SECOND, 0.0 * METRE / SECOND)
    bodies = [Particle(Vector2(0.0 * METRE, 0.0 * METRE), still, decimal("-1e10", KILOGRAM),
                       "either"),
              Particle(Vector2(decimal("1", METRE), 0.0 * METRE), still,
                       decimal("1e10", KILOGRAM), "either")]  # fmt: skip
    bent = world_module.World(bodies, integrators.mutual_gravitation("either"), "velocity verlet")
    assert bent.mechanical_energy().value == pytest.approx(6.6743e9, rel=1e-4)
    ours = world_module.World(bodies, integrators.mutual_gravitation(), "velocity verlet")
    with pytest.raises(ValueError, match="surely positive"):  # our universe's law, as before
        ours.accelerations()
    # two blocks that meet stick: v = (m₁ u₁ + m₂ u₂) / (m₁ + m₂) = (-1 × 1) / 1 = -1 m/s
    places = [Vector2(0.0 * METRE, 0.0 * METRE), Vector2(0.0 * METRE, 0.0 * METRE)]
    speeds = [Vector2(decimal("1", METRE / SECOND), 0.0 * METRE / SECOND), still]
    masses = [decimal("-1", KILOGRAM), decimal("2", KILOGRAM)]
    assert systems.stuck(masses, places, speeds, [0, 1])[1][0].value == pytest.approx(-1.0)
    with pytest.raises(ValueError, match="sum to") as refused:  # m₁ + m₂ = 0: no velocity
        systems.stuck([masses[0], decimal("1", KILOGRAM)], places, speeds, [0, 1])
    assert readings.assumptions_behind(refused.value) == ["A2.2"]
    assert systems.SpringSystem(masses, "either").signs == "either"


def test_the_propagation_table_gives_no_orbit_widening_beside_a_negative_mass():
    # 8 pi m1 m2 v / ((m1 + m2)^2 c) divides by (m1 + m2)^2 = 0 for the runaway pair, and a
    # negative mass keeps no body on a circle, so the row names A2.2 in place of a number
    rows = readings.propagation(_pair())
    gravitation = [r for r in rows if r["interaction"].startswith("gravitation")]
    assert len(gravitation) == 1
    assert "has no value here" in gravitation[0]["measure"]
    assert "(A2.2)" in gravitation[0]["measure"]
