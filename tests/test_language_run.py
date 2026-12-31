"""Sprint B24 of docs/project/plans/language_spec.md (section 12.2): the run of W5 (simulation/language/analysis/run.py).

The form's calls are made on a fresh Scene in the form's order, each reference turned into the id its declaring call
returned; a refusal of the Scene that an assumption enforces is E801 at the argument's span, naming the assumption
(A0.39); any other exception is E901. BALL_DROP's program and the preset BALL_DROP give one landing event, and five
more Tier 0 programs give their presets' events and final states, bit for bit (the floats' hex).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from simulation import presets
from simulation.observables import readings
from simulation.language.frontend import errors
from simulation.language.lowering import action, lower
from simulation.language.lowering import form as F
from simulation.language.analysis import run as R
from simulation.scene import Scene

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "worlds" / "tier0"
BALL_DROP = (CORPUS / "BALL_DROP.scene").read_text(encoding="utf-8")


def _lowered(text, file="BALL_DROP.scene"):
    return lower.lower(text, file=file)


def _compiled(text, file="BALL_DROP.scene"):
    """Match pipeline.lower_stage: pass the lowered form through action.through and attach its integrator."""
    form, _world = action.through(lower.lower(text, file=file))
    return action.with_its_integrator(form)


def _bits(value):
    """A quantity, a vector or a number as the hex of its nominal value and both ends (bit for bit)."""
    if hasattr(value, "lower") and hasattr(value, "upper") and hasattr(value, "value"):
        return (float(value.value).hex(), float(value.lower).hex(), float(value.upper).hex())
    if isinstance(value, (int, float)):
        return float(value).hex()
    return tuple(_bits(component) for component in value)


def _events(scene):
    """Each occurrence the run noticed: its time, and each body's (x, v) then."""
    out = []
    for occurrence in scene.occurrences():
        states = tuple(_bits(occurrence.states[key]) for key in sorted(occurrence.states))
        out.append((_bits(occurrence.noticed), states))
    return out


def _final(scene):
    """Each body's state now, in the order the bodies were made."""
    return tuple(
        (_bits(reading.x), _bits(reading.v))
        for reading in (readings.reading_of(scene, body.id) for body in scene.objects() if not body.static)
    )


# ---- the calls on the Scene ---------------------------------------------------------------------------------------


def _recording_scene(form, log):
    """A Scene whose every method the form calls is recorded (its arguments, its return) before it runs."""
    scene = Scene()
    for name in {call.method for call in form.calls}:
        original = getattr(scene, name)

        def recorded(*args, _name=name, _original=original, **kwargs):
            result = _original(*args, **kwargs)
            log.append((_name, kwargs, result))
            return result

        setattr(scene, name, recorded)
    return scene


def test_the_calls_are_made_in_the_forms_order_with_references_as_ids():
    form = _lowered(BALL_DROP)
    log = []
    result = R.run(form, scene_factory=lambda: _recording_scene(form, log))
    assert result.ok
    assert [name for name, _, _ in log] == [call.method for call in form.calls]
    at = {name: i for i, (name, _, _) in enumerate(log)}  # BALL_DROP's model errors stand before its body (B40)
    ball_id = result.names[("body", "Ball")]
    assert ball_id == log[at["add_body"]][2].id  # add_body returned the body; watch_position takes its id
    assert log[at["watch_position"]][1]["object_id"] == ball_id
    watch = result.names[("watch", "w1")]
    assert log[at["stop_when"]][1]["watch"] is watch  # stop_when takes the Watch watch_position returned
    assert watch is log[at["watch_position"]][2]


def test_a_reference_turns_into_the_id_its_declaring_call_returned():
    result = R.run(_lowered(BALL_DROP))
    assert result.ok and result.stopped
    (body,) = [b for b in result.scene.objects() if b.name == "Ball"]
    assert result.names[("body", "Ball")] == body.id


def test_the_word_none_runs_as_none():
    assert R._engine(F.Word("none"), {}) is None
    assert R._engine(F.Word("earth"), {}) == "earth"


# ---- E801 and E901 -------------------------------------------------------------------------------------------------


def test_a_refusal_of_the_scene_is_E801_at_the_argument_naming_its_assumption():
    text = BALL_DROP.replace("step 0.001 s", "step -0.001 s")
    lines = text.split("\n")
    number = next(n for n, row in enumerate(lines) if row.startswith("step ")) + 1
    line = lines[number - 1]
    result = R.run(_lowered(text))
    assert not result.ok and not result.stopped
    (error,) = result.errors
    assert error.code == "E801"
    assert error.primary == errors.Span("BALL_DROP.scene", number, line.index("-") + 1, len(line))
    assert "A0.35" in error.help
    assert "a step size must be a surely positive time" in error.message


def test_a_failure_with_no_assumption_behind_it_is_E901(monkeypatch):
    def broken(self, planet, turning=False, latitude=None, centred=False):
        raise KeyError("planet")

    monkeypatch.setattr(Scene, "set_planet", broken)
    result = R.run(_lowered(BALL_DROP))
    (error,) = result.errors
    assert error.code == "E901"
    assert error.primary.line == BALL_DROP.split("\n").index("planet earth") + 1  # the statement the lowering made, `planet earth`
    assert error.message.startswith("the compiler failed on this line: KeyError")


# ---- BALL_DROP and the preset, bit for bit -------------------------------------------------------------------------


def test_BALL_DROP_runs_to_one_landing_event_equal_to_the_preset_bit_for_bit():
    result = R.run(_compiled(BALL_DROP))
    assert result.ok and result.stopped
    preset_scene = presets.load(presets.find_preset("BALL_DROP"))
    assert preset_scene.run()
    program, preset = _events(result.scene), _events(preset_scene)
    assert len(program) == 1 and program == preset
    assert _final(result.scene) == _final(preset_scene)


@pytest.mark.parametrize(
    "key",
    ["CAR_FROM_REST", "BRAKING_CAR", "CHASE", "HEAD_ON", "THROWN_UP"],
)
def test_a_tier0_program_runs_as_its_preset_bit_for_bit(key):
    path = CORPUS / f"{key}.scene"
    result = R.run(_compiled(path.read_text(encoding="utf-8"), file=path.name))
    assert result.ok and result.stopped
    preset_scene = presets.load(presets.find_preset(key))
    preset_scene.run()
    assert _events(result.scene) == _events(preset_scene)
    assert _final(result.scene) == _final(preset_scene)
