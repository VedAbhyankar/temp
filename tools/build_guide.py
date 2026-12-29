"""Build the guides: docs/lab/guide/correctness.html, the guide to dimensions and
error ranges, from docs/lab/guide/template.html; and each tier's walkthrough of its
hardest parts, docs/lab/guide/<name>.html from docs/lab/guide/pages/<name>.html; and
docs/lab/guide/index.html, the list of them all.

Nothing in a page is copied by hand:

- {{code:FILE:NAME}} becomes the source of NAME (a function, class, method or
  assignment, found with ast) in FILE, one of the short names in SOURCES or a
  path from the repository's root: its
  own lines with their numbers, the comment lines just above it included.
  NAME..OTHER runs from one statement to another; NAME+N takes the N
  statements after it as well.
- {{session}} ... {{/session}} holds lines of Python, each after ">>> ". Each is
  run here, in one namespace for the whole page, in page order, and printed
  with what the interpreter would print: an expression's repr, or the error
  raised, as "ErrorName: message": a refusal (a TypeError, a ValueError, an
  ArithmeticError, an AttributeError), or any error the engine or the
  simulation defines, such as the scene's ValidationError.
- {{eval:EXPR}} is str() of EXPR, run the same way; {{repr:EXPR}} its repr();
  {{dimrow:EXPR}} three table cells: EXPR, its result and its dimension.
- {{assumption:ID}} is that assumption's statement, and {{assumptions}} the
  table of every one, from every registry simulation.readings.assumptions_held()
  gathers, grouped by layer and tier.
- {{script}} is docs/lab/guide/quantity.js, the port of the arithmetic, and
  docs/lab/guide/applets.js, the instruments, inlined.
- {{style}} is docs/lab/guide/style.css, the one look every page shares.
- {{svg:NAME}} is the drawing tools/figures_cli/guide_figures.py's NAME() makes from the
  engine's own numbers as the page is built.
- {{pages}} is the list of every page, each with its title and its lede.

    python tools/build_guide.py           # write every page
    python tools/build_guide.py --check   # exit 1 if a page on disk is stale

tests/test_guide.py checks that the page on disk is what this makes.
"""

import argparse
import ast
import builtins
import contextlib
import html
import importlib.util
import io
import keyword
import re
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

GUIDE = ROOT / "docs" / "lab" / "guide"
TEMPLATE = GUIDE / "template.html"
PAGE = GUIDE / "correctness.html"
PAGES = GUIDE / "pages"  # each tier's walkthrough of its hardest parts, a template each
INDEX = GUIDE / "index.html"
STYLE = GUIDE / "style.css"
SCRIPTS = (GUIDE / "quantity.js", GUIDE / "applets.js")

SOURCES = {
    "quantity": "mathematics/core/quantity.py",
    "particle": "physics/kinematics/line_particle.py",
    "closed_form": "physics/kinematics/line_closed_form.py",
    "vector": "mathematics/geometry/vector.py",
    "angles": "mathematics/special/angles.py",
    "scene": "simulation/scene.py",
    "test_arithmetic": "tests/test_tier0_units_and_margins.py",
    "test_drop": "tests/test_tier0_ball_drop.py",
}
PLACEHOLDER = re.compile(
    r"\{\{session\}\}\n(?P<session>.*?)\{\{/session\}\}"
    r"|\{\{(?P<kind>code|eval|repr|dimrow|assumption|svg):(?P<arg>.*?)\}\}"
    r"|\{\{(?P<word>assumptions|script|style|pages)\}\}",
    re.DOTALL,
)

# --- code, cut from its file ------------------------------------------------------------


def _named(statement, name):
    """Whether a statement defines `name`: a def, a class, or an assignment to it."""
    if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return statement.name == name
    targets = []
    if isinstance(statement, ast.Assign):
        targets = statement.targets
    elif isinstance(statement, (ast.AnnAssign, ast.AugAssign)):
        targets = [statement.target]
    names = set()
    for target in targets:
        for node in ast.walk(target):
            if isinstance(node, ast.Name):
                names.add(node.id)
    return name in names


def _find(body, dotted):
    """The statement `dotted` names ("Quantity.__add__"), and the body it sits in."""
    *outer, name = dotted.split(".")
    for part in outer:
        body = next(s for s in body if isinstance(s, ast.ClassDef) and s.name == part).body
    matches = [s for s in body if _named(s, name)]
    if not matches:
        raise LookupError(f"{dotted} is not defined there")
    return matches[0], body


def _first_line(statement):
    decorators = getattr(statement, "decorator_list", [])
    return min([statement.lineno] + [d.lineno for d in decorators])


def locate(path, spec):
    """(first, last): the 1-based lines of `spec` in the file at `path`."""
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    tree = ast.parse("\n".join(lines))
    if ".." in spec:
        start_name, end_name = spec.split("..")
        start, _ = _find(tree.body, start_name)
        end, _ = _find(tree.body, end_name)
    elif "+" in spec:
        start_name, count = spec.split("+")
        start, body = _find(tree.body, start_name)
        end = body[body.index(start) + int(count)]
    else:
        start, _ = _find(tree.body, spec)
        end = start
    first, last = _first_line(start), end.end_lineno
    while first > 1 and lines[first - 2].strip().startswith("#"):
        first -= 1  # the comment that introduces it
    return first, last


_BUILTINS = set(dir(builtins))
# Python 3.12 and later split an f-string into its own tokens, start, middle, the names in its
# braces, end; Python 3.11 gives one STRING token. Both are highlighted as one string.
_FSTRING_START = getattr(tokenize, "FSTRING_START", None)
_FSTRING_END = getattr(tokenize, "FSTRING_END", None)


def _whole_strings(tokens):
    """The tokens with each f-string, from its start to its matching end, made one STRING token
    spanning it, as Python 3.11 tokenizes it, so a page is built the same under either."""
    opened, depth = None, 0
    for token in tokens:
        if token.type == _FSTRING_START:
            depth += 1
            if depth == 1:
                opened = token
            continue
        if depth:
            if token.type == _FSTRING_END:
                depth -= 1
                if depth == 0:
                    text = opened.string + "…" + token.string  # its quotes, for "d" or "s"
                    yield tokenize.TokenInfo(
                        tokenize.STRING, text, opened.start, token.end, opened.line
                    )
            continue
        yield token


def _token_classes(path):
    """{(row, col): class} for every character of the file that is highlighted."""
    source = (ROOT / path).read_text(encoding="utf-8")
    source_lines = source.splitlines()
    classes = {}
    previous = None
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    for token in _whole_strings(tokens):
        kind, text = token.type, token.string
        css = None
        if kind == tokenize.COMMENT:
            css = "c"
        elif kind == tokenize.STRING:
            css = "d" if text.startswith(('"""', "'''")) else "s"
        elif kind == tokenize.NUMBER:
            css = "n"
        elif kind == tokenize.NAME:
            if previous in ("def", "class"):
                css = "f"
            elif keyword.iskeyword(text):
                css = "k"
            elif text in _BUILTINS and not text.startswith("_"):
                css = "b"
        if kind not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT):
            previous = text
        if css:
            (row, col), (end_row, end_col) = token.start, token.end
            for r in range(row, end_row + 1):
                first = col if r == row else 0
                last = end_col if r == end_row else len(source_lines[r - 1])
                for c in range(first, last):
                    classes[(r, c)] = css
    return classes


_HIGHLIGHTS = {}


def highlighted(path, first, last):
    """Lines first..last of the file, HTML-escaped, each in a numbered span."""
    if path not in _HIGHLIGHTS:
        _HIGHLIGHTS[path] = _token_classes(path)
    classes = _HIGHLIGHTS[path]
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    out = []
    for row in range(first, last + 1):
        text = lines[row - 1]
        pieces, run, run_class = [], "", None
        for col, char in enumerate(text):
            css = classes.get((row, col))
            if css != run_class and run:
                pieces.append((run_class, run))
                run = ""
            run_class = css
            run += char
        if run:
            pieces.append((run_class, run))
        body = "".join(
            (
                f'<span class="t-{css}">{html.escape(piece, quote=False)}</span>'
                if css
                else html.escape(piece, quote=False)
            )
            for css, piece in pieces
        )
        out.append(f'<span class="ln" data-n="{row}">{body}</span>')
    return "\n".join(out)


def code_figure(file_key, spec):
    path = SOURCES.get(file_key, file_key)
    first, last = locate(path, spec)
    label = spec.replace("..", " to ").replace("+", " and the next ")
    span = f"line {first}" if first == last else f"lines {first}–{last}"
    return (
        f'<figure class="code">'
        f'<figcaption><span class="code-name">{html.escape(label)}</span>'
        f'<span class="code-where">{html.escape(path)} · {span}</span></figcaption>'
        f'<div class="code-scroll"><pre><code class="src" data-path="{html.escape(path)}" '
        f'data-first="{first}" data-last="{last}">{highlighted(path, first, last)}'
        f"</code></pre></div></figure>"
    )


# --- the engine, run as the page is built ------------------------------------------------


def _raised_by_the_engine(error):
    """Whether an error is one the engine or the simulation defines and raises, such as
    the scene's ValidationError: shown on the page like a refusal."""
    return type(error).__module__.split(".")[0] in ("mathematics", "physics", "simulation")


class Session:
    """One namespace for the whole page, run in page order, as an interpreter would."""

    def __init__(self):
        self.names = {"__name__": "guide"}

    def evaluate(self, source):
        """(value, error): what one line of Python gives, or the error it raises."""
        try:
            code = compile(source, "<guide>", "eval")
        except SyntaxError:
            code = None
        try:
            if code is not None:
                return eval(code, self.names), None  # noqa: S307 - the page's own lines
            exec(compile(source, "<guide>", "exec"), self.names)  # noqa: S102
            return None, None
        except Exception as error:  # noqa: BLE001 - shown only when the engine raised it
            refused = isinstance(error, (TypeError, ValueError, ArithmeticError, AttributeError))
            if not (refused or _raised_by_the_engine(error)):
                raise  # the page's own mistake, a NameError or an ImportError, stops the build
            return None, f"{type(error).__name__}: {error}"

    def transcript(self, block):
        out = []
        for line in block.splitlines():
            if not line.strip():
                continue
            if not line.startswith(">>> "):
                raise ValueError(f"a session line starts with '>>> ': {line!r}")
            source = line[4:]
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                value, error = self.evaluate(source)
            shown = printed.getvalue().rstrip("\n")
            if error is not None:
                shown = error
            elif value is not None:
                shown = repr(value)
                self.names["_"] = value
            out.append(f'<span class="in">&gt;&gt;&gt; {html.escape(source, quote=False)}</span>')
            if shown:
                css = "out err" if error is not None else "out"
                out.append(f'<span class="{css}">{html.escape(shown, quote=False)}</span>')
        return "\n".join(out)

    def text(self, source, form):
        value, error = self.evaluate(source)
        if error is not None:
            return html.escape(error, quote=False)
        return html.escape(repr(value) if form == "repr" else str(value), quote=False)

    def dimension_row(self, source):
        value, error = self.evaluate(source)
        cells = [f"<td><code>{html.escape(source, quote=False)}</code></td>"]
        if error is not None:
            cells += [f'<td colspan="2" class="refused">{html.escape(error, quote=False)}</td>']
        else:
            dimension = getattr(value, "dimension", "a plain number")
            cells += [
                f"<td><samp>{html.escape(str(value), quote=False)}</samp></td>",
                f"<td><samp>{html.escape(str(dimension), quote=False)}</samp></td>",
            ]
        return "".join(cells)


# --- the assumptions ------------------------------------------------------------------------


def registries():
    """(label, assumptions) for each registry simulation.readings.assumptions_held()
    gathers, in its order: each layer's assumptions, tier by tier, as plain records."""
    from simulation.observables import readings

    groups = {}
    for assumption in readings.assumptions_held():
        label = f"Tier {assumption['tier']} {assumption['layer']}"
        groups.setdefault(label, []).append(assumption)
    return list(groups.items())


def assumption_statement(assumption_id):
    for _, assumptions in registries():
        for assumption in assumptions:
            if assumption["id"] == assumption_id:
                return html.escape(assumption["statement"], quote=False)
    raise LookupError(f"no assumption {assumption_id}")


def _dotted_list(names):
    return "".join(f"<li><code>{html.escape(name)}</code></li>" for name in names)


def assumptions_table():
    rows = []
    for label, assumptions in registries():
        rows.append(
            f'<tr class="group"><th colspan="4" scope="colgroup">{html.escape(label)} '
            f'<span class="count">{len(assumptions)}</span></th></tr>'
        )
        for assumption in assumptions:
            identity, title, statement = (assumption[k] for k in ("id", "title", "statement"))
            tests = [reference.replace("::", " · ") for reference in assumption["checked_by"]]
            words = " ".join([identity, title, statement]).lower()
            rows.append(
                f'<tr id="assumption-{html.escape(identity)}" data-search="{html.escape(words)}">'
                f'<th scope="row"><span class="aid">{html.escape(identity)}</span></th>'
                f"<td><strong>{html.escape(title)}</strong><p>{html.escape(statement)}</p></td>"
                f'<td><ul class="names">{_dotted_list(assumption["enforced_by"])}</ul></td>'
                f'<td><ul class="names">{_dotted_list(tests)}</ul></td></tr>'
            )
    head = (
        '<thead><tr><th scope="col">Id</th><th scope="col">Assumption</th>'
        '<th scope="col">Enforced by</th><th scope="col">Checked by</th></tr></thead>'
    )
    return f'<table class="assumptions">{head}<tbody>{"".join(rows)}</tbody></table>'


# --- the page ---------------------------------------------------------------------------------


def script():
    parts = [path.read_text(encoding="utf-8") for path in SCRIPTS]
    joined = "\n".join(parts)
    if "</script" in joined.lower():
        raise ValueError("an inlined script may not contain </script")
    return joined


def figure_svg(name):
    """The drawing tools/figures_cli/guide_figures.py's `name`() makes, from the engine's numbers."""
    spec = importlib.util.spec_from_file_location("guide_figures", ROOT / "tools" / "figures_cli" / "guide_figures.py")
    figures = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(figures)
    return getattr(figures, name)()


def page_templates():
    """{output path: template path} for every page: the correctness guide, then each
    tier's walkthrough in the order of their names."""
    found = {PAGE: TEMPLATE}
    for template in sorted(PAGES.glob("*.html")):
        found[GUIDE / template.name] = template
    return found


def _title_and_lede(template):
    text = template.read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", text, re.S).group(1).strip()
    lede = re.search(r'<p class="lede">(.*?)</p>', text, re.S)
    plain = re.sub(r"<[^>]+>|\{\{.*?\}\}", "", lede.group(1)) if lede else ""
    return title, " ".join(plain.split())


def pages_list():
    """Every page, linked, with its title and its lede."""
    items = []
    for out, template in page_templates().items():
        title, lede = _title_and_lede(template)
        items.append(
            f'<li><a href="{html.escape(out.name)}">{html.escape(title)}</a>'
            f'<p class="muted">{html.escape(lede)}</p></li>'
        )
    return '<ol class="pages">' + "".join(items) + "</ol>"


def render(template=TEMPLATE):
    """A page, built afresh from its template, the sources and the engine."""
    session = Session()

    def fill(match):
        if match.group("session") is not None:
            return session.transcript(match.group("session"))
        word = match.group("word")
        if word == "assumptions":
            return assumptions_table()
        if word == "script":
            return script()
        if word == "style":
            return STYLE.read_text(encoding="utf-8")
        if word == "pages":
            return pages_list()
        kind, arg = match.group("kind"), match.group("arg")
        if kind == "code":
            file_key, _, spec = arg.rpartition(":") if "/" in arg else arg.partition(":")
            return code_figure(file_key, spec)
        if kind in ("eval", "repr"):
            return session.text(arg, kind)
        if kind == "dimrow":
            return session.dimension_row(arg)
        if kind == "svg":
            return figure_svg(arg)
        return assumption_statement(arg)

    page = PLACEHOLDER.sub(fill, template.read_text(encoding="utf-8"))
    left = re.search(r"\{\{[a-z/]", page)
    if left:
        raise ValueError(f"an unfilled placeholder: {page[left.start():left.start() + 60]!r}")
    return page


def render_all():
    """{output path: page} for every page and the index."""
    built = {out: render(template) for out, template in page_templates().items()}
    built[INDEX] = render(GUIDE / "index.template.html")
    return built


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if a page on disk is stale")
    arguments = parser.parse_args(argv)
    stale = []
    for out, page in render_all().items():
        if arguments.check:
            if not out.exists() or out.read_text(encoding="utf-8") != page:
                stale.append(out)
            continue
        out.write_text(page, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} ({len(page.encode('utf-8')) // 1024} KB)")
    if arguments.check:
        for out in stale:
            print(f"{out.relative_to(ROOT)} is stale")
        if not stale:
            print("every guide page is up to date")
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
