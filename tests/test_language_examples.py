"""The specification's examples, written as test files (B4, Q4).

The accepted programs of docs/project/plans/language_spec.md are in tests/language/accepted/, the refused ones with
their checker output in tests/language/golden/. These tests extract the examples again from the specification and
compare them with the committed files, and check that a second extraction changes no file.
"""

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# The golden cases that build sprints add beside the specification's own (each sprint names its files here; B31a adds
# its cases when it is built): B21's params, sweeps and parts (tests/test_language_parts.py).
SPRINT_CASES = frozenset(
    f"{stem}.{ext}"
    for stem in (
        "E701_no_part", "E703_parts_cycle", "E704_no_such_param", "E705_no_entry", "E732_member_outside",
        "E733_product_bound", "E735_swept_twice", "E736_swept_find",
    )
    for ext in ("scene", "out")
)
ACCEPTED = ROOT / "tests" / "language" / "accepted"
GOLDEN = ROOT / "tests" / "language" / "golden"

_spec = importlib.util.spec_from_file_location("language_examples", ROOT / "tools" / "language_examples.py")
LE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LE)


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
    assert len(examples["accepted"]) == 42
    outs = {name: text for name, text in examples["golden"].items() if name.endswith(".out")}
    assert len(outs) == 44  # the 43 refused examples and the illustration of section 4.2 (E5)
    codes = {m.group(1) for text in outs.values() for m in re.finditer(r"error (E\d+):", text)}
    assert len(codes) == 41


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
    assert len(names) == 44
