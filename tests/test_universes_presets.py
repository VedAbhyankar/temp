"""Alternate universes run as presets: each bends one assumption and shows what breaks.

Collisions that break momentum (A4.3 bent to λ = 0.5): the pair gains (1 - λ) J at each
collision, and the energy it gains depends on the frame, 0.302 J on the table and -0.151 J
riding with the cue ball. A ball bounces higher (A7.6 bent, e = 1.2): it leaves the floor at
1.2 times the speed it met it with. Each explainer has its sections and no emphasis markers.
"""

import re

import pytest

from mathematics.core.quantity import DIMENSIONLESS, decimal
from simulation import presets
from simulation.observables import readings
from simulation.presets.universes import UNIVERSE_PRESETS

SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
    "### Sources",
)


def kinetic(scene, names):
    """½ m v² summed over the bodies named, as plain numbers in joules."""
    found = 0.0
    for obj in scene.objects():
        if obj.name in names:
            v = obj.particle.v
            found += 0.5 * obj.mass.value * v.dot(v).value
    return found


def test_every_universe_preset_bends_an_assumption_and_its_explainer_has_its_sections():
    for preset in UNIVERSE_PRESETS:
        scene = presets.load(preset)
        assert scene.bends(), preset.key
        for section in SECTIONS:
            assert section in preset.explainer, (preset.key, section)
        assert "**" not in preset.explainer, preset.key
        body = preset.explainer.split("```python")[1].split("```")[0]
        assert "scene.bend(" in body


@pytest.mark.parametrize("preset", UNIVERSE_PRESETS, ids=lambda preset: preset.key)
def test_every_universe_explainers_code_builds_the_same_scene_as_its_preset(preset):
    from simulation.presets import universes
    from simulation.scene import Scene

    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    by_hand = Scene()
    exec(code, {**vars(universes), "scene": by_hand})
    assert readings.snapshot(by_hand) == readings.snapshot(presets.load(preset)), preset.key


def test_collisions_that_break_momentum_make_it_and_their_energy_depends_on_the_frame():
    scene = presets.load(presets.find_preset("MOMENTUM_FROM_NOWHERE"))
    assert scene.run()
    v = {obj.name: obj.particle.v for obj in scene.objects()}
    assert v["Cue ball, table"][0].value == pytest.approx(2 / 3, 1e-9)
    assert v["Object ball, table"][0].value == pytest.approx(8 / 3, 1e-9)
    assert v["Cue ball, riding"][0].value == pytest.approx(-4 / 3, 1e-9)
    for found in scene.collisions():
        assert found.reaction_kept and not found.momentum_kept
    gained = scene.total_momentum()[0].value
    assert gained == pytest.approx(2 * 0.5 * 0.453333333, 1e-6)  # (1 - λ) J, each pair
    table = kinetic(scene, {"Cue ball, table", "Object ball, table"}) - 0.34
    riding = kinetic(scene, {"Cue ball, riding", "Object ball, riding"}) - 0.34
    assert table == pytest.approx(0.302222, 1e-5) and riding == pytest.approx(-0.151111, 1e-5)
    assert riding == pytest.approx(table - 2.0 * (gained / 2), 1e-9)  # ΔK' = ΔK - w · ΔP, w = 2
    rows = {row["law"]: row for row in readings.laws(scene)}
    for law in ("momentum", "angular momentum", "energy"):
        assert rows[law]["bent"] == ["A4.3"] and not rows[law]["expected"]


def test_a_reaction_outside_0_to_2_is_refused_and_ours_keeps_the_stop_shot():
    scene = presets.load(presets.find_preset("STOP_SHOT"))
    with pytest.raises(ValueError, match="within 0 and 2") as refusal:
        scene.bend("A4.3", decimal("2.5", DIMENSIONLESS))
    assert readings.assumptions_behind(refusal.value) == ["A0.43"]
    scene.bend("A4.3", decimal("1", DIMENSIONLESS))
    assert scene.bends() == {}
    assert scene.run()
    assert all(found.momentum_kept and found.energy_kept for found in scene.collisions())


def test_a_ball_on_a_floor_with_e_above_1_leaves_faster_than_it_came():
    scene = presets.load(presets.find_preset("BALL_BOUNCES_HIGHER"))
    while scene.time.value < 0.46:
        scene.step()
    [contact] = scene.contacts()
    ball = [obj.id for obj in scene.objects() if obj.name == "Ball"][0]
    before = contact.velocities_before[ball][0][1]
    after = contact.velocities_after[ball][0][1]
    assert before.value == pytest.approx(-4.43285, 1e-5)
    assert after.lower <= -1.2 * before.value <= after.upper
    [energy] = [row for row in readings.laws(scene) if row["law"] == "energy"]
    assert energy["bent"] == ["A7.6"] and "above 1" in energy["reason"]


def _ball_at(stop, tier8):
    """BALL_BOUNCES_HIGHER stepped to `stop` (s) under Tier 7's solver or Tier 8's, Tier 8's
    without warm starting; the Ball's position and velocity."""
    scene = presets.load(presets.find_preset("BALL_BOUNCES_HIGHER"))
    if tier8:
        scene.set_solver("tier 8")
        scene.set_warm_starting(False)
    while scene.time.value < stop:
        scene.step()
    ball = [obj for obj in scene.objects() if obj.name == "Ball"][0]
    return ball.particle.x, ball.particle.v


def test_a_bend_of_restitution_reaches_tier_8s_solver_and_bounces_as_tier_7s():
    """A7.6 bent to e = 1.2 is the universe's range under Tier 8's ContactConstraint too
    (within=, from contacts.restitution_rule): the ball bounces, and its place and velocity
    after the bounce are Tier 7's to the last bit, their ranges to 1e-9 of themselves."""
    seven, eight = _ball_at(0.6, False), _ball_at(0.6, True)
    for a, b in zip(seven, eight):
        for p, q in zip(a.components, b.components):
            assert p.value == q.value
            assert p.radius == pytest.approx(q.radius, rel=1e-9)
    assert eight[1].components[1].value > 0  # A7.6: rising after the bounce


def test_inverse_cube_gravity_keeps_every_law_and_the_light_body_falls_inside_its_start():
    scene = presets.load(presets.find_preset("INVERSE_CUBE_SPIRAL"))
    assert scene.bends() == {"A5.3": 3}
    assert all(row["bent"] == [] and row["expected"] for row in readings.laws(scene))
    with pytest.raises(ValueError, match="inverse square") as refusal:
        scene.set_planet("earth")
    assert readings.assumptions_behind(refusal.value) == ["A5.3"]
    for _ in range(250):  # 0.5 s at 2 ms
        scene.step()
    light = [obj for obj in scene.objects() if obj.name == "Light body"][0]
    heavy = [obj for obj in scene.objects() if obj.name == "Heavy body"][0]
    gap = light.particle.x - heavy.particle.x
    assert gap.dot(gap).value == pytest.approx(1 - 0.0132726 * 0.25, abs=1e-5)  # r² = 1 - c t²
    with pytest.raises(ValueError, match="A5.3"):
        scene.bend("A5.3", 5)


def test_a_glancing_hit_without_the_pair_parts_at_60_degrees_and_gains_1_minus_lambda_j():
    import math

    scene = presets.load(presets.find_preset("GLANCING_HIT_WITHOUT_THE_THIRD_LAW"))
    assert scene.run()
    v = {obj.name: obj.particle.v for obj in scene.objects()}
    angles = [
        math.atan2(v[name][1].value, v[name][0].value) for name in ("Cue ball", "Object ball")
    ]
    assert math.degrees(angles[0] - angles[1]) == pytest.approx(60.0, abs=0.2)  # ours: 90
    for name, hand in (("Cue ball", (1.0, 0.57735)), ("Object ball", (2.0, -1.1547))):
        for axis in (0, 1):  # by hand, θ = 30°, j = 2u m / (1 + λ); the depth tilts n 0.08°
            assert v[name][axis].lower <= hand[axis] <= v[name][axis].upper, (name, axis)
    [contact] = scene.contacts()
    assert contact.reaction.value == 0.5 and contact.reaction_kept
    [point] = contact.points
    gained = contact.after["momentum"] - contact.before["momentum"]
    for axis in (0, 1):  # A4.3: the momentum made is (1 - λ) j n
        assert gained[axis].value == pytest.approx(0.5 * (point.impulse * point.normal[axis]).value)


def test_the_negative_mass_runaway_keeps_every_law_and_alpha_g_excludes_antigravity():
    preset = presets.find_preset("NEGATIVE_MASS_RUNAWAY")
    scene = presets.load(preset)
    assert scene.bends() == {"A2.2": "either"}
    for _ in range(100):  # 1 s: both at G |m| / r² t = 0.66743 m/s along +x
        scene.step()
    for obj in scene.objects():
        v = scene.reading(obj.id).v[0]
        assert v.lower <= 0.66743 <= v.upper, obj.name
    assert all(row["verdict"] == "kept" for row in readings.laws(scene))
    verdicts = [row["verdict"] for row in readings.evidence(scene, preset)]
    assert verdicts == ["agrees", "disagrees"]  # Bondi's kind falls down; antigravity, up


def test_the_negative_mass_collision_sends_both_bodies_back_its_way():
    scene = presets.load(presets.find_preset("NEGATIVE_MASS_COLLISION"))
    for _ in range(1000):  # v1 = (m1 - m2) u1 / (m1 + m2) = -3, v2 = 2 m1 u1 / (m1 + m2) = -2
        scene.step()
    v = {o.name: scene.reading(o.id).v[0].value for o in scene.objects()}
    assert v == pytest.approx({"Negative mass": -3.0, "Positive mass": -2.0})
    assert all(row["verdict"] == "kept" for row in readings.laws(scene))


def test_the_negative_mass_on_a_spring_runs_away_as_cosh_while_its_twin_swings():
    scene = presets.load(presets.find_preset("NEGATIVE_MASS_ON_A_SPRING"))
    for _ in range(1000):  # 0.1 s: 1 mm cosh 1 = 1.54308 mm, 1 mm cos 1 = 0.540302 mm
        scene.step()
    x = {o.name: scene.reading(o.id).x[0].value - 1.0 for o in scene.objects()}
    assert x["Negative block"] == pytest.approx(0.00154308, rel=1e-5)
    assert x["Positive block"] == pytest.approx(0.000540302, rel=1e-5)


def test_forwards_drive_keeps_its_centre_of_mass_and_the_craft_twice_as_fast():
    scene = presets.load(presets.find_preset("FORWARD_DRIVE"))
    for _ in range(100):  # 1 s; the centre of mass stays at -1 m: x₋ = -1 m + d, x₊ = -1 m + 2 d
        scene.step()
    by = {o.name: (scene.reading(o.id).x[0], scene.reading(o.id).v[0]) for o in scene.objects()}
    (x1, v1), (x2, v2) = by["Negative drive"], by["Craft"]
    assert v2.value == pytest.approx(2.0 * v1.value, rel=1e-9)
    assert (x2 - x1).value - x1.value == pytest.approx(1.0, abs=1e-9)
    assert all(row["verdict"] == "kept" for row in readings.laws(scene))
