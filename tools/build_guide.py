"""Build the guide to dimensions and error ranges, docs/guide/correctness.html.

The page is made from docs/guide/template.html, and nothing in it is copied by
hand:

- {{code:FILE:NAME}} becomes the source of NAME (a function, class, method or
  assignment, found with ast) in FILE, one of the short names in SOURCES: its
  own lines with their numbers, the comment lines just above it included.
  NAME..OTHER runs from one statement to another; NAME+N takes the N
  statements after it as well.
- {{session}} ... {{/session}} holds lines of Python, each after ">>> ". Each is
  run here, in one namespace for the whole page, in page order, and printed
  with what the interpreter would print: an expression's repr, or the error
  raised, as "ErrorName: message".
- {{eval:EXPR}} is str() of EXPR, run the same way; {{repr:EXPR}} its repr();
  {{dimrow:EXPR}} three table cells: EXPR, its result and its dimension.
- {{assumption:ID}} is that assumption's statement, and {{assumptions}} the
  table of every one, from every registry simulation.readings.assumptions_held()
  gathers, grouped by layer and tier.
- {{script}} is docs/guide/quantity.js, the port of the arithmetic, and
  docs/guide/applets.js, the instruments, inlined.

    python tools/build_guide.py           # write the page
    python tools/build_guide.py --check   # exit 1 if the page on disk is stale

tests/test_guide.py checks that the page on disk is what this makes.
"""

import argparse
import ast
import builtins
import contextlib
import html
import io
import keyword
import re
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

GUIDE = ROOT / "docs" / "guide"
TEMPLATE = GUIDE / "template.html"
PAGE = GUIDE / "correctness.html"
SCRIPTS = (GUIDE / "quantity.js", GUIDE / "applets.js")

SOURCES = {
    "quantity": "engine/tier0_kinematics_scalar/quantity.py",
    "particle": "engine/tier0_kinematics_scalar/particle.py",
    "closed_form": "engine/tier0_kinematics_scalar/closed_form.py",
    "vector": "engine/tier1_vectors/vector.py",
    "angles": "engine/tier1_vectors/angles.py",
    "scene": "simulation/scene.py",
    "test_arithmetic": "tests/test_tier0_units_and_margins.py",
    "test_drop": "tests/test_tier0_ball_drop.py",
}
PLACEHOLDER = re.compile(
    r"\{\{session\}\}\n(?P<session>.*?)\{\{/session\}\}"
    r"|\{\{(?P<kind>code|eval|repr|dimrow|assumption):(?P<arg>.*?)\}\}"
    r"|\{\{(?P<word>assumptions|script)\}\}",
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


def _token_classes(path):
    """{(row, col): class} for every character of the file that is highlighted."""
    source = (ROOT / path).read_text(encoding="utf-8")
    source_lines = source.splitlines()
    classes = {}
    previous = None
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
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
    path = SOURCES[file_key]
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
        except (TypeError, ValueError, ArithmeticError, AttributeError) as error:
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
    from simulation import readings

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


def render():
    """The page, built afresh from the template, the sources and the engine."""
    session = Session()

    def fill(match):
        if match.group("session") is not None:
            return session.transcript(match.group("session"))
        word = match.group("word")
        if word == "assumptions":
            return assumptions_table()
        if word == "script":
            return script()
        kind, arg = match.group("kind"), match.group("arg")
        if kind == "code":
            file_key, _, spec = arg.partition(":")
            return code_figure(file_key, spec)
        if kind in ("eval", "repr"):
            return session.text(arg, kind)
        if kind == "dimrow":
            return session.dimension_row(arg)
        return assumption_statement(arg)

    page = PLACEHOLDER.sub(fill, TEMPLATE.read_text(encoding="utf-8"))
    left = re.search(r"\{\{[a-z/]", page)
    if left:
        raise ValueError(f"an unfilled placeholder: {page[left.start():left.start() + 60]!r}")
    return page


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if the page on disk is stale")
    arguments = parser.parse_args(argv)
    page = render()
    if arguments.check:
        stale = not PAGE.exists() or PAGE.read_text(encoding="utf-8") != page
        print(f"{PAGE.relative_to(ROOT)} is {'stale' if stale else 'up to date'}")
        return 1 if stale else 0
    PAGE.write_text(page, encoding="utf-8")
    print(f"wrote {PAGE.relative_to(ROOT)} ({len(page.encode('utf-8')) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
