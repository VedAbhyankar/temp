"""The fast part of Q7 (docs/project/plans/language_spec.md, section 10.7; sprint B36): every corpus program of Tiers 0
and 1 parses, checks and lowers, with no run. Each program is its own test case, so a failure names its program.

A program the compiler does not lower yet is listed in KNOWN_FAILURES with the code of its first error, or "waiting" for
the compiler's own wait, and its reason; it is a strict xfail, and a test checks that its code is the one listed. The
detached run of tools/language/language_corpus.py covers every tier, with the run to the stop; it is not run here.
"""

import importlib.util
from pathlib import Path

import pytest

from simulation.language import pipeline

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "tests" / "language" / "corpus"
FAST_TIERS = ("tier0", "tier1")

# name -> (first error's code, or "waiting"; the reason). Empty: Tiers 0 and 1 check and lower (B36's measure).
KNOWN_FAILURES: dict = {}

_spec = importlib.util.spec_from_file_location("language_corpus", ROOT / "tools" / "language" / "language_corpus.py")
LC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LC)


def _programs():
    for tier in FAST_TIERS:
        for path in sorted(LC.tier_dir(tier).glob("*.scene")):
            yield f"{tier}/{path.name}", path


def _cases():
    for name, path in _programs():
        if name in KNOWN_FAILURES:
            code, reason = KNOWN_FAILURES[name]
            yield pytest.param(name, path, marks=pytest.mark.xfail(strict=True, reason=f"{code}: {reason}"), id=name)
        else:
            yield pytest.param(name, path, id=name)


@pytest.mark.parametrize("name,path", list(_cases()))
def test_the_corpus_program_checks_and_lowers(name, path):
    checked = pipeline.check(path.read_text(encoding="utf-8"), file=name, folder=path.parent)
    assert checked.errors == (), [f"{e.code} {e.primary.line}:{e.primary.first} {e.message}" for e in checked.errors]
    assert checked.form is not None, checked.lowering


@pytest.mark.parametrize("name", sorted(KNOWN_FAILURES))
def test_a_known_failure_still_fails_with_its_code(name):
    tier, filename = name.split("/", 1)
    path = LC.tier_dir(tier) / filename
    assert path.exists(), f"{name} is not a corpus program"
    code, _reason = KNOWN_FAILURES[name]
    checked = pipeline.check(path.read_text(encoding="utf-8"), file=name, folder=path.parent)
    got = "waiting" if not checked.errors and checked.form is None else (checked.errors[0].code if checked.errors else None)
    assert got == code


def test_tiers_are_in_the_order_of_the_tiers():
    names = ["tier10", "tier2", "tier11d", "tier11a", "tier12", "tier1"]
    assert sorted(names, key=LC.tier_key) == ["tier1", "tier2", "tier10", "tier11a", "tier11d", "tier12"]


def test_a_tier_may_be_named_by_its_number_or_its_folder():
    assert LC.normal_tier("1") == LC.normal_tier("tier1") == "tier1"
    assert LC.normal_tier("11a") == "tier11a"


def test_the_page_counts_each_stage_and_names_the_failures_by_code():
    rows = [
        {"file": "tier0/A.scene", "tier": "tier0", "checked": True, "lowered": True, "ran": True, "code": None},
        {"file": "tier0/B.scene", "tier": "tier0", "checked": True, "lowered": False, "ran": False, "code": "waiting"},
        {"file": "tier1/C.scene", "tier": "tier1", "checked": False, "lowered": False, "ran": False, "code": "E401"},
    ]
    text = LC.page_text({"commit": "abcdef1234567890", "programs": rows})
    assert "| tier0 | 2 | 2 | 1 | 1 | 0 | 1 | waiting 1 |" in text
    assert "| tier1 | 1 | 0 | 0 | 0 | 0 | 1 | E401 1 |" in text
    assert "| Total | 3 | 2 | 1 | 1 | 0 | 2 | E401 1, waiting 1 |" in text
    assert "abcdef123456" in text and "abcdef1234567890" not in text


def test_a_timed_out_program_has_its_own_row_with_its_step_count():
    rows = [
        {"file": "tier0/SLOW.scene", "tier": "tier0", "checked": True, "lowered": True, "ran": False,
         "code": "timed out", "seconds": 180.0, "steps": 1200},
        {"file": "tier0/NOSTEP.scene", "tier": "tier0", "checked": True, "lowered": True, "ran": False,
         "code": "timed out", "seconds": 180.0, "steps": None},
    ]
    text = LC.page_text({"commit": "abc", "programs": rows})
    assert "| tier0 | 2 | 2 | 2 | 0 | 2 | 2 | timed out 2 |" in text
    assert "| tier0/SLOW.scene | 180 | 1200 |" in text
    assert "| tier0/NOSTEP.scene | 180 | not stated |" in text


def test_the_step_count_is_the_stop_over_the_step():
    assert LC.steps_of("step 0.001 s\nstop at 1.2 s\n") == 1200
    assert LC.steps_of("step 1e-11 s\nstop at 1 s\n") == 100000000000
    assert LC.steps_of("step 0.0003 s\nstop at 1 s\n") == pytest.approx(1 / 0.0003)
    assert LC.steps_of("step 0.001 s\nstop when w1\n") is None
