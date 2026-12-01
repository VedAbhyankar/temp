"""Tier 0's thought experiments: scenes that make the lesson's laws vivid on a line.

Proof: tier0.md, "Methods and proofs", `tier0_thought.py`, the module."""

from mathematics.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from simulation.presets.preset import Preset
from simulation.uniform_field import surface_pull, uniform_field_model_error


def achilles_and_the_tortoise(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    achilles = scene.add_object(
        "Achilles",
        x=0.0 * METRE,
        v=decimal("10", METRE_PER_SECOND),
        a=0.0 * METRE_PER_SECOND_SQUARED,
    )
    tortoise = scene.add_object(
        "Tortoise",
        x=decimal("100", METRE),
        v=decimal("1", METRE_PER_SECOND),
        a=0.0 * METRE_PER_SECOND_SQUARED,
    )
    for place in ("100", "110", "111", "111.1"):
        scene.watch_position(achilles.id, decimal(place, METRE))
    scene.stop_when(scene.watch_meeting(achilles.id, tortoise.id))


def chase_on_a_moving_deck(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    scene.add_object(
        "Mast",
        x=0.0 * METRE,
        v=decimal("5", METRE_PER_SECOND),
        a=0.0 * METRE_PER_SECOND_SQUARED,
    )
    deck_cat = scene.add_object(
        "Cat on deck",
        x=0.0 * METRE,
        v=decimal("5", METRE_PER_SECOND),
        a=decimal("1", METRE_PER_SECOND_SQUARED),
    )
    deck_mouse = scene.add_object(
        "Mouse on deck",
        x=0.0 * METRE,
        v=decimal("7", METRE_PER_SECOND),
        a=0.0 * METRE_PER_SECOND_SQUARED,
    )
    quay_cat = scene.add_object(
        "Cat on the quay",
        x=0.0 * METRE,
        v=0.0 * METRE_PER_SECOND,
        a=decimal("1", METRE_PER_SECOND_SQUARED),
    )
    quay_mouse = scene.add_object(
        "Mouse on the quay",
        x=0.0 * METRE,
        v=decimal("2", METRE_PER_SECOND),
        a=0.0 * METRE_PER_SECOND_SQUARED,
    )
    scene.watch_meeting(deck_cat.id, deck_mouse.id)
    scene.watch_meeting(quay_cat.id, quay_mouse.id)
    scene.stop_at_time(decimal("5", SECOND))


def one_meeting_on_three_worlds(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    scene.carry_model_error(
        "the uniform field over the Earth's fall",
        uniform_field_model_error(decimal("20", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the uniform field over the Moon's fall",
        uniform_field_model_error(decimal("20", METRE), "moon"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the uniform field over Jupiter's fall",
        uniform_field_model_error(decimal("20", METRE), "jupiter"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    worlds = (
        ("Earth", -surface_pull("earth")),  # the Earth's pull at its surface, from the record (A5.27)
        ("Moon", -surface_pull("moon")),  # the Moon's pull at its surface, from the record (A5.27)
        ("Jupiter", -surface_pull("jupiter")),  # Jupiter's pull at its equatorial radius, from the record (A5.27)
    )
    for world, pull in worlds:
        dropped = scene.add_object(
            f"Dropped on {world}",
            x=decimal("20", METRE),
            v=0.0 * METRE_PER_SECOND,
            a=pull,
        )
        thrown = scene.add_object(
            f"Thrown on {world}",
            x=0.0 * METRE,
            v=decimal("20", METRE_PER_SECOND),
            a=pull,
        )
        scene.watch_meeting(dropped.id, thrown.id)
    scene.stop_at_time(decimal("1.2", SECOND))


TIER0_THOUGHT_PRESETS = [
    Preset(
        "ACHILLES_AND_THE_TORTOISE",
        "Achilles and the tortoise",
        "Zeno's race: Achilles at 10 m/s reaches each place the tortoise was at 10, 11, 11.1 "
        "and 11.11 s, steps that shrink tenfold, and passes it at 100/9 s, 111.11 m along.",
        achilles_and_the_tortoise,
        focus="Achilles",
        view="horizontal",
        no_evidence="Zeno's thought experiment: the shrinking steps are the argument's, and no measured race is modelled",
    ),
    Preset(
        "CHASE_ON_A_MOVING_DECK",
        "A chase on a moving deck",
        "A cat chases a mouse on a ship's deck moving at 5 m/s and on the quay: both cats "
        "catch their mice at 4 s, 8 m from where the chase began, as measured from where "
        "it is run.",
        chase_on_a_moving_deck,
        focus="Cat on deck",
        view="horizontal",
        no_evidence="a thought experiment: the catch follows from the relative motion of deck and quay, and no measured chase is modelled",
    ),
    Preset(
        "ONE_MEETING_ON_THREE_WORLDS",
        "One meeting on three worlds",
        "A ball dropped from 20 m and one thrown up at 20 m/s meet at 1 s on the Earth, the "
        "Moon and Jupiter alike; only the height of the meeting depends on the world.",
        one_meeting_on_three_worlds,
        focus="Thrown on Earth",
        view="vertical",
        no_evidence="a thought experiment: each world's pull is an input of the scene, and no measured meeting on any of the three is modelled",
    ),
]
