"""Sprints K2 and K3 of docs/project/plans/language_spec.md (sections 12.3 and 12.5): Tier 1's rows of the construct table.

K2, the metric: the file simulation/language_next/tables/constructs/tier01.toml loads with the metric row (its tier 1, its
assumption A1.3, phase 1 as a bend of I3, once), and its form matches its example through signatures.check; its words
are the engine's (physics.analytical.central.METRICS), and each word carries the tier and assumption of its registry
entry (K1 ruling: slots.metric.words); its two calls name Scene.set_metric with the parameter it takes, and are made
only for the words that bend A1.3; the Tier 0 and Tier 1 corpus holds the metric lines the row must match.

K3, the path: the path row (one form, `path <name>`, its block's first property `kind`) and the kind's property row
(six forms, one per kind, owner path). Each kind's quantities are slots of the path row with the kinds that take them;
each form's example (one path per kind in the row's example) matches through the matcher; each call names Scene.add_path
with the parameters it takes, and its engine builder with the parameters it takes; the corpus's 36 path lines match the
row, with their counts per form.

The examples and the corpus are read as in test_language_tier00.py, through the same stand-in for the parser (B10, B11).
"""

import importlib
import inspect
from pathlib import Path

import pytest

from physics.analytical.central import METRICS
from simulation.language_next import signatures, tables
from simulation.language_next.syntax import TokenKind
from simulation.scene import Scene
from tests.test_language_tier00 import _checkable, _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
CORPORA = (
    Path(__file__).resolve().parent / "language" / "corpus" / "tier0",
    Path(__file__).resolve().parent / "language" / "corpus" / "tier1",
)
METRIC_WORDS = {"euclidean": ("1", "A1.3"), "manhattan": ("5", "A5.14"), "chebyshev": ("5", "A5.14")}
METRIC_CORPUS_LINES = 0  # the metric lines of the Tier 0 and Tier 1 programs, counted by the last test of this file


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(1, CONSTRUCTS)


def _program(text):
    """The top-level constructs of an example (its own header is added), each with its property lines as its block."""
    lines = _lines("language 1\n" + text + "\n")
    tops = []
    for depth, tokens in lines[1:]:
        if depth == 0:
            tops.append([tokens, []])
        else:
            tops[-1][1].append(tokens)
    return tuple(_construct(tokens, [_construct(child) for child in children]) for tokens, children in tops)


def test_the_metric_row_is_in_the_tier1_file_with_its_tier_assumption_and_phase(table):
    row = table.top["metric"]
    assert "tier01.toml" in row.where, row.where
    assert row.tier == "1" and row.assumption == "A1.3" and row.since == 1
    assert row.phase == 1, "set_metric is a bend (A0.43), phase 1 of I3"
    assert row.once is True
    assert row.built and row.say and row.example
    assert row.forms == ("metric <metric>",)
    assert row.block == () and row.owner is None
    assert {word for word, r in table.top.items() if "tier01.toml" in r.where} == {"metric", "path"}


def test_the_metric_slot_defaults_to_euclidean_and_lists_the_words_with_their_tiers(table):
    slot = table.top["metric"].slots["metric"]
    assert slot["default"] == "euclidean" and slot["assumption"] == "A1.3" and slot["required"] is False
    assert {word: (w["tier"], w["assumption"]) for word, w in slot["words"].items()} == METRIC_WORDS


def test_the_metric_words_are_the_engine_s_metrics(table):
    words = signatures.word_alternatives(table.top["metric"].slots["metric"]["type"])
    assert {" ".join(alternative) for alternative in words} == set(METRICS)
    assert set(METRIC_WORDS) == set(METRICS)


def test_the_example_matches_its_form_through_the_matcher(table):
    row = table.top["metric"]
    constructs = _program(row.example)
    assert [construct.word.text for construct in constructs] == ["metric"]
    assert signatures.check(constructs[0], table, "example.scene") == []


@pytest.mark.parametrize("text", ["metric", "metric taxicab"])
def test_a_phrase_no_form_derives_is_refused_by_the_matcher(table, text):
    errors = signatures.check(_program(text)[0], table, "example.scene")
    assert [error.code for error in errors] == ["E220"]


def test_each_call_names_set_metric_and_its_parameter(table):
    row = table.top["metric"]
    parameters = [name for name in inspect.signature(Scene.set_metric).parameters if name != "self"]
    assert parameters == ["name"]
    found = []
    for call in row.calls:
        assert call["method"] == "set_metric"
        assert call["args"] == {"name": "metric"}
        assert set(call["if"]) == {"metric"}
        found.append(call["if"]["metric"])
    assert found == ["manhattan", "chebyshev"], "euclidean is the scene's own metric and makes no bend"


def test_the_calls_bend_only_the_words_of_tier_5(table):
    for call in table.top["metric"].calls:
        word = call["if"]["metric"]
        assert METRIC_WORDS[word] == ("5", "A5.14"), word


def _metric_lines():
    for directory in CORPORA:
        for path in sorted(directory.glob("*.scene")):
            for depth, tokens in _lines(path.read_text(encoding="utf-8")):
                if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text == "metric":
                    yield path.name, tokens


def test_every_metric_line_of_the_tier0_and_tier1_corpus_matches_the_row(table):
    matched = 0
    for name, tokens in _metric_lines():
        matched += 1
        assert signatures.check(_construct(tokens), table, name) == [], (name, tokens)
    assert matched == METRIC_CORPUS_LINES, matched


# ---- Sprint K3: the path (A1.20, A1.25, A1.32; section 2.8) ----------------------------------------------------------

PATH_KINDS = ("circle", "constant_acceleration", "cycloid", "sine", "helix", "polygon")
PATH_CORPUS_LINES = 36  # the path lines of the Tier 0 and Tier 1 programs, counted by the tests below
CORPUS_KIND_COUNTS = {"kind circle": 18, "kind constant_acceleration": 2, "kind cycloid": 2, "kind sine": 1,
                      "kind helix": 8, "kind polygon": 5}  # the corpus's kind lines, by the form each matches
REQUIRED = {  # the quantities each kind requires
    "circle": {"centre", "radius", "rate"},
    "constant_acceleration": {"x", "v", "a"},
    "cycloid": {"start", "radius", "rate"},
    "sine": {"start", "speed", "amplitude", "wavenumber"},
    "helix": {"radius", "rate", "climb"},
    "polygon": {"centre", "radius", "period", "kicks"},
}
DEFAULTED = {  # the quantities each kind takes with a default
    "circle": {"phase", "rate_change", "pole"},
    "constant_acceleration": {"pole"},
    "cycloid": {"pole"},
    "sine": {"pole"},
    "helix": {"pole"},
    "polygon": {"phase", "pole"},
}
PATH_QUANTITIES = ("centre", "radius", "phase", "rate", "rate_change", "x", "v", "a", "start", "speed", "amplitude",
                   "wavenumber", "climb", "kicks", "period", "pole")
BUILDERS = {  # the engine's constructor of each kind's Path (physics.kinematics)
    "circle": "physics.kinematics.curvilinear.circle",
    "constant_acceleration": "physics.kinematics.curvilinear.constant_acceleration",
    "cycloid": "physics.kinematics.curvilinear.cycloid",
    "sine": "physics.kinematics.curvilinear.sine",
    "helix": "physics.kinematics.helix.helix",
    "polygon": "physics.kinematics.polygon.polygon_path",
}


def _kind_child(construct):
    if construct.block is None:
        return None
    return next((child for child in construct.block.constructs if child.word.text == "kind"), None)


def _kind_of(construct):
    child = _kind_child(construct)
    if child is None or not child.phrase.items or child.phrase.items[0].word is None:
        return None
    return child.phrase.items[0].word.text


def _quantities(construct):
    if construct.block is None:
        return ()
    return tuple(child.word.text for child in construct.block.constructs if child.word.text != "kind")


def _quantity_gaps(kind, quantities):
    """(the required quantities missing, the quantities the kind does not take) of a path of this kind (I6, S36)."""
    return REQUIRED[kind] - set(quantities), set(quantities) - (REQUIRED[kind] | DEFAULTED[kind])


def _derived_forms(table, child):
    forms = [signatures.parse_form(text) for text in table.properties[("path", "kind")].forms]
    return [form.text for form in forms if signatures.derive(form, child.phrase.items) is not None]


def _corpus_paths():
    for directory in CORPORA:
        for path in sorted(directory.glob("*.scene")):
            tops = []
            for depth, tokens in _lines(path.read_text(encoding="utf-8")):
                if depth == 0:
                    tops.append([tokens, []])
                elif tops:
                    tops[-1][1].append(tokens)
            for tokens, children in tops:
                if tokens[0].kind is TokenKind.NAME and tokens[0].text == "path":
                    yield path.name, _construct(tokens, [_construct(child) for child in children])


def test_the_path_row_and_its_kind_row_load_with_their_tier_assumption_and_phase(table):
    row = table.top["path"]
    assert "tier01.toml" in row.where and row.tier == "1" and row.assumption == "A1.20" and row.since == 1
    assert row.phase == 3, "add_path makes a named path, a declaration (I3)"
    assert row.once is False and row.built and row.say and row.example
    assert row.forms == ("path <name>",)
    assert row.block == ("kind",)
    kind = table.properties[("path", "kind")]
    assert kind.owner == "path" and kind.word == "kind" and "tier01.toml" in kind.where
    assert kind.phase == 3 and kind.once is True and kind.tier == "1" and kind.assumption == "A1.20"
    assert kind.block == () and kind.calls == () and kind.say


def test_the_six_kind_forms_are_one_per_kind_and_each_derives_only_its_own_phrase(table):
    kind = table.properties[("path", "kind")]
    assert kind.forms == tuple(f"kind {word}" for word in PATH_KINDS)
    for word in PATH_KINDS:
        items = _program(f"path P\n  kind {word}")[0].block.constructs[0].phrase.items
        derived = [text for text in kind.forms if signatures.derive(signatures.parse_form(text), items) is not None]
        assert derived == [f"kind {word}"], word


def test_each_kind_is_the_engine_s_path_constructor_and_the_kind_words_carry_their_assumption(table):
    kind = table.properties[("path", "kind")]
    assert {" ".join(alt) for alt in signatures.word_alternatives(kind.slots["kind"]["type"])} == set(PATH_KINDS)
    assert set(BUILDERS) == set(PATH_KINDS)
    for dotted in BUILDERS.values():
        module, _, name = dotted.rpartition(".")
        assert callable(getattr(importlib.import_module(module), name)), dotted
    words = kind.slots["kind"]["words"]
    assert {word: entry["assumption"] for word, entry in words.items()} == {**{w: "A1.20" for w in PATH_KINDS},
                                                                           "polygon": "A1.32"}
    assert {entry["tier"] for entry in words.values()} == {"1"}


def test_each_quantity_is_a_slot_of_the_path_with_the_kinds_that_take_it(table):
    slots = table.top["path"].slots
    assert set(slots) == {"name"} | set(PATH_QUANTITIES)
    assert slots["name"]["type"] == "text" and slots["name"]["required"] is True
    for kind in PATH_KINDS:
        taken = {q for q in PATH_QUANTITIES if kind in slots[q]["kinds"]}
        assert taken == REQUIRED[kind] | DEFAULTED[kind], kind
    for q in PATH_QUANTITIES:
        takers = [kind for kind in PATH_KINDS if q in REQUIRED[kind] | DEFAULTED[kind]]
        assert slots[q]["required"] is all(q in REQUIRED[kind] for kind in takers), q
        assert ("default" in slots[q]) is (not slots[q]["required"]), q
        assert slots[q]["type"].split()[0] in ("vector", "quantity", "count"), q


def test_the_defaults_of_the_optional_quantities_are_the_engine_s(table):
    slots = table.top["path"].slots
    assert (slots["phase"]["default"], slots["phase"]["assumption"]) == ("zero", "A1.9")
    assert (slots["rate_change"]["default"], slots["rate_change"]["assumption"]) == ("zero", "A1.20")
    assert (slots["pole"]["default"], slots["pole"]["assumption"]) == ("origin", "A1.25")
    assert slots["kicks"]["type"] == "count"


@pytest.mark.parametrize("kind", PATH_KINDS)
def test_the_quantities_of_each_kind_are_the_builder_s_parameters(kind):
    """The builder's required parameters are the kind's required quantities, and its other parameters the defaulted
    ones (with the names of the builder: polygon's n is the kicks, speed_along the speed)."""
    names = {"x0": "x", "v0": "v", "a0": "a", "speed_along": "speed", "n": "kicks"}
    module, _, name = BUILDERS[kind].rpartition(".")
    parameters = dict(inspect.signature(getattr(importlib.import_module(module), name)).parameters)
    quantities = {names.get(p, p) for p in parameters}
    assert REQUIRED[kind] <= quantities, kind
    assert quantities <= REQUIRED[kind] | DEFAULTED[kind] | {"pole"}, kind


def test_each_kind_has_one_call_naming_add_path_and_its_engine_builder(table):
    row = table.top["path"]
    assert [call["if"]["kind"] for call in row.calls] == list(PATH_KINDS)
    parameters = [name for name in inspect.signature(Scene.add_path).parameters if name != "self"]
    assert parameters == ["name", "path", "pole", "color"]
    for call in row.calls:
        kind = call["if"]["kind"]
        assert call["method"] == "add_path" and call["build"] == BUILDERS[kind], kind
        assert call["args"] == {"name": "name", "pole": "pole"}
        assert {"name", "path"} <= set(call["args"]) | {"path"}
        assert set(call["args"]) <= set(parameters), kind
        module, _, name = call["build"].rpartition(".")
        builder = dict(inspect.signature(getattr(importlib.import_module(module), name)).parameters)
        build_args = call["build_args"]
        assert set(build_args) <= set(builder), (kind, sorted(set(build_args) - set(builder)))
        required = {p for p, par in builder.items() if par.default is inspect.Parameter.empty}
        assert required <= set(build_args), (kind, sorted(required - set(build_args)))
        assert set(build_args.values()) <= set(row.slots), kind


def test_the_row_example_holds_one_path_per_kind_and_each_path_matches_the_row(table):
    row = table.top["path"]
    constructs = _program(row.example)
    assert [construct.word.text for construct in constructs] == ["path"] * len(PATH_KINDS)
    assert [_kind_of(construct) for construct in constructs] == list(PATH_KINDS)
    for construct in constructs:
        assert signatures.check(_checkable(construct, row), table, "example.scene") == []
        assert _quantity_gaps(_kind_of(construct), _quantities(construct)) == (set(), set())


@pytest.mark.parametrize("kind", PATH_KINDS)
def test_the_example_of_each_form_matches_its_form_through_the_matcher(table, kind):
    row = table.top["path"]
    construct = next(c for c in _program(row.example) if _kind_of(c) == kind)
    assert signatures.check(_checkable(construct, row), table, "example.scene") == []
    assert _derived_forms(table, _kind_child(construct)) == [f"kind {kind}"]


def test_every_path_line_of_the_tier0_and_tier1_corpus_matches_the_row(table):
    row = table.top["path"]
    found = list(_corpus_paths())
    assert len(found) == PATH_CORPUS_LINES, len(found)
    for name, construct in found:
        kind = _kind_of(construct)
        assert kind in PATH_KINDS, (name, kind)
        assert all(q in row.slots for q in _quantities(construct)), name
        assert signatures.check(_checkable(construct, row), table, name) == [], (name, kind)
        assert _quantity_gaps(kind, _quantities(construct)) == (set(), set()), (name, kind)


def test_the_count_of_corpus_path_lines_each_form_matches(table):
    counts = {}
    for name, construct in _corpus_paths():
        derived = _derived_forms(table, _kind_child(construct))
        assert len(derived) == 1, (name, derived)
        counts[derived[0]] = counts.get(derived[0], 0) + 1
    assert counts == CORPUS_KIND_COUNTS
    assert sum(counts.values()) == PATH_CORPUS_LINES


@pytest.mark.parametrize("text", ["path", "path Ball\n  kind wobble", "path Ball\n  kind circle sine"])
def test_a_path_or_kind_no_form_derives_is_refused_by_the_matcher(table, text):
    errors = signatures.check(_program(text)[0], table, "example.scene")
    assert [error.code for error in errors] == ["E220"]


def test_a_circle_with_no_centre_lacks_a_required_quantity():
    assert _quantity_gaps("circle", ["radius", "rate"]) == ({"centre"}, set())
    assert _quantity_gaps("helix", ["radius", "rate", "climb", "centre"]) == (set(), {"centre"})
