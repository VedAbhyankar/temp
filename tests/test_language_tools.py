"""Sprint B26 of docs/project/plans/language_spec.md (section 12.2): the commands `check` (T2), `fmt` (T3) and `lower`
(T8) of tools/world_next.py, run from the command line.

Every golden case's `check` output equals its `.out` (Q3): the error block, with the summary line that check adds after
it left out, since the `.out` files hold the errors alone. Every accepted program checks clean; every corpus program
that lowers formats idempotently (fmt of fmt is fmt). The JSON form of check is E1's fields, one object a line.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import world_next  # noqa: E402
from simulation.language_next import form as F  # noqa: E402
from simulation.language_next import lower as L  # noqa: E402

LANGUAGE = ROOT / "tests" / "language"
GOLDEN_DIRS = (LANGUAGE / "golden", LANGUAGE / "golden_stance")
ACCEPTED = sorted((LANGUAGE / "accepted").glob("*.scene"))
CORPUS = sorted((LANGUAGE / "corpus").glob("*/*.scene"))
SUMMARY_TAIL = (": language 1, 0 errors.", " errors.", " error.")


def _golden_cases():
    for folder in GOLDEN_DIRS:
        for scene in sorted(folder.glob("*.scene")):
            yield pytest.param(scene, id=f"{folder.name}/{scene.stem}")


def _error_block(stdout: str) -> str:
    """The text of check's output without its summary line (the last line, `FILE: N errors.`)."""
    lines = stdout.rstrip("\n").split("\n")
    assert lines[-1].endswith("errors.") or lines[-1].endswith("error."), lines[-1]
    return "\n".join(lines[:-1]) + "\n"


def _run(capsys, *argv) -> tuple[int, str]:
    code = world_next.main([str(a) for a in argv])
    return code, capsys.readouterr().out


@pytest.mark.parametrize("scene", _golden_cases())
def test_check_golden_case_matches_its_out(scene, capsys, monkeypatch):
    monkeypatch.chdir(scene.parent)
    code, out = _run(capsys, "check", "--fragment", scene.name)
    expected = scene.with_suffix(".out").read_text(encoding="utf-8")
    assert _error_block(out) == expected
    assert code == 1


def test_check_clean_program_exits_zero_and_prints_its_record(capsys):
    code, out = _run(capsys, "check", "--fragment", ACCEPTED[0])
    assert code == 0
    assert out.splitlines()[0].endswith(": language 1, 0 errors.")
    assert any(line.startswith("  tier ") for line in out.splitlines())
    assert any(line.startswith("  axes ") for line in out.splitlines())


@pytest.mark.parametrize("scene", ACCEPTED, ids=lambda p: p.stem)
def test_every_accepted_program_checks_clean(scene, capsys):
    code, out = _run(capsys, "check", "--fragment", scene)
    assert code == 0, out


def test_check_prints_errors_sorted_and_stops_at_fifty(tmp_path, capsys):
    body = "language 1\nscene \"Example\"\nstop at 1 s\n" + "let a = 1 m\n" * 60
    path = tmp_path / "many.scene"
    path.write_text(body, encoding="utf-8")
    code, out = _run(capsys, "check", path)
    assert code == 1
    assert out.count(": error E301:") == 50
    assert "and 9 errors more" in out
    assert out.rstrip().endswith(f"{path}: 59 errors.")


def test_check_json_gives_one_object_a_line_and_the_summary(capsys):
    golden = LANGUAGE / "golden" / "E301_declared_twice.scene"
    code, out = _run(capsys, "check", "--json", golden)
    assert code == 1
    lines = out.strip().split("\n")
    first = json.loads(lines[0])
    assert list(first)[:9] == ["code", "phase", "file", "line", "first", "last", "message", "help", "secondary"]
    assert first["code"] == "E301"
    summary = json.loads(lines[-1])
    assert summary["errors"] == len(lines) - 1


def test_check_exit_status_is_worst_of_files(capsys):
    clean = ACCEPTED[0]
    bad = LANGUAGE / "golden" / "E301_declared_twice.scene"
    code, _ = _run(capsys, "check", clean, bad)
    assert code == 1


def test_malformed_command_line_exits_two(capsys):
    code, _ = _run(capsys, "check")
    assert code == 2


def test_check_from_the_command_line_matches_the_golden_text():
    scene = LANGUAGE / "golden" / "E201_header_first.scene"
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "world_next.py"), "check", scene.name],
                          cwd=scene.parent, capture_output=True, text=True, check=False)
    assert done.returncode == 1
    assert _error_block(done.stdout) == scene.with_suffix(".out").read_text(encoding="utf-8")


def _write(tmp_path, text: str) -> Path:
    path = tmp_path / "prog.scene"
    path.write_text(text, encoding="utf-8")
    return path


UNCANONICAL = 'language 1\n\nscene "Example"\nstop at 1 s\n\n\n\n'


def test_fmt_check_exits_one_where_the_file_is_not_canonical(tmp_path, capsys):
    path = _write(tmp_path, UNCANONICAL)
    code, out = _run(capsys, "fmt", "--check", path)
    assert code == 1
    assert str(path) in out
    assert path.read_text(encoding="utf-8") == UNCANONICAL  # --check writes nothing


def test_fmt_diff_prints_a_unified_diff_and_writes_nothing(tmp_path, capsys):
    path = _write(tmp_path, UNCANONICAL)
    code, out = _run(capsys, "fmt", "--diff", path)
    assert code == 1
    assert out.startswith("---") or "\n---" in out
    assert "+++" in out
    assert path.read_text(encoding="utf-8") == UNCANONICAL


def test_fmt_rewrites_then_is_idempotent(tmp_path, capsys):
    path = _write(tmp_path, UNCANONICAL)
    _run(capsys, "fmt", path)
    once = path.read_text(encoding="utf-8")
    assert once.endswith("\n") and "\r" not in once
    code, _ = _run(capsys, "fmt", "--check", path)
    assert code == 0
    _run(capsys, "fmt", path)
    assert path.read_text(encoding="utf-8") == once


def test_fmt_leaves_a_syntax_error_program_as_written(tmp_path, capsys):
    path = _write(tmp_path, "language 1\nscene \"Example\"\nbody\n")
    before = path.read_text(encoding="utf-8")
    code, out = _run(capsys, "fmt", path)
    assert code == 1
    assert "error" in out
    assert path.read_text(encoding="utf-8") == before


def _lowering_corpus():
    for scene in CORPUS:
        try:
            L.lower(scene.read_text(encoding="utf-8"), file=scene.name)
        except (L.LowerError, L.NotLowered):
            continue
        yield pytest.param(scene, id=f"{scene.parent.name}/{scene.stem}")


@pytest.mark.parametrize("scene", list(_lowering_corpus()))
def test_corpus_program_that_lowers_formats_idempotently(scene):
    from simulation.language_next import pipeline

    once = pipeline.format_text(scene.read_text(encoding="utf-8"), scene.name)
    assert once is not None
    assert pipeline.format_text(once, scene.name) == once


def test_lower_prints_the_form_as_json(capsys):
    scene = next(p for p in CORPUS if p.parent.name == "tier0" and p.stem == "BALL_DROP")
    code, out = _run(capsys, "lower", scene)
    assert code == 0
    expected = F.form_to_json(L.lower(scene.read_text(encoding="utf-8"), file=scene.name), indent=2)
    assert json.loads(out) == json.loads(expected)


def test_lower_refuses_a_program_with_errors_with_exit_one(capsys):
    code, out = _run(capsys, "lower", LANGUAGE / "golden" / "E301_declared_twice.scene")
    assert code == 1
    assert ": error E301:" in out
