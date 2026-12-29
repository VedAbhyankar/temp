"""Sprint B1 of docs/project/plans/language_spec.md (section 12.2): the tables read from their TOML files.

The check: tables.load() gives the 40 keywords (L9), the token forms of L7 in L7's order, the 32 units of
L12 with their dimensions, angle exponents, kinds and scales as exact fractions where exact, and the 12 functions of
S17; a row with a field missing is refused with its file and line.
"""

import shutil
from fractions import Fraction
from pathlib import Path

import pytest

from simulation.language.frontend import tables
from simulation.language.frontend.tables import TableError

TABLES = Path(tables.TABLES)

KEYWORDS_L9 = frozenset("""
scene part tier let param include bend model watch stop ask evidence compare laws film shot caption
on off from to at when with as by in over reaches meets max min each between and against
dataset quoted exactly
""".split())

# name: (exponents of mass, length, time, current, temperature), angle exponent, kind, scale (exact) or None
UNITS_L12 = {
    "m": ((0, 1, 0, 0, 0), 0, "exact", Fraction(1)),
    "km": ((0, 1, 0, 0, 0), 0, "exact", Fraction(10**3)),
    "cm": ((0, 1, 0, 0, 0), 0, "exact", Fraction(1, 10**2)),
    "mm": ((0, 1, 0, 0, 0), 0, "exact", Fraction(1, 10**3)),
    "um": ((0, 1, 0, 0, 0), 0, "exact", Fraction(1, 10**6)),
    "nm": ((0, 1, 0, 0, 0), 0, "exact", Fraction(1, 10**9)),
    "s": ((0, 0, 1, 0, 0), 0, "exact", Fraction(1)),
    "ms": ((0, 0, 1, 0, 0), 0, "exact", Fraction(1, 10**3)),
    "us": ((0, 0, 1, 0, 0), 0, "exact", Fraction(1, 10**6)),
    "ns": ((0, 0, 1, 0, 0), 0, "exact", Fraction(1, 10**9)),
    "ps": ((0, 0, 1, 0, 0), 0, "exact", Fraction(1, 10**12)),
    "minute": ((0, 0, 1, 0, 0), 0, "exact", Fraction(60)),
    "h": ((0, 0, 1, 0, 0), 0, "exact", Fraction(3600)),
    "day": ((0, 0, 1, 0, 0), 0, "exact", Fraction(86400)),
    "kg": ((1, 0, 0, 0, 0), 0, "exact", Fraction(1)),
    "g": ((1, 0, 0, 0, 0), 0, "exact", Fraction(1, 10**3)),
    "tonne": ((1, 0, 0, 0, 0), 0, "exact", Fraction(10**3)),
    "Da": ((1, 0, 0, 0, 0), 0, "measured", None),
    "N": ((1, 1, -2, 0, 0), 0, "exact", Fraction(1)),
    "J": ((1, 2, -2, 0, 0), 0, "exact", Fraction(1)),
    "W": ((1, 2, -3, 0, 0), 0, "exact", Fraction(1)),
    "eV": ((1, 2, -2, 0, 0), 0, "exact", Fraction(1602176634, 10**28)),
    "C": ((0, 0, 1, 1, 0), 0, "exact", Fraction(1)),
    "A": ((0, 0, 0, 1, 0), 0, "exact", Fraction(1)),
    "V": ((1, 2, -3, -1, 0), 0, "exact", Fraction(1)),
    "T": ((1, 0, -2, -1, 0), 0, "exact", Fraction(1)),
    "K": ((0, 0, 0, 0, 1), 0, "exact", Fraction(1)),
    "rad": ((0, 0, 0, 0, 0), 1, "exact", Fraction(1)),
    "deg": ((0, 0, 0, 0, 0), 1, "enclosure", None),
    "degrees": ((0, 0, 0, 0, 0), 1, "enclosure", None),
    "mph": ((0, 1, -1, 0, 0), 0, "exact", Fraction(1397, 3125)),
    "c": ((0, 1, -1, 0, 0), 0, "exact", Fraction(299792458)),
}

# name: (argument names, tier, assumption)
FUNCTIONS_S17 = {
    "polar": (("r", "theta"), "1", "A1.14"),
    "sqrt": (("a",), "0", "none"),
    "sin": (("theta",), "0", "none"),
    "cos": (("theta",), "0", "none"),
    "tan": (("theta",), "0", "none"),
    "exp": (("a",), "0", "none"),
    "log": (("a",), "0", "none"),
    "norm": (("u",), "1", "none"),
    "dot": (("u", "w"), "1", "none"),
    "cross": (("u", "w"), "6", "none"),
    "angle": (("u", "w"), "11d", "none"),
    "surface_pull": (("p",), "0", "A5.27"),
    "uniform_field_model_error": (("h", "p"), "0", "A0.14"),
    "turning_model_error": (("d", "p"), "0", "A0.14"),
    "hull": (("a", "b"), "0", "A0.21"),
    "riccioli_drag_shift": ((), "0", "A0.40"),
}


def _classes_matching(tokens, text):
    """The token classes that match a prefix of text, as (length, class name); the maximal munch of L7."""
    found = []
    for token in tokens.tokens:
        match = token.pattern.match(text)
        if match and match.end() > 0:
            found.append((match.end(), token.name))
    return found


def _lex_first(tokens, text):
    """The class L7 gives the text's first token: the longest match, a tie going to the class listed first."""
    found = _classes_matching(tokens, text)
    best = max(length for length, _ in found)
    return next(name for length, name in found if length == best)  # found is in L7's order


@pytest.fixture(scope="module")
def real():
    return tables.load()


def test_the_keywords_of_L9_and_still_is_contextual_rule_3_6(real):
    assert real.keywords == KEYWORDS_L9
    assert "still" not in real.keywords  # a keyword only as `still at T` (tests/test_language_gaps.py)


def test_the_token_classes_are_L7s_in_L7s_order(real):
    assert tuple(token.name for token in real.tokens) == tables.TOKEN_CLASSES
    assert len(real.tokens) == 7


@pytest.mark.parametrize("text, expected", [
    ("1e3", "NUMBER"),     # NUMBER and LABEL both match three characters; NUMBER is listed first
    ("14e", "LABEL"),      # LABEL matches three characters, NUMBER two
    ("13b", "LABEL"),
    ("A5.27", "ASSUMPTION"),
    ("A5.x", "identifier"),  # the identifier A5, then the operator "." and the identifier x
    ("6.674e-11", "NUMBER"),
    ("surface_pull", "identifier"),
    ('"Cue ball"', "STRING"),
    ("+-", "operator"),    # "+-" is one token, longer than "+"
    ("# note", "COMMENT"),
])
def test_maximal_munch_of_L7_on_its_ties(real, text, expected):
    assert _lex_first(real, text) == expected


def test_the_forms_of_L7_match_their_own_examples(real):
    for token in real.tokens:
        assert token.examples, token.name
        for example in token.examples:
            assert token.pattern.fullmatch(example), (token.name, example)


UNITS_ADDED = {
    "Pa": ((1, -1, -2, 0, 0), 0, "exact", Fraction(1)),  # K12: a string's modulus (A9.12)
    "ohm": ((1, 2, -3, -2, 0), 0, "exact", Fraction(1)),  # K17: a ring's and a bar's resistance (A11.20, A11.22)
    "S": ((-1, -2, 3, 2, 0), 0, "exact", Fraction(1)),  # K17: a copper tube's conductivity, S/m (A11.29)
}


def test_version_1_has_the_32_units_of_L12_and_those_its_sprints_added(real):
    assert set(real.units) == set(UNITS_L12) | set(UNITS_ADDED)
    assert len(UNITS_L12) == 32
    for name, (exponents, angle, kind, scale) in UNITS_ADDED.items():
        unit = real.units[name]
        assert (unit.exponents, unit.angle, unit.kind) == (exponents, angle, kind), name


@pytest.mark.parametrize("name", sorted(UNITS_L12))
def test_each_unit_of_L12_has_its_dimension_angle_kind_and_scale(real, name):
    exponents, angle, kind, scale = UNITS_L12[name]
    unit = real.units[name]
    assert unit.exponents == exponents
    assert unit.angle == angle
    assert unit.kind == kind
    if kind == "exact":
        assert unit.scale == scale
        assert type(unit.scale) is Fraction
    elif kind == "enclosure":
        assert unit.scale is None and unit.by == "mathematics.special.angles.degrees"
    else:
        assert unit.scale is None and (unit.dataset, unit.label) == ("CODATA_2022", "dalton")


def test_mph_and_the_day_are_the_exact_fractions_of_L12(real):
    assert real.units["mph"].scale == Fraction(1397, 3125)
    assert real.units["mph"].scale == Fraction("0.44704")  # 1609.344 m over 3600 s
    assert real.units["day"].scale == 86400


# The functions the cutover's programs added, each a law or a record the engine computes (causes, section 12.5).
FUNCTIONS_ADDED = {"uniform_field_model_error", "turning_model_error", "hull", "riccioli_drag_shift", "pi",
                   "atan2", "value_at_min", "value_at_max"}  # the scan of rules 6.6.6 and 6.6.7


def test_pi_is_a_constant_written_bare_with_its_source(real):
    pi = real.functions["pi"]
    assert pi.constant and pi.args == () and "math.pi" in pi.source


def test_the_twelve_functions_of_S17_with_their_arguments_tiers_and_assumptions(real):
    assert set(real.functions) == set(FUNCTIONS_S17) | FUNCTIONS_ADDED
    for name in FUNCTIONS_ADDED:
        function = real.functions[name]
        assert function.by and function.result and function.tier, name
    for name, (arguments, tier, assumption) in FUNCTIONS_S17.items():
        function = real.functions[name]
        assert tuple(argument.name for argument in function.args) == arguments, name
        assert function.tier == tier and function.assumption == assumption, name
        assert function.by and function.result, name


def _copy_tables(destination):
    for name in ("lexicon.toml", "units.toml", "functions.toml"):
        shutil.copy(TABLES / name, destination / name)


def _edit(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, old
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_a_row_with_a_field_missing_is_refused_with_its_file_and_line(tmp_path):
    _copy_tables(tmp_path)
    units = tmp_path / "units.toml"
    _edit(units, 'name = "ps"\nname_text = "the picosecond"\ndimension = { time = 1 }\nangle = 0\nkind = "exact"\n'
                 'scale = "1/1000000000000"\nsource = "the SI prefix pico, 10^-12, exact"\n',
          'name = "ps"\nname_text = "the picosecond"\ndimension = { time = 1 }\nangle = 0\nkind = "exact"\n'
          'scale = "1/1000000000000"\n')
    # the [[unit]] header sits on the line above the row's first field, so its 1-based line is that field's index
    line = units.read_text(encoding="utf-8").split("\n").index('name = "ps"')
    with pytest.raises(TableError) as error:
        tables.load(directory=tmp_path)
    message = str(error.value)
    assert f"{units}:{line}:" in message
    assert "'ps'" in message and "'source'" in message


@pytest.mark.parametrize("old, new, what", [
    ('scale = "1/1000000000000"', 'scale = "1/0"', "scale"),
    ('scale = "1/1000000000000"', 'scale = "1.5"', "scale"),
    ('scale = "1/1000000000000"', 'scale = "1/1000000000000"\nby = "x.y"', "'by'"),
    ('angle = 0\nkind = "exact"\nscale = "1/1000000000000"', 'angle = 0\nkind = "gauss"\nscale = "1"', "kind"),
    ('dimension = { time = 1 }\nangle = 0\nkind = "exact"\nscale = "1/1000000000000"\n',
     'dimension = { time = 1 }\nangle = 0\nkind = "exact"\nscale = "1/1000000000000"\nfoo = 2\n', "foo"),
])
def test_a_bad_unit_row_is_refused_with_its_line(tmp_path, old, new, what):
    _copy_tables(tmp_path)
    units = tmp_path / "units.toml"
    _edit(units, old, new)
    with pytest.raises(TableError) as error:
        tables.load(directory=tmp_path)
    assert f"{units}:" in str(error.value) and what in str(error.value)


def test_a_keyword_that_is_also_a_unit_is_refused(tmp_path):
    _copy_tables(tmp_path)
    lexicon = tmp_path / "lexicon.toml"
    lexicon.write_text(lexicon.read_text(encoding="utf-8") + '\n[[keyword]]\nword = "m"\n',
                       encoding="utf-8")
    with pytest.raises(TableError, match="D3"):
        tables.load(directory=tmp_path)


def test_a_missing_function_field_is_refused_at_its_header(tmp_path):
    _copy_tables(tmp_path)
    functions = tmp_path / "functions.toml"
    _edit(functions, 'by = "mathematics.special.exponential.exp"\n', "")
    lines = functions.read_text(encoding="utf-8").split("\n")
    header = next(i for i, line in enumerate(lines) if line == "[[function]]" and i > 0
                  and lines[i + 1] == 'name = "exp"') + 1
    with pytest.raises(TableError) as error:
        tables.load(directory=tmp_path)
    assert f"{functions}:{header}:" in str(error.value) and "'by'" in str(error.value)
