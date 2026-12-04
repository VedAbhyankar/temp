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
