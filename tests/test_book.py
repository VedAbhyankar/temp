"""The book, docs/book/: the chapters written in docs/book/src/, built by tools/build_book.py.

The book on disk is what a fresh build makes, so it is never stale, and holds no page
the build no longer makes. The plan (docs/book/src/book.md) holds every source, and the
contents page lists every part and every planned document. Every directive names
something that exists: a figure function, an applet defined in its module's file, a
label for each reference, a preset for each preset link, and each preset link has its
card on the page. Labels are unique and numbers run in order. The pages load nothing
from the network. The Markdown and the mathematics are rendered as docs/book/README.md
says, and the lessons window shows each lesson's figures with their numbers.
"""

import importlib.util
import json
import math
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from simulation import presets

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "docs" / "book"
SOURCES = sorted(p for p in (BOOK / "src").glob("*.md") if p.name != "book.md")
NOTES = sorted((ROOT / "docs" / "notes" / "tier_notes").glob("tier*.md"))
FIGURE = re.compile(r"\{\{svg:([\w.]+)\}\}")
APPLET = re.compile(r"\{\{applet:([\w.]+)\}\}")
PRESET = re.compile(r"\]\(preset:([^)\s]*)\)")


def load(name):
    """A script in tools/, loaded by its path: tools/ is not a package."""
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def build():
    return load("build_book")


@pytest.fixture(scope="module")
def built(build):
    return build.render_all()


@pytest.fixture(scope="module")
def plan(build):
    return build.Plan()


# --- the book on disk ---------------------------------------------------------------------------


def test_the_book_on_disk_is_what_a_fresh_build_makes(built, build, plan):
    # A change to a chapter, a figure, the renderer or the engine without a rebuild
    # (python tools/build_book.py) fails here.
    # the documents, the apparatus's pages, the contents and the two files of numbers
    assert len(built) == len(plan.written()) + len(build.BACK_MATTER) + 3
    for path, page in built.items():
        assert path.exists(), f"build the book: {path.name} is missing"
        assert path.read_text(encoding="utf-8") == page, f"rebuild the book: {path.name} is stale"
    assert build.stale_pages(built) == [], "rebuild the book: it removes pages it no longer makes"


def test_the_plan_holds_every_source_and_the_contents_list_every_part_and_document(
    built, build, plan
):
    assert {entry.source for entry in plan.written()} == set(SOURCES)
    index = built[build.INDEX]
    for part in plan.parts:
        assert f'id="{part.anchor}"' in index, part.name
        for entry in part.entries:
            assert entry.name in index, entry.name
            if entry.source:  # listed under its own title, linked
                assert f'href="{entry.page}"' in index, entry.name
            else:  # listed under its planned title, in preparation
                assert entry.planned.replace("'", "&#x27;") in index, entry.name
    keys = [entry.key for entry in plan.entries()]
    assert len(keys) == len(set(keys))


def test_a_source_the_plan_does_not_hold_stops_the_build(build, tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "book.md").write_text("# T\n\n## Part I. One\n\n- Chapter 1. First\n", encoding="utf-8")
    (src / "01-first.md").write_text("# First\n", encoding="utf-8")
    plan = build.Plan(src / "book.md", src)
    assert [entry.source.name for entry in plan.written()] == ["01-first.md"]
    (src / "02-second.md").write_text("# Second\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no document the plan"):
        build.Plan(src / "book.md", src)


# --- every directive names something that exists ------------------------------------------------


def test_every_figure_and_applet_a_chapter_or_lesson_names_exists(build):
    for source in SOURCES + NOTES:
        text = source.read_text(encoding="utf-8")
        for name in FIGURE.findall(text):
            module, _, function = name.partition(".")
            mod = load("figures_cli/guide_figures") if module == "guide" else load(f"book_figures/{module}")
            assert callable(getattr(mod, function, None)), name
        for name in APPLET.findall(text):
            assert name in build.defined_applets(name.partition(".")[0]), name


def test_every_applet_file_defines_its_own_modules_applets_once(build):
    for path in sorted((BOOK / "applets").glob("*.js")):
        if path.name == "kit.js":
            continue
        assert build.MODULE.fullmatch(path.stem), f"{path.name}: name it chNN, inta, appa or tierN"
        names = build.APPLET_DEFINED.findall(path.read_text(encoding="utf-8"))
        assert names and len(names) == len(set(names)), path.name
        assert all(name.startswith(f"{path.stem}.") for name in names), path.name


def test_every_preset_link_names_a_preset_with_its_card_on_the_page(built, plan):
    for entry in plan.written():
        keys = PRESET.findall(entry.source.read_text(encoding="utf-8"))
        page = built[BOOK / entry.page]
        for key in keys:
            presets.find_preset(key)
            assert f'href="#preset-{key}"' in page and f'id="preset-{key}"' in page, key
            assert f"python -m viz --preset {key}" in page, key


def test_a_reference_or_a_definition_writes_its_word_once():
    # {{ref:eq:…}} writes "equation 7.1" and {{define:…}} writes its term, so the text before
    # them must not: "equation {{num:eq:…}}" and "{{define:term|words}}" are the forms.
    doubled = re.compile(r"[Ee]quations?,? \(?\{\{ref:eq|\*[^*\n]+\*[.,:;]?\{\{define:")
    for source in SOURCES:
        found = doubled.findall(source.read_text(encoding="utf-8"))
        assert not found, f"{source.name}: {found[:3]}"


def test_every_reference_names_a_label_and_every_number_runs_in_order(built, build, plan):
    numbers = json.loads(built[build.NUMBERS])
    keys = {entry.key for entry in plan.entries()}
    for entry in plan.written():
        text = entry.source.read_text(encoding="utf-8")
        labels = re.findall(r"^:::\s*(?:figure|example|problem)\s+([\w-]+)", text, re.M)
        assert len(labels) == len(set(labels)), entry.source.name
        refs = re.findall(
            r"\{\{ref:(fig|eq|sec|ex|prob):(?:([0-9]+|[A-Z][A-Za-z]?)/)?([\w-]+)\}\}", text
        )
        for kind, other, label in refs:
            assert f"{kind}:{label}" in numbers[other or entry.key], (entry.source.name, label)
        for kind, key in re.findall(r"\{\{ref:(ch|part):([\w]+)\}\}", text):
            assert kind == "part" or key in keys, (entry.source.name, key)
        page = built[BOOK / entry.page]
        for pattern in (
            r'<span class="fig-no">Figure [\w]+\.(\d+)</span>',
            r'<span class="eq-no">\([\w]+\.(\d+)\)</span>',
            r'<span class="box-no">Example [\w]+\.(\d+)</span>',
            r'<span class="box-no">Problem [\w]+\.(\d+)</span>',
        ):
            shown = [int(n) for n in re.findall(pattern, page)]
            assert shown == list(range(1, len(shown) + 1)), (entry.source.name, pattern)


def test_numbers_carry_their_documents_name(built, build, plan):
    numbers = json.loads(built[build.NUMBERS])
    for entry in plan.written():
        assert all(n.startswith(f"{entry.key}.") for n in numbers.get(entry.key, {}).values())


# --- local files only --------------------------------------------------------------------------


def test_the_book_loads_nothing_from_the_network(built):
    css = (BOOK / "book.css").read_text(encoding="utf-8")
    assert "@import" not in css and "url(http" not in css
    for path, page in built.items():
        if path.suffix != ".html":
            continue
        for source in re.findall(r'<(?:script|link|img)\b[^>]*(?:src|href)="([^"]+)"', page):
            assert not re.match(r"[a-z]+:", source), (path.name, source)
            assert (path.parent / source).exists(), (path.name, source)


# --- the Markdown and the mathematics ------------------------------------------------------------


class Plain:
    """A chapter that renders blocks plainly, to test the Markdown alone."""

    def __getattr__(self, name):
        return {
            "heading": lambda level, words: f"<h{level}>{words}</h{level}>",
            "paragraph": lambda raw, words: f"<p>{words}</p>",
            "equation": lambda text, label: f"<eq {label}>{text}</eq>",
            "inline": lambda kind, arg: f"[{kind}:{arg}]",
            "link": lambda words, url: f'<a href="{url}">{words}</a>',
            "text": lambda words: words,
            "after": lambda block: "",
            "row_anchor": lambda cells: None,
            "footnote_mark": lambda mark: f"<sup>{mark}</sup>",
            "notes_at_foot": lambda: True,
            "citation": lambda raw: f"<cite {raw}>",
            "margin": lambda body: f"<margin>{len(body)}</margin>",
            "sim": lambda body: f"<sim>{len(body)}</sim>",
            "example": lambda rest, body: f"<example {rest}>{len(body)}</example>",
            "problem": lambda rest, body, shows: f"<problem {rest}>{len(body)}/{len(shows)}</problem>",
        }[name]


def test_the_markdown_renders_what_the_chapters_use():
    markdown = load("book/book_markdown")
    text = (
        "Some *emphasis*, **strength** and `code`, a [link](#here) and 0.5*|a|*dt**2.\n\n"
        "| Id | Statement |\n|---|---|\n| **A0.16** | at most 0.5*|a|*dt**2 a step, ½\\|a\\|dt² |\n\n"
        "1. **One.** First.\n   - *Inner.* Nested.\n2. Two.\n\n"
        "v = dx/dt,  a = dv/dt.\n\n"
        "½ a dt²  {#eq:truncation}\n"
    )
    made = markdown.render(text, Plain())
    assert "<em>emphasis</em>" in made and "<strong>strength</strong>" in made
    assert "<code>code</code>" in made and '<a href="#here">link</a>' in made
    assert "0.5*|a|*dt**2." in made  # asterisks inside a word stay as written
    assert made.count("<td>") == 2 and "at most 0.5*|a|*dt**2 a step, ½|a|" in made and "dt²" in made
    assert re.search(
        r"<ol><li><strong>One\.</strong> First\.<ul><li><em>Inner\.</em> Nested\.</li></ul></li><li>Two\.</li></ol>",
        made,
    )
    assert "<eq None>v = dx/dt,  a = dv/dt.</eq>" in made
    assert "<eq truncation>½ a dt²</eq>" in made


def test_mathematics_in_a_line_is_set_between_dollar_signs():
    markdown = load("book/book_markdown")
    made = markdown.render("Where $|v_b| > r_b$ holds, it costs \\$5 and US$ 3.\n", Plain())
    assert '<math aria-label="|v_b| &gt; r_b">' in made and "<msub><mi>v</mi>" in made
    assert "costs $5 and US$ 3." in made and made.count("<math") == 1


def test_margin_notes_examples_and_problems_are_fenced_blocks():
    markdown = load("book/book_markdown")
    text = (
        "::: margin\nA note.\n:::\n\n"
        "::: example drop When does it land?\n**Strategy.** First.\n\nSecond.\n:::\n\n"
        "::: problem odd derivation\nShow it.\n::: shows\nThe steps.\n\nThe answer.\n:::\n"
    )
    made = markdown.render(text, Plain())
    assert "<margin>1</margin>" in made
    assert "<example drop When does it land?>2</example>" in made
    assert "<problem odd derivation>1/2</problem>" in made


def test_an_in_the_simulation_block_is_a_closed_details_with_its_summary(build):
    markdown = load("book/book_markdown")
    assert "<sim>2</sim>" in markdown.render("::: sim\nA `code` line.\n\n- a list\n:::\n", Plain())
    document = build.Document("4", {}, apparatus=build.Apparatus())
    made = markdown.render(
        "A paragraph.\n\n::: sim\nThe module `quantity`, A0.7 and {{index:range}} for $a + b$.\n\n"
        "- one\n- two\n:::\n\nAfter.\n",
        document,
    )
    assert re.search(
        r'<details class="sim"><summary>In the simulation</summary><p>The module <code>quantity</code>.*'
        r"</ul></details>",
        made,
        re.S,
    )
    assert "<details class=\"sim\" open" not in made and 'class="ixm"' in made
    assert document.places[0][:2] == ("index", "range")  # an index mark inside is gathered
    # what the build gathers from the main text it does not gather from a block
    for text, said in (
        ("::: sim\n## A heading\n:::\n", "enter the contents"),
        ("::: sim\nA {{define:range}} here.\n:::\n", "defined in the main text"),
    ):
        with pytest.raises(ValueError, match=said):
            markdown.render(text, build.Document("4", {}, apparatus=build.Apparatus()))
    assert document.headings == [] and not any(p[0] == "define" for p in document.places)


def test_fences_do_not_nest_and_a_sim_block_inside_one_stops_the_build(build):
    markdown = load("book/book_markdown")
    for text in (
        "::: margin\nA note.\n::: sim\nHow.\n:::\n:::\n",
        "::: example a Title\nWork.\n::: sim\nHow.\n:::\n:::\n",
        "::: sim\nHow.\n::: sim\nAgain.\n:::\n:::\n",
        "::: sim\nHow.\n::: margin\nA note.\n:::\n:::\n",
    ):
        with pytest.raises(ValueError, match="fences do not nest"):
            markdown.render(text, Plain())
    with pytest.raises(ValueError, match="takes no words"):
        markdown.render("::: sim Some title\nHow.\n:::\n", Plain())


def test_an_in_the_simulation_block_is_styled_and_opens_for_print():
    css = (BOOK / "book.css").read_text(encoding="utf-8")
    assert "details.sim" in css
    print_rules = css[css.index("@media print") :]
    assert "details.sim::details-content" in print_rules and "content-visibility: visible" in css


def test_a_page_with_a_sim_block_carries_the_script_that_opens_it_and_others_none(built, build):
    sample = built[build.BOOK / "appendix-a-the-engines-arithmetic.html"]
    assert '<details class="sim"><summary>In the simulation</summary>' in sample
    assert "beforeprint" in sample and "details.sim" in sample
    for path, page in built.items():
        if path.suffix == ".html" and 'class="sim"' not in page:
            assert "beforeprint" not in page, path.name


# --- the project's narration stays out of a reworked document's main text ---------------------------

PROJECT_NAMED = re.compile(
    r"\bthe\s+(?:engine|tier|code)s?\b|\bthe\s+simulation[\u2019']s\s+code\b", re.I
)  # \s+: a paragraph's lines are joined by line breaks
CODE_SPAN = re.compile(r"(`+).+?\1", re.S)
QUOTED = re.compile(r"\u201c[^\u201d]*\u201d|\"[^\"\n]*\"")  # a quotation inside a paragraph


def reworked_documents():
    """The sources of docs/book/src/ named in docs/book/reworked.txt (docs/book/REWORK.md)."""
    lines = (BOOK / "reworked.txt").read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]


def main_text(parsed):
    """The strings of the main text in parsed blocks: paragraphs, headings, list items, table
    cells, the bodies of examples, problems and margin notes, figure captions and written
    notes; not what is inside a sim block, code, a session, a directive line or a quotation."""
    for block in parsed:
        kind = block[0]
        if kind == "paragraph":
            yield block[1]
        elif kind == "heading":
            yield block[2]
        elif kind == "list":
            for item in block[3]:
                yield from main_text(item)
        elif kind == "table":
            yield from block[1]
            for row in block[2]:
                yield from row
        elif kind in ("example", "margin"):
            yield from main_text(block[2])
        elif kind == "problem":
            yield from main_text(block[2])
            yield from main_text(block[3])
        elif kind == "figure":
            yield from (
                line for line in block[2] if not re.match(r"\s*\{\{[a-z]+:[^{}]+\}\}\s*$", line)
            )
        elif kind == "footnote":
            yield block[2]
        # sim, code, session, directive, quote and rule blocks are left out


def project_named(text):
    """The words of the main text that name the project, one string per offending paragraph."""
    markdown = load("book/book_markdown")
    found = []
    for words in main_text(markdown.blocks(text.splitlines())):
        match = PROJECT_NAMED.search(QUOTED.sub("", CODE_SPAN.sub("", words)))
        if match:
            found.append(f"{match.group(0)!r} in: {words[:90]}")
    return found


def test_the_check_reads_the_main_text_and_leaves_sim_blocks_code_and_quotations():
    text = (
        "## The engine's heading\n\n"
        "Plain physics, a `the engine` code span and the engineer.\n\n"
        "> The Engine of 1948 in a quotation.\n\n"
        "```\nthe code of the tier\n```\n\n"
        "::: sim\nThe engine, the tier and the code, and the simulation's code.\n:::\n\n"
        "- A list names The Tiers.\n\n"
        "::: margin\nSee the code.\n:::\n\n"
        "A line says THE SIMULATION\u2019S CODE.\n\n"
        "Babbage wrote \u201cthe engine\u201d and \"the code\" in quotation marks, then the\nengine.\n\n"
        "[^n]: A note on the tier.\n"
    )
    assert [said.split(" in: ")[0] for said in project_named(text)] == [
        "'The engine'", "'The Tiers'", "'the code'", "'THE SIMULATION’S CODE'", "'the\\nengine'",
        "'the tier'",
    ]  # fmt: skip
    assert project_named("The ball falls.\n\n::: sim\nThe engine's tier.\n:::\n") == []


@pytest.mark.parametrize("name", reworked_documents())
def test_a_reworked_document_names_the_project_only_in_simulation_blocks(name):
    source = BOOK / "src" / f"{name}.md"
    assert source.exists(), f"docs/book/reworked.txt names {name}, which is no source"
    assert project_named(source.read_text(encoding="utf-8")) == []


def test_a_chapter_numbers_its_sections_examples_and_problems(build):
    markdown = load("book/book_markdown")
    document = build.Document("4", {}, drawn=False)
    text = (
        "# Force and mass\n\n## The first law {#sec:first}\n\n### A detail\n\n## Mass\n\n"
        "::: example push A push\nWork.\n:::\n\n"
        "::: problem cart estimate\nGuess.\n:::\n\n## Problems\n\n## Further reading\n"
    )
    made = markdown.render(text, document)
    assert document.title == "Force and mass"
    assert document.labels == {"sec:first": "4.1", "ex:push": "4.1", "prob:cart": "4.1"}
    assert [(level, number) for level, _, number, _ in document.headings] == [
        (2, "4.1"), (3, ""), (2, "4.2"), (2, ""), (2, "")
    ]  # fmt: skip
    assert 'id="sec-first"' in made and "Example 4.1" in made and "Problem 4.1" in made
    with pytest.raises(ValueError, match="KIND one of"):
        markdown.render(
            "::: problem cart hard\nGuess.\n:::\n", build.Document("4", {}, drawn=False)
        )


def test_the_mathematics_lays_out_fractions_roots_scripts_and_units():
    math = load("book/book_math")
    assert (
        "<mfrac><mrow><mi>d</mi><mi>x</mi></mrow><mrow><mi>d</mi><mi>t</mi></mrow></mfrac>"
        in math.mathml("v = dx/dt")
    )
    root = math.mathml("t = √(2D/g)")
    assert (
        "<msqrt><mfrac>" in root and "<mo>(</mo>" not in root
    )  # the parentheses the root holds are dropped
    half = math.mathml("x(t) = x₀ + v₀t + ½at²")
    assert (
        "<mi>a</mi><msup><mi>t</mi><mrow><mn>2</mn></mrow></msup>" in half
    )  # the power sets on t alone
    assert (
        '<mi mathvariant="normal">m</mi><mo lspace="0" rspace="0">/</mo><msup><mi mathvariant="normal">s</mi>'
        in math.mathml("a = 9.8 m/s²")
    )
    loose = math.mathml("R = v² sin 2θ / g")
    assert re.search(
        r"<mfrac><mrow><msup><mi>v</mi>.*<mi>sin</mi>.*</mrow><mrow><mi>g</mi></mrow></mfrac>",
        loose,
    )
    assert "<munderover><mo>∑</mo>" in math.mathml("S = Σ_{k=0}^{n−1} r^k")
    sign = '<mo form="prefix" lspace="0" rspace="0">−</mo>'
    assert math.mathml("|x| = −x").count(sign) == 1  # a minus after = is a sign
    assert math.mathml("f(−x) = x − y").count(sign) == 1  # after (: a sign; between x and y: an operation
    gap = math.BAR_GAP
    assert f"<mo>|</mo>{gap}<msub><mi>E</mi>" in math.mathml("|E_k| ≤ 1")  # the bar kept off the italic E
    assert gap not in math.mathml("|x| ≤ 1")
    assert (
        math.display_equation("At 20 m/s and 45° under 9.8 m/s²: T = 2.886 s, R = 40.816 m.")
        is None
    )
    assert math.display_equation("v′ = v − u,  a′ = a.") == ("v′ = v − u,  a′ = a.", None)


# --- the lessons, numbered for the lessons window ------------------------------------------------


def test_the_lessons_window_shows_each_figure_with_its_number(built, build):
    pytest.importorskip("PySide6")
    from viz.lessons import readable

    numbers = json.loads(built[build.LESSON_NUMBERS])
    text = (ROOT / "docs" / "notes" / "tier_notes" / "tier0.md").read_text(encoding="utf-8")
    shown = readable(text, 0)
    assert "{{" not in shown and ":::" not in shown and "{#eq:" not in shown
    figures = [
        (label, number) for label, number in numbers["0"].items() if label.startswith("fig:")
    ]
    assert figures
    for label, number in figures:
        assert f"*Figure {number}* (" in shown
    assert "tools/book_figures/tier0.py" in shown and "docs/book/applets/tier0.js" in shown


# --- the ports of later tiers' arithmetic, bit for bit ------------------------------------------

HARNESS = ROOT / "tests" / "book_port_harness.js"
DENO = shutil.which("deno") or next(
    (path for path in ("/opt/homebrew/bin/deno", "/usr/local/bin/deno") if Path(path).exists()),
    None,
)
UNITS = [(1, 0, 0), (1, -1, 0), (1, -2, 0), (0, 0, 0), (1, -1, 1), (1, -2, 1)]


def spec(value, dimension=(1, 0, 0), radius=0.0):
    return {"v": value, "r": radius, "d": list(dimension)}


def drawn(rng, dimension, size=50.0, ranged=0.4):
    value = rng.uniform(-size, size)
    radius = abs(value) * 10.0 ** rng.uniform(-16, -3) if rng.random() < ranged else 0.0
    return spec(value, dimension, radius)


def arrow_spec(rng, axes, dimension, size=50.0):
    return [drawn(rng, dimension, size) for _ in range(axes)]


def vector_cases(rng):
    cases = []
    ops = ("add", "sub", "neg", "scale", "rscale", "dot", "magnitude", "sizes", "widened",
           "agrees", "text")  # fmt: skip
    for _ in range(300):
        axes, unit = rng.choice([2, 3]), rng.choice(UNITS)
        a, b = arrow_spec(rng, axes, unit), arrow_spec(rng, axes, unit)
        op = rng.choice(ops)
        case = {"kind": "vector", "op": op, "a": a, "b": b}
        if op in ("scale", "rscale"):
            case["s"] = rng.uniform(-3, 3) if rng.random() < 0.5 else drawn(rng, (0, 1, 0), 5)
        if op == "widened":
            case["b"] = [spec(abs(c["v"]) * 1e-3, unit) for c in b]
        if op == "agrees" and rng.random() < 0.5:
            case["b"] = [dict(c, r=c["r"] + 1e-9) for c in a]
        if op == "magnitude" and rng.random() < 0.3:
            case["a"] = [spec(0.0, unit, 1e-6) for _ in range(axes)]  # a range across zero
        cases.append(case)
    for _ in range(80):
        a, b = arrow_spec(rng, 2, rng.choice(UNITS)), arrow_spec(rng, 2, rng.choice(UNITS))
        cases.append({"kind": "vector", "op": "cross", "a": a, "b": b})
    two, three = arrow_spec(rng, 2, (1, 0, 0)), arrow_spec(rng, 3, (1, 0, 0))
    seconds = arrow_spec(rng, 2, (0, 1, 0))
    cases += [
        {"kind": "vector", "op": "add", "a": two, "b": three},  # AxisCountError (A1.2)
        {"kind": "vector", "op": "add", "a": two, "b": seconds},  # DimensionError (A1.4)
        {"kind": "vector", "op": "times_vector", "a": two, "b": two},  # TypeError (A1.6)
        {"kind": "vector", "op": "cross", "a": three, "b": three},  # a vector (Tier 11a)
        {"kind": "vector", "op": "dot", "a": two, "b": three},
    ]
    return cases


def motion_cases(rng):
    cases = []
    for _ in range(40):
        axes = rng.choice([2, 3])
        start = {
            "x0": arrow_spec(rng, axes, (1, 0, 0)),
            "v0": arrow_spec(rng, axes, (1, -1, 0), 30),
            "a": arrow_spec(rng, axes, (1, -2, 0), 10),
        }
        dt = spec(rng.choice([0.1, 0.01, 0.001, 0.05]), (0, 1, 0))
        cases.append({"kind": "steps", **start, "dt": dt, "n": rng.randint(1, 200)})
        t = drawn(rng, (0, 1, 0), 10)
        t["v"] = abs(t["v"])
        axis, value = rng.randrange(axes), drawn(rng, (1, 0, 0))
        cases.append({"kind": "calculator", **start, "t": t, "axis": axis, "value": value})
    refused = {"x0": arrow_spec(rng, 2, (1, 0, 0)), "v0": arrow_spec(rng, 2, (1, -1, 0)),
               "a": arrow_spec(rng, 2, (1, -2, 0))}  # fmt: skip
    cases.append({"kind": "steps", **refused, "dt": spec(-0.1, (0, 1, 0)), "n": 1})
    return cases


def angle_cases(rng):
    cases = [{"kind": "angle", "a": drawn(rng, (0, 0, 0), 7.5)} for _ in range(120)]
    cases.append({"kind": "angle", "a": spec(8.5, (0, 0, 0))})  # beyond 8 rad (A1.9)
    for _ in range(40):
        cases.append({"kind": "degrees", "a": drawn(rng, (0, 0, 0), 360)})
        speed = drawn(rng, (1, -1, 0), 40)
        cases.append({"kind": "polar", "l": speed, "a": drawn(rng, (0, 0, 0), 3)})
        cases.append({"kind": "spherical", "l": speed, "e": drawn(rng, (0, 0, 0), 1.5),
                      "az": drawn(rng, (0, 0, 0), 3)})  # fmt: skip
        cases.append({"kind": "turned", "r": arrow_spec(rng, 2, (1, 0, 0), 1),
                      "a": drawn(rng, (0, 0, 0), 20)})  # fmt: skip
    return cases


def moving_body(rng):
    return {"m": spec(rng.uniform(0.2, 5), (0, 0, 1)), "i": spec(rng.uniform(0.01, 0.5), (2, 0, 1))}


def contact_cases(rng):
    cases = []
    for _ in range(40):
        width, height = spec(rng.uniform(0.05, 1.0)), spec(rng.uniform(0.05, 1.0))
        mass = spec(rng.uniform(0.1, 10), (0, 0, 1))
        cases.append({"kind": "inertia", "w": width, "h": height, "m": mass})
        q = drawn(rng, (1, 0, 0), 2)
        if rng.random() < 0.3:
            q["r"] = abs(q["v"]) * 2  # a range across zero
        cases.append({"kind": "square", "a": q})
        u = drawn(rng, (1, -1, 0), 5)
        if rng.random() < 0.2:
            u["r"] = abs(u["v"]) * 2
        cases.append({"kind": "push", "a": u})
        e = spec(rng.choice([0.0, 0.5, 1.0, rng.random()]), (0, 0, 0))
        cases.append(
            {"kind": "impulse", "u": u, "k": spec(rng.uniform(0.1, 5), (0, 0, -1)), "e": e}
        )
    cases.append({"kind": "impulse", "u": spec(-2.0, (1, -1, 0)), "k": spec(1.0, (0, 0, -1)),
                  "e": spec(1.2, (0, 0, 0))})  # e above 1 (A7.6)  # fmt: skip
    for index in range(60):
        theta = rng.uniform(-3, 3)
        static = rng.random() < 0.5
        # the reaction λ (A4.3) runs over 0, 1 and 2, the ends of its range included; a static
        # body takes 1, as the engine's _points gives it
        reaction = 1.0 if static else (0.0, 0.5, 1.0, 1.5, 2.0)[index % 5]
        case = {
            "kind": "contact", "reaction": reaction,
            "e": spec(rng.choice([0.0, 0.5, 1.0]), (0, 0, 0)),
            "n": [spec(math.cos(theta), (0, 0, 0)), spec(math.sin(theta), (0, 0, 0))],
            "a": None if static else moving_body(rng), "b": moving_body(rng),
            "disc": rng.random() < 0.2,
            "ra": arrow_spec(rng, 2, (1, 0, 0), 0.3), "rb": arrow_spec(rng, 2, (1, 0, 0), 0.3),
            "vb": arrow_spec(rng, 2, (1, -1, 0), 3), "wb": drawn(rng, (0, -1, 0), 10),
        }  # fmt: skip
        if not static:
            case["va"], case["wa"] = arrow_spec(rng, 2, (1, -1, 0), 3), drawn(rng, (0, -1, 0), 10)
        cases.append(case)
    return cases


def charge_cases(rng):
    # Tier 11a: atan with its range, Boris's closed-form errors, and Boris steps in a plane
    cases = [{"kind": "atan", "a": drawn(rng, (0, 0, 0), rng.choice([0.3, 1.0, 5.0, 300.0]))}
             for _ in range(80)]  # fmt: skip
    cases.append({"kind": "atan", "a": spec(1.0, (1, 0, 0))})  # a tangent is a number (A11.10)
    for w in (0.001, 0.01, 0.1, 0.3, 0.8, 1.0, 2.0, 2.5):
        cases.append({"kind": "boris_errors", "w": spec(w, (0, 0, 0))})
    for _ in range(30):
        cases.append({
            "kind": "boris",
            "q": rng.choice([1.602176634e-19, -1.602176634e-19, rng.uniform(-1e-6, 1e-6)]),
            "m": rng.choice([1.67262192595e-27, 9.1093837139e-31, rng.uniform(1e-3, 1.0)]),
            "dt": spec(10.0 ** rng.uniform(-11, -2), (0, 1, 0)),
            "E": [rng.uniform(-1e3, 1e3), rng.uniform(-1e3, 1e3)], "B": rng.uniform(-2.0, 2.0),
            "x": arrow_spec(rng, 2, (1, 0, 0), 0.1), "v": arrow_spec(rng, 2, (1, -1, 0), 1e6),
            "n": rng.randint(1, 60),
        })  # fmt: skip
    return cases


def field_cases(rng):
    # Tier 11c: the retarded time, Lienard and Wiechert's field, Heaviside's and Coulomb's
    c = 299792458.0

    def place(size):
        return [rng.uniform(-size, size) for _ in range(3)]

    def velocity(top):
        u = [rng.gauss(0.0, 1.0) for _ in range(3)]
        size = math.sqrt(sum(x * x for x in u))
        speed = rng.uniform(0.0, top) * c
        return [speed * x / size for x in u]

    cases = []
    for _ in range(70):
        kind = rng.choice(["rest", "uniform", "stopping", "starting"])
        moving = {"kind": kind, "place": place(1.0), "v": velocity(0.95),
                  "duration": rng.uniform(1e-10, 3e-9), "t0": rng.uniform(-1e-9, 1e-9)}  # fmt: skip
        cases.append({"kind": "lienard_wiechert", "q": rng.uniform(-1e-6, 1e-6), "path": moving,
                      "x": place(3.0), "t": rng.uniform(-2e-9, 8e-9)})  # fmt: skip
    for beta in (0.5, 0.9):  # the stopping charge of Chapter 19, across its kink
        for t in (2e-9, 3.5e-9, 4e-9, 5e-9):
            stop = {"kind": "stopping", "place": [0.0, 0.0, 0.0], "v": [beta * c, 0.0, 0.0],
                    "duration": 1e-9}  # fmt: skip
            cases.append({"kind": "lienard_wiechert", "q": 1e-9, "path": stop, "x": [0.0, 1.0, 0.0],
                          "t": t})  # fmt: skip
    light = {"kind": "uniform", "place": [0.0, 0.0, 0.0], "v": [c, 0.0, 0.0], "t0": 0.0}
    cases.append({"kind": "lienard_wiechert", "q": 1e-9, "path": light, "x": [1.0, 1.0, 0.0], "t": 1e-9})
    for _ in range(30):
        cases.append({"kind": "heaviside", "q": rng.uniform(-1e-6, 1e-6), "present": place(1.0),
                      "v": velocity(0.95), "x": place(3.0)})  # fmt: skip
        cases.append({"kind": "coulomb", "q": rng.uniform(-1e-6, 1e-6), "present": place(1.0),
                      "x": place(3.0)})  # fmt: skip
    for _ in range(30):
        cases.append({"kind": "fsum", "values": [rng.uniform(-1, 1) * 10.0 ** rng.randint(-20, 20)
                                                 for _ in range(rng.randint(1, 6))]})  # fmt: skip
    return cases


def spec_ends(q, dimension):
    """A quantity as the port receives it, with its exact ends: value, lower and upper (the port's
    Quantity.fromEnds), so no rounding of a radius changes them."""
    return {"v": q.value, "r": q.radius, "d": list(dimension), "lo": q.lower, "hi": q.upper}


def charge_inputs(case):
    """The engine's charge, mass, E and B of a Boris case, and its k = (q/m)(dt/2) and t = k B,
    as the port receives them: k as a time, E as an acceleration (docs/book/port/tier11a.js)."""
    from mathematics.core.quantity import Quantity
    from mathematics.geometry.vector import Vector
    from physics.electromagnetism.charge.units import COULOMB, TESLA, VOLT_PER_METRE

    charge, mass = Quantity(case["q"], COULOMB), port_quantity(spec(case["m"], (0, 0, 1)))
    electric = Vector(*(Quantity(e, VOLT_PER_METRE) for e in case["E"]))
    magnetic = Quantity(case["B"], TESLA)
    k = charge / mass * (0.5 * port_quantity(case["dt"]))
    t = k * magnetic
    # k and t carry their exact ends: a value and radius alone would round the lopsided ends the
    # engine's products have, and the port would then compute from a different quantity.
    case = dict(case, k=spec_ends(k, (0, 1, 0)), t=spec_ends(t, (0, 0, 0)))
    case["e"] = [spec(e.value, (1, -2, 0), e.radius) for e in electric]
    return case, charge, mass, electric, magnetic


def book_port_cases():
    rng = random.Random(20261006)
    cases = vector_cases(rng) + motion_cases(rng) + angle_cases(rng) + contact_cases(rng)
    cases += [charge_inputs(c)[0] if c["kind"] == "boris" else c for c in charge_cases(rng)]
    return cases + field_cases(rng) + count_cases(rng) + mean_cases(rng)


def mean_cases(rng):
    """Tier 9's arithmetic-geometric mean, K(k) and a pendulum's period ratio (port/tier9.js)."""
    one = (0, 0, 0)
    cases = []
    for _ in range(40):
        a, b = spec(rng.uniform(0.01, 3.0)), spec(rng.uniform(0.01, 3.0))
        if rng.random() < 0.3:
            b["r"] = b["v"] * 1e-6
        cases.append({"kind": "agm", "a": a, "b": b})
        cases.append({"kind": "elliptic_k", "k": spec(rng.uniform(0.0, 0.999), one)})
        cases.append({"kind": "pendulum_ratio", "a": spec(rng.uniform(-3.1, 3.1), one)})
    cases.append({"kind": "agm", "a": spec(1.0), "b": spec(-1.0)})  # refused (A9.23)
    for degrees in (2, 30, 80, 700):  # the chapter's table, its preset, and one past a turn
        cases.append({"kind": "pendulum_ratio", "a": spec(degrees * 0.017453292519943295, one)})
    return cases


def port_quantity(s):
    from mathematics.core.quantity import Dimension, Quantity

    length, time, mass = s["d"]
    return Quantity(s["v"], Dimension(length, time, mass=mass), s["r"])


def port_vector(specs):
    from mathematics.geometry.vector import Vector

    return Vector(*(port_quantity(s) for s in specs))


def port_figure(q):
    return [q.value.hex(), q.radius.hex(), str(q.dimension)]


def port_arrow(v):
    return [port_figure(c) for c in v]


def engine_vector_answer(case):
    from mathematics.geometry.vector import agrees

    a = port_vector(case["a"])
    b = port_vector(case["b"]) if case.get("b") else None
    scale = case.get("s")
    scale = port_quantity(scale) if isinstance(scale, dict) else scale
    answers = {
        "add": lambda: port_arrow(a + b),
        "sub": lambda: port_arrow(a - b),
        "neg": lambda: port_arrow(-a),
        "scale": lambda: port_arrow(a * scale),
        "rscale": lambda: port_arrow(scale * a),
        "dot": lambda: port_figure(a.dot(b)),
        "cross": lambda: (port_arrow if a.axes == 3 else port_figure)(a.cross(b)),
        "magnitude": lambda: port_figure(a.magnitude()),
        "sizes": lambda: port_arrow(a.axis_sizes()),
        "widened": lambda: port_arrow(a.widened_by(b)),
        "agrees": lambda: agrees(a, b),
        "text": lambda: [str(a), repr(a)],
        "times_vector": lambda: port_arrow(a * b),
    }
    return answers[case["op"]]()


def engine_motion_answer(case):
    from physics.kinematics import vector_closed_form as closed_form
    from physics.kinematics.vector_particle import Particle

    x0, v0, a = port_vector(case["x0"]), port_vector(case["v0"]), port_vector(case["a"])
    if case["kind"] == "steps":
        p = Particle(x0, v0, a)
        dt = port_quantity(case["dt"])
        for _ in range(case["n"]):
            p.step(dt)
        return [port_arrow(p.x), port_arrow(p.v)]
    t = port_quantity(case["t"])
    found = closed_form.times_at(x0, v0, a, case["axis"], port_quantity(case["value"]))
    later = closed_form.velocity_at(v0, a, t)
    return {
        "x": port_arrow(closed_form.position_at(x0, v0, a, t)),
        "v": port_arrow(later),
        "times": [port_figure(q) for q in found],
        "relative": port_arrow(closed_form.relative_velocity(v0, later)),
    }


def engine_angle_answer(case):
    from mathematics.special import angles
    from physics.rotation import body as rigid

    q = {name: port_quantity(case[name]) for name in ("a", "l", "e", "az") if name in case}
    if case["kind"] == "angle":
        return {"sin": port_figure(angles.sin(q["a"])), "cos": port_figure(angles.cos(q["a"]))}
    if case["kind"] == "degrees":
        return port_figure(angles.degrees(q["a"]))
    if case["kind"] == "polar":
        return port_arrow(angles.polar(q["l"], q["a"]))
    if case["kind"] == "spherical":
        return port_arrow(angles.spherical(q["l"], q["e"], q["az"]))
    return port_arrow(rigid.turned(port_vector(case["r"]), q["a"]))


def engine_contact_answer(case):
    from mathematics.geometry.vector import Vector
    from physics.energy import energy
    from physics.rotation import shapes
    from physics.collision import impulse, solver
    from physics.collision.static import StaticBody

    def made(s, shape):
        return SimpleNamespace(
            mass=port_quantity(s["m"]), inertia=port_quantity(s["i"]), shape=shape
        )

    box = shapes.Box(port_quantity(spec(0.4)), port_quantity(spec(0.2)))
    disc = shapes.Disc(port_quantity(spec(0.1)))
    b = made(case["b"], disc if case["disc"] else box)
    if case["a"] is None:
        floor = shapes.Box(port_quantity(spec(4.0)), port_quantity(spec(1.0)))
        a = StaticBody(Vector(port_quantity(spec(0.0)), port_quantity(spec(-0.5))), floor)
    else:
        a = made(case["a"], box)
    normal = port_vector(case["n"])
    rn_a = port_vector(case["ra"]).cross(normal)
    rn_b = impulse.lever_arm(b, port_vector(case["rb"]), normal)
    # since 9071f2d the engine's _points gives each contact its reaction λ (A4.3), 1 for a static
    # body; the case carries it, and apply_impulse and inverse_effective_mass read it
    reaction = case["reaction"]
    point = SimpleNamespace(a="a", b="b", normal=normal, rn_a=rn_a, rn_b=rn_b, reaction=reaction)
    k = impulse.inverse_effective_mass(a, b, rn_a, rn_b, reaction)
    state = {"b": [port_vector(case["vb"]), port_quantity(case["wb"]), impulse.inverse_mass(b),
                   impulse.inverse_inertia(b)]}  # fmt: skip
    if case["a"] is not None:
        state["a"] = [port_vector(case["va"]), port_quantity(case["wa"]), impulse.inverse_mass(a),
                      impulse.inverse_inertia(a)]  # fmt: skip
    before = solver.closing_speed(state, point)
    j = impulse.impulse(before, k, port_quantity(case["e"]))
    solver.apply_impulse(state, point, j)
    out = {
        "k": port_figure(k),
        "rn": [port_figure(rn_a), port_figure(rn_b)],
        "before": port_figure(before),
        "j": port_figure(j),
        "after": port_figure(solver.closing_speed(state, point)),
        "vb": port_arrow(state["b"][0]),
        "wb": port_figure(state["b"][1]),
    }
    if "a" in state:
        out["va"], out["wa"] = port_arrow(state["a"][0]), port_figure(state["a"][1])
    out["kinetic"] = port_figure(energy.kinetic(b.mass, state["b"][0]))
    return out


def engine_charge_answer(case):
    from mathematics.special import elementary as functions
    from physics.electromagnetism.charge import lorentz

    if case["kind"] == "atan":
        return port_figure(functions.atan(port_quantity(case["a"])))
    if case["kind"] == "boris_errors":
        w = port_quantity(case["w"])
        return [port_figure(lorentz.boris_phase_error(w)), port_figure(lorentz.boris_radius_factor(w))]
    _, charge, mass, electric, magnetic = charge_inputs(case)
    x, v, dt = port_vector(case["x"]), port_vector(case["v"]), port_quantity(case["dt"])
    for _ in range(case["n"]):
        x, v = lorentz.boris_step(x, v, charge, mass, lambda at: electric, lambda at: magnetic, dt)
    return [port_arrow(x), port_arrow(v)]


def engine_field_answer(case):
    from physics.electromagnetism.fields_that_move import retarded

    if case["kind"] == "fsum":
        return math.fsum(case["values"]).hex()
    if case["kind"] == "heaviside":
        found = retarded.heaviside_field(case["q"], case["present"], case["v"], case["x"])
        return [port_figure(e) for e in found]
    if case["kind"] == "coulomb":
        return [port_figure(e) for e in retarded.coulomb_field(case["q"], case["present"], case["x"])]
    p = case["path"]
    kinds = {"rest": lambda: retarded.Rest(p["place"]),
             "uniform": lambda: retarded.Uniform(p["place"], p["v"], p["t0"]),
             "stopping": lambda: retarded.Stopping(p["place"], p["v"], p["duration"]),
             "starting": lambda: retarded.Starting(p["place"], p["v"], p["duration"])}  # fmt: skip
    path = kinds[p["kind"]]()
    E, B = retarded.lienard_wiechert(case["q"], path, case["x"], case["t"])
    tr = retarded.retarded_time(path, case["x"], case["t"])
    return [[port_figure(e) for e in E], [port_figure(b) for b in B], port_figure(tr)]


def count_cases(rng):
    # Tier 12: logarithms of whole counts, Einstein's solids, hops, urns, Kac's ring, and
    # Einstein's relation read backwards
    cases = [{"kind": "log_whole", "n": str(n)} for n in (1, 2, 3, 7, 462, 2**53 - 1, 2**53,
                                                          2**53 + 1, 10**30 + 7)]  # fmt: skip
    cases += [{"kind": "log_whole", "n": str(rng.getrandbits(rng.randint(2, 900)) + 1)}
              for _ in range(40)]  # fmt: skip
    cases.append({"kind": "log_whole", "n": "0"})  # a count starts at 1
    for _ in range(20):
        cases.append({"kind": "multiplicity", "oscillators": rng.randint(1, 400),
                      "quanta": rng.randint(0, 300)})  # fmt: skip
    cases.append({"kind": "multiplicity", "oscillators": 0, "quanta": 3})  # refused (A12.77)
    cases.append({"kind": "pair_table", "first": 3, "second": 3, "quanta": 6})
    cases.append({"kind": "pair_table", "first": 300, "second": 200, "quanta": 100})
    for _ in range(6):
        n = rng.randint(1, 300)
        cases.append({"kind": "hops", "first": rng.randint(1, 30), "second": rng.randint(1, 30),
                      "qa": rng.randint(0, 40), "qb": rng.randint(0, 40), "n": n,
                      "uniforms": [rng.random() for _ in range(2 * n)]})  # fmt: skip
        count = rng.randint(2, 60)
        cases.append({"kind": "urns", "count": count, "in_first": rng.randint(0, count), "n": n,
                      "uniforms": [rng.random() for _ in range(n)]})  # fmt: skip
    for _ in range(6):
        sites = rng.randint(2, 200)
        cases.append({"kind": "kac", "colours": [rng.randint(0, 1) for _ in range(sites)],
                      "marked": [rng.random() < 0.1 for _ in range(sites)],
                      "n": rng.randint(1, 3 * sites), "reverse_at": rng.randint(0, sites)})  # fmt: skip
    for _ in range(20):
        cases.append({"kind": "brownian", "eta": rng.uniform(5e-4, 2e-2),
                      "a": rng.uniform(1e-7, 6e-6), "T": rng.uniform(273, 320),
                      "k": 1.380649e-23, "R": 8.31446261815324, "axes": rng.choice([1, 2, 3]),
                      "t": rng.choice([30.0, 60.0, 0.5]), "x2": rng.uniform(1e-12, 1e-10)})  # fmt: skip
    cases.append({"kind": "brownian", "eta": 1e-3, "a": 0.0, "T": 293.0, "k": 1.380649e-23,
                  "R": 8.3, "axes": 2, "t": 30.0, "x2": 1e-11})  # a grain of no size (A12.85)
    return cases


def engine_count_answer(case):
    from physics.thermodynamics import brownian, counting

    kind = case["kind"]
    if kind == "log_whole":
        return port_figure(counting.entropy(int(case["n"])))
    if kind == "multiplicity":
        return str(counting.einstein_multiplicity(case["oscillators"], case["quanta"]))
    if kind == "pair_table":
        return [[q, str(w)] for q, w in counting.pair_table(case["first"], case["second"],
                                                            case["quanta"])]  # fmt: skip
    if kind in ("hops", "urns"):
        draws = iter(case["uniforms"])
        if kind == "hops":
            model = counting.EinsteinPair(case["first"], case["second"], case["qa"], case["qb"])
            states = []
            for _ in range(case["n"]):
                model.hop(lambda: next(draws))
                states.append(model.quanta_first)
            return [states, model.levels, str(model.multiplicity())]
        model = counting.Urns(case["count"], case["in_first"])
        states = []
        for _ in range(case["n"]):
            model.tick(lambda: next(draws))
            states.append(model.in_first)
        return [states, str(model.multiplicity())]
    if kind == "kac":
        ring = counting.KacRing(case["colours"], case["marked"])
        out = []
        for k in range(case["n"]):
            if case["reverse_at"] == k:
                ring.reverse()
            ring.tick()
            out.append(ring.difference().hex())
        return [out, ring.colours, ring.ticks]
    drag = brownian.drag_coefficient(case["eta"], case["a"])
    d = brownian.diffusion_constant(case["T"], drag, case["k"])
    return [drag.hex(), d.hex(), brownian.mean_square(case["axes"], d, case["t"]).hex(),
            brownian.avogadro(case["R"], case["T"], case["eta"], case["a"], case["t"],
                              case["x2"]).hex()]  # fmt: skip


def engine_port_answer(case):
    from physics.rotation import shapes
    from physics.collision import impulse

    kind = case["kind"]
    if kind == "vector":
        return engine_vector_answer(case)
    if kind in ("steps", "calculator"):
        return engine_motion_answer(case)
    if kind in ("angle", "degrees", "polar", "spherical", "turned"):
        return engine_angle_answer(case)
    if kind == "inertia":
        box = shapes.Box(port_quantity(case["w"]), port_quantity(case["h"]))
        return port_figure(box.inertia(port_quantity(case["m"])))
    if kind == "square":
        return port_figure(impulse.square(port_quantity(case["a"])))
    if kind == "push":
        return port_figure(impulse.push(port_quantity(case["a"])))
    if kind == "impulse":
        u, k, e = (port_quantity(case[name]) for name in ("u", "k", "e"))
        return port_figure(impulse.impulse(u, k, e))
    if kind == "contact":
        return engine_contact_answer(case)
    if kind in ("atan", "boris_errors", "boris"):
        return engine_charge_answer(case)
    if kind in ("lienard_wiechert", "heaviside", "coulomb", "fsum"):
        return engine_field_answer(case)
    if kind in ("agm", "elliptic_k", "pendulum_ratio"):
        return engine_mean_answer(case)
    if kind in ("log_whole", "multiplicity", "pair_table", "hops", "urns", "kac", "brownian"):
        return engine_count_answer(case)
    raise ValueError(kind)


def engine_mean_answer(case):
    from physics.oscillation import closed_form
    from mathematics.special import elliptic_period as elliptic

    if case["kind"] == "agm":
        a, b = port_quantity(case["a"]), port_quantity(case["b"])
        return port_figure(elliptic.arithmetic_geometric_mean(a, b))
    if case["kind"] == "elliptic_k":
        return port_figure(elliptic.complete_elliptic_k(port_quantity(case["k"])))
    return port_figure(closed_form.pendulum_period_ratio(port_quantity(case["a"])))


def engine_port_result(case):
    try:
        return {"ok": engine_port_answer(case)}
    except (TypeError, ValueError, ArithmeticError) as error:
        return {"error": type(error).__name__, "message": str(error)}


@pytest.mark.skipif(DENO is None, reason="Deno runs the book's JavaScript; it is not installed")
def test_the_ports_of_later_tiers_give_the_engines_answers_bit_for_bit():
    # Tier 1's vectors, steps, calculator and sines, Tier 7's impulse at a point, Tier 11a's
    # arctangent and Boris step, Tier 11c's retarded field, and Tier 12's counts and
    # Einstein's relation, as the applets run them in the browser
    # (docs/book/port/), against the engine's own.
    cases = book_port_cases()
    expected = [engine_port_result(case) for case in cases]
    run = subprocess.run(
        [DENO, "run", "--no-lock", "--quiet", str(HARNESS)],
        input=json.dumps(cases),
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
        cwd=ROOT,
    )
    assert run.returncode == 0, run.stderr
    actual = json.loads(run.stdout)
    assert len(actual) == len(cases) > 900
    mismatches = [(c, w, g) for c, w, g in zip(cases, expected, actual) if w != g]
    shown = "\n\n".join(
        f"{json.dumps(c)[:300]}\n  engine: {json.dumps(w)[:400]}\n  port:   {json.dumps(g)[:400]}"
        for c, w, g in mismatches[:6]
    )
    assert not mismatches, f"{len(mismatches)} of {len(cases)} cases differ:\n{shown}"
    refusals = {result["error"] for result in expected if "error" in result}
    assert {"AxisCountError", "DimensionError", "TypeError", "ValueError"} <= refusals


# --- the apparatus: notes and the works cited --------------------------------------------------


def test_a_citation_is_a_shortened_note_set_after_its_punctuation():
    apparatus = load("book/book_apparatus")
    works = apparatus.References()
    knuth = works.entry("knuth1997")
    assert (
        apparatus.short_note(knuth, "§4.2.2") == "Knuth, <i>Art of Computer Programming</i>, §4.2.2"
    )
    assert apparatus.full_note(knuth, "230").startswith(
        "Donald E. Knuth, <i>The Art of Computer Programming</i>, vol. 2, "
        "<i>Seminumerical Algorithms</i>, 3rd ed. (Reading, MA: Addison-Wesley, 1997), 230"
    )
    # the period goes inside the closing quotation mark (CMOS 6.9), a link or not
    dekker = apparatus.short_note(works.entry("dekker1971"))
    assert apparatus.closed(f"<a>{dekker}</a>").endswith("Technique.”</a>")
    magazine = apparatus.bibliography_entry(works.entry("skeel1992patriot"))
    assert "<i>SIAM News</i>, July 1992, 11." in magazine  # by date (CMOS 14.181)
    talk = apparatus.full_note(works.entry("lewin1999lecture1"))
    assert "(Lecture, 8.01 Physics I" in talk  # a talk by its occasion (CMOS 14.217)
    assert apparatus.citations("see @knuth1997, §4.2.2; @dekker1971") == [
        ("see", "knuth1997", "§4.2.2"),
        ("", "dekker1971", ""),
    ]
    markdown = load("book/book_markdown")
    made = markdown.render("Added exactly [@knuth1997, 236], then rounded.\n", Plain())
    assert made == "<p>Added exactly,<cite @knuth1997, 236> then rounded.</p>"


def test_every_work_cited_is_in_the_bibliography_with_the_notes_that_cite_it(built, build):
    sample = built[build.BOOK / "appendix-a-the-engines-arithmetic.html"]
    notes = re.search(r'<section class="notes".*?</section>', sample, re.S).group(0)
    assert "Knuth, <i>Art of Computer Programming</i>, §4.2.2</a>." in notes
    assert "account (<a" in notes  # a citation inside a written note, in parentheses
    reading = sample.split('id="further-reading"')[1].split("</ul>")[0]
    assert "Donald E. Knuth, <i>The Art of Computer Programming</i>, vol. 2" in reading
    bibliography = built[build.BIBLIOGRAPHY]
    for key in set(re.findall(r'href="bibliography.html#ref-([\w-]+)"', sample)):
        entry = re.search(rf'<li class="work" id="ref-{key}">.*?</li>', bibliography, re.S)
        assert entry and "appendix-a-the-engines-arithmetic.html" in entry.group(0), key


def test_the_glossary_chronology_and_indexes_point_to_the_places_marked(built, build):
    sample = built[build.BOOK / "appendix-a-the-engines-arithmetic.html"]
    assert '<dfn id="ix-1" title="The interval every number' in sample  # {{define:range}}
    glossary = built[build.GLOSSARY]
    assert '<dt id="g-unit-roundoff">unit roundoff</dt>' in glossary
    assert 'Defined in <a href="appendix-a-the-engines-arithmetic.html#ix-' in glossary
    chronology = built[build.CHRONOLOGY]
    dates = re.findall(r'<td class="chron-date">([^<]+)</td>', chronology)
    years = [int(re.search(r"\d{3,4}", d).group()) for d in dates]
    assert years == sorted(years)  # by date
    assert "1977–1985" in dates  # a range as a range
    experiments = built[build.EXPERIMENTS]
    assert 'id="x-gao1992-clock"' in experiments
    assert "Patriot Missile Defense</i>, 15" in experiments
    index = built[build.GENERAL_INDEX]
    assert re.search(r'<li>quotient of, <a class="ix-loc" href="[^"]+#ix-\d+">A\.3</a>', index)
    assert re.search(r'<a class="ix-loc ix-def" href="[^"]+">A\.1</a>', index)  # binary64


def test_an_eval_that_renders_an_error_stops_the_build_and_a_marked_refusal_shows_it(build):
    """{{eval}} and {{repr}} that raise stop the build; {{refusal}} sets the error it means to
    show, and stops the build when its expression raises nothing."""
    markdown = load("book/book_markdown")
    for text in ("{{eval:1 / 0}}", "{{repr:int('x')}}"):
        with pytest.raises(ValueError, match="renders an error"):
            markdown.render(text + "\n", build.Document("A", {}))
    with pytest.raises(ValueError, match="raises nothing"):
        markdown.render("{{refusal:1 + 1}}\n", build.Document("A", {}))
    shown = markdown.render("Dividing gives {{refusal:1 / 0}}.\n", build.Document("A", {}))
    assert "ZeroDivisionError: division by zero" in shown
    assert "2" in markdown.render("{{eval:1 + 1}}\n", build.Document("A", {}))


def test_a_mark_naming_nothing_in_the_apparatus_stops_the_build(build):
    apparatus = build.Apparatus()
    markdown = load("book/book_markdown")
    for text in ("A {{define:no such term}} here.", "{{experiment:nobody1900}}", "{{index:a!b!c}}"):
        document = build.Document("A", {}, apparatus=apparatus)
        with pytest.raises(ValueError):
            markdown.render(text + "\n", document)
    schemas = load("book/book_apparatus")
    root = json.loads((build.BOOK / "schemas" / "chronology.schema.json").read_text("utf-8"))
    day = {"$ref": "#/$defs/day"}
    assert schemas.check({"year": 1985, "month": 13}, day, root=root) == [
        "the file.month: 13 lies outside 1 to 12"
    ]
    assert schemas.date_text({"year": -239}) == "240 BCE"
    assert schemas.date_text({"year": 1985, "month": 3, "day": 21, "circa": True}) == (
        "c. March 21, 1985"
    )


CH02_DRAWINGS = (
    "plane_apparatus folio_chords zeno_race secants slopes_of_squares chord_bisection rectangles mean_speed "
    "odd_numbers odd_squares folio_107v folio_models plane_forces pull_with_height roots euler_steps "
    "first_order landing_windows speedometer speed_place rival_rule kater_pendulum"
).split()


@pytest.mark.parametrize("name", CH02_DRAWINGS)
def test_the_words_in_a_chapter_2_drawing_stand_clear_of_each_other_and_inside_its_frame(name):
    load("build_book")  # puts tools/ on the path
    from book_figures import ch02
    from book_figures._labelcheck import problems

    assert problems(getattr(ch02, name)()) == []
