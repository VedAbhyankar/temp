"""The scene language, sprint 1: each example preset's program compiles to a Scene that reads what the preset
reads (the round trip), and a refused program is refused at its line."""

import pytest

from simulation import presets
from simulation.language.compile import compile_program
from simulation.language.program import program_of
from simulation.language.syntax import LanguageError

EXAMPLES = ("BALL_DROP", "LAUNCH_45", "CART_AND_CAR", "CUT_SHOT", "EARTH_AND_MOON", "BALL_BOUNCES_BACK")


def _overlap(a, b):
    return a.lower <= b.upper and b.lower <= a.upper


def _components(value):
    return list(value) if hasattr(value, "__iter__") and not hasattr(value, "lower") else [value]


@pytest.mark.parametrize("key", EXAMPLES)
def test_round_trip_reads_what_the_preset_reads(key):
    preset_scene = presets.load(presets.find_preset(key))
    compiled = compile_program(program_of(key), path=key).scene
    preset_scene.run()
    compiled.run()
    assert _overlap(preset_scene.time, compiled.time)
    preset_bodies = {body.name: body.id for body in preset_scene.objects()}
    compiled_bodies = {body.name: body.id for body in compiled.objects()}
    assert set(preset_bodies) == set(compiled_bodies)
    for name, object_id in preset_bodies.items():
        read, made = preset_scene.reading(object_id), compiled.reading(compiled_bodies[name])
        for field in ("x", "v"):
            ours, theirs = _components(getattr(read, field)), _components(getattr(made, field))
            assert len(ours) == len(theirs)
            assert all(_overlap(a, b) for a, b in zip(ours, theirs)), (name, field)


def test_refusal_names_the_line_of_the_wrong_unit():
    text = 'scene "bad"\ntier 2\nbody Ball\n  mass 2 s\n  x (0, 1) m\n'
    with pytest.raises(LanguageError) as refused:
        compile_program(text, path="bad.scene")
    assert refused.value.line == 4
    assert "mass" in refused.value.message
