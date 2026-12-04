"""The action IR (docs/project/plans/action_language.md, milestone A1): a Tier 0 or 1 program lowers to an ActionWorld
whose Scene calls are today's, bit for bit, and whose Euler-Lagrange accelerations agree with the Scene's."""

from __future__ import annotations

from pathlib import Path

from simulation.language import action, pipeline, run as language_run

ROOT = Path(__file__).resolve().parents[1]


def _form(relative):
    path = ROOT / relative
    return pipeline.check(path.read_text(encoding="utf-8"), file=str(path)).form


def test_ball_drop_is_a_particle_in_the_planets_field():
    form = _form("worlds/tier0/BALL_DROP.scene")
    world = action.from_form(form)
    assert [p.name for p in world.particles] == ["Ball"]
    assert [t.kind for t in world.terms] == ["planet field"]
    assert action.calls(world) == form.calls


def test_launch_45_equations_agree_with_the_scene():
    form = _form("worlds/tier1/LAUNCH_45.scene")
    made_form, world = action.through(form)
    made = language_run.make_calls(made_form)
    rows = action.equations_agree(world, made.scene, made.names)
    assert rows and all(ok for *_rest, ok in rows)


BASE = """language 1
scene "x"
axes 2
tier 10
step 0.001 s
theory newtonian

particle Bob
  mass MASS
  place (0.6 m, -0.8 m)
  velocity (0 m/s, 0 m/s)
anchor Pivot
  place (0 m, 0 m)
constraint rod distance(Bob, Pivot) = LEN
potential spring POT
stop at 1 s
"""

CASES = {
    "ok": dict(MASS="1 kg", LEN="1 m", POT="1/2 * 40 N/m * (distance(Bob, Pivot) - 1 m)^2"),
    "E440": dict(MASS="1 kg", LEN="1 m", POT="1/2 * 40 N/m * (distance(Bob, Pivot2) - 1 m)^2"),
    "E441": dict(MASS="1 kg", LEN="1 m", POT="40 N/m * distance(Bob, Pivot)"),
    "E442": dict(MASS="1 kg", LEN="1 m", POT="1 kg * dot(Bob.v, Bob.v)"),
    "E444": dict(MASS="1 kg", LEN="2 m", POT="40 N/m * distance(Bob, Pivot)^2"),
    "E446": dict(MASS="-1 kg", LEN="1 m", POT="40 N/m * distance(Bob, Pivot)^2"),
}


def _check(want):
    text = BASE
    for key, value in CASES[want].items():
        text = text.replace(key, value)
    return pipeline.check(text, file="x.scene")


def test_a_rod_pendulum_lowers_to_one_action_system():
    checked = _check("ok")
    assert not checked.errors
    assert [c.method for c in checked.form.calls if c.method == "add_action_system"] == ["add_action_system"]


def test_each_refusal_of_the_action_rows_has_its_code():
    for want in ("E440", "E441", "E442", "E444", "E446"):
        assert {e.code for e in _check(want).errors} == {want}, want


def test_the_principles_of_launch_45_keep_e_and_the_momentum_across_the_field():
    from simulation.language import principles
    sections, _checked = principles.for_program(ROOT / "worlds/tier1/LAUNCH_45.scene")
    lines = dict(sections)["Symmetries and what they keep (Noether)"]
    assert any("translation along x: promised" in line for line in lines)
    assert any("translation along y: broken" in line for line in lines)
