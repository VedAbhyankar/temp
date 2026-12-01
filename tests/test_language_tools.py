"""Sprint B26 of docs/project/plans/language_spec.md (section 12.2): the commands `check` (T2), `fmt` (T3) and `lower`
(T8) of tools/world_next.py, run from the command line.

Golden cases (Q3): `check` on each golden program, read as an example of the specification (B16: its stop and its
declared names lie in the lines its `...` stands for, FRAGMENT_ELIDED of tests/test_language_names.py), prints exactly
its `.out`: the error block, and the summary line that follows it. A `.out`'s wrapped lines are folded (B20's ruling).
Accepted programs check clean under the same reading. Each case that waits for a construct row not yet built, or whose
checker output still differs, is a strict xfail with its reason in GOLDEN_GAPS or ACCEPTED_GAPS.
Every corpus program that lowers formats idempotently (fmt of fmt is fmt).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import world_next  # noqa: E402
from simulation.language_next import form as F  # noqa: E402
from simulation.language_next import lower as L  # noqa: E402
from simulation.language_next import parser, pipeline, printer, tables  # noqa: E402
from test_language_names import FRAGMENT_ELIDED  # noqa: E402

LANGUAGE = ROOT / "tests" / "language"
GOLDEN_DIRS = (LANGUAGE / "golden", LANGUAGE / "golden_stance")
ACCEPTED = sorted((LANGUAGE / "accepted").glob("*.scene"))
CORPUS = sorted((LANGUAGE / "corpus").glob("*/*.scene"))
NO_ELIDED_STOP = frozenset({"E604_no_stop"})  # the one golden case whose stop is absent from the program itself

# The golden cases whose output differs from the .out, each with its reason. Generated from one run: the reasons name
# the construct row, the name, or the message the checker does not yet give.
GOLDEN_GAPS = {
    "E103_tab_indent": "E221: x is no construct of the language (the tier-0 construct x's row is not built, B17)",
    "E104_indent_depth": "E221: v is no construct of the language (its row is not built, B17)",
    "E107_beyond_binary64": "the help reads 'a value within the range'; the .out reads 'write a value within binary64's "
                            "range; space and time hold no infinite values.', and the message lacks the final period",
    "E201_header_first": "the help lacks the final period the .out gives ('move the scene line to line 2.')",
    "E202_part_stop": "the part's help text and its line's wording differ from the .out",
    "E203_watch_colon": "E305: Ball is named but not declared in the golden's elided lines (FRAGMENT_ELIDED has no entry)",
    "E204_evidence_value": "the message or help of E204 differs from the .out",
    "E215_number_after_unit": "E220: the phrase 'clock' matches no form (the row of clock's reciprocal form is not built)",
    "E305_undeclared_name": "the golden names Nobody and Cart; the .out's help for Nobody reads differently (S3's rule)",
    "E306_stop_when_body": "E306 is not reported: a name passed as declared is a left-out name (E5), whose kind is unknown",
    "E401a_omega_rad_s": "E222: body has no property omega or shape (the body's property rows are not built, B17)",
    "E401b_restitution_unit": "E221: restitution is no construct of the language (its row is not built, B17)",
    "E401c_target_time": "E305: Ball is not declared in the golden's elided lines (FRAGMENT_ELIDED has no entry)",
    "E402_literal_dimension": "the message names the quantities by their units; the .out names them as 'the radius 0.5 m'",
    "E403_component_types": "E305: omega and r are not declared in the golden's elided lines (FRAGMENT_ELIDED has no entry)",
    "E404_vector_product": "the message lacks the operands the .out names ('p is a ...')",
    "E406_divide_by_range": "E406's message is the engine's refusal text; the .out reads 'divides by gap, whose range ...'",
    "E407_moment_type": "E305: Ball is not declared in the golden's elided lines (FRAGMENT_ELIDED has no entry)",
    "E412_count_decimal": "E412 is not reported: the count slot's check (S14) does not see the decimal 3.7",
    "E413_switch_word": "E221: collisions is no construct of the language (its row is not built, B17)",
    "E414_switch_off": "E305 for Muon and arrival (not in the golden's elided lines); E414 itself is reported",
    "E416_tolerance_unit": "E305 for elevation and range (not in the golden's elided lines)",
    "E419_vector_counts": "an extra E401 for v: the vector slot's check of S18 is not yet reached",
    "E420_axes_vectors": "an extra E401 for x: the vector slot's check of S18 is not yet reached",
    "E423_mass_and_force": "E423 is not reported: the body-with-mass and force rule is not built",
    "E502_tier_needed": "E221: collisions is no construct of the language (its row is not built, B17)",
    "E503_unknown_bend": "the help or the span of E503 differs from the .out",
    "E405_angle_argument": "E405's message lacks the .out's final period, and its help reads 'give sin an angle' where "
                           "the .out gives 'write the angle with its unit: sin(0.785 rad), or sin(45 deg).'",
    "E608_force_set_twice": "E221: force is no construct of the language (its row is not built, B17)",
    "E702_part_hash": "E701: the part is not found: the golden's part lies in worlds/parts, which this run's fixtures do not hold",
    "E703_parts_cycle": "E701: the parts are not found in the fixtures this run reads (B21's fixtures)",
    "E704_no_such_param": "E701: the part is not found in the fixtures this run reads (B21's fixtures)",
    "E705_no_entry": "E701: the part is not found in the fixtures this run reads (B21's fixtures)",
    "E713_measurement_no_sigma": "E713 is not reported: the dataset record check (B15c) does not see this measurement",
    "E734_sweep_end": "E305: elevation is not declared in the golden's elided lines (FRAGMENT_ELIDED has no entry)",
}

# The accepted programs that check clean but for a construct row or a property row not yet built, or a checker output
# not yet given, each named.
ACCEPTED_GAPS = {
    "L13": "E222: a body has no property shape (the property row is not built, B17)",
    "S3": "E221: force is no construct of the language (its row is not built, B17)",
    "S15": "E221: collisions is no construct of the language (its row is not built, B17)",
    "S18": "E221: restitution is no construct of the language (its row is not built, B17)",
    "S24": "E414: relativity is reported as no switch (the switch's row is not built, B19)",
    "S30": "E221: collisions is no construct of the language (its row is not built, B17)",
    "S56": "E221: force is no construct of the language (its row is not built, B17)",
}


def _fold(text: str) -> str:
    """A golden block with its wrapped message and help lines folded into one line each (B20's ruling)."""
    out: list[str] = []
    for line in text.rstrip("\n").split("\n"):
        continuation = (
            out
            and line.startswith("  ")
            and not line.startswith("  help: ")
            and not re.match(r"^\s+(\d+ \||\|)", line)
            and not re.match(r"^  \d", line)
        )
        if continuation:
            out[-1] = out[-1] + " " + line.strip()
        else:
            out.append(line)
    return "\n".join(out) + "\n"


def _expected_output(scene: Path) -> str:
    """What check prints for a golden case: its .out's error block (the spec's golden text, Q3, folded), then the
    summary line of T2 with the count of the block's errors. The .out files hold the block alone, as Q4 extracts them."""
    block = _fold(scene.with_suffix(".out").read_text(encoding="utf-8"))
    count = sum(1 for line in block.split("\n") if ": error " in line)
    return block + f"{scene.name}: {count} errors.\n"


def _golden_args(stem: str) -> list[str]:
    """The reading of a golden case: a fragment whose stop lies in the elided lines, with the names they declare."""
    args = [] if stem in NO_ELIDED_STOP else ["--fragment"]
    for name in FRAGMENT_ELIDED.get(stem, ()):
        args += ["--declare", name]
    return args


def _golden_cases():
    for folder in GOLDEN_DIRS:
        for scene in sorted(folder.glob("*.scene")):
            marks = ()
            if scene.stem in GOLDEN_GAPS:
                marks = (pytest.mark.xfail(strict=True, reason=GOLDEN_GAPS[scene.stem]),)
            yield pytest.param(scene, marks=marks, id=f"{folder.name}/{scene.stem}")


def _accepted_args(scene: Path) -> list[str]:
    """The fragment reading of an accepted example (B16, as tests/test_language_names.py reads it): every name it uses
    and does not declare is declared by the lines its `...` stands for."""
    text = scene.read_text(encoding="utf-8")
    first = pipeline.check(text, file=scene.name, folder=scene.parent, fragment=True)
    names = sorted({re.match(r"(\S+) is no name", e.message).group(1) for e in first.errors if e.code == "E305"})
    args = ["--fragment"]
    for name in names:
        args += ["--declare", name]
    return args


def _run(capsys, *argv) -> tuple[int, str]:
    code = world_next.main([str(a) for a in argv])
    return code, capsys.readouterr().out


@pytest.mark.parametrize("scene", _golden_cases())
def test_check_golden_case_matches_its_out(scene, capsys, monkeypatch):
    monkeypatch.chdir(scene.parent)
    code, out = _run(capsys, "check", *_golden_args(scene.stem), scene.name)
    assert out == _expected_output(scene)
    assert code == 1


@pytest.mark.parametrize("scene", [
    pytest.param(p, marks=(pytest.mark.xfail(strict=True, reason=ACCEPTED_GAPS[p.stem]),)
                 if p.stem in ACCEPTED_GAPS else ())
    for p in ACCEPTED
], ids=lambda p: p.stem)
def test_every_accepted_program_checks_clean(scene, capsys):
    code, out = _run(capsys, "check", *_accepted_args(scene), scene)
    assert code == 0, out
    assert out.rstrip("\n").endswith(": language 1, 0 errors.") or ": language 1, 0 errors." in out


def test_check_clean_program_prints_its_record(capsys):
    scene = next(p for p in CORPUS if p.parent.name == "tier0" and p.stem == "BALL_DROP")
    code, out = _run(capsys, "check", scene)
    assert code == 0
    lines = out.splitlines()
    assert lines[0].endswith(": language 1, 0 errors.")
    assert any(line.startswith("  tier ") for line in lines)
    assert any(line.startswith("  axes ") for line in lines)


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
    code, out = _run(capsys, "check", "--json", *_golden_args(golden.stem), golden)
    assert code == 1
    lines = out.strip().split("\n")
    first = json.loads(lines[0])
    e1_fields = ["code", "phase", "file", "line", "first", "last", "message", "help", "secondary"]
    assert [key for key in first if key != "label"] == e1_fields  # E1's fields, in their order (label: the span's)
    assert first["code"] == "E301"
    summary = json.loads(lines[-1])
    assert summary["errors"] == len(lines) - 1


def test_check_exit_status_is_worst_of_files(capsys):
    bad = LANGUAGE / "golden" / "E301_declared_twice.scene"
    code, _ = _run(capsys, "check", *_golden_args(bad.stem), ACCEPTED[0], *_accepted_args(ACCEPTED[0]), bad)
    assert code == 1


def test_malformed_command_line_exits_two(capsys):
    code, _ = _run(capsys, "check")
    assert code == 2


def test_check_from_the_command_line_matches_the_golden_text():
    scene = LANGUAGE / "golden" / "E301_declared_twice.scene"
    args = [sys.executable, str(ROOT / "tools" / "world_next.py"), "check", *_golden_args(scene.stem), scene.name]
    done = subprocess.run(args, cwd=scene.parent, capture_output=True, text=True, check=False)
    assert done.returncode == 1
    assert done.stdout == _expected_output(scene)


def test_checks_run_after_a_parse_error_and_both_are_reported(tmp_path, capsys):
    path = tmp_path / "both.scene"
    path.write_text('language 1\nscene "Example"\nstop at 1 s\nlet a = 1 m\nlet a = 2 m\nbody\n', encoding="utf-8")
    code, out = _run(capsys, "check", path)
    assert code == 1
    assert ": error E301:" in out
    assert out.count(": error ") >= 2


def test_a_compiler_failure_is_E901_on_the_first_line_and_exit_two(tmp_path, capsys, monkeypatch):
    path = tmp_path / "boom.scene"
    path.write_text('language 1\nscene "Example"\nstop at 1 s\n', encoding="utf-8")

    def boom(*args, **kwargs):
        raise KeyError("boom")

    monkeypatch.setattr(L, "diagnose", boom)
    code, out = _run(capsys, "check", path)
    assert code == 2
    assert f"{path}:1:1-" in out
    assert "error E901: the compiler failed on this line: KeyError: 'boom'" in out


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
    path = _write(tmp_path, "language 1\nscene \"Example\"\nlet = 3\n")  # a name left out: a syntax error (E2xx)
    before = path.read_text(encoding="utf-8")
    code, out = _run(capsys, "fmt", path)
    assert code == 1
    assert "error" in out
    assert path.read_text(encoding="utf-8") == before


# The corpus programs that lower and still do not round trip through the printer, each with its reason. A comment that
# stands before a top-level statement is read, once the printer has put an indented block before it, as that block's
# end comment (L3: a comment before a DEDENT stays with the block), so K5's reordering can move it to a place where
# it reads back as another node (K2, K7). Reading it as the statement's own comment needs a ruling on L3 or K7.
CORPUS_GAPS = {
    "tier0/GALILEOS_INCLINED_PLANE": "the folio's comment stands after the plank's block once K5 moves the watches "
                                     "down; L3 reads a comment before a DEDENT as that block's end comment, so the "
                                     "second print moves it (K7 has no place for the statement's comment there)",
}


# The corpus programs whose printed form lowers to a different form. K5 prints the settings of group 7 in the table's
# row order (axes, step, integrator, planet, ...); lower.py's _ordered keeps the program's order within a group, so a
# program that writes `planet` before `step` lowers its calls in the other order (I3 wants one order, K5's).
ORDER_GAPS = {
    ident: "the printed settings stand in the construct table's row order (K5, group 7: step before planet), and the "
           "lowering keeps the program's order within the group (lower.py's _ordered), so the calls come in another order"
    for ident in ("tier1/STONE_FROM_THE_MAST", "tier1/GALILEOS_FOLIO_116V_FLIGHTS", "tier9/A_MILLION_BEADS",
                  "tier9/PLUCKED_AT_A_FIFTH")
}


def _lowering_corpus(gaps=CORPUS_GAPS):
    """The corpus programs that lower (B23). Each one is a case; one named in `gaps` is a strict xfail with its reason."""
    for scene in CORPUS:
        text = scene.read_text(encoding="utf-8")
        try:
            L.lower(text, file=scene.name, folder=scene.parent, root=ROOT)
        except (L.LowerError, L.NotLowered, ValueError):
            continue
        ident = f"{scene.parent.name}/{scene.stem}"
        marks = ()
        if ident in gaps:
            marks = (pytest.mark.xfail(strict=True, reason=gaps[ident]),)
        yield pytest.param(scene, marks=marks, id=ident)


@pytest.mark.parametrize("scene", list(_lowering_corpus()))
def test_corpus_program_that_lowers_formats_idempotently(scene):
    once = pipeline.format_text(scene.read_text(encoding="utf-8"), scene.name)
    assert once is not None
    assert pipeline.format_text(once, scene.name) == once


def _without_locations(form_json):
    """The form as JSON with its spans and the source's hash left out: the printer moves lines, and K2 compares trees
    with spans left out. Each call's `span` and each argument's `span` are dropped, as is the source's `sha256`. A
    written cause keeps its text, which the printer changes only as K6 gives: `degrees` prints `deg` (D16)."""
    def strip(node):
        if isinstance(node, dict):
            return {key: strip(value) for key, value in node.items() if key != "span"}
        if isinstance(node, list):
            return [strip(item) for item in node]
        if isinstance(node, str):
            return node.replace("degrees", "deg")
        return node

    obj = strip(json.loads(form_json))
    obj.get("source", {}).pop("sha256", None)
    return obj


@pytest.mark.parametrize("scene", list(_lowering_corpus(ORDER_GAPS)))
def test_corpus_program_that_lowers_prints_to_a_program_that_lowers_to_the_same_form(scene):
    text = scene.read_text(encoding="utf-8")
    printed = pipeline.format_text(text, scene.name)
    assert printed is not None
    before = F.form_to_json(L.lower(text, file=scene.name, folder=scene.parent, root=ROOT), indent=2)
    after = F.form_to_json(L.lower(printed, file=scene.name, folder=scene.parent, root=ROOT), indent=2)
    assert _without_locations(after) == _without_locations(before)


def test_lower_prints_the_form_as_json(capsys):
    scene = next(p for p in CORPUS if p.parent.name == "tier0" and p.stem == "BALL_DROP")
    code, out = _run(capsys, "lower", scene)
    assert code == 0
    expected = F.form_to_json(L.lower(scene.read_text(encoding="utf-8"), file=str(scene), folder=scene.parent,
                                      root=ROOT), indent=2)
    assert json.loads(out) == json.loads(expected)


def test_lower_refuses_a_program_with_errors_with_exit_one(capsys):
    code, out = _run(capsys, "lower", LANGUAGE / "golden" / "E301_declared_twice.scene")
    assert code == 1
    assert ": error E301:" in out
