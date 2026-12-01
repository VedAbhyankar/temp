"""The migration's rewrite of the present dialect into language 1 (language_spec.md section 11, M2 and M3).

Each rule of M3 is a function of a program's text. It reads the text with the present lexer, whose tokens carry
their lines and columns, and rewrites the text at those columns: the text between the tokens, comments and blank
lines included, stays as written. The rules run in RULE_ORDER, and each reads the text the one before left. A
form a rule cannot rewrite is listed for a person (kind "by hand") and kept as it stands.

    python tools/migrate_language.py collect   list the programs the migration reads (M1, M2)
    python tools/migrate_language.py migrate   rewrite them into tests/language/corpus/ and write the record
    python tools/migrate_language.py one-token rewrite version 1 programs in tests/language/corpus/ and
                                               tests/language/tutorial/ in place: each multi-word word of a
                                               word slot becomes one identifier (note 161)

The programs of M1 are read from logs/presets/ (the present writer's output, written once by the queue), from
logs/stop1_45f44c07/ (the Stop 1 programs of commit 45f44c07), and from worlds/examples/. A program written by
hand keeps its text: a preset whose key is a hand program's key is not written from the writer (M1).
"""

import argparse
import re
import sys
import time
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from simulation.language.lexer import tokenize  # noqa: E402
from simulation.language.units import UNITS as PRESENT_UNITS  # noqa: E402

RULE_ORDER = ("M3.4", "M3.3", "M3.2", "M3.5", "M3.6", "M3.7", "M3.8", "M3.9", "M3.10", "M3.11", "M3.12",
              "M3.13", "M3.14", "M3.15", "M3.16", "M3.17", "M3.1")

# The names version 1 reserves (L9, L12, S17): a bare name may not be one of them (D3, rule S2).
VERSION1_KEYWORDS = frozenset("""language scene part tier let param sweep include bend model watch stop ask
evidence compare find laws on off from to at when with as by in over where within reaches meets max min each
between and against dataset quoted""".split())
VERSION1_UNITS = frozenset("""m km cm mm um nm s ms us ns ps minute h day kg g tonne Da N J W eV C A V T K rad
deg degrees mph c""".split())
VERSION1_FUNCTIONS = frozenset("polar sqrt sin cos tan exp log norm dot cross angle surface_pull".split())
RESERVED = VERSION1_KEYWORDS | VERSION1_UNITS | VERSION1_FUNCTIONS
# The units a present program can write: the present table, version 1's names, and the three names of M3.13.
UNIT_NAMES = frozenset(PRESENT_UNITS) | VERSION1_UNITS | frozenset({"t", "d", "u", "min"})
RENAMED_UNITS = {"t": "tonne", "d": "day", "u": "Da", "min": "minute"}  # M3.13 (D15, D33)


class Note(NamedTuple):
    line: int
    rule: str
    kind: str  # "applied", "renamed", "by hand", "kept", "no stop"
    detail: str


class Span(NamedTuple):
    start: int  # the index of the first token of the unit (the 1 of a reciprocal)
    end: int  # the index after the last token
    parts: tuple  # (name, exponent, sign) each; sign -1 below a slash
    reciprocal: bool


# ---- the tokens --------------------------------------------------------------------------------------------

def tokens_of(text):
    """The program's tokens without the line rules' INDENT, DEDENT, NEWLINE and EOF."""
    return [t for t in tokenize(text) if t.kind not in ("INDENT", "DEDENT", "NEWLINE", "EOF")]


def end_col(token):
    return token.col + len(token.text)


def at(tokens, index):
    return tokens[index] if 0 <= index < len(tokens) else None


def is_op(token, text=None):
    return token is not None and token.kind == "OP" and (text is None or token.text == text)


def is_name(token, text=None):
    return token is not None and token.kind == "NAME" and (text is None or token.text == text)


def same_line(a, b):
    return a is not None and b is not None and a.line == b.line


def first_on_line(tokens, index):
    return index == 0 or tokens[index - 1].line != tokens[index].line


def line_tokens(tokens, index):
    """The indices of the tokens on the line of tokens[index]."""
    return [j for j in range(len(tokens)) if tokens[j].line == tokens[index].line]


def is_call(tokens, index):
    """A name directly followed by "(" (no space): a function call, D14."""
    nxt = at(tokens, index + 1)
    token = tokens[index]
    return token.kind == "NAME" and is_op(nxt, "(") and token.line == nxt.line and end_col(token) == nxt.col


def matching_close(tokens, index):
    """The index of the ")" closing the "(" at index, or None."""
    depth = 0
    for j in range(index, len(tokens)):
        if is_op(tokens[j], "("):
            depth += 1
        elif is_op(tokens[j], ")"):
            depth -= 1
            if depth == 0:
                return j
    return None


def matching_open(tokens, index):
    depth = 0
    for j in range(index, -1, -1):
        if is_op(tokens[j], ")"):
            depth += 1
        elif is_op(tokens[j], "("):
            depth -= 1
            if depth == 0:
                return j
    return None


def is_vector_close(tokens, index):
    """A ")" that closes a vector literal (a call's does not): the unit may follow it (v (6, 0) m/s)."""
    if not is_op(tokens[index], ")"):
        return False
    opener = matching_open(tokens, index)
    return opener is not None and not (opener > 0 and is_call(tokens, opener - 1))


# ---- the units ---------------------------------------------------------------------------------------------

def product_at(tokens, index):
    token = at(tokens, index)
    return is_name(token) and token.text in UNIT_NAMES and same_line(tokens[index - 1], token) if index > 0 else False


def recip_at(tokens, index):
    """The "1" of a reciprocal unit, 1/UNIT (D5): a value one written over a unit."""
    token = at(tokens, index)
    return (token is not None and token.kind == "NUMBER" and token.text == "1" and is_op(at(tokens, index + 1), "/")
            and same_line(token, tokens[index + 1]) and product_at(tokens, index + 2)
            and same_line(tokens[index + 1], tokens[index + 2]))


def parse_product(tokens, index):
    """The parts of a product of unit names from index, with the slash of M3.2 read as the present reader reads
    it: a slash sends only the next name below the line. Returns (parts, index after the last token)."""
    parts, sign = [], 1
    j = index
    while True:
        name = tokens[j].text
        j += 1
        exponent = 1
        if is_op(at(tokens, j), "^") and same_line(tokens[j - 1], tokens[j]):
            j += 1
            negative = is_op(at(tokens, j), "-")
            if negative:
                j += 1
            exponent = int(tokens[j].text)
            j += 1
            if negative:
                exponent = -exponent
        effective = sign if exponent >= 0 else -sign
        parts.append((name, abs(exponent), effective))
        sign = 1
        if is_op(at(tokens, j), "/") and product_at(tokens, j + 1) and same_line(tokens[j], tokens[j + 1]):
            sign, j = -1, j + 1
            continue
        if product_at(tokens, j):
            continue
        return tuple(parts), j


def unit_spans(tokens):
    """Every unit of the program: a product after a number or after a vector's ")", or a reciprocal 1/UNIT."""
    found = {}
    for index in range(len(tokens)):
        if recip_at(tokens, index):
            parts, end = parse_product(tokens, index + 2)
            found[index] = Span(index, end, parts, True)
        elif ((tokens[index].kind == "NUMBER" or is_vector_close(tokens, index)) and product_at(tokens, index + 1)):
            parts, end = parse_product(tokens, index + 1)
            found[index + 1] = Span(index + 1, end, parts, False)
    return [found[k] for k in sorted(found)]


def covered_by_units(tokens):
    covered = set()
    for span in unit_spans(tokens):
        covered.update(range(span.start, span.end))
    return covered


def _power(name, exponent):
    return name if exponent == 1 else f"{name}^{exponent}"


def canonical_unit(parts):
    """The unit of language 1 for these parts: the numerators, a slash, one denominator or a parenthesised product."""
    numerator = " ".join(_power(name, e) for name, e, sign in parts if sign > 0)
    denominator = [(name, e) for name, e, sign in parts if sign < 0]
    if not denominator:
        return numerator
    below = _power(*denominator[0]) if len(denominator) == 1 else \
        "(" + " ".join(_power(name, e) for name, e in denominator) + ")"
    return (numerator or "1") + "/" + below


def needs_rewrite(parts):
    """A form of M3.2: a numerator after a slash (kg/m s), or more than one slash (J/kg/K)."""
    signs = [sign for _, _, sign in parts]
    below = sum(1 for sign in signs if sign < 0)
    numerator_after_slash = any(sign > 0 and any(s < 0 for s in signs[:i]) for i, sign in enumerate(signs))
    return below >= 2 or numerator_after_slash


# ---- the text ----------------------------------------------------------------------------------------------

def replace(text, edits):
    """Apply edits (line, first column, column after, new text), columns from 1, each replacing one span."""
    lines = text.split("\n")
    for line, c0, c1, new in sorted(edits, reverse=True):
        raw = lines[line - 1]
        lines[line - 1] = raw[:c0 - 1] + new + raw[c1 - 1:]
    return "\n".join(lines)


def raw_between(text, line, c0, c1):
    return text.split("\n")[line - 1][c0 - 1:c1 - 1]


def note(token, rule, kind, detail):
    return Note(token.line, rule, kind, detail)


# ---- the rules of M3 ---------------------------------------------------------------------------------------

def m3_1(text):
    """M3.1: a program with no version line gets `language 1` as its first line (D1)."""
    tokens = tokens_of(text)
    if tokens and is_name(tokens[0], "language"):
        return text, []
    return "language 1\n" + text, [Note(1, "M3.1", "applied", "language 1 as the first line")]


def m3_2(text):
    """M3.2: a slash followed by a product, or two slashes: kg/m s is kg s/m, J/kg/K is J/(kg K) (D4)."""
    tokens = tokens_of(text)
    edits, notes = [], []
    for span in unit_spans(tokens):
        if span.reciprocal or not needs_rewrite(span.parts):
            continue
        first, last = tokens[span.start], tokens[span.end - 1]
        new = canonical_unit(span.parts)
        old = raw_between(text, first.line, first.col, end_col(last))
        edits.append((first.line, first.col, end_col(last), new))
        notes.append(note(first, "M3.2", "applied", f"{old} -> {new}"))
    return replace(text, edits), notes


def m3_3(text):
    """M3.3: a reciprocal of a product, 1/m s, is 1/(m s) (D4)."""
    tokens = tokens_of(text)
    edits, notes = [], []
    for span in unit_spans(tokens):
        if not span.reciprocal:
            continue
        inside = tokens[span.start + 2:span.end]
        if any(sign < 0 for _, _, sign in span.parts):
            notes.append(note(tokens[span.start], "M3.3", "by hand", "a reciprocal with a slash below it: 1/m/s"))
            continue
        if len(span.parts) < 2:
            continue
        first, last = inside[0], inside[-1]
        edits.append((first.line, first.col, first.col, "("))
        edits.append((last.line, end_col(last), end_col(last), ")"))
        notes.append(note(first, "M3.3", "applied", "1/(" + " ".join(_power(*p[:2]) for p in span.parts) + ")"))
    return replace(text, edits), notes


def m3_4(text):
    """M3.4: a reciprocal unit with no number before it takes the value one: rate 1/s is rate 1 1/s (D5)."""
    tokens = tokens_of(text)
    edits, notes = [], []
    for index, token in enumerate(tokens):
        if not recip_at(tokens, index):
            continue
        before = at(tokens, index - 1)
        anchored = same_line(before, token) and (before.kind == "NUMBER" or is_vector_close(tokens, index - 1))
        if anchored:
            continue
        edits.append((token.line, token.col, token.col, "1 "))
        notes.append(note(token, "M3.4", "applied", "1/UNIT takes the value 1: 1 1/UNIT"))
    return replace(text, edits), notes


def m3_5(text):
    """M3.5: degrees(N) is N deg (D16); a call on any other argument is listed for a person."""
    tokens = tokens_of(text)
    edits, notes = [], []
    for index, token in enumerate(tokens):
        if not (is_name(token, "degrees") and is_call(tokens, index)):
            continue
        close = matching_close(tokens, index + 1)
        argument = tokens[index + 2] if close == index + 3 else None
        if argument is not None and argument.kind == "NUMBER":
            edits.append((token.line, token.col, end_col(tokens[close]), f"{argument.text} deg"))
            notes.append(note(token, "M3.5", "applied", f"degrees({argument.text}) -> {argument.text} deg"))
        else:
            notes.append(note(token, "M3.5", "by hand", "degrees of an argument that is not a number"))
    return replace(text, edits), notes


def m3_6(text):
    """M3.6: a body named by a reserved word is quoted, and every reference to it: body "A", "A".x, on "A"."""
    tokens = tokens_of(text)
    bodies = set()
    for index, token in enumerate(tokens):
        if (is_name(token, "body") and first_on_line(tokens, index) and is_name(at(tokens, index + 1))
                and tokens[index + 1].text in RESERVED):
            bodies.add(tokens[index + 1].text)
    units = covered_by_units(tokens)
    edits, notes = [], []
    for name in sorted(bodies):
        found = [i for i, t in enumerate(tokens) if is_name(t, name) and i not in units and not is_call(tokens, i)]
        edits.extend((tokens[i].line, tokens[i].col, end_col(tokens[i]), f'"{name}"') for i in found)
        notes.append(Note(tokens[found[0]].line if found else 0, "M3.6", "renamed",
                          f'body "{name}": {len(found)} occurrences quoted'))
    return replace(text, edits), notes


def m3_7(text):
    """M3.7: a let, a param or a watch label named by a reserved word takes the digit 0 (then 1, and on), every use
    renamed: let g becomes let g0 (D32)."""
    tokens = tokens_of(text)
    declared = {}
    for index, token in enumerate(tokens):
        if not first_on_line(tokens, index) or index + 1 >= len(tokens):
            continue
        following = tokens[index + 1]
        if is_name(token) and token.text in ("let", "param") and is_name(following) and following.text in RESERVED:
            declared.setdefault(following.text, token.line)
        if is_name(token, "watch") and is_name(following) and following.text in RESERVED and is_op(at(tokens, index + 2), ":"):
            declared.setdefault(following.text, token.line)
    taken = {t.text for t in tokens if t.kind == "NAME"}
    renames = {}
    for name in sorted(declared):
        k = 0
        while f"{name}{k}" in taken:
            k += 1
        renames[name] = f"{name}{k}"
        taken.add(renames[name])
    units = covered_by_units(tokens)
    edits, notes = [], []
    for name, new in renames.items():
        for index, token in enumerate(tokens):
            if is_name(token, name) and index not in units and not is_call(tokens, index):
                edits.append((token.line, token.col, end_col(token), new))
        notes.append(Note(declared[name], "M3.7", "renamed", f"{name} -> {new}"))
    return replace(text, edits), notes


def m3_8(text):
    """M3.8: a bend's range written as a pair is written with to: bend A7.6 (0, 2) is bend A7.6 0 to 2 (D22)."""
    tokens = tokens_of(text)
    edits, notes = [], []
    for index, token in enumerate(tokens):
        if not (is_name(token, "bend") and first_on_line(tokens, index) and at(tokens, index + 1) is not None
                and tokens[index + 1].kind == "ASSUMPTION" and is_op(at(tokens, index + 2), "(")):
            continue
        opener = index + 2
        close = matching_close(tokens, opener)
        if close is None or not same_line(tokens[opener], tokens[close]):
            continue
        depth, commas = 0, []
        for j in range(opener + 1, close):
            if is_op(tokens[j], "("):
                depth += 1
            elif is_op(tokens[j], ")"):
                depth -= 1
            elif is_op(tokens[j], ",") and depth == 0:
                commas.append(j)
        if len(commas) != 1:
            continue
        comma = tokens[commas[0]]
        left = raw_between(text, token.line, end_col(tokens[opener]), comma.col).strip()
        right = raw_between(text, token.line, end_col(comma), tokens[close].col).strip()
        edits.append((token.line, tokens[opener].col, end_col(tokens[close]), f"{left} to {right}"))
        notes.append(note(token, "M3.8", "applied", f"({left}, {right}) -> {left} to {right}"))
    return replace(text, edits), notes


def m3_9(text):
    """M3.9: ask angle between A.v and B.v is ask angle(A.v, B.v) (D25)."""
    tokens = tokens_of(text)
    edits, notes = [], []
    for index, token in enumerate(tokens):
        if not (is_name(token, "ask") and first_on_line(tokens, index)
                and is_name(at(tokens, index + 1), "angle") and is_name(at(tokens, index + 2), "between")):
            continue
        line = line_tokens(tokens, index)
        ands = [j for j in line if j > index + 2 and is_name(tokens[j], "and")]
        if not ands:
            notes.append(note(token, "M3.9", "by hand", "angle between without and"))
            continue
        and_index = ands[0]
        after = [j for j in line if j > and_index]
        if any(tokens[j].kind == "NAME" and tokens[j].text in VERSION1_KEYWORDS for j in after):
            notes.append(note(token, "M3.9", "by hand", "a clause after the second vector"))
            continue
        left = raw_between(text, token.line, end_col(tokens[index + 2]), tokens[and_index].col).strip()
        right = raw_between(text, token.line, end_col(tokens[and_index]), end_col(tokens[line[-1]])).strip()
        edits.append((token.line, tokens[index + 1].col, end_col(tokens[line[-1]]), f"angle({left}, {right})"))
        notes.append(note(token, "M3.9", "applied", f"angle between {left} and {right} -> angle({left}, {right})"))
    return replace(text, edits), notes


def m3_10(text):
    """M3.10: find P so that E = T is find P where E = T (D23)."""
    tokens = tokens_of(text)
    edits, notes = [], []
    for index, token in enumerate(tokens):
        if not (is_name(token, "find") and first_on_line(tokens, index)):
            continue
        for j in line_tokens(tokens, index):
            if j + 1 < len(tokens) and is_name(tokens[j], "so") and is_name(tokens[j + 1], "that") \
                    and same_line(tokens[j], tokens[j + 1]):
                edits.append((tokens[j].line, tokens[j].col, end_col(tokens[j + 1]), "where"))
                notes.append(note(tokens[j], "M3.10", "applied", "so that -> where"))
                break
    return replace(text, edits), notes


def m3_11(text):
    """M3.11: ask E at M, where E holds more than one reading, is listed for a rewrite by hand."""
    tokens = tokens_of(text)
    notes = []
    for index, token in enumerate(tokens):
        if not (is_name(token, "ask") and first_on_line(tokens, index)):
            continue
        at_index = [j for j in line_tokens(tokens, index) if j > index and is_name(tokens[j], "at")]
        if not at_index:
            continue
        readings = sum(1 for j in range(index + 1, at_index[0]) if is_op(tokens[j], "."))
        if readings > 1:
            notes.append(note(token, "M3.11", "by hand", f"ask of {readings} readings at one moment"))
    return text, notes


def m3_12(text):
    """M3.12: compare X with dataset NAME is listed for a rewrite by hand, its theory named by the author."""
    tokens = tokens_of(text)
    notes = []
    for index, token in enumerate(tokens):
        if not (is_name(token, "compare") and first_on_line(tokens, index)):
            continue
        for j in line_tokens(tokens, index):
            if is_name(tokens[j], "with") and is_name(at(tokens, j + 1), "dataset"):
                notes.append(note(token, "M3.12", "by hand", "compare with dataset"))
                break
    return text, notes


def m3_13(text):
    """M3.13: the units t, d, u and min are tonne, day, Da and minute where a program writes them (D15, D33)."""
    tokens = tokens_of(text)
    edits, notes = [], []
    for span in unit_spans(tokens):
        for j in range(span.start, span.end):
            token = tokens[j]
            if is_name(token) and token.text in RENAMED_UNITS:
                edits.append((token.line, token.col, end_col(token), RENAMED_UNITS[token.text]))
                notes.append(note(token, "M3.13", "applied", f"{token.text} -> {RENAMED_UNITS[token.text]}"))
    return replace(text, edits), notes


def m3_14(text):
    """M3.14: a program with no stop gets none; it is listed (D31)."""
    tokens = tokens_of(text)
    if any(is_name(t, "stop") and first_on_line(tokens, i) for i, t in enumerate(tokens)):
        return text, []
    return text, [Note(0, "M3.14", "no stop", "no stop statement: listed, no stop written (D31)")]


def m3_15(text):
    """M3.15: a `# not yet:` line of the writer is kept as it stands, a comment."""
    notes = []
    for number, line in enumerate(text.split("\n"), start=1):
        if line.lstrip().startswith("# not yet:"):
            notes.append(Note(number, "M3.15", "kept", "a not-yet comment kept as a comment"))
    return text, notes


ANGLE_SLOTS = frozenset({"phase"})  # the slots whose quantity is an angle (D6, S11), `quantity angle` in the table
ROW_UNITS = {"wavenumber": ("rad/m", "1/m")}  # a slot's unit is the row's: (the present unit, the row's unit)


def m3_16(text):
    """M3.16: a bare number in an angle slot is written with `rad` (D6): `phase 0.0` is `phase 0.0 rad`, a tolerance
    too. The present dialect read the bare number as an angle of no unit, which version 1's checker refuses (E401)."""
    tokens = tokens_of(text)
    unit_starts = {span.start for span in unit_spans(tokens)}
    edits, notes = [], []
    for index, token in enumerate(tokens):
        if not (token.kind == "NAME" and token.text in ANGLE_SLOTS and first_on_line(tokens, index)):
            continue
        depth = 0  # the numbers of an ends form, (LOW to HIGH), take no unit: the unit is written once, before it (B38)
        for j in line_tokens(tokens, index):
            number = tokens[j]
            if is_op(number, "("):
                depth += 1
            elif is_op(number, ")"):
                depth -= 1
            if j <= index or number.kind != "NUMBER" or (j + 1) in unit_starts or depth:
                continue
            edits.append((number.line, number.col, end_col(number), f"{number.text} rad"))
            notes.append(note(number, "M3.16", "applied", f"{number.text} -> {number.text} rad (D6)"))
    return replace(text, edits), notes


def m3_17(text):
    """M3.17: a slot whose row gives its unit is written in that unit (B23): the path's wavenumber is 1/m, where the
    present dialect's rad/m is an angle of exponent 1 against the row's 0 (E401)."""
    tokens = tokens_of(text)
    edits, notes = [], []
    for span in unit_spans(tokens):
        head = tokens[line_tokens(tokens, span.start)[0]]
        if head.text not in ROW_UNITS:
            continue
        present, row = ROW_UNITS[head.text]
        first, last = tokens[span.start], tokens[span.end - 1]
        old = raw_between(text, first.line, first.col, end_col(last))
        if old != present:
            continue
        edits.append((first.line, first.col, end_col(last), row))
        notes.append(note(first, "M3.17", "applied", f"{head.text}: {old} -> {row} (the row's unit, B23)"))
    return replace(text, edits), notes


RULES = {"M3.1": m3_1, "M3.2": m3_2, "M3.3": m3_3, "M3.4": m3_4, "M3.5": m3_5, "M3.6": m3_6, "M3.7": m3_7,
         "M3.8": m3_8, "M3.9": m3_9, "M3.10": m3_10, "M3.11": m3_11, "M3.12": m3_12, "M3.13": m3_13,
         "M3.14": m3_14, "M3.15": m3_15, "M3.16": m3_16, "M3.17": m3_17}


def migrate(text):
    """The program in language 1, and the notes of every rule that applied, was listed or kept."""
    notes = []
    for rule in RULE_ORDER:
        text, found = RULES[rule](text)
        notes.extend(found)
    tokens_of(text)  # the rewrite must still read with the lexer
    return text, notes


def state_of(notes):
    """The state of a rewritten program in the record of M5, before the new compiler checks it."""
    kinds = {n.kind for n in notes}
    if "by hand" in kinds:
        return "by hand"
    if "no stop" in kinds:
        return "no stop"
    if "kept" in kinds:
        return "partly"
    return "rewritten"


# ---- the programs of M1 and the record ---------------------------------------------------------------------

TIER_LINE = re.compile(r"^tier\s+(\S+)", re.MULTILINE)


def tier_of(text):
    match = TIER_LINE.search(text)
    return match.group(1) if match else "?"


def collect(root=ROOT):
    """The programs of M1: (key, origin, tier folder, path). A hand program keeps its text; a preset whose key a
    hand program holds is not written from the writer."""
    hand = []
    for path in sorted((root / "worlds" / "examples").glob("*.scene")):
        hand.append((path.stem, "examples", f"tier{tier_of(path.read_text(encoding='utf-8'))}", path))
    stop1 = root / "logs" / "stop1_45f44c07" / "worlds"
    for path in sorted(stop1.glob("tier*/*.scene")):
        hand.append((path.stem, "stop1", path.parent.name, path))
    keys = {item[0] for item in hand}
    presets = []
    for path in sorted((root / "logs" / "presets").glob("tier*/*.scene")):
        if path.stem not in keys:
            presets.append((path.stem, "presets", path.parent.name, path))
    failures = []
    failure_file = root / "logs" / "presets" / "failures.tsv"
    if failure_file.exists():
        for row in failure_file.read_text(encoding="utf-8").splitlines()[1:]:
            key, tier, error = row.split("\t", 2)
            failures.append((key, "presets", f"tier{tier}", error))
    return hand, presets, failures


def write_corpus(root, record_dir):
    """M3 over every program of M1: the corpus under tests/language/corpus/, and the record of M5's states."""
    hand, presets, failures = collect(root)
    corpus = root / "tests" / "language" / "corpus"
    rows = []
    for key, origin, folder, path in hand + presets:
        text = path.read_text(encoding="utf-8")
        rewritten, notes = migrate(text)
        target = corpus / folder / f"{key}.scene"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rewritten, encoding="utf-8")
        rows.append((key, origin, folder, state_of(notes), notes))
    for key, origin, folder, error in failures:
        rows.append((key, origin, folder, "not written", [Note(0, "M2", "not written", error)]))
    record_dir.mkdir(parents=True, exist_ok=True)
    with open(record_dir / "migration.tsv", "w", encoding="utf-8") as handle:
        handle.write("key\torigin\ttier\tstate\trules\n")
        for key, origin, folder, state, notes in rows:
            applied = "; ".join(f"{n.rule}@{n.line} {n.kind}: {n.detail}" for n in notes)
            handle.write(f"{key}\t{origin}\t{folder}\t{state}\t{applied}\n")
    counts = {}
    for _, _, folder, state, _ in rows:
        counts[state] = counts.get(state, 0) + 1
    with open(record_dir / "summary.md", "w", encoding="utf-8") as handle:
        handle.write("# The migration's record, by state\n\n")
        handle.write("| state | programs |\n| --- | --- |\n")
        for state in sorted(counts):
            handle.write(f"| {state} | {counts[state]} |\n")
    return rows


# Note 161 (owner's ruling): each multi-word word of a word slot is one identifier in version 1. The words of the
# integrator's slot are the only ones; a line that states the integrator is rewritten, its phrase joined with `_`.
ONE_TOKEN_WORDS = re.compile(r"(?m)^(\s*integrator[ \t]+)(explicit|symplectic|velocity)[ \t]+(euler|verlet)(?=[ \t]*(?:#[^\n]*)?$)")


def one_token_words(text):
    """The version 1 program with each multi-word word of a word slot written as one identifier (note 161), and the
    count of words rewritten. The text between the words stays as written."""
    rewritten, count = ONE_TOKEN_WORDS.subn(lambda m: f"{m.group(1)}{m.group(2)}_{m.group(3)}", text)
    return rewritten, count


def rewrite_one_token(root=ROOT):
    """Rewrite each version 1 program of the corpus and the tutorial; return {path: count} for the changed ones."""
    changed = {}
    for folder in (root / "tests" / "language" / "corpus", root / "tests" / "language" / "tutorial"):
        for path in sorted(folder.rglob("*.scene")):
            text = path.read_text(encoding="utf-8")
            rewritten, count = one_token_words(text)
            if count:
                path.write_text(rewritten, encoding="utf-8")
                changed[path] = count
    return changed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("collect", "migrate", "one-token"))
    args = parser.parse_args(argv)
    if args.command == "one-token":
        changed = rewrite_one_token()
        print(f"one-token: {sum(changed.values())} words in {len(changed)} programs rewritten.")
        return 0
    if args.command == "collect":
        hand, presets, failures = collect()
        print(f"hand {len(hand)}, presets {len(presets)}, unwritten {len(failures)}")
        return 0
    stamp = time.strftime("%Y%m%d-%H%M%S")
    rows = write_corpus(ROOT, ROOT / "logs" / f"language_migration_{stamp}")
    print(f"migrated {len(rows)} records into tests/language/corpus/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
