"""The scene language's grammar file against the specification (Q9, item 1, sprint B3).

The grammar file `simulation/language/tables/grammar.ebnf` is the EBNF of section 2 of
`docs/project/plans/language_spec.md`, the five ```ebnf blocks in order, one blank line between them. The section
2.5 uncertainty already carries K3's ends form, so the file is the blocks as written.

The well-formedness checks read the file alone: every nonterminal used is defined, every defined nonterminal is used
or is the start symbol, every double-quoted alphabetic terminal is a keyword of L9, and the single-quoted names are
the ones section 2.1 allows.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs" / "project" / "plans" / "language_spec.md"
GRAMMAR = ROOT / "simulation" / "language" / "tables" / "grammar.ebnf"

START = "file"
TOKENS = {"NAME", "UNIT", "NUMBER", "LABEL", "STRING", "ASSUMPTION", "NEWLINE", "INDENT", "DEDENT", "EOF",
          "INTEGER", "ONE"}  # section 2.1
SINGLE_QUOTED_NAMES = {"error", "fps", "size", "x", "layout", "seconds"}  # section 2.1 and rule model_error


def _section_2_blocks():
    text = SPEC.read_text(encoding="utf-8")
    start = text.index("## 2. The syntactic grammar")
    end = text.index("## 3. The static semantics")
    section = text[start:end]
    return re.findall(r"^```ebnf\n(.*?)^```$", section, flags=re.S | re.M)


def _keywords():
    text = SPEC.read_text(encoding="utf-8")
    start = text.index("### 1.2 Tokens")
    block = re.search(r"^```\n(language .*?)^```$", text[start:], flags=re.S | re.M).group(1)
    return set(block.split())


def _rules(source):
    """The productions of an ISO/IEC 14977 text, without comments, as {name: right-hand side}."""
    source = re.sub(r"\(\*.*?\*\)", " ", source, flags=re.S)
    rules = {}
    for chunk in source.split(";"):
        if "=" in chunk:
            left, right = chunk.split("=", 1)
            name = left.strip()
            assert re.fullmatch(r"[a-z_][a-z0-9_]*", name), f"not a nonterminal: {name!r}"
            assert name not in rules, f"defined twice: {name}"
            rules[name] = right
    return rules


def test_grammar_file_equals_the_ebnf_of_section_2():
    blocks = _section_2_blocks()
    assert len(blocks) == 5
    expected = "\n\n".join(block.rstrip("\n") for block in blocks) + "\n"
    assert GRAMMAR.read_text(encoding="utf-8") == expected


def test_uncertainty_is_k3s_ends_form():
    text = GRAMMAR.read_text(encoding="utf-8")
    assert 'uncertainty   = "+-" NUMBER [ unit ] | "(" ( "quoted" | "exactly" | NUMBER "to" NUMBER ) ")" ;' in text


def test_every_nonterminal_used_is_defined():
    source = GRAMMAR.read_text(encoding="utf-8")
    rules = _rules(source)
    body = {name: re.sub(r'"[^"]*"|\'[^\']*\'', " ", right) for name, right in rules.items()}
    used = {word for right in body.values() for word in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", right)
            if word[0].islower()}
    undefined = sorted(used - set(rules))
    assert undefined == [], f"used but undefined: {undefined}"
    assert START in rules


def test_every_defined_nonterminal_is_used_or_is_the_start_symbol():
    rules = _rules(GRAMMAR.read_text(encoding="utf-8"))
    body = {name: re.sub(r'"[^"]*"|\'[^\']*\'', " ", right) for name, right in rules.items()}
    used = {word for right in body.values() for word in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", right)}
    unused = sorted(name for name in rules if name not in used and name != START)
    assert unused == [], f"defined but unused: {unused}"


def test_tokens_are_the_tokens_of_section_2_1():
    source = GRAMMAR.read_text(encoding="utf-8")
    source = re.sub(r"\(\*.*?\*\)", " ", source, flags=re.S)
    source = re.sub(r'"[^"]*"|\'[^\']*\'', " ", source)
    upper = set(re.findall(r"\b[A-Z][A-Z]+\b", source))
    assert upper <= TOKENS, f"not tokens of section 2.1: {sorted(upper - TOKENS)}"
    assert upper == TOKENS, f"tokens of section 2.1 not used: {sorted(TOKENS - upper)}"


def test_double_quoted_words_are_keywords_and_single_quoted_names_are_the_listed_ones():
    source = GRAMMAR.read_text(encoding="utf-8")
    keywords = _keywords()
    assert len(keywords) == 45  # L9
    words = set(re.findall(r'"([a-z]+)"', source))
    assert words <= keywords, f"quoted words that are no keyword of L9: {sorted(words - keywords)}"
    assert set(re.findall(r"'([^']*)'", source)) <= SINGLE_QUOTED_NAMES
