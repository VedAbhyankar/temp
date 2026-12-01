"""The scene language, sprint 1: each example preset's program compiles to a Scene that reads what the preset
reads (the round trip), and a refused program is refused at its line."""

import pytest

from simulation import presets
from mathematics.quantity import METRE, SECOND
from simulation.language.compile import compile_program, value_of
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
    assert "v (" in text  # B38: the components with their ends; the polar call is not written (parity cause P)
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


def test_a_reciprocal_unit_reads_as_the_inverse_of_its_product():
    rate = value_of("0.5 1/s")  # 1/s: the reciprocal of one unit, checked as any unit is (section 4, language.md)
    assert rate.dimension == SECOND**-1 and rate.value == pytest.approx(0.5)
    assert value_of("1/m s").dimension == (METRE * SECOND)**-1  # the reciprocal of a product, inverted as a whole
    assert value_of("2 1/s^2").dimension == SECOND**-2
    with pytest.raises(LanguageError) as refused:
        value_of("1/m/s")  # a quotient after a reciprocal is ambiguous, and is refused at its place
    assert "reciprocal" in refused.value.message


def test_the_axes_program_writes_its_coupling_rate_as_one_over_a_second():
    text = program_of("A_WORLD_WHERE_THE_AXES_TALK")
    assert "bend A1.5 0.1 1/s" in text
    assert "rad/s" not in text  # the coupling is a rate of the Scene, written with no rad


def test_the_mile_per_hour_is_exact_and_reads_the_gao_scud_speed():
    speed = value_of("3750 mph")  # the mile of 1609.344 m over the hour: 0.44704 m/s exactly (CLOCK_THAT_ROUNDS)
    assert speed.dimension == METRE / SECOND
    assert speed.value == pytest.approx(1676.4, abs=1e-9)


def test_quoted_on_an_angle_is_half_a_unit_in_radians():
    # 1 degrees (quoted): the last written place is the units' place, so the range is half a degree,
    # 0.5 * pi / 180 = 0.0087266 rad; it was read as 0.5 rad (57.3 times too wide) before the fix (V1).
    value = value_of("1 degrees (quoted)")
    assert value.radius == pytest.approx(0.00872664625997166, rel=1e-12)


def test_a_degree_over_a_second_keeps_its_dimension():
    # 1 deg/s is (pi/180) rad/s: the /s was dropped before the fix, and the value read as a bare angle (V6).
    import math
    value = value_of("1 deg/s")
    assert value.dimension == SECOND**-1
    assert value.value == pytest.approx(math.pi / 180, rel=1e-12)


def test_a_degree_squared_keeps_its_power():
    # 1 deg^2 is (pi/180)^2 rad^2: the ^2 was dropped before the fix, and the value read as one degree (V7).
    import math
    value = value_of("1 degrees^2")
    assert value.value == pytest.approx((math.pi / 180) ** 2, rel=1e-12)


@pytest.mark.parametrize("key", ("THIRD_LAW_INVERSE_CUBE", "LAUNCH_45", "ELECTRONS_AT_THE_ULTIMATE_SPEED",
                                 "BALL_BOUNCES_BACK"))
def test_save_as_program_carries_the_bends_model_errors_relativity_and_statics(key):
    # P2: the sandbox's Save as program dropped the bends, the model errors and relativity, and wrote a static
    # body with no shape, which does not compile. The saved program must be the same universe.
    from simulation.language.program import scene_program
    scene = presets.load(presets.find_preset(key))
    saved = compile_program(scene_program(scene), path=key).scene
    assert sorted(saved.bends()) == sorted(scene.bends())
    assert sorted(saved.model_errors()) == sorted(scene.model_errors())
    assert saved.relativistic == scene.relativistic


def test_print_and_read_keep_every_range_bit_for_bit():
    # P3: a range printed and read back widened by two units in the last place each cycle (the electron's mass
    # in ELECTRONS_AT_THE_ULTIMATE_SPEED). The ends must hold after every print and read, bit for bit.
    from simulation.language.program import _quantity
    first = value_of("9.1093837139e-31 kg +- 8.400003069733417e-40 kg")
    second = value_of(_quantity(first, None))
    third = value_of(_quantity(second, None))
    assert (second.lower, second.upper) == (first.lower, first.upper)
    assert (third.lower, third.upper) == (second.lower, second.upper)


_REPEAT_BASE = ['scene "a"', 'axes 1', 'tier 5', 'body Ball', '  mass 1 kg', '  x 0 m', '  v 0 m/s']
_REPEATS = (
    ('stop at 1 s', 'stop at 2 s'),
    ('step 0.1 s', 'step 0.2 s'),
    ('watch w: Ball.x reaches 1 m', 'watch w: Ball.x reaches 2 m'),
    ('let k = 1 m', 'let k = 2 m'),
    ('bend A0.8 off', 'bend A0.8 on'),
    ('model error "lag" 1 m/s^2 by "first omitted term" from "x"',
     'model error "lag" 2 m/s^2 by "first omitted term" from "y"'),
)


@pytest.mark.parametrize("first, second", _REPEATS)
def test_a_repeated_statement_is_refused_at_its_line_naming_the_first(first, second):
    # F5 (C5, C7, C9, C22): a repeated watch label, stop, let, setting, bend or model error was accepted silently.
    lines = _REPEAT_BASE + [first, second]
    with pytest.raises(LanguageError) as refused:
        compile_program("\n".join(lines) + "\n", path="repeat.scene")
    assert refused.value.line == len(lines)
    assert f"line {len(_REPEAT_BASE) + 1}" in refused.value.message


def test_a_second_scene_header_is_refused_at_its_line():
    text = '\n'.join(_REPEAT_BASE + ['scene "b"']) + "\n"
    with pytest.raises(LanguageError) as refused:
        compile_program(text, path="header.scene")
    assert refused.value.line == len(_REPEAT_BASE) + 1


def test_a_second_tier_line_is_refused_at_its_line_naming_the_first():
    text = '\n'.join(_REPEAT_BASE + ['tier 6']) + "\n"  # the base's tier 5 is the first occurrence, at line 3
    with pytest.raises(LanguageError) as refused:
        compile_program(text, path="tier.scene")
    assert refused.value.line == len(_REPEAT_BASE) + 1
    assert "line 3" in refused.value.message
