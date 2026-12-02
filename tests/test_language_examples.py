"""The specification's examples, written as test files (B4, Q4).

The accepted programs of docs/project/plans/language_spec.md are in tests/language/accepted/, the refused ones with
their checker output in tests/language/golden/. These tests extract the examples again from the specification and
compare them with the committed files, and check that a second extraction changes no file.
"""

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED = ROOT / "tests" / "language" / "accepted"
GOLDEN = ROOT / "tests" / "language" / "golden"

_spec = importlib.util.spec_from_file_location("language_examples", ROOT / "tools" / "language_examples.py")
LE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LE)

# The golden cases that build sprints add beside the specification's own (B21's params, sweeps and parts, and B23b's
# E736): the tool keeps them (tools/language_examples.py, SPRINT_CASES).
SPRINT_CASES = LE.SPRINT_CASES


def _examples():
    return LE.spec_examples()


def test_committed_files_equal_the_specification():
    assert [p for p in LE.stale(_examples()) if p.name not in SPRINT_CASES] == []


def test_extraction_again_changes_no_file(tmp_path):
    examples = _examples()
    accepted, golden = tmp_path / "accepted", tmp_path / "golden"
    first = LE.write(examples, accepted, golden)
    assert len(first) == len(examples["accepted"]) + len(examples["golden"])
    assert LE.write(examples, accepted, golden) == []


def test_counts_of_the_specification():
    examples = _examples()
    assert len(examples["accepted"]) == 44
    outs = {name: text for name, text in examples["golden"].items() if name.endswith(".out")}
    assert len(outs) == 49  # the 48 refused examples and the illustration of section 4.2 (E5)
    codes = {m.group(1) for text in outs.values() for m in re.finditer(r"error (E\d+):", text)}
    assert len(codes) == 46


def test_every_accepted_program_is_error_free():
    for path in sorted(ACCEPTED.glob("*.scene")):
        text = path.read_text(encoding="utf-8")
        assert "error E" not in text, path.name
        assert text.startswith(("language 1\n", 'scene "')), path.name


def test_each_golden_output_names_its_program_and_code():
    for out in sorted(GOLDEN.glob("*.out")):
        scene = out.with_suffix(".scene")
        assert scene.exists(), out.name
        lines = out.read_text(encoding="utf-8").split("\n")
        code = re.match(r"^E\d+", out.name).group(0)
        assert lines[0].startswith(scene.name + ":"), out.name
        assert f"error {code}:" in lines[0], out.name


def test_the_golden_names_are_unique_per_code():
    names = [p.name for p in GOLDEN.glob("*.scene") if p.name not in SPRINT_CASES]
    assert len(names) == len(set(names))
    assert len(names) == 49


def test_the_extraction_keeps_a_sprint_case_it_does_not_name(tmp_path):
    examples = _examples()
    accepted, golden = tmp_path / "accepted", tmp_path / "golden"
    LE.write(examples, accepted, golden)
    sprint = golden / "E736_swept_find.scene"
    sprint.write_text("language 1\nscene \"Example\"\n", encoding="utf-8")
    stray = golden / "STRAY_CASE.scene"
    stray.write_text("language 1\n", encoding="utf-8")
    LE.write(examples, accepted, golden)
    assert sprint.read_text(encoding="utf-8") == "language 1\nscene \"Example\"\n"  # a sprint's case stays
    assert not stray.exists()  # a file no example names and no sprint holds is removed
    assert LE.stale(examples, accepted, golden) == []  # the sprint's case is not stale, and nothing else is listed


def test_the_check_does_not_list_a_sprint_case(tmp_path):
    examples = _examples()
    accepted, golden = tmp_path / "accepted", tmp_path / "golden"
    LE.write(examples, accepted, golden)
    (golden / "E701_no_part.scene").write_text("language 1\n", encoding="utf-8")
    assert all(path.name not in SPRINT_CASES for path in LE.stale(examples, accepted, golden))
