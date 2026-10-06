"""The book, docs/book/: each tier's notes built into a chapter by tools/build_book.py.

The book on disk is what a fresh build makes, so it is never stale. Every directive
in the notes names something that exists: a figure function, an applet defined in
its tier's file, a label for each reference, a preset for each preset link, and each
preset link has its card on the page. Labels are unique and numbers run in order.
The pages load nothing from the network. The Markdown and the mathematics are
rendered as the README says, and the lessons window shows each figure's number.
"""

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

from simulation import presets

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "docs" / "book"
NOTES = sorted((ROOT / "docs" / "tier_notes").glob("tier*.md"))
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


# --- the book on disk ---------------------------------------------------------------------------


def test_the_book_on_disk_is_what_a_fresh_build_makes(built):
    # A change to the notes, a figure, the renderer or the engine without a rebuild
    # (python tools/build_book.py) fails here.
    assert len(built) == len(NOTES) + 2  # the chapters, the index, the numbers
    for path, page in built.items():
        assert path.exists(), f"build the book: {path.name} is missing"
        assert path.read_text(encoding="utf-8") == page, f"rebuild the book: {path.name} is stale"


def test_the_index_lists_every_chapter_and_its_reference(built, build):
    index = built[build.INDEX]
    for note in NOTES:
        tier = re.fullmatch(r"tier(\d+)\.md", note.name).group(1)
        assert f'href="chapter{tier}.html"' in index
    assert 'href="chapter0.html#literature"' in index


# --- every directive names something that exists ------------------------------------------------


def test_every_figure_and_applet_a_chapter_names_exists(build):
    for note in NOTES:
        text = note.read_text(encoding="utf-8")
        for name in FIGURE.findall(text):
            module, _, function = name.partition(".")
            source = (
                ROOT / "tools" / "guide_figures.py"
                if module == "guide"
                else ROOT / "tools" / "book_figures" / f"{module}.py"
            )
            assert re.search(
                rf"^def {function}\(\):", source.read_text(encoding="utf-8"), re.M
            ), name
        for name in APPLET.findall(text):
            tier = int(re.fullmatch(r"tier(\d+)\.\w+", name).group(1))
            assert name in build.defined_applets(tier), name


def test_every_applet_file_defines_its_own_tiers_applets_once(build):
    for path in sorted((BOOK / "applets").glob("tier*.js")):
        tier = int(re.fullmatch(r"tier(\d+)\.js", path.name).group(1))
        names = build.APPLET_DEFINED.findall(path.read_text(encoding="utf-8"))
        assert names and len(names) == len(set(names)), path.name
        assert all(name.startswith(f"tier{tier}.") for name in names), path.name


def test_every_preset_link_names_a_preset_with_its_card_on_the_page(built, build):
    for note in NOTES:
        keys = PRESET.findall(note.read_text(encoding="utf-8"))
        tier = re.fullmatch(r"tier(\d+)\.md", note.name).group(1)
        page = built[build.BOOK / f"chapter{tier}.html"]
        for key in keys:
            presets.find_preset(key)
            assert f'href="#preset-{key}"' in page and f'id="preset-{key}"' in page, key
            assert f"python -m viz --preset {key}" in page, key


def test_every_reference_names_a_label_and_every_label_is_numbered_in_order(built, build):
    numbers = json.loads(built[build.NUMBERS])
    for note in NOTES:
        tier = re.fullmatch(r"tier(\d+)\.md", note.name).group(1)
        text = note.read_text(encoding="utf-8")
        labels = re.findall(r"^:::\s*figure\s+([\w-]+)", text, re.M)
        assert len(labels) == len(set(labels)), note.name
        for kind, other, label in re.findall(r"\{\{ref:(fig|eq):(?:(\d+)/)?([\w-]+)\}\}", text):
            assert f"{kind}:{label}" in numbers[other or tier], (note.name, label)
        page = built[build.BOOK / f"chapter{tier}.html"]
        for kind in ("Figure", "eq"):
            pattern = (
                r'<span class="fig-no">Figure \d+\.(\d+)</span>'
                if kind == "Figure"
                else r'<span class="eq-no">\(\d+\.(\d+)\)</span>'
            )
            shown = [int(n) for n in re.findall(pattern, page)]
            assert shown == list(range(1, len(shown) + 1)), (note.name, kind)


def test_every_assumption_id_links_to_a_row_that_exists(built, build):
    pages = {path.name: page for path, page in built.items() if path.suffix == ".html"}
    for name, page in pages.items():
        for where, identity in re.findall(
            r'<a class="aid" href="([^"#]*)#assumption-(A\d+\.\d+)"', page
        ):
            target = pages[where or name]
            assert f'<tr id="assumption-{identity}">' in target, (name, identity)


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
        }[name]


def test_the_markdown_renders_what_the_notes_use():
    markdown = load("book_markdown")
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
    assert made.count("<td>") == 2 and "at most 0.5*|a|*dt**2 a step, ½|a|dt²" in made
    assert re.search(
        r"<ol><li><strong>One\.</strong> First\.<ul><li><em>Inner\.</em> Nested\.</li></ul></li><li>Two\.</li></ol>",
        made,
    )
    assert "<eq None>v = dx/dt,  a = dv/dt.</eq>" in made
    assert "<eq truncation>½ a dt²</eq>" in made


def test_the_mathematics_lays_out_fractions_roots_scripts_and_units():
    math = load("book_math")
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
    assert (
        math.display_equation("At 20 m/s and 45° under 9.8 m/s²: T = 2.886 s, R = 40.816 m.")
        is None
    )
    assert math.display_equation("v′ = v − u,  a′ = a.") == ("v′ = v − u,  a′ = a.", None)


def test_the_lessons_window_shows_each_figure_with_its_number(built, build):
    pytest.importorskip("PySide6")
    from viz.lessons import readable

    numbers = json.loads(built[build.NUMBERS])
    text = (ROOT / "docs" / "tier_notes" / "tier0.md").read_text(encoding="utf-8")
    shown = readable(text, 0)
    assert "{{" not in shown and ":::" not in shown and "{#eq:" not in shown
    for label, number in numbers["0"].items():
        if label.startswith("fig:"):
            assert f"*Figure {number}* (drawn in the book, docs/book/chapter0.html)" in shown
