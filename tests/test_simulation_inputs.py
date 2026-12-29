"""What a person types into the sandbox, as the quantities a scene takes.

Typing 9.8 for an acceleration means exactly 9.8 m/s^2: the decimal as
written, in the SI unit of the role it is typed into. Typing -9.8 twice gives
one number, so two bodies given it fall alike. Text that is no decimal number,
or nothing at all, is refused, and the scene does not change. A minus sign
pasted from a document counts as a minus.
"""

import pytest

from simulation.epistemic import inputs
from simulation.observables import readings
from simulation.scene import Scene


def test_a_typed_number_is_the_decimal_written_in_the_unit_of_its_role():
    acceleration = inputs.entered("acceleration", " -9.8 ")

    assert readings.figure(acceleration)["unit"] == "m/s^2"
    assert readings.figure(acceleration)["value"] == -9.8
    assert readings.figure(inputs.entered("position", "20"))["unit"] == "m"
    assert readings.figure(inputs.entered("velocity", "1.5e1"))["value"] == 15.0
    assert readings.figure(inputs.entered("time", "0.001"))["unit"] == "s"
    assert inputs.entered("acceleration", "-9.8") is inputs.entered("acceleration", "-9.80")
    assert inputs.UNIT_SYMBOLS == {
        "position": "m", "velocity": "m/s", "acceleration": "m/s^2", "time": "s",
        "mass": "kg", "gm": "m^3/s^2", "force": "kg m/s^2",  # Tier 5's G M (A5.43)
        "angle": "1", "spin": "1/s", "torque": "kg m^2/s^2",  # Tier 6's: rad, rad/s, N m
    }  # fmt: skip


def test_a_pasted_minus_sign_counts_as_a_minus():
    assert readings.figure(inputs.entered("velocity", "−5"))["value"] == -5.0


@pytest.mark.parametrize("text", ["", "abc", "1,5", "9.8 m", "--1", "1e", "."])
def test_text_that_is_no_decimal_number_is_refused_and_changes_nothing(text):
    scene = Scene()
    ball = scene.add_object(
        "Ball", x=inputs.entered("position", "20"), v=inputs.entered("velocity", "0"),
        a=inputs.entered("acceleration", "-9.8"),
    )  # fmt: skip
    before = readings.snapshot(scene)
    with pytest.raises(ValueError):
        scene.set_position(ball.id, inputs.entered("position", text))
    assert readings.snapshot(scene) == before


def test_watches_and_scheduled_changes_read_as_plain_rows():
    scene = Scene()
    rocket = scene.add_object(
        "Rocket", x=inputs.entered("position", "0"), v=inputs.entered("velocity", "0"),
        a=inputs.entered("acceleration", "20"),
    )  # fmt: skip
    change = scene.schedule_acceleration(
        rocket.id, inputs.entered("time", "10"), inputs.entered("acceleration", "-9.8")
    )
    top = scene.watch_velocity(rocket.id, inputs.entered("velocity", "0"))
    scene.stop_when(top)

    [row] = readings.schedule_rows(scene)
    assert row["object"] == "Rocket" and row["change"] is change
    assert row["time"]["value"] == 10.0 and row["acceleration"]["unit"] == "m/s^2"
    [watch] = readings.watch_rows(scene)
    assert (
        watch["label"] == "Rocket reaches v = 0 m/s" and watch["watch"] is top and watch["is_stop"]
    )


def test_the_calculator_is_sampled_for_a_graph_along_the_bodys_history():
    scene = Scene(step_size=inputs.entered("time", "0.01"))
    car = scene.add_object(
        "Car", x=inputs.entered("position", "0"), v=inputs.entered("velocity", "0"),
        a=inputs.entered("acceleration", "2"),
    )  # fmt: skip
    for _ in range(1000):
        scene.step()
    samples = readings.calculator_samples(scene, car.id, count=11)

    assert len(samples) == 11
    times = [t for t, _, _ in samples]
    assert abs(times[0]) < 1e-12 and abs(times[-1] - 10.0) < 1e-9
    for t, x, v in samples:
        assert abs(x - t * t) < 1e-9 and abs(v - 2 * t) < 1e-9
