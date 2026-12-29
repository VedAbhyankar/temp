"""What a person types for Tier 2: a mass in kilograms, a force in newtons.

Typing 20 into a mass means exactly 20 kg; typing 200 and 0 into a force means
the vector (200, 0) N, each component the decimal written, as a velocity's
are. A force typed as its length and its direction in degrees is the very
vector the engine's polar() and spherical() make of the same numbers, so a
force typed in the sandbox is the force a preset sets. A mass is never a
vector; a force typed into a field of another role is refused by the scene's
dimension check; a mass that is not surely positive is refused by the scene,
which then does not change; text that is no number is refused before
anything changes.
"""

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE_PER_SECOND_SQUARED,
    DimensionError,
    decimal,
)
from mathematics.special.angles import degrees, polar, spherical
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from simulation.epistemic import inputs
from simulation.observables import readings
from simulation.scene import Scene


def same(first, second):
    """Two vectors with the same components, value for value and range for range."""
    return [(c.value, c.radius, c.dimension) for c in first] == [
        (c.value, c.radius, c.dimension) for c in second
    ]


def cart_scene():
    scene = Scene(axes=2)
    cart = scene.add_body(
        "Cart",
        x=inputs.entered_vector("position", ["0", "0"]),
        v=inputs.entered_vector("velocity", ["0", "0"]),
        mass=inputs.entered("mass", "20"),
    )
    return scene, cart


def test_a_mass_is_the_decimal_typed_in_kilograms_and_never_a_vector():
    mass = inputs.entered("mass", " 20 ")

    assert mass is decimal("20", KILOGRAM)
    assert readings.figure(mass) == {"value": 20.0, "radius": 0.0, "unit": "kg"}
    assert inputs.entered("mass", "0.17") is inputs.entered("mass", "0.170")
    with pytest.raises(KeyError):
        inputs.entered_vector("mass", ["1", "2"])
    with pytest.raises(KeyError):
        inputs.entered_by_angles("mass", "1", ["30"])


def test_a_force_is_typed_component_by_component_in_newtons():
    force = inputs.entered_vector("force", ["200", "−0"])

    assert isinstance(force, Vector) and force.axes == 2
    assert force[0] is decimal("200", NEWTON) and force.dimension == NEWTON
    figure = readings.figure(inputs.entered_vector("force", ["3", "4", "0"]))
    assert figure["unit"] == "kg m/s^2" and figure["axes"] == 3
    assert inputs.entered("force", "5") is decimal("5", NEWTON)
    pushed = inputs.entered_component("force", force, 1, "50")
    assert pushed[0] is force[0] and pushed[1] is decimal("50", NEWTON)


def test_a_force_typed_as_its_length_and_angles_is_the_engines_own_vector():
    typed = inputs.entered_by_angles("force", "200", ["30"])
    made = polar(decimal("200", NEWTON), degrees(decimal("30", DIMENSIONLESS)))
    assert same(typed, made)

    solid = inputs.entered_by_angles("force", "10", ["45", "-60"])
    turned = spherical(
        decimal("10", NEWTON),
        degrees(decimal("45", DIMENSIONLESS)),
        degrees(decimal("-60", DIMENSIONLESS)),
    )
    assert same(solid, turned)
    with pytest.raises(ValueError):
        inputs.entered_by_angles("force", "-1", ["30"])  # turn the angle instead


def test_a_typed_force_and_mass_are_the_scenes_own_and_give_a_equal_to_f_over_m():
    scene, cart = cart_scene()
    scene.set_force(cart.id, "push", inputs.entered_vector("force", ["200", "0"]))

    body = readings.snapshot(scene)["objects"][0]
    assert body["mass"]["value"] == 20.0
    assert [c["value"] for c in body["forces"]["push"]["components"]] == [200.0, 0.0]
    assert [c["value"] for c in body["a"]["components"]] == [10.0, 0.0]


@pytest.mark.parametrize("text", ["0", "-2", "-0"])
def test_a_mass_not_surely_positive_is_refused_and_changes_nothing(text):
    scene, cart = cart_scene()
    before = readings.snapshot(scene)
    with pytest.raises(ValueError):
        scene.set_mass(cart.id, inputs.entered("mass", text))
    assert readings.snapshot(scene) == before


@pytest.mark.parametrize("text", ["", "abc", "200 N", "1e", "--1"])
def test_a_force_component_that_is_no_number_is_refused_and_changes_nothing(text):
    scene, cart = cart_scene()
    before = readings.snapshot(scene)
    with pytest.raises(ValueError):
        scene.set_force(cart.id, "push", inputs.entered_vector("force", [text, "0"]))
    assert readings.snapshot(scene) == before


def test_a_force_typed_in_the_wrong_role_is_refused_by_its_dimension():
    scene, cart = cart_scene()
    before = readings.snapshot(scene)
    with pytest.raises(DimensionError):
        scene.set_force(cart.id, "push", inputs.entered_vector("acceleration", ["200", "0"]))
    with pytest.raises(DimensionError):
        scene.set_mass(cart.id, inputs.entered("force", "20"))
    with pytest.raises(DimensionError):
        scene.set_gravity(inputs.entered_vector("force", ["0", "-9.8"]))
    assert readings.snapshot(scene) == before
    field = inputs.entered_vector("acceleration", ["0", "-9.8"])
    scene.set_gravity(field)  # a field is typed as an acceleration, N/kg
    assert scene.gravity is field and field.dimension == METRE_PER_SECOND_SQUARED
