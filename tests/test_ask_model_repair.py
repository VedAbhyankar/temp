"""Tests for E502 tier auto-promotion, repair exemplar retention, and normalization."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tools.language import ask_model


def test_e502_promotes_numeric_and_subtier_headers():
    src = 'scene "Test"\n\ntier 0\naxes 2\n'
    diags = [
        {
            "code": "E502",
            "message": "this scene stands on Tier 0, and axes 2 needs Tier 1 (A1.14).",
            "help": "write tier 1, or leave axes 2 out.",
        },
        {
            "code": "E502",
            "message": "this scene stands on Tier 0, and atom H needs Tier 14a (A14.1).",
            "help": "write tier 14a, or leave atom H out.",
        },
    ]
    out = ask_model.apply_diagnostic_repairs(src, diags)
    assert "tier 14a\n" in out
    assert "tier 0\n" not in out


def test_e502_never_downgrades_tier_header():
    src = 'scene "Test"\n\ntier 16b\naxes 3\n'
    diags = [
        {
            "code": "E502",
            "message": "this scene stands on Tier 16b, and theory newtonian needs Tier 10 (A10.1).",
            "help": "write tier 10, or leave theory newtonian out.",
        }
    ]
    assert ask_model.apply_diagnostic_repairs(src, diags) == src


def test_e502_inserts_tier_when_missing():
    src = 'scene "Missing Tier"\n  description "No tier header yet."\n\naxes 2\nstep 0.01 s\nstop at 0.1 s\n'
    diags = [
        {
            "code": "E502",
            "message": "this scene stands on Tier 0, and theory newtonian needs Tier 10 (A10.1).",
            "help": "write tier 10, or leave theory newtonian out.",
        }
    ]
    out = ask_model.apply_diagnostic_repairs(src, diags)
    lines = out.splitlines()
    assert lines[0] == 'scene "Missing Tier"'
    assert lines[1] == '  description "No tier header yet."'
    assert "tier 10" in lines
    assert lines.index("tier 10") < lines.index("axes 2")


def test_e502_picks_highest_across_subtiers():
    src = 'scene "Subtier"\n\ntier 10\n'
    diags = [
        {"code": "E502", "message": "this scene stands on Tier 10, and x needs Tier 14a (A14.1)."},
        {"code": "E502", "message": "this scene stands on Tier 10, and y needs Tier 16b (A16.2)."},
        {"code": "E502", "message": "this scene stands on Tier 10, and z needs Tier 11c (A11.3)."},
    ]
    out = ask_model.apply_diagnostic_repairs(src, diags)
    assert "tier 16b\n" in out


def test_e502_no_change_without_e502():
    src = 'scene "Unrelated"\n\ntier 2\n'
    diags = [{"code": "E200", "message": "syntax error"}]
    assert ask_model.apply_diagnostic_repairs(src, diags) == src


def test_normalize_preserves_new_3d_and_unified_constructs():
    src = """scene "Unified 3D Check"
  description "Keep speed 0.3 c inside quotes untouched."

tier 10
axes 3
step 0.01 s
stop at 0.2 s

unified_world Arena
  substeps 2

fluid_box_3d Channel
  nx 12
  ny 8
  nz 8
  turbulence k_omega_sst

reacting_flow_3d Blast
  nx 10
  case blast_3d

elasticity_fem3d Flange
  geometry flange
  young_modulus 2.1e11

let beta = 0.3 c
"""
    norm = ask_model.normalize_scene_candidate(src)
    assert "unified_world Arena" in norm
    assert "fluid_box_3d Channel" in norm
    assert "reacting_flow_3d Blast" in norm
    assert "elasticity_fem3d Flange" in norm
    assert 'description "Keep speed 0.3 c inside quotes untouched."' in norm
    assert "let beta = 0.3 * c" in norm


def test_retrieve_exemplars_exclude_ids_and_tier_boost():
    ex_all = ask_model.retrieve_exemplars("BEND TIME BACKWARD", k=2)
    assert ex_all
    first_rel = ex_all[0][0]
    first_stem = Path(first_rel).stem
    ex_excl = ask_model.retrieve_exemplars("BEND TIME BACKWARD", k=2, exclude_ids={first_stem})
    assert all(Path(rel).stem != first_stem for rel, _ in ex_excl)


def test_generate_verified_scene_retains_exemplar_and_auto_repairs_e502():
    seen_prompts: list[str] = []

    class _FakeGen:
        def __init__(self, *_args, **_kwargs):
            self.calls = 0

        def complete(self, messages, max_tokens=640, temp=0.0):
            self.calls += 1
            seen_prompts.append(messages[-1]["content"])
            if self.calls == 1:
                return '```scene\nscene "Demo"\ntier 0\naxes 2\nstep 0.01 s\nstop at 0.05 s\n```'
            return '```scene\nscene "Demo"\ntier 10\naxes 2\nstep 0.01 s\nstop at 0.05 s\n```'

    def _fake_score(code, **_kwargs):
        if "tier 0" in code:
            return SimpleNamespace(
                ok=False,
                reward=0.35,
                compiled_ok=False,
                ran_ok=False,
                repair_feedback=[
                    {
                        "code": "E502",
                        "line": 3,
                        "message": "this scene stands on Tier 0, and axes 2 needs Tier 1 (A1.14).",
                        "help": "write tier 1, or leave axes 2 out.",
                    }
                ],
            )
        if "tier 1\n" in code:
            return SimpleNamespace(
                ok=False,
                reward=0.45,
                compiled_ok=False,
                ran_ok=False,
                repair_feedback=[
                    {
                        "code": "E305",
                        "line": 4,
                        "message": "needs a further fix",
                        "help": "adjust",
                    }
                ],
            )
        return SimpleNamespace(
            ok=True,
            reward=1.0,
            compiled_ok=True,
            ran_ok=True,
            repair_feedback=[],
        )

    fake_ex = [("worlds/library/EX.scene", 'scene "EX"\ntier 10\naxes 2\n')]
    with (
        patch.object(ask_model, "_MLXGenerator", _FakeGen),
        patch.object(ask_model, "retrieve_exemplars", return_value=fake_ex),
        patch.object(ask_model, "score_scene_candidate", side_effect=_fake_score),
    ):
        res = ask_model.generate_verified_scene("demo physics", max_repairs=2, use_exemplars=True)

    assert res["ran"] is True
    assert res["attempts"] == 2
    assert res["history"][0]["auto_repaired"] is True
    assert res["history"][0]["reward"] == 0.45
    assert "Reference verified world (worlds/library/EX.scene):" in seen_prompts[1]
    assert "tier 1\n" in seen_prompts[1]
