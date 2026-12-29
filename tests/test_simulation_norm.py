"""The norm of a vector's length is a scene choice, apart from the metric of distances (A1.26).

Our universe reads a vector's length by Euclid's norm, √(v · v). A scene may bend it to the
Manhattan norm or the max norm at any moment, while distances keep A1.3's metric. A velocity
of (0.6, 0.8) m/s then reads 1 m/s, 1.4 m/s or 0.8 m/s, and ½ m |v|² with it; energy is
withdrawn where a velocity can turn, and the parts of a scene that read Euclid's norm alone
refuse the bend.
"""

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.rotation import shapes
from physics.electromagnetism.charge.units import COULOMB
from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene


def walker(norm=None, gravitation=False):
    """A 1 kg body at (1, 0) m moving at (0.6, 0.8) m/s, and a heavy body at the origin."""
    scene = Scene(axes=2)
    scene.set_step_size(decimal("0.001", SECOND))
    if gravitation:
        scene.set_gravitation(True)
    if norm is not None:
        scene.set_norm(norm)
    scene.add_body(
        "Heavy",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1e10", KILOGRAM),
    )
    body = scene.add_body(
        "Walker",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(decimal("0.6", METRE_PER_SECOND), decimal("0.8", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    return scene, body


def walker_reading(scene):
    return [o for o in readings.snapshot(scene)["objects"] if o["name"] == "Walker"][0]


def test_the_norm_is_a_scene_choice_apart_from_the_metric():
    scene, _ = walker()
    assert scene.norm.name == "euclidean" and scene.metric.name == "euclidean"
    scene.set_norm("manhattan")
    assert scene.norm.name == "manhattan" and scene.metric.name == "euclidean"
    assert scene.bends() == {"A1.26": "manhattan"}
    scene.bend("A1.3", "chebyshev")
    assert scene.norm.name == "manhattan" and scene.metric.name == "chebyshev"
    rows = {row["id"]: row for row in readings.universe(scene)}
    assert rows["A1.26"]["when"] == "at any moment" and rows["A1.3"]["when"] == "before a run"
    assert rows["A1.26"]["value"] == "manhattan" and "turns" in rows["A1.26"]["rule"]
    scene.step()
    scene.set_norm("chebyshev")  # A1.26 bends at any moment, A1.3 before a run
    with pytest.raises(ValueError, match="before a run"):
        scene.bend("A1.3", "euclidean")
    with pytest.raises(ValueError, match="A0.43"):
        scene.set_norm("p = 3")
    scene.unbend("A1.26")
    assert "A1.26" not in scene.bends()


@pytest.mark.parametrize(
    ("norm", "speed"), [("euclidean", 1.0), ("manhattan", 1.4), ("chebyshev", 0.8)]
)
def test_a_velocity_reads_its_length_and_its_kinetic_energy_by_the_norm(norm, speed):
    scene, _ = walker(norm)
    found = walker_reading(scene)
    assert found["telemetry"]["speed"]["value"] == pytest.approx(speed, 1e-12)
    assert found["v"]["magnitude"]["value"] == pytest.approx(speed, 1e-12)
    assert found["telemetry"]["kinetic energy"]["value"] == pytest.approx(0.5 * speed**2, 1e-12)
    assert found["energy"]["kinetic"]["value"] == pytest.approx(0.5 * speed**2, 1e-12)
    assert found["x"]["magnitude"]["value"] == pytest.approx(1.0, 1e-12)


def test_a_turning_body_keeps_its_euclidean_speed_and_changes_its_manhattan_speed():
    scene = presets.load(presets.find_preset("MANHATTAN_SPEEDS"))
    [energy] = [row for row in readings.laws(scene) if row["law"] == "energy"]
    assert not energy["expected"] and energy["bent"] == ["A1.26"]
    for row in readings.laws(scene):
        if row["law"] != "energy":
            assert row["expected"] and row["bent"] == []
    body = [o for o in scene.objects() if o.name == "Turning body"][0]
    start = walker_reading_named(scene, "Turning body")
    assert start["telemetry"]["speed"]["value"] == pytest.approx(0.81696, 1e-9)
    for _ in range(250):  # to 0.25 s
        scene.step()
    turned = walker_reading_named(scene, "Turning body")
    euclid = body.particle.v.magnitude().value
    assert euclid == pytest.approx(0.81696, 1e-5)  # the orbit keeps its Euclidean speed
    vx, vy = (abs(c.value) for c in body.particle.v)
    assert turned["telemetry"]["speed"]["value"] == pytest.approx(vx + vy, 1e-9)
    assert turned["telemetry"]["speed"]["value"] > 1.1 * euclid  # turned by 0.2 rad
    scene.set_norm("euclidean")  # live: the same body read by Euclid's norm again
    assert walker_reading_named(scene, "Turning body")["telemetry"]["speed"][
        "value"
    ] == pytest.approx(euclid, 1e-12)


def walker_reading_named(scene, name):
    return [o for o in readings.snapshot(scene)["objects"] if o["name"] == name][0]


def test_energy_is_withdrawn_only_where_a_velocity_can_turn():
    alone, _ = walker("manhattan")
    assert all(row["expected"] for row in readings.laws(alone) if row["law"] == "energy")
    pulled, _ = walker("manhattan", gravitation=True)
    [energy] = [row for row in readings.laws(pulled) if row["law"] == "energy"]
    assert not energy["expected"] and "(A1.26 bent)" in energy["reason"]


def test_a_bent_norm_is_refused_where_a_part_reads_euclids_alone():
    scene, body = walker("manhattan")
    with pytest.raises(ValueError, match="A1.26"):
        scene.set_charge(body.id, _coulomb("1e-6"))
    with pytest.raises(ValueError, match="A1.26"):
        scene.add_static_body(
            "Floor", x=Vector2(0.0 * METRE, decimal("-5", METRE)),
            shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
        )  # fmt: skip
    ours, _ = walker()
    ours.add_static_body(
        "Floor", x=Vector2(0.0 * METRE, decimal("-5", METRE)),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    )  # fmt: skip
    with pytest.raises(ValueError, match="Floor"):
        ours.set_norm("manhattan")
    assert ours.norm.name == "euclidean"


def _coulomb(text):
    return decimal(text, COULOMB)
