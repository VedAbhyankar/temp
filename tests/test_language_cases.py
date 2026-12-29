"""The scenarios of the old compiler's tests (tests/test_language.py, deleted by the switch of M8, section 11.3 of
docs/project/plans/language_spec.md) that still hold for the language, kept as cases (Q6): a program read by the
compiler gives the Scene the preset gives; a wrong unit and a repeated statement are refused at their lines; a
scene saved as a program (K3) checks, carries its settings and reads back bit for bit.

The scenarios that stated the old writer (`program_of`), the old dialect's value reader (`value_of`) or a construct
of a tier not built yet (a gm, a static body, electrostatics, a path kind) went with the old compiler: the writer
is retired (K1), the literals are tests/test_language_literals.py's, and the presets of Tiers 0 and 1 are
compared by tools/language/language_parity.py.
"""

from __future__ import annotations

import pytest

from simulation import presets
from simulation.language.frontend import numbers, printer
from simulation.language import pipeline
from simulation.language.analysis import run as language_run
from simulation.language.frontend.scene_program import scene_program

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLDS = ROOT / "worlds"
CORPUS = ROOT / "tests" / "language" / "corpus"


def _overlap(a, b):
    return a.lower <= b.upper and b.lower <= a.upper


def _components(value):
    return list(value) if hasattr(value, "__iter__") and not hasattr(value, "lower") else [value]


def _errors(lines):
    checked = pipeline.check("\n".join(lines) + "\n", file="case.scene", folder=ROOT)
    return [(error.code, error.primary.line) for error in checked.errors]


@pytest.mark.parametrize("key, tier", (("BALL_DROP", 0), ("LAUNCH_45", 1)))
def test_round_trip_reads_what_the_preset_reads(key, tier):
    preset_scene = presets.load(presets.find_preset(key))
    folder = WORLDS / f"tier{tier}" if (WORLDS / f"tier{tier}").is_dir() else CORPUS / f"tier{tier}"
    path = folder / f"{key}.scene"
    built = language_run.build(path.read_text(encoding="utf-8"), file=str(path), folder=path.parent)
    assert built.ok
    compiled = built.scene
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


def test_a_wrong_unit_is_refused_at_its_line():
    lines = ['scene "bad"', 'tier 2', 'body Ball', '  mass 2 s', '  place (0, 1) m']
    assert ("E401", 4) in _errors(lines)  # a mass is in kg, and 2 s is a time


_BASE = ['scene "a"', 'tier 0', 'axes 1', 'body Ball', '  place 0 m', '  velocity 0 m/s']
_REPEATS = (
    ('stop at 1 s', 'stop at 2 s', "E603"),
    ('step 0.1 s', 'step 0.2 s', "E606"),
    ('watch w: Ball.x reaches 1 m', 'watch w: Ball.x reaches 2 m', "E301"),
    ('let k = 1 m', 'let k = 2 m', "E301"),
    ('model error "lag" 1 m/s^2 by "first omitted term" from "x"',
     'model error "lag" 2 m/s^2 by "first omitted term" from "y"', "E610"),
)


@pytest.mark.parametrize("first, second, code", _REPEATS)
def test_a_repeated_statement_is_refused_at_its_line(first, second, code):
    # F5: a repeated watch label, stop, let, setting or model error was accepted silently.
    lines = _BASE + [first, second]
    assert (code, len(lines)) in _errors(lines)


def test_a_second_scene_header_is_refused_at_its_line():
    lines = _BASE + ['scene "b"']
    assert ("E200", len(lines)) in [(code, line) for code, line in _errors(lines)]


def test_a_second_tier_line_is_refused_at_its_line():
    lines = _BASE + ['tier 1']
    assert ("E602", len(lines)) in _errors(lines)


@pytest.mark.parametrize("key", ("BALL_DROP", "LAUNCH_45"))
def test_save_as_program_checks_and_carries_the_model_errors(key):
    # P2: the sandbox's Save as program dropped the model errors. The saved program is the same universe (K3).
    scene = presets.load(presets.find_preset(key))
    saved = scene_program(scene, key)
    checked = pipeline.check(saved, file="saved.scene", folder=ROOT)
    assert checked.errors == ()
    built = language_run.build(saved, file="saved.scene", folder=ROOT)
    assert built.ok
    assert sorted(built.scene.model_errors()) == sorted(scene.model_errors())
    assert sorted(built.scene.bends()) == sorted(scene.bends())


def test_save_as_program_lists_what_the_language_cannot_say_yet():
    scene = presets.load(presets.find_preset("EARTH_AND_MOON"))
    saved = scene_program(scene, "Earth and Moon")
    assert "# not yet: gravitation on" in saved
    assert "integrator velocity_verlet" in saved
    assert pipeline.format_text(saved) == saved  # a program the printer wrote is its own canonical form


def test_print_and_read_keep_every_range_bit_for_bit():
    # P3: a range printed and read back widened by two units in the last place each cycle (the electron's mass).
    # The ends must hold after every print and read, bit for bit.
    def read(text):
        program = f'scene "m"\ntier 2\naxes 2\nbody Electron\n  mass {text}\n  place (0, 0) m\n  velocity (0, 0) m/s\nstop at 1 s\n'
        built = language_run.build(program, file="mass.scene", folder=ROOT)
        assert built.ok, built.errors
        return built.scene.objects()[0].mass

    first = read("9.1093837139e-31 kg +- 8.400003069733417e-40 kg")
    ends = (first.lower, first.upper)
    for _ in range(3):
        again = read(printer.value_text(_value_of(first)))
        assert (again.lower, again.upper) == ends
        first = again


def _value_of(quantity):
    from types import SimpleNamespace

    return SimpleNamespace(value=quantity.value, lower=quantity.lower, upper=quantity.upper,
                           dimension=quantity.dimension, angle=0)


def test_the_coherent_unit_of_a_rate_is_one_over_a_second():
    from mathematics.core.quantity import SECOND

    assert numbers.coherent_unit(SECOND**-1) == "1/s"
