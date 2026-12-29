"""Build sprint B9 of docs/project/plans/language_spec.md (section 12.2): the lexer of L1 to L11.

The check: every program of tests/language/accepted/ and of tests/language/corpus/ lexes with no error; the ties of
L7 (1e3 a NUMBER, 14e a LABEL, A5.27 an ASSUMPTION, A5.x three tokens); INDENT and DEDENT of L5 at the end of a file
with open blocks; the comments as trivia (L3); the errors E101 to E106, E108 and E109 at their spans, and the golden
cases of E101 to E106 matching their .out files exactly.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from simulation.language.frontend import errors, tables
from simulation.language.frontend.lexer import lex
from simulation.language.frontend.syntax import TokenKind as K

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED = ROOT / "tests" / "language" / "accepted"
WORLDS = ROOT / "worlds"
CORPUS = ROOT / "tests" / "language" / "corpus"
GOLDEN = ROOT / "tests" / "language" / "golden"
LAYOUT = {K.NEWLINE, K.INDENT, K.DEDENT, K.EOF}


def _corpus_programs():
    """Every tier program: worlds/tier*/ for cut-over tiers, plus remaining tiers in tests/language/corpus/."""
    seen = {}
    for folder in sorted(WORLDS.glob("tier*")):
        if folder.is_dir():
            for path in sorted(folder.glob("*.scene")):
                seen[(folder.name, path.name)] = path
    for path in sorted(CORPUS.rglob("*.scene")):
        seen.setdefault((path.parent.name, path.name), path)
    return [seen[key] for key in sorted(seen)]


def _after_version(line):
    """The (kind, text) of the tokens of one line."""
    result = lex(line + "\n")
    assert result.errors == (), result.errors
    tokens = result.tokens
    return [(t.kind, t.text) for t in tokens if t.kind not in LAYOUT]


def _codes(result):
    return [error.code for error in result.errors]


# ---- Every accepted program and the corpus lex with no error -------------------------------------------------------


@pytest.mark.parametrize("path", sorted(ACCEPTED.glob("*.scene")), ids=lambda p: p.stem)
def test_every_accepted_program_lexes_without_error(path):
    text = path.read_text(encoding="utf-8")
    result = lex(text, file=path.name)
    assert result.errors == (), [e.message for e in result.errors]
    assert result.tokens[-1].kind is K.EOF


def test_the_corpus_lexes_without_error():
    programs = _corpus_programs()
    assert len(programs) >= 500, "the corpus of B8 holds 570 programs"
    failures = []
    for path in programs:
        result = lex(path.read_text(encoding="utf-8"), file=path.name)
        if result.errors:
            failures.append(f"{path.name}: {result.errors[0].code} {result.errors[0].message}")
    assert failures == []


# ---- The ties of L7 -------------------------------------------------------------------------------------------------


def test_1e3_is_a_number_and_14e_is_a_label_on_a_tier_line():
    assert _after_version("1e3") == [(K.NUMBER, "1e3")]
    assert _after_version("tier 14e") == [(K.KEYWORD, "tier"), (K.LABEL, "14e")]


def test_A5_27_is_an_assumption_and_A5_x_is_three_tokens():
    assert _after_version("A5.27") == [(K.ASSUMPTION, "A5.27")]
    assert _after_version("A5.x") == [(K.NAME, "A5"), (K.DOT, "."), (K.NAME, "x")]


def test_a_sign_is_an_operator_and_plus_minus_is_one_token():
    assert _after_version("-2") == [(K.MINUS, "-"), (K.NUMBER, "2")]
    assert _after_version("+-") == [(K.PLUS_MINUS, "+-")]
    assert _after_version(".5") == [(K.NUMBER, ".5")]


def test_keywords_units_and_names_are_classed_by_the_tables():
    assert _after_version("mass 2 kg") == [(K.NAME, "mass"), (K.NUMBER, "2"), (K.UNIT, "kg")]
    assert _after_version("let x = 1") == [(K.KEYWORD, "let"), (K.NAME, "x"), (K.EQUALS, "="), (K.NUMBER, "1")]


@pytest.mark.parametrize("name", [t.name for t in tables.load().tokens if t.name != "COMMENT"])
def test_every_L7_example_lexes_as_one_token(name):
    token_class = next(t for t in tables.load().tokens if t.name == name)
    for example in token_class.examples:
        line = f"tier {example}" if name == "LABEL" else example
        result = lex(line + "\n")
        assert result.errors == (), (example, [e.code for e in result.errors])
        significant = [t for t in result.tokens if t.kind not in LAYOUT]
        assert len(significant) == (2 if name == "LABEL" else 1), (example, significant)


def test_a_string_token_agrees_with_the_regular_expression_of_L7():
    string_class = next(t for t in tables.load().tokens if t.name == "STRING")
    for text in ['"Cue ball"', '"the \\"long\\" plank"', '""']:
        result = lex("scene " + text + "\n")
        (token,) = [t for t in result.tokens if t.kind is K.STRING]
        assert token.text == text
        assert string_class.pattern.fullmatch(token.text) is not None


# ---- L5: INDENT and DEDENT -----------------------------------------------------------------------------------------


def test_open_blocks_at_end_of_file_give_dedents_then_eof():
    result = lex("body B\n  part P\n    mass 2 kg\n")
    kinds = [t.kind for t in result.tokens]
    assert kinds.count(K.INDENT) == 2
    assert kinds[-4:] == [K.NEWLINE, K.DEDENT, K.DEDENT, K.EOF]


def test_a_line_without_a_final_line_end_still_ends_its_statement():
    result = lex("scene \"x\"")
    kinds = [t.kind for t in result.tokens]
    assert kinds[-3:] == [K.STRING, K.NEWLINE, K.EOF]
    assert result.errors == ()


# ---- L3: comments are trivia ---------------------------------------------------------------------------------------


def test_comments_are_trivia_on_the_token_after_them():
    text = (
        "# lead\n"
        'scene "x"\n'
        "body B\n"
        "  mass 2 kg  # trailing\n"
        "  # block end\n"
        "body C\n"
    )
    result = lex(text)
    assert result.errors == ()
    index = {(t.kind, t.text): i for i, t in enumerate(result.tokens)}
    scene = result.tokens.index(next(t for t in result.tokens if t.text == "scene"))
    assert [c.text for c in result.trivia[scene]] == ["# lead"]
    kg = result.tokens.index(next(t for t in result.tokens if t.text == "kg"))
    assert result.tokens[kg + 1].kind is K.NEWLINE
    assert [c.text for c in result.trivia[kg + 1]] == ["# trailing", "# block end"]
    body_c = [i for i, t in enumerate(result.tokens) if t.text == "body"][-1]
    assert result.trivia[body_c] == ()
    assert index[(K.NAME, "B")] < kg


def test_comment_spans_are_kept():
    result = lex("# note\nscene \"x\"\n")
    (comment,) = result.trivia[result.tokens.index(next(t for t in result.tokens if t.text == "scene"))]
    assert (comment.text, comment.span.start_line, comment.span.start_col) == ("# note", 1, 1)
    assert comment.span.end_col == 6


# ---- Spans of tokens (E1) ------------------------------------------------------------------------------------------


def test_token_spans_count_from_one_with_both_ends_included():
    result = lex('scene "x"\n')
    got = [(t.kind, t.text, t.span.start_line, t.span.start_col, t.span.end_line, t.span.end_col)
           for t in result.tokens]
    assert got == [
        (K.KEYWORD, "scene", 1, 1, 1, 5),
        (K.STRING, '"x"', 1, 7, 1, 9),
        (K.NEWLINE, "", 1, 10, 1, 10),
        (K.EOF, "", 2, 1, 2, 1),
    ]


# ---- The lexical errors ---------------------------------------------------------------------------------------------


GOLDEN_CASES = [
    "E102_micro_sign",
    "E103_tab_indent",
    "E104_indent_depth",
    "E105_string_escape",
    "E106_number_letter",
]


@pytest.mark.parametrize("case", GOLDEN_CASES)
def test_golden_lexical_cases_match_their_out_files_exactly(case):
    name = case + ".scene"
    text = (GOLDEN / name).read_text(encoding="utf-8")
    result = lex(text, file=name)
    assert {e.phase for e in result.errors} == {"lexical"}
    expected = (GOLDEN / (case + ".out")).read_text(encoding="utf-8").rstrip("\n")
    assert errors.format_report(result.errors, {name: text.split("\n")}) == expected


def test_E108_an_unclosed_string_is_reported_to_the_end_of_its_line():
    result = lex('scene "A\n')
    (error,) = result.errors
    assert error.code == "E108"
    assert (error.primary.line, error.primary.first, error.primary.last) == (1, 7, 8)
    assert error.message == "the string has no closing quotation mark on its line."
    assert error.help == "close it on the line."


def test_E106_a_label_outside_a_tier_line_is_reported_at_its_span():
    result = lex("body B\n  place 14e\n")
    (error,) = result.errors
    assert error.code == "E106"
    assert (error.primary.line, error.primary.first, error.primary.last) == (2, 9, 11)
    assert error.help == "put a space between the number and its unit: 14 e."


def test_E102_outside_the_printable_ascii_is_reported_but_not_in_a_comment_or_string():
    assert lex("scene \"3 µm\"  # 3 µm\n").errors == ()
    result = lex("body B % x\n")
    (error,) = result.errors
    assert (error.code, error.primary.line, error.primary.first, error.primary.last) == ("E102", 1, 8, 8)


def test_a_tab_inside_a_string_is_not_an_error():
    assert lex("scene \"a\tb\"\n").errors == ()


def test_line_endings_crlf_is_read_as_lf_and_a_lone_cr_is_refused():
    lf = lex('scene "x"\n')
    crlf = lex('scene "x"\r\n')
    assert [(t.kind, t.text) for t in lf.tokens] == [(t.kind, t.text) for t in crlf.tokens]
    assert crlf.errors == ()
    lone = lex('scene "x"\rbody B\n')
    (error,) = lone.errors
    assert (error.code, error.primary.line, error.primary.first, error.primary.last) == ("E102", 1, 10, 10)


def test_a_byte_order_mark_at_the_start_is_skipped():
    result = lex('﻿scene "x"\n')
    assert result.errors == ()
    assert (result.tokens[0].text, result.tokens[0].span.start_col) == ("scene", 1)


def test_the_bad_escape_is_reported_and_the_string_stays_a_token():
    result = lex('param tilt = 1 as "the plank\\\'s lift"\n')
    (error,) = result.errors
    assert error.code == "E105"
    assert [t.text for t in result.tokens if t.kind is K.STRING] == ['"the plank\\\'s lift"']
