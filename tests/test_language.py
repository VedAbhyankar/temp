"""The scene language, sprint 1: each example preset's program compiles to a Scene that reads what the preset
reads (the round trip), and a refused program is refused at its line."""

import pytest

from simulation import presets
from simulation.language.compile import compile_program
from simulation.language.program import program_of
from simulation.language.syntax import LanguageError

EXAMPLES = ("BALL_DROP", "LAUNCH_45", "CART_AND_CAR", "CUT_SHOT", "EARTH_AND_MOON", "BALL_BOUNCES_BACK",
            "LIKE_AND_UNLIKE", "HEAVIER_WHEN_STUCK")
NEW_CONSTRUCTS = ("UNIFORM_CIRCLE", "WHEEL_SPUN_UP", "CYCLOID_CUSP", "S_BEND", "MIRROR_HELIX", "NEWTONS_POLYGON",
                  "PROJECTILE_DECOMPOSED", "ROCKET", "PATRIOT_CLOCK", "SPEED_PROPORTIONAL_TO_DISTANCE")  # path kinds, accelerate, clock, rate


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


def test_a_mass_and_a_gm_together_are_refused_at_the_gm_line():
    text = 'scene "g"\ntier 5\naxes 2\nbody Sun\n  mass 1 kg\n  gm 1.3e20 m^3/s^2\n  x (0, 0) m\n'
    with pytest.raises(LanguageError) as refused:
        compile_program(text, path="g.scene")
    assert refused.value.line == 6
    assert "A5.43" in refused.value.message


def test_electrostatics_off_is_written_and_compiles_back():
    text = program_of("OPPOSITE_CURVES")  # two protons at one place: no Coulomb push between them (A11.3)
    assert "electrostatics off" in text
    compiled = compile_program(text, path="OPPOSITE_CURVES").scene
    assert compiled.electrostatics is False
    assert compiled.charges()


def test_the_writer_writes_the_causes_the_author_set():
    text = program_of("LAUNCH_45")
    assert "v polar(20 m/s, 45 degrees)" in text
    assert "surface_pull(earth)" in text


@pytest.mark.parametrize("key", NEW_CONSTRUCTS)
def test_the_tier_0_and_1_constructs_are_written_whole_and_read_what_the_preset_reads(key):
    text = program_of(key)
    assert "# not yet" not in text
    preset_scene = presets.load(presets.find_preset(key))
    compiled = compile_program(text, path=key).scene
    preset_scene.run()
    compiled.run()
    assert _overlap(preset_scene.time, compiled.time)
    for name, path in preset_scene.prescribed_paths().items():
        for field in ("r", "v", "a"):
            ours = _components(getattr(preset_scene.path_state(name), field))
            theirs = _components(getattr(compiled.path_state(name), field))
            assert all(_overlap(a, b) for a, b in zip(ours, theirs)), (name, field)
