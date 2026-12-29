"""The scene language's tutorial (docs/language/tutorial/): every program runs, and every quotation equals its run.

tools/language/language_tutorial.py quotes a program from tests/language/tutorial/ or the output of a command in each chapter.
The checks here:

- each program of the folder runs with the exit status its name states (`_error_` in the name: 1, else 0), through
  `run`, or through the tutorial tool's `sweep` and `find` for a program that holds those statements;
- each program that is not an error or the untidy example is in canonical form (`fmt --check`);
- each program is quoted in some chapter;
- each quotation in a chapter equals the program's file or the command's output. A quotation marked
  `<!-- waits: BRANCH -->` is skipped with that reason.

Run it with `python -m pytest tests/test_language_tutorial.py`. The runs go in parallel and take a few minutes;
`python tools/language/language_tutorial.py refresh` rewrites the quotations after a change.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from tools.language import language_tutorial as tutorial  # noqa: E402
from simulation.language import pipeline  # noqa: E402

NAMES = tutorial.programs()
UNTIDY = ("01_untidy.scene",)


@pytest.fixture(scope="module")
def statuses():
    return tutorial.status_all(NAMES)


@pytest.fixture(scope="module", autouse=True)
def runs():
    """Every quoted command, run once and in parallel."""
    tutorial.run_all([block for _, _, block in QUOTATIONS])


def _quotations():
    out = []
    for path in tutorial.chapter_files(()):
        lines = path.read_text(encoding="utf-8").split("\n")
        for block in tutorial.blocks(lines):
            out.append((path, lines, block))
    return out


QUOTATIONS = _quotations()


def test_the_tutorial_has_its_chapters_and_a_readme():
    names = [p.name for p in tutorial.chapter_files(())]
    assert len(names) == 10
    assert (tutorial.CHAPTERS / "README.md").exists()
    for name in names:
        assert name in (tutorial.CHAPTERS / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("name", NAMES)
def test_a_program_runs_with_the_status_its_name_states(name, statuses):
    status, output = statuses[name]
    expected = 1 if "_error_" in name else 0
    assert status == expected, f"{name}: exit {status}, expected {expected}:\n{output}"


@pytest.mark.parametrize("name", [n for n in NAMES if "_error_" not in n and n not in UNTIDY])
def test_a_program_is_in_canonical_form(name):
    text = tutorial.program_text(name) + "\n"
    assert pipeline.format_text(text, name) == text


@pytest.mark.parametrize("name", NAMES)
def test_a_program_is_quoted_in_a_chapter(name):
    assert tutorial.included(name), f"{name} is in no chapter"


@pytest.mark.parametrize("path,lines,block", QUOTATIONS,
                         ids=[f"{p.name}:{b.first + 1}" for p, _, b in QUOTATIONS])
def test_a_quotation_equals_its_run(path, lines, block):
    if block.waits:
        pytest.skip(f"waits on {block.waits}")
    assert tutorial.current(lines, block) == tutorial.wanted(block)
