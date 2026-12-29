"""Build sprint B2 of docs/project/plans/language_spec.md (section 12.2): the error record of E1.

The record of six fields prints the examples of S4 (E301) and S34 (E419) exactly, in text and in JSON;
errors sort by span and stop at 50 with the count of the rest; the table codes.toml holds the 90 codes of
section 4.4 (W11 and K3 add none). The examples are read from the specification, so the check moves with it.
"""

from __future__ import annotations

import json
import random
import re
from pathlib import Path

import pytest

from simulation.language.frontend import errors
from simulation.language.frontend.errors import Error, Span

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs" / "project" / "plans" / "language_spec.md"


def _spec_block(header: str) -> list[str]:
    """The lines of the specification's example, from its header line to its help line."""
    lines = SPEC.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(header))
    end = next(i for i in range(start, len(lines)) if lines[i].startswith("  help:"))
    return lines[start : end + 1]


def _sources_from(block: list[str], file: str) -> dict[str, list[str]]:
    """The source lines the example shows, at their numbers (the others left empty)."""
    numbered = {}
    for line in block:
        match = re.match(r"^  (\d+) \| (.*)$", line)
        if match:
            numbered[int(match.group(1))] = match.group(2)
    top = max(numbered)
    return {file: [numbered.get(n, "") for n in range(1, top + 1)]}


E301 = Error(
    code="E301",
    primary=Span("twice.scene", 4, 7, 13),
    message="landing is declared twice, as a watch at line 3 and as a watch at line 4.",
    help="give the second watch its own label, such as landing_1m.",
    secondary=(Span("twice.scene", 3, 7, 13, "first declared here"),),
)

E419 = Error(
    code="E419",
    primary=Span("ball.scene", 4, 9, 19, "3 components"),
    message="the program's vectors have different counts of components.",
    help="write every vector with the scene's axes: (0, 0) m in a plane, or a vector of 3 for space.",
    secondary=(Span("ball.scene", 5, 12, 32, "2 components"),),
)


def test_the_table_holds_the_90_codes_of_section_4_4_once_each():
    spec_codes = []
    in_table = False
    for line in SPEC.read_text(encoding="utf-8").splitlines():
        if line.startswith("### 4.4 "):
            in_table = True
        elif line.startswith("## 5."):
            break
        elif in_table:
            match = re.match(r"^\| ([EWK]\d{3}) \|", line)
            if match:
                spec_codes.append(match.group(1))
    # 90 codes of section 4.4, E225 (note 161, D34), the film's E428 to E431 and E611 (note 153), the link's E706,
    # E707 and E715 (the toolchain), the action's E440 to E447 (action_language.md, A1), E448 (A4), E449 (A8.7) and
    # E450 (A9.1), E226 (annex A of the specification) and E451 (rule 6.3.3)
    assert len(spec_codes) == 113  # and the codes of the laws, fields and variables added since, to 111
    assert len(set(spec_codes)) == 113
    assert set(spec_codes) == set(errors.CODES)
    assert len(errors.CODES) == 113


def test_the_phases_are_the_twelve_of_E1_and_each_code_sits_in_its_family_of_E2():
    assert len(errors.PHASES) == 12
    assert {row["phase"] for row in errors.CODES.values()} == set(errors.PHASES)
    for code, row in errors.CODES.items():
        assert row["phase"] in errors.FAMILIES[code[1]], code


def test_a_code_takes_its_phase_from_the_table():
    assert E301.phase == "names"
    assert errors.CODES["E711"]["phase"] == "data"
    assert errors.CODES["E731"]["phase"] == "params"
    assert errors.CODES["E802"]["phase"] == "run"
    assert errors.CODES["E801"]["phase"] == "lowering"


def test_E301_prints_the_example_of_S4_exactly():
    block = _spec_block("twice.scene:4:7-13: error E301")
    text = errors.format_error(E301, _sources_from(block, "twice.scene"))
    assert text.splitlines() == block


def test_E419_prints_the_example_of_S34_exactly():
    block = _spec_block("ball.scene:4:9-19: error E419")
    text = errors.format_error(E419, _sources_from(block, "ball.scene"))
    assert text.splitlines() == block


def test_E301_and_E419_in_JSON_carry_the_fields_of_E1():
    assert json.loads(errors.format_json([E301])[0]) == {
        "code": "E301",
        "phase": "names",
        "file": "twice.scene",
        "line": 4,
        "first": 7,
        "last": 13,
        "message": "landing is declared twice, as a watch at line 3 and as a watch at line 4.",
        "rule": "6.1.5",
        "help": "give the second watch its own label, such as landing_1m.",
        "label": None,
        "secondary": [{"file": "twice.scene", "line": 3, "first": 7, "last": 13, "label": "first declared here"}],
    }
    decoded = json.loads(errors.format_json([E419])[0])
    assert decoded["label"] == "3 components"
    assert decoded["phase"] == "types"
    assert decoded["secondary"] == [
        {"file": "ball.scene", "line": 5, "first": 12, "last": 32, "label": "2 components"}
    ]


def test_errors_sort_by_span_and_the_report_stops_at_50_with_the_count_of_the_rest():
    lines = list(range(1, 121))
    random.Random(0).shuffle(lines)
    many = [Error("E107", Span("f.scene", n, 1, 1), "a value is too large.", "a smaller value.") for n in lines]
    shown, rest = errors.select(many)
    assert [e.primary.line for e in shown] == list(range(1, 51))
    assert rest == 70
    report = errors.format_report(many, {}).splitlines()
    headers = [line for line in report if line.startswith("f.scene:")]
    assert [int(h.split(":")[1]) for h in headers] == list(range(1, 51))
    assert report[-1] == "and 70 errors more"
    assert len(errors.format_json(many)) == 50


def test_a_record_refuses_what_E1_forbids():
    with pytest.raises(ValueError):
        Error("E999", Span("f.scene", 1, 1, 1), "m", "h")
    with pytest.raises(ValueError):
        Error("E301", Span("f.scene", 1, 1, 1), "m", "h", secondary=(Span("f.scene", 2, 1, 1),))
    with pytest.raises(ValueError):
        Span("f.scene", 1, 5, 4)
    with pytest.raises(ValueError):
        Span("f.scene", 0, 1, 1)
    with pytest.raises(ValueError):
        Error("E301", Span("f.scene", 1, 1, 1), "", "h")
