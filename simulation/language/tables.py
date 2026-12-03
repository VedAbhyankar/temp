"""The tables of the scene language, version 1: the lexicon (L7, L9), the unit table (L12) and the function table (S17).

The tables are data, TOML files in tables/, read with the standard library's tomllib (section 6.2 of
docs/project/plans/language_spec.md). load(version) returns the rows whose `since` is at most the version: a
version adds rows and removes none. A row that misses a field the table names, holds a field it does not name, or
holds a value of the wrong form is refused with its file and line (TableError). The checks are on the table alone:
the scales are exact fractions, the kinds are the three of I7, the token classes come in L7's order, and no name is
at once a keyword, a unit and a function (D3). The types the function table names, the engine functions named by
`by`, and the lexer's use of the tokens are read by later sprints.

A unit's exponents are a tuple in the order of DIMENSIONS: mass, length, time, current, temperature. An omitted
exponent is zero, as I7's example writes a velocity with only its length and time.
"""

import re
import tomllib
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

TABLES = Path(__file__).resolve().parent / "tables"
DIMENSIONS = ("mass", "length", "time", "current", "temperature")
KINDS = ("exact", "enclosure", "measured")
TOKEN_CLASSES = ("ASSUMPTION", "NUMBER", "LABEL", "identifier", "STRING", "operator", "COMMENT")

_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_DOTTED = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*")
_SCALE = re.compile(r"[0-9]+(/[0-9]+)?")
_ASSUMPTION = re.compile(r"none|A[0-9]+[a-z]?(\.[0-9]+)+")
_TIER = re.compile(r"[0-9]+[a-z]?")

_LEXICON_ROW_FIELDS = {"keyword": ("word", "since"), "token": ("name", "form", "examples", "since")}
_UNIT_BASE_FIELDS = ("name", "name_text", "dimension", "angle", "kind", "source", "since")
_UNIT_KIND_FIELDS = {"exact": ("scale",), "enclosure": ("by",), "measured": ("dataset", "label")}
_ALL_UNIT_KIND_FIELDS = tuple(field for fields in _UNIT_KIND_FIELDS.values() for field in fields)
_FUNCTION_FIELDS = ("name", "args", "result", "by", "tier", "assumption", "since")
_FUNCTION_OPTIONAL = ("example",)  # the reference's example of a call (tools/language_docs.py checks it and shows its value)


class TableError(ValueError):
    """A table the loader refuses; the message names the file and line of the row."""


@dataclass(frozen=True)
class TokenClass:
    """One token class of L7: its name, its form as a regular expression over ASCII, and its examples."""

    name: str
    form: str
    pattern: re.Pattern
    examples: tuple
    since: int


@dataclass(frozen=True)
class Unit:
    """One row of the unit table. scale is an exact Fraction for kind exact; by, dataset and label are set for the
    other two kinds (enclosure, measured), and the other is None."""

    name: str
    name_text: str
    exponents: tuple
    angle: int
    kind: str
    scale: Fraction | None
    by: str | None
    dataset: str | None
    label: str | None
    source: str
    since: int


@dataclass(frozen=True)
class Argument:
    name: str
    type: str


@dataclass(frozen=True)
class Function:
    name: str
    args: tuple
    result: str
    by: str
    tier: str
    assumption: str
    since: int


@dataclass(frozen=True)
class Tables:
    """The tables of one version: its keywords, its token classes in L7's order, its units and its functions."""

    version: int
    keywords: frozenset
    tokens: tuple
    units: dict
    functions: dict


def load(version=1, directory=TABLES):
    """The tables of a version, read from the TOML files of `directory`; TableError on any refused row."""
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise TableError(f"a language version is a whole number from 1, not {version!r}")
    directory = Path(directory)
    lexicon = _read(directory / "lexicon.toml", ("keyword", "token"))
    units = _read(directory / "units.toml", ("unit",))
    functions = _read(directory / "functions.toml", ("function",))

    keywords = {}
    for row, where in _rows(lexicon, "keyword"):
        word = _keyword(row, where)
        if word in keywords:
            raise TableError(f"{where}: the keyword {word!r} is already listed")
        keywords[word] = row["since"]
    tokens = tuple(_token(row, where) for row, where in _rows(lexicon, "token"))
    names = tuple(token.name for token in tokens)
    if names != TOKEN_CLASSES:
        bad = next(i for i in range(max(len(names), len(TOKEN_CLASSES)))
                   if i >= len(names) or i >= len(TOKEN_CLASSES) or names[i] != TOKEN_CLASSES[i])
        headers = _headers(lexicon, "token")
        line = headers[min(bad, len(headers) - 1)] if headers else 1
        wanted = TOKEN_CLASSES[bad] if bad < len(TOKEN_CLASSES) else "no further class"
        found = names[bad] if bad < len(names) else "no row"
        raise TableError(f"{lexicon['path']}:{line}: the token classes must be {', '.join(TOKEN_CLASSES)} in "
                         f"L7's order; at place {bad + 1} the class is {wanted!r} and the row is {found!r}")

    unit_rows = {}
    for row, where in _rows(units, "unit"):
        unit = _unit(row, where)
        if unit.name in unit_rows:
            raise TableError(f"{where}: the unit {unit.name!r} is already listed")
        unit_rows[unit.name] = unit
    function_rows = {}
    for row, where in _rows(functions, "function"):
        function = _function(row, where)
        if function.name in function_rows:
            raise TableError(f"{where}: the function {function.name!r} is already listed")
        function_rows[function.name] = function

    # D3: a bare name may not be a keyword, a unit of the version's table or a function's name.
    owner = {}
    for name, kind in [(w, "keyword") for w in keywords] + [(u, "unit") for u in unit_rows] + \
            [(f, "function") for f in function_rows]:
        if name in owner:
            raise TableError(f"the name {name!r} is both a {owner[name]} and a {kind} (D3)")
        owner[name] = kind

    return Tables(
        version=version,
        keywords=frozenset(w for w, since in keywords.items() if since <= version),
        tokens=tuple(token for token in tokens if token.since <= version),
        units={n: u for n, u in unit_rows.items() if u.since <= version},
        functions={n: f for n, f in function_rows.items() if f.since <= version},
    )


_PARSED = {}  # a table file's text -> its parsed TOML, which no caller changes


def _read(path, arrays):
    """The parsed TOML of one file, with the text kept for the line of each row; a file with a key it does not
    name, or with a TOML error, is refused."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise TableError(f"{path}: cannot read the table ({error.strerror})") from None
    data = _PARSED.get(text)
    if data is None:  # each file's text is parsed once a process: every program checked re-reads the tables
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as error:
            raise TableError(f"{path}: {error}") from None
        _PARSED[text] = data
    for key in data:
        if key not in arrays:
            raise TableError(f"{path}: the table holds {key!r}, which it does not name")
    return {"path": path, "text": text, "data": data}


def _headers(table, key):
    """The line of each [[key]] header of a file, in order."""
    return [table["text"].count("\n", 0, match.start()) + 1
            for match in re.finditer(rf"^\[\[{key}\]\]", table["text"], re.MULTILINE)]


def _rows(table, key):
    """Each row of an array of tables with its place, "file:line", the line of its [[key]] header."""
    headers = _headers(table, key)
    rows = table["data"].get(key, [])
    if len(headers) != len(rows):
        raise TableError(f"{table['path']}: the rows of [[{key}]] cannot be placed in the file")
    return [(row, f"{table['path']}:{line}") for row, line in zip(rows, headers)]


def _fields(row, where, what, required, allowed=None):
    """Refuse a row that misses a required field, or holds one the table does not name."""
    for field in required:
        if field not in row:
            raise TableError(f"{where}: {what} has no field {field!r}")
    allowed = tuple(required) if allowed is None else allowed
    for field in row:
        if field not in allowed:
            raise TableError(f"{where}: {what} has a field {field!r} the table does not name")


def _text(value, where, what, field, pattern=None):
    if not isinstance(value, str) or not value:
        raise TableError(f"{where}: {what}: {field!r} must be a non-empty text, not {value!r}")
    if pattern is not None and not pattern.fullmatch(value):
        raise TableError(f"{where}: {what}: {field!r} is {value!r}, which is not of the form {pattern.pattern!r}")
    return value


def _int(value, where, what, field, minimum=None):
    if not isinstance(value, int) or isinstance(value, bool):
        raise TableError(f"{where}: {what}: {field!r} must be a whole number, not {value!r}")
    if minimum is not None and value < minimum:
        raise TableError(f"{where}: {what}: {field!r} must be at least {minimum}, not {value}")
    return value


def _keyword(row, where):
    _fields(row, where, "a keyword", _LEXICON_ROW_FIELDS["keyword"])
    _int(row["since"], where, "a keyword", "since", minimum=1)
    return _text(row["word"], where, "a keyword", "word", _IDENTIFIER)


def _token(row, where):
    _fields(row, where, "a token class", _LEXICON_ROW_FIELDS["token"])
    name = _text(row["name"], where, "a token class", "name")
    since = _int(row["since"], where, f"token class {name!r}", "since", minimum=1)
    try:
        pattern = re.compile(_text(row["form"], where, f"token class {name!r}", "form"))
    except re.error as error:
        raise TableError(f"{where}: token class {name!r}: the form does not compile ({error})") from None
    examples = row["examples"]
    if not isinstance(examples, list) or not examples:
        raise TableError(f"{where}: token class {name!r}: 'examples' must be a non-empty list")
    for example in examples:
        _text(example, where, f"token class {name!r}", "examples")
        if not pattern.fullmatch(example):
            raise TableError(f"{where}: token class {name!r}: the example {example!r} does not match its form")
    return TokenClass(name, row["form"], pattern, tuple(examples), since)


def _unit(row, where):
    what = f"unit {row.get('name')!r}" if "name" in row else "a unit"
    _fields(row, where, what, _UNIT_BASE_FIELDS, _UNIT_BASE_FIELDS + _ALL_UNIT_KIND_FIELDS)
    name = _text(row["name"], where, what, "name", _IDENTIFIER)
    name_text = _text(row["name_text"], where, what, "name_text")
    kind = row["kind"]
    if kind not in KINDS:
        raise TableError(f"{where}: {what}: 'kind' is {kind!r}, and the kinds are {', '.join(KINDS)}")
    _fields(row, where, what, _UNIT_BASE_FIELDS + _UNIT_KIND_FIELDS[kind])

    dimension = row["dimension"]
    if not isinstance(dimension, dict):
        raise TableError(f"{where}: {what}: 'dimension' must be a table of exponents")
    for key in dimension:
        if key not in DIMENSIONS:
            raise TableError(f"{where}: {what}: the dimension {key!r} is none of {', '.join(DIMENSIONS)}")
        _int(dimension[key], where, what, f"dimension.{key}")
    exponents = tuple(_int(dimension.get(key, 0), where, what, f"dimension.{key}") for key in DIMENSIONS)

    angle = _int(row["angle"], where, what, "angle")
    scale = by = dataset = label = None
    if kind == "exact":
        text = _text(row["scale"], where, what, "scale", _SCALE)
        numerator, _, denominator = text.partition("/")
        if int(denominator or 1) == 0:
            raise TableError(f"{where}: {what}: 'scale' {text!r} has a zero denominator")
        scale = Fraction(int(numerator), int(denominator or 1))
        if scale <= 0:
            raise TableError(f"{where}: {what}: 'scale' {text!r} must be positive")
    elif kind == "enclosure":
        by = _text(row["by"], where, what, "by", _DOTTED)
    else:
        dataset = _text(row["dataset"], where, what, "dataset")
        label = _text(row["label"], where, what, "label")
    source = _text(row["source"], where, what, "source")
    since = _int(row["since"], where, what, "since", minimum=1)
    return Unit(name, name_text, exponents, angle, kind, scale, by, dataset, label, source, since)


def _function(row, where):
    what = f"function {row.get('name')!r}" if "name" in row else "a function"
    _fields(row, where, what, _FUNCTION_FIELDS, _FUNCTION_FIELDS + _FUNCTION_OPTIONAL)
    name = _text(row["name"], where, what, "name", _IDENTIFIER)
    args = row["args"]
    if not isinstance(args, list):
        raise TableError(f"{where}: {what}: 'args' must be a list of {{ name, type }} tables")
    arguments = []
    for argument in args:
        if not isinstance(argument, dict):
            raise TableError(f"{where}: {what}: each argument is a table of name and type, not {argument!r}")
        _fields(argument, where, f"an argument of {what}", ("name", "type"))
        arguments.append(Argument(_text(argument["name"], where, what, "args.name", _IDENTIFIER),
                                  _text(argument["type"], where, what, "args.type")))
    names = [argument.name for argument in arguments]
    if len(set(names)) != len(names):
        raise TableError(f"{where}: {what}: two arguments share a name")
    return Function(
        name,
        tuple(arguments),
        _text(row["result"], where, what, "result"),
        _text(row["by"], where, what, "by", _DOTTED),
        _text(row["tier"], where, what, "tier", _TIER),
        _text(row["assumption"], where, what, "assumption", _ASSUMPTION),
        _int(row["since"], where, what, "since", minimum=1),
    )


# ---- The construct table (I6, D28): one file a tier under tables/constructs/ --------------------------------------

CONSTRUCTS = TABLES / "constructs"
_CONSTRUCT_FILE = re.compile(r"tier[0-9]+[a-z]?\.toml")
_CONSTRUCT_REQUIRED = ("word", "forms", "slots", "phase", "once", "tier", "assumption", "calls", "since")
_CONSTRUCT_OPTIONAL = ("owner", "block", "built", "say", "example", "slot_say", "declares", "form_tiers")
PHASES_OF_I3 = (1, 6)


@dataclass(frozen=True)
class ConstructRow:
    """One row of the construct table: a top-level construct (owner None) or a property of the row named by owner.

    forms are the signatures of section 2.8, each beginning with the row's word; slots is the table as written, each
    slot a table with its type; block is the words of the row's properties; built is False where the Scene call is
    still to be made (E224). where is "file:line" of the row's header."""

    word: str
    owner: str | None
    forms: tuple
    slots: dict
    block: tuple
    phase: int
    once: bool
    tier: str
    assumption: str
    calls: tuple
    since: int
    built: bool
    say: str | None
    example: str | None
    where: str
    slot_say: dict = field(default_factory=dict)  # a property's sentence by slot (B27, T4.3): "{owner}'s mass is {mass}."
    declares: str | None = None  # the kind of the name the row declares, where it is not the word (K9: static declares a body)
    form_tiers: tuple = ()  # K6: the (tier, assumption) of each form, where the forms need different tiers (see need_of)

    def need_of(self, form_index=None):
        """The (tier, assumption) a use of this row needs: the row's own, or that of its matched form where the forms
        need different tiers (restitution's pair form is Tier 4, its number form Tier 7)."""
        if self.form_tiers and form_index is not None:
            return self.form_tiers[form_index]
        return self.tier, self.assumption


@dataclass(frozen=True)
class ConstructTable:
    """The construct rows of one version: all of them in file order, the top-level ones by word, and the properties
    by (owner word, word)."""

    version: int
    rows: tuple
    top: dict
    properties: dict


def load_constructs(version=1, directory=CONSTRUCTS):
    """The construct table of a version, read from the files tierNN.toml of `directory`; TableError on any refused
    row, or on a property whose owner does not list it in its block (or a block word with no property row)."""
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise TableError(f"a language version is a whole number from 1, not {version!r}")
    directory = Path(directory)
    if not directory.is_dir():
        raise TableError(f"{directory}: no folder of constructs")
    rows = []
    for path in sorted(directory.iterdir()):
        if not _CONSTRUCT_FILE.fullmatch(path.name):
            continue
        table = _read(path, ("construct",))
        for row, where in _rows(table, "construct"):
            rows.append(_construct(row, where))

    top, properties = {}, {}
    for row in rows:
        if row.owner is None:
            if row.word in top:
                raise TableError(f"{row.where}: the construct {row.word!r} is already listed at {top[row.word].where}")
            top[row.word] = row
        else:
            key = (row.owner, row.word)
            if key in properties:
                raise TableError(f"{row.where}: the property {row.word!r} of {row.owner!r} is already listed at "
                                 f"{properties[key].where}")
            properties[key] = row

    for row in rows:
        owners = [other for other in rows if other.word == (row.owner or row.word) and other is not row]
        for word in row.block:
            if (row.word, word) not in properties:
                raise TableError(f"{row.where}: {row.word!r} lists the property {word!r}, which has no row of its own "
                                 f"with owner {row.word!r}")
        if row.owner is not None:
            if not any(row.word in other.block for other in owners):
                raise TableError(f"{row.where}: the property {row.word!r} names the owner {row.owner!r}, which does "
                                 f"not list it in its block")
    kept = tuple(row for row in rows if row.since <= version)
    return ConstructTable(
        version=version,
        rows=kept,
        top={row.word: row for row in kept if row.owner is None},
        properties={(row.owner, row.word): row for row in kept if row.owner is not None},
    )


def _bool(value, where, what, field):
    if not isinstance(value, bool):
        raise TableError(f"{where}: {what}: {field!r} must be true or false, not {value!r}")
    return value


def _construct(row, where):
    what = f"construct {row.get('word')!r}" if "word" in row else "a construct"
    _fields(row, where, what, _CONSTRUCT_REQUIRED, _CONSTRUCT_REQUIRED + _CONSTRUCT_OPTIONAL)
    word = _text(row["word"], where, what, "word", _IDENTIFIER)
    owner = None
    if "owner" in row:
        owner = _text(row["owner"], where, what, "owner", _IDENTIFIER)

    forms = row["forms"]
    if not isinstance(forms, list) or not forms:
        raise TableError(f"{where}: {what}: 'forms' must be a non-empty list of texts")
    for form in forms:
        _text(form, where, what, "forms")
        begins = form.split()
        if not begins or begins[0] != word:
            raise TableError(f"{where}: {what}: the form {form!r} does not begin with the word {word!r}")

    slots = row["slots"]
    if not isinstance(slots, dict):
        raise TableError(f"{where}: {what}: 'slots' must be a table of slot tables")
    for name, slot in slots.items():
        if not isinstance(slot, dict) or "type" not in slot:
            raise TableError(f"{where}: {what}: the slot {name!r} must be a table with its 'type'")
        _text(slot["type"], where, what, f"slots.{name}.type")

    block = row.get("block", [])
    if not isinstance(block, list):
        raise TableError(f"{where}: {what}: 'block' must be a list of the property words")
    for prop in block:
        _text(prop, where, what, "block", _IDENTIFIER)
    if len(set(block)) != len(block):
        raise TableError(f"{where}: {what}: 'block' lists a property twice")

    phase = _int(row["phase"], where, what, "phase", minimum=PHASES_OF_I3[0])
    if phase > PHASES_OF_I3[1]:
        raise TableError(f"{where}: {what}: 'phase' is {phase}, and the phases are 1 to {PHASES_OF_I3[1]} (I3)")
    once = _bool(row["once"], where, what, "once")
    tier = _text(row["tier"], where, what, "tier", _TIER)
    assumption = _text(row["assumption"], where, what, "assumption", _ASSUMPTION)

    calls = row["calls"]
    if not isinstance(calls, list):
        raise TableError(f"{where}: {what}: 'calls' must be a list of call tables")
    for call in calls:
        if not isinstance(call, dict) or "method" not in call:
            raise TableError(f"{where}: {what}: each call is a table with its 'method'")
        _text(call["method"], where, what, "calls.method", _IDENTIFIER)
        if "phase" in call:  # K4: a template's own phase, in place of the row's (I3)
            _int(call["phase"], where, what, "calls.phase", minimum=PHASES_OF_I3[0])
            if call["phase"] > PHASES_OF_I3[1]:
                raise TableError(f"{where}: {what}: 'calls.phase' is {call['phase']}, and the phases are 1 to "
                                 f"{PHASES_OF_I3[1]} (I3)")

    since = _int(row["since"], where, what, "since", minimum=1)
    built = _bool(row["built"], where, what, "built") if "built" in row else True
    say = _text(row["say"], where, what, "say") if "say" in row else None
    example = _text(row["example"], where, what, "example") if "example" in row else None
    slot_say = {}
    for slot, text in dict(row.get("slot_say", {})).items():
        if slot not in slots:
            raise TableError(f"{where}: {what}: slot_say names {slot!r}, which is no slot of the row")
        slot_say[slot] = _text(text, where, what, f"slot_say.{slot}")
    declares = _text(row["declares"], where, what, "declares", _IDENTIFIER) if "declares" in row else None
    form_tiers = _form_tiers(row, where, what, forms)
    return ConstructRow(word, owner, tuple(forms), dict(slots), tuple(block), phase, once, tier, assumption,
                        tuple(calls), since, built, say, example, where, slot_say, declares, form_tiers)


def _form_tiers(row, where, what, forms):
    """The optional `form_tiers` of a row (K6): one table with `tier` and `assumption` for each form, in the forms'
    order, where the forms need different tiers; () where the row has none."""
    if "form_tiers" not in row:
        return ()
    listed = row["form_tiers"]
    if not isinstance(listed, list) or len(listed) != len(forms):
        raise TableError(f"{where}: {what}: 'form_tiers' lists one table for each of the {len(forms)} forms")
    out = []
    for entry in listed:
        if not isinstance(entry, dict):
            raise TableError(f"{where}: {what}: each form_tiers entry is a table with 'tier' and 'assumption'")
        out.append((_text(entry.get("tier"), where, what, "form_tiers.tier", _TIER),
                    _text(entry.get("assumption"), where, what, "form_tiers.assumption", _ASSUMPTION)))
    return tuple(out)


# ---- The readings of S6 (build sprint B18b): tables/readings.toml -----------------------------------------------------

READINGS = TABLES / "readings.toml"
READING_OWNERS = ("body", "event", "system")
READING_SHAPES = ("vector", "quantity", "index")
_READING_FIELDS = ("owner", "member", "shape", "axes", "tier", "source", "since")
_READING_TYPED = ("dimension", "angle")
_READING_TIER = re.compile(r"[0-9]+[a-z]?")


@dataclass(frozen=True)
class Reading:
    """One reading of S6: its owner kind, its member, its shape, and for a typed one its dimension and angle exponent
    (the exponents of DIMENSIONS, as units.toml gives them), whether an axis name follows it, its tier and its source."""

    owner: str
    member: str
    shape: str
    axes: bool
    dimension: tuple | None
    angle: int | None
    tier: str
    source: str
    since: int


@dataclass(frozen=True)
class Readings:
    """The readings of one version, in the file's order."""

    version: int
    rows: tuple

    def members(self, owner: str) -> dict:
        """The member name -> Reading of one owner kind (S6)."""
        return {row.member: row for row in self.rows if row.owner == owner}


def load_readings(version=1, directory=TABLES):
    """The readings of S6 read from readings.toml; TableError on any refused row (the same checks as the units)."""
    table = _read(Path(directory) / "readings.toml", ("reading",))
    rows, seen = [], {}
    for row, where in _rows(table, "reading"):
        reading = _reading(row, where)
        key = (reading.owner, reading.member)
        if key in seen:
            raise TableError(f"{where}: the reading {reading.owner} {reading.member!r} is already listed")
        seen[key] = where
        if reading.since <= version:
            rows.append(reading)
    return Readings(version, tuple(rows))


def _reading(row, where):
    what = f"reading {row.get('member')!r}" if "member" in row else "a reading"
    typed = row.get("shape") in ("vector", "quantity")
    _fields(row, where, what, _READING_FIELDS + (_READING_TYPED if typed else ()), _READING_FIELDS + _READING_TYPED)
    owner = _text(row["owner"], where, what, "owner")
    if owner not in READING_OWNERS:
        raise TableError(f"{where}: {what}: 'owner' is {owner!r}, and the owners are {', '.join(READING_OWNERS)}")
    member = _text(row["member"], where, what, "member")
    shape = _text(row["shape"], where, what, "shape")
    if shape not in READING_SHAPES:
        raise TableError(f"{where}: {what}: 'shape' is {shape!r}, and the shapes are {', '.join(READING_SHAPES)}")
    if not isinstance(row["axes"], bool):
        raise TableError(f"{where}: {what}: 'axes' must be true or false")
    dimension = angle = None
    if typed:
        table = row["dimension"]
        if not isinstance(table, dict):
            raise TableError(f"{where}: {what}: 'dimension' must be a table of exponents")
        for key in table:
            if key not in DIMENSIONS:
                raise TableError(f"{where}: {what}: the dimension {key!r} is none of {', '.join(DIMENSIONS)}")
            _int(table[key], where, what, f"dimension.{key}")
        dimension = tuple(_int(table.get(key, 0), where, what, f"dimension.{key}") for key in DIMENSIONS)
        angle = _int(row["angle"], where, what, "angle")
    tier = _text(row["tier"], where, what, "tier", _READING_TIER)
    source = _text(row["source"], where, what, "source")
    since = _int(row["since"], where, what, "since", minimum=1)
    return Reading(owner, member, shape, row["axes"], dimension, angle, tier, source, since)
