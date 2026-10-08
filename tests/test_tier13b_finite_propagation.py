"""Tier 13b's refusals of every force that acts at once (spec A5 relaxed): a rigid body, the
limit of infinite sound speed (A7.21), refused for Tier 9's chain at its sound speed (A13.14); a
massless spring refused for the same chain (A13.15); Newton's gravitation at once refused for
gravity whose change travels at c (A13.16, A13.30): the Sun moved, the Earth hears it 499 s
later."""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier6_rotation.shapes import Box
from engine.tier13b_relativity import gravity
from engine.tier13b_relativity.spacetime import C
from simulation import presets, propagation
from simulation import relativity as relativistic
from simulation.relativity import RelativityError
from simulation.scene import Scene

ZERO = 0.0 * METRE
STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
ONE = decimal("1", KILOGRAM)
AU = decimal("149597870700", METRE)  # exact, IAU 2012 resolution B2


def relativistic_scene():
    scene = Scene(axes=2)
    scene.set_step_size(decimal("1e-9", SECOND))
    scene.set_relativity(True)
    return scene


def test_a_rigid_body_is_refused_as_the_limit_of_infinite_sound_and_pointed_to_the_chain():
    rod = Box(decimal("1000", METRE), decimal("0.1", METRE))
    scene = relativistic_scene()
    with pytest.raises(RelativityError, match=r"A13\.14") as refused:
        scene.add_rigid_body("Rod", Vector2(ZERO, ZERO), STILL, ONE, rod)
    assert "A7.21" in str(refused.value) and "add_chain" in str(refused.value)
    newtonian = Scene(axes=2)
    newtonian.add_rigid_body("Rod", Vector2(ZERO, ZERO), STILL, ONE, rod)
    with pytest.raises(RelativityError, match=r"A7\.21"):  # A13.14, chosen the other way round
        newtonian.set_relativity(True)


def test_a_spring_is_refused_in_a_relativistic_scene_and_pointed_to_the_chain():
    scene = relativistic_scene()
    a = scene.add_body("A", Vector2(ZERO, ZERO), STILL, ONE)
    b = scene.add_body("B", Vector2(decimal("1", METRE), ZERO), STILL, ONE)
    k = decimal("100", NEWTON / METRE)
    with pytest.raises(RelativityError, match=r"A13\.15") as refused:
        scene.add_spring("link", a.id, k, b.id)
    assert "a sqrt(k/m)" in str(refused.value)
    with pytest.raises(RelativityError, match=r"A13\.15"):
        scene.add_chain("rod", 5, Vector2(ZERO, ZERO), Vector2(decimal("4", METRE), ZERO), ONE, k)
    assert scene.springs() == {} and scene.chains() == {}


def test_newtons_gravitation_at_once_is_refused_and_gravity_at_light_speed_offered():
    for choose in (
        lambda s: s.set_gravitation(True),
        lambda s: s.set_planet("earth"),
        lambda s: s.set_gravity(
            Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
        ),
    ):
        scene = relativistic_scene()
        with pytest.raises(RelativityError, match=r"A13\.16") as refused:
            choose(scene)
        assert "set_gravity_at_light_speed" in str(refused.value)
        assert scene.fields() == []
    with pytest.raises(RelativityError, match=r"A13\.30"):  # a Newtonian scene has no c to wait for
        Scene(axes=2).set_gravity_at_light_speed(True)


def test_the_retarded_moment_is_a_light_delay_and_its_range_holds_it():
    here = Vector2(AU, ZERO)
    origin = Vector2(ZERO, ZERO)
    now = decimal("1000", SECOND)
    moment = gravity.retarded_moment(lambda t: origin, here, now, C)
    assert moment.lower <= 1000 - 149597870700 / 299792458 <= moment.upper  # 499.004784 s
    assert moment.upper - moment.lower < 1e-6
    assert abs(gravity.light_delay(AU, C).value - 499.00478383615643) < 1e-9


def test_the_earth_feels_the_suns_move_499_seconds_later_and_not_before():
    """The Sun pushed 2.5e7 m sideways in its first 100 s: the Earth's pull keeps pointing at
    the Sun's old place until the news arrives at d/c = 499.005 s."""
    preset = presets.find_preset("SUNS_MOVE_REACHES_THE_EARTH")
    scene = presets.load(preset)
    sun, earth = scene.objects()
    scene.stop_at_time(decimal("495", SECOND))
    scene.run()
    sideways = earth.particle.v[1]
    assert sideways.lower <= 0.0 <= sideways.upper  # A13.30: no news yet
    scene.stop_at_time(decimal("1500", SECOND))
    scene.run()
    assert scene.stopped
    assert earth.particle.v[1].lower > 0.0  # the pull now leans toward the Sun's new place
    (row,) = [r for r in relativistic.gravity_rows(scene) if r["body"] == "Earth"]
    assert abs(row["delay_s"] - 499.0) < 0.1  # the Earth has fallen a few km nearer
    assert all(o.validated for o in scene.occurrences())


def test_newtons_earth_feels_the_move_at_once():
    preset = presets.find_preset("SUNS_MOVE_REACHES_THE_EARTH")
    scene = Scene(axes=2)
    preset.build(scene)
    scene.reset()
    newton = Scene(axes=2)
    newton.set_step_size(decimal("5", SECOND))
    newton.set_gravitation(True)
    sun_mass, earth_mass = (o.mass for o in scene.objects())
    s = newton.add_body("Sun", Vector2(ZERO, ZERO), STILL, sun_mass)
    e = newton.add_body("Earth", Vector2(AU, ZERO), STILL, earth_mass)
    for change in scene.scheduled_changes():
        newton.schedule_force(s.id, change.time, change.name, change.force)
    newton.stop_at_time(decimal("100", SECOND))
    newton.run()
    assert newton.get_object(e.id).particle.v[1].lower > 0.0  # A5.1: at once


def test_a_chain_whose_sound_outruns_light_is_flagged_in_the_propagation_table():
    scene = presets.load(presets.find_preset("SOUND_FASTER_THAN_LIGHT"))
    (row,) = [r for r in propagation.rows(scene) if r["assumption"] == "A13.15"]
    assert row["flagged"] and row["speed_m_per_s"] > C.value
    scene.run()
    assert scene.stopped
