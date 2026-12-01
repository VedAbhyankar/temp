"""Sprint B27 of docs/project/plans/language_spec.md (section 12.2): `explain FILE` and `explain CODE` (T4, T5).

The program of W4 reads back line by line; each construct row and each statement has its sentence; a program with an
error is not explained and the command exits 1.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from simulation.language_next import explain as E  # noqa: E402
from simulation.language_next import tables  # noqa: E402

CORPUS = ROOT / "tests" / "language" / "corpus"
W4 = (
    'language 1\nscene "Ball dropped from 20 m"\ntier 0\nstep 1 ms\nplanet earth\nbody Ball\n'
    "  mass 0.5 kg\n  x 20 m\nwatch landing: Ball.x reaches 0 m\nstop when landing\nask landing.time\n"
)


def _explain(text, name="W4.scene"):
    explanation, checked = E.explain(text, file=name)
    assert explanation is not None, checked.errors
    return explanation


def test_w4_reads_back_as_t4_gives_it():
    lines = {line.number: line.sentence for line in _explain(W4).lines}
    assert lines[2] == 'The scene is called "Ball dropped from 20 m".'
    assert lines[3] == "The scene stands on Tier 0."
    assert lines[4] == "Each step advances the time by 1 ms, which is 0.001 s, exact."
    assert lines[6] == "A body named Ball."
    assert lines[7] == "Ball's mass is 0.5 kg, exact."
    assert lines[8] == "Ball starts at 20 m, exact."
    assert lines[9] == "A watch named landing fires when Ball.x reaches 0 m."
    assert lines[10] == "The run stops when landing fires."
    assert lines[11] == "The run is asked for landing.time."


def test_w4_tier_paragraph_and_questions_are_t4s():
    explanation = _explain(W4)
    assert explanation.tier == "The scene stands on Tier 0, as stated; each construct it holds needs Tier 0."
    assert explanation.questions == ("The run is asked for landing.time.",)
    assert any(sentence.startswith("axes 1") for sentence in explanation.defaults)


def test_each_construct_row_has_its_sentence():
    table = tables.load_constructs()
    for row in table.rows:
        if row.owner is None:
            assert row.say, f"{row.word} has no say (I6)"
        for slot in row.slots:
            if row.owner is None and slot in row.block:
                assert slot in row.slot_say, f"{row.word}.{slot} has no slot_say"


@pytest.mark.parametrize("name", ["tier0/BALL_DROP.scene", "tier1/ACCELERATION_OFF_CENTRE.scene"])
def test_corpus_programs_have_a_sentence_for_every_line(name):
    text = (CORPUS / name).read_text(encoding="utf-8")
    explanation = _explain(text, name=name)
    assert not [line for line in explanation.lines if "no sentence" in line.sentence]
    numbers = [line.number for line in explanation.lines]
    assert numbers == sorted(numbers)


def test_a_program_with_an_error_is_not_explained():
    explanation, checked = E.explain("language 1\nscene \"x\"\nmass 3 kg\n", file="bad.scene")
    assert explanation is None and checked.errors


def test_explain_CODE_prints_the_code_page_and_its_golden_case():
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "world_next.py"), "explain", "E412"],
                            capture_output=True, text=True, cwd=ROOT)
    assert result.returncode == 0
    assert result.stdout.startswith("E412, types, rule S14.")
    assert "kicks is a count, and 3.7 is a decimal" in result.stdout
