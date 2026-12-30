"""What a person types into a scene of two or three axes, as the vectors it takes.

A position, a velocity or an acceleration in a flat or solid scene is a
vector. Typed component by component, each component is the decimal written,
in the SI unit of its role, exactly as a number typed on a line is. Typed one
component at a time, the other components stay exactly as they were, range
and all, so editing v_x never nudges v_y. Typed as a speed and an angle (or,
in three axes, a speed, an elevation and an azimuth), it is the very vector a
preset builds from the same numbers with the engine's polar() and
spherical(). Text that is no number, a vector of the wrong number of axes, a
time typed as a vector, a negative length and an angle beyond the engine's
reach are refused, and the scene does not change. A typo such as "1e" is
refused whatever was typed before it.
"""

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    DimensionError,
    decimal,
)
from mathematics.special.angles import degrees, polar, spherical
from mathematics.geometry.vector import Vector
from simulation.epistemic import inputs
from simulation.observables import readings
from simulation.presets import tier1
from simulation.scene import Scene


def same(first, second):
    """Two vectors with the same components, value for value and range for range."""
    return [(c.value, c.radius, c.dimension) for c in first] == [
        (c.value, c.radius, c.dimension) for c in second
    ]


def flat_scene():
    scene = Scene(axes=2)
    ball = scene.add_object(
        "Ball",
        x=inputs.entered_vector("position", ["0", "0"]),
        v=inputs.entered_vector("velocity", ["3", "4"]),
        a=inputs.entered_vector("acceleration", ["0", "-9.8"]),
    )
    return scene, ball


def test_a_vector_is_typed_component_by_component_in_the_unit_of_its_role():
    velocity = inputs.entered_vector("velocity", [" 3 ", "−4"])

    assert isinstance(velocity, Vector) and velocity.axes == 2
    assert velocity[0] is decimal("3", METRE_PER_SECOND)
    assert velocity[1] is decimal("-4", METRE_PER_SECOND)
    figure = readings.figure(inputs.entered_vector("acceleration", ["0", "-9.8", "1.5e1"]))
    assert figure["unit"] == "m/s^2" and figure["axes"] == 3
    assert [c["value"] for c in figure["components"]] == [0.0, -9.8, 15.0]
    assert readings.figure(inputs.entered_vector("position", ["1", "2"]))["unit"] == "m"


@pytest.mark.parametrize("texts", [[], ["1"], ["1", "2", "3", "4"]])
def test_a_vector_has_two_or_three_components(texts):
    with pytest.raises(ValueError):
        inputs.entered_vector("position", texts)


def test_a_time_is_never_typed_as_a_vector():
    with pytest.raises(KeyError):
        inputs.entered_vector("time", ["1", "2"])
    with pytest.raises(KeyError):
        inputs.entered_by_angles("time", "1", ["30"])


@pytest.mark.parametrize("text", ["", "abc", "1,5", "9.8 m", "--1", "1e", "1_0", "inf"])
def test_a_component_that_is_no_number_is_refused_and_changes_nothing(text):
    scene, ball = flat_scene()
    before = readings.snapshot(scene)
    with pytest.raises(ValueError):
        scene.set_velocity(ball.id, inputs.entered_vector("velocity", ["1", text]))
    with pytest.raises(ValueError):
        scene.set_velocity(
            ball.id, inputs.entered_component("velocity", scene.reading(ball.id).v, 0, text)
        )
    assert readings.snapshot(scene) == before


def test_one_component_typed_keeps_every_other_exactly_as_it_was():
    scene, ball = flat_scene()
    for _ in range(25):
        scene.step()
    before = scene.reading(ball.id).v

    edited = inputs.entered_component("velocity", before, 0, "12")

    assert edited[0] is decimal("12", METRE_PER_SECOND)
    assert edited[1] is before[1]  # range and all
    scene.set_velocity(ball.id, edited)
    after = readings.figure(scene.reading(ball.id).v)["components"]
    assert after[0]["value"] == 12.0
    assert after[1] == readings.figure(before)["components"][1]


def test_a_component_is_typed_only_into_an_axis_the_vector_has_and_in_its_unit():
    velocity = inputs.entered_vector("velocity", ["3", "4"])
    for axis in (-1, 2, 1.0, None):
        with pytest.raises(ValueError):
            inputs.entered_component("velocity", velocity, axis, "1")
    with pytest.raises(TypeError):
        inputs.entered_component("velocity", decimal("3", METRE_PER_SECOND), 0, "1")
    with pytest.raises(DimensionError):
        inputs.entered_component("position", velocity, 0, "1")  # a length among speeds


def test_a_speed_and_an_angle_give_the_vector_a_preset_builds_from_them():
    typed = inputs.entered_by_angles("velocity", "20", ["45"])

    built = polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS)))
    assert typed.axes == 2 and same(typed, built)
    from simulation import presets

    scene = presets.load(presets.find_preset("LAUNCH_45"))
    [ball] = scene.objects()
    assert same(typed, scene.reading(ball.id).v)


def test_a_speed_an_elevation_and_an_azimuth_give_the_kick_turned_to_the_side():
    typed = inputs.entered_by_angles("velocity", "20", ["45", " 30 "])

    built = spherical(
        decimal("20", METRE_PER_SECOND),
        degrees(decimal("45", DIMENSIONLESS)),
        degrees(decimal("30", DIMENSIONLESS)),
    )
    assert typed.axes == 3 and same(typed, built)
    from simulation import presets

    scene = presets.load(presets.find_preset("KICK_TO_THE_SIDE"))
    turned = scene.objects()[1]
    assert same(typed, scene.reading(turned.id).v)
    assert same(
        inputs.entered_by_angles("acceleration", "9.8", ["-90"]),
        polar(decimal("9.8", METRE_PER_SECOND_SQUARED), degrees(decimal("-90", DIMENSIONLESS))),
    )


@pytest.mark.parametrize(
    "length, angles",
    [
        ("20", []),  # no direction
        ("20", ["1", "2", "3"]),  # three angles
        ("-20", ["45"]),  # a negative length
        ("20", ["north"]),  # no number
        ("twenty", ["45"]),
        ("20", ["1000"]),  # beyond the engine's reach of 8 rad: reduce it first
    ],
)
def test_a_direction_the_engine_cannot_take_is_refused_and_changes_nothing(length, angles):
    scene, ball = flat_scene()
    before = readings.snapshot(scene)
    with pytest.raises(ValueError):
        scene.set_velocity(ball.id, inputs.entered_by_angles("velocity", length, angles))
    assert readings.snapshot(scene) == before


def test_a_typed_vector_of_the_wrong_number_of_axes_is_refused_by_the_scene():
    scene, ball = flat_scene()
    before = readings.snapshot(scene)
    with pytest.raises(ValueError):
        scene.set_position(ball.id, inputs.entered_vector("position", ["1", "2", "3"]))
    assert readings.snapshot(scene) == before
    assert readings.figure(inputs.entered_vector("position", ["1", "2"]))["unit"] == str(METRE)


def test_a_typo_is_refused_whatever_was_typed_before_it():
    inputs.entered("position", "1")  # the engine's decimal() now holds 1 m
    for text in ("1e", "1E", "1e+"):
        with pytest.raises(ValueError):
            inputs.entered("position", text)
        with pytest.raises(ValueError):
            inputs.entered_vector("position", [text, "0"])
