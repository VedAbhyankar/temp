"""The project's word style (docs/guides/project-style.md), as a scan.

    python3 tools/style.py scan      every tracked text file; exit 1 on a hit, each listed as file:line

The scan finds:

- "X, not Y", "not X, but Y", "no X but Y", "rather than" and "instead of";
- "not just", "not only" and "not merely";
- a foil, "X, never Y" or "and never";
- honestly, genuinely, genuine, actually, truly, really, simply and merely;
- bold in Markdown (**...** or __...__) outside a heading, a code span and a code block, tables
  included, and <strong> or <b> in a guide page's template or a book applet;
- a run-in label: a paragraph or a list item that opens on an italic phrase ending in ".", ":" or "?";
- italics around lowercase words outside a definition: a phrase in italics that starts lowercase,
  longer than a symbol, with no definition beside it ("a *range* is", "a *kick*, the", "called *x*");
- a callout word at the start of a line: "Note:", "Important:", "Key point", "Warning:", "Tip:".
- staged framing: "for exactly this reason", "answers this question", "one and only one", "this is exactly why";
- a closing back-reference: "says so", "does so", "does it so", "noted so", "now does it", in prose (code blocks
  and code spans are not read).

A never that is itself the fact (a rule, a refusal, a conserved quantity) stays, listed in
ALLOW with its reason, and so does a quotation. Line breaks are folded, so a phrase split
over two lines is found. The rule follows UniverseBuilder's tools/checks/style.py.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULE = re.compile(
    r"\b(honestly|genuinely|genuine|actually|truly|really|simply(?! connected)|merely)\b"  # "simply connected" is topology
    r"|, not [a-z]+[ ,.;:)]|\bnot [a-z]+, but\b|\brather than\b|\binstead of\b"
    r"|\bnot (?:just|only|merely)\b|\bno [a-z]+ but\b|(?:,|;|—| -) never\b|\band never\b"
    r"|\bfor (?:exactly|precisely) (?:this|that) reason\b|\banswers (?:exactly )?(?:this|that|one|the) question\b"
    r"|\bexactly one question\b|\bone and only one\b|\b(?:this|that) is (?:exactly|precisely) (?:why|what|how)\b"
    r"|\bis exactly what\b",
    re.IGNORECASE,
)
# A closing back-reference points back at a clause and leaves its content to the reader. Read in prose only:
# _backrefs leaves out a Markdown file's code blocks and code spans, as the emphasis rules do.
BACKREF = re.compile(r"\b(say|says|said|note|notes|noted|do|does|did) (it )?so\b|\bnow does it\b", re.IGNORECASE)
TEXT = (".py", ".md", ".txt", ".toml")
SKIP = (
    "CLAUDE.md",  # the user's own instructions
    "Physics Engine From Scratch — Tiered Build Specification.md",  # the spec, quoted as written
    "docs/lab/guide/",  # built from the code and the registries, which are scanned at their source
    "tools/style.py",  # the rule itself, which names every phrase it bans
    "docs/project/reference/",  # the owner's reference style guides, quoted verbatim
    "docs/guides/agent-operations.md",  # the owner's general guide, kept as given (owner note 134)
    "docs/guides/agent-delegation.md",  # the owner's general guide, kept as given (owner note 134)
    "docs/guides/research-guide.md",  # the owner's general guide, kept as given (owner note 134)
    "docs/guides/style-guide.md",  # the owner's general guide, kept as given (owner note 134)
)
# Bold stays inside its paragraph and its table row, and opens after a space or a mark, not a letter or a
# digit: "dt**2 a step" is a power.
_INNER = r"(?:(?!\n[ \t]*\n)(?!\n[ \t]*\|)[\s\S])+?"
BOLD = re.compile(
    r"(?<![\w)\]*\\])\*\*(?=\S)((?:(?!\*\*)(?!\n[ \t]*\n)(?!\n[ \t]*\|)[\s\S])+?)(?<=\S)\*\*(?![\w(*])"
    r"|(?<![\w\\])__(?=\S)(" + _INNER + r")(?<=\S)__(?!\w)"
)
HTML_BOLD = re.compile(r"<(?:strong|b)>", re.IGNORECASE)
CALLOUT = re.compile(
    r"^[\s#>*+-]*(?:\d+[.)]\s*)?(?:Note|Important|Warning|Tip|Caution)\s*:|^[\s#>*+-]*Key points?\b",
    re.IGNORECASE | re.MULTILINE,
)
FENCE = re.compile(r"^\s*(```|~~~)")
ITALIC = re.compile(
    r"(?<![*\w\\])\*(?=[^\s*])([^*\n]+?)(?<=[^\s*])\*(?![*\w])"
    r"|(?<![\w\\])_(?=[^\s_])([^_\n]+?)(?<=[^\s_])_(?!\w)"
)
RUN_IN = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+|\d+[.)][ \t]+)?(?:\*[^*\n]+?[.?]\*(?=[ \t]+[A-Z\"“(])|\*[^*\n]+?:\*|\*[^*\n]+?\*[.:])"
    r"(?=[ \t]+\S)",
    re.M,
)
# The book sets a term in italics where its prose defines it, often with {{define:...}}; its
# sheet, docs/book/STYLE.md, holds that use, so its italics are left to its review.
BOOK = "docs/book/"
# Verbatim source files, quoted as their publishers wrote them: not prose, and never edited.
VERBATIM = "simulation/datasets/files/"
# A definition beside a term in italics: a verb or a gloss after it, a naming word before it.
DEFINED_AFTER = re.compile(
    r"(?:[ \t]+[^\s*.;:,]+){0,3}?[ \t]*(?:,|\(|:|—|–|;)"
    r"|(?:[ \t]+[^\s*.;:,]+){0,3}?[ \t]+(?:is|are|was|were|means|asks|holds|counts|when|if)\b"
    r"|[ \t]+or\b|\{\{(?:define|index):"
)
DEFINED_BEFORE = re.compile(
    r"(?:\b(?:is|are|called|calls|call|named|termed|labelled|labeled|known as|said to|defines)"
    r"(?:\s+of)?(?:\s+(?:the|a|an|be|its|it))?|\(|\[|\*[ \t]+or)\s*$"
)

# A phrase the rule finds that stays: (the snippet as it stands, folded to one line; why).
ALLOW = [
    (
        'no "X, not Y", "not X but Y", "X — not Y", "not because X but because Y"',
        "the rule naming what it bans",
    ),
    ('no "rather than" and no "instead of"', "the rule naming what it bans"),
    ('no "not just", "not only", "not merely"', "the rule naming what it bans"),
    (
        '"actually", "genuinely", "genuine", "really", "simply", "truly", "honestly", "merely"',
        "the rule naming what it bans",
    ),
    ('"X, never Y", "its A, never B", "A and never B"', "the rule naming what it bans"),
    ('"it is for exactly this reason", "for precisely this reason", "it has one and only one purpose"', "the rule naming what it bans"),
    ('"this answers this question", "this answers exactly this question", "the range answers exactly one question", "this is exactly why"', "the rule naming what it bans"),
    ('"says so", "does so", "does it so", "noted so" and "now does it"', "the rule naming what it bans"),
    ('"Estimated, not proven" becomes', "the style sheet's example of a rewrite"),
    ('"A force, not a field" becomes', "the style sheet's example of a rewrite"),
    ('"Rather than accumulate, it computes" becomes', "the style sheet's example of a rewrite"),
    ('"The ball lands at 2.02 s, and the explainer says so"', "the style sheet's example of a closing back-reference"),
    (
        '"The step of 0.01 s keeps the error under 1 mm, and the lesson does it so for the drop too"',
        "the style sheet's example of a closing back-reference",
    ),
    ("once made, never changes", "a rule: a quantity and a vector are immutable"),
    ("and never replaced or removed", "a rule: the telemetry registry only grows (A1.12)"),
    ("chosen before a run and never changes", "a rule: a mass is fixed during a run (A2.1)"),
    ("setRowVisible(row, not vector)", "Python's not"),
    (
        "They are never the subject of a sentence and never stand in for the statement.",
        "the style sheet's own rule",
    ),
    (
        '"and the explainer and lesson now say so", "and this now does it", "noted so", "does it so"',
        "the owner's rule quoting its own banned examples (owner's notes 2026-10-08, item 15)",
    ),
    ("refused to do so, and instead started precessing", "a quotation: the source's words keep their form"),
    ("for some reason refused to do so", "a quotation: the source's words keep their form"),
    (
        "tier 0, not stated; the constructs need tier 0.",
        "the compiler's own output, quoted from a run in docs/language/tutorial/",
    ),
]


def _files():
    """Every tracked or new text file the scan reads, the guide pages' templates among them."""
    listed = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.splitlines()  # fmt: skip
    return [
        name for name in listed
        if (name.endswith(TEXT) and not any(name.startswith(s) for s in SKIP) or _guide_text(name))
        and (ROOT / name).exists()
    ]  # fmt: skip


def _guide_text(name):
    """A guide page's template or one of the book's applets, written by hand (the built
    pages are skipped)."""
    applet = name.startswith("docs/book/applets/") and name.endswith(".js")
    return applet or name.endswith(".html") and (
        name.startswith("docs/lab/guide/pages/") or name == "docs/lab/guide/index.template.html"
    )


def _folded(text):
    """(the folded text, the index in `text` each of its characters came from).

    Each line break, with the indentation and comment marks after it, folds to one space.
    A blank line stays a break.
    """
    out, origin, i = [], [], 0
    while i < len(text):
        if text[i] == "\n":
            j = i + 1
            while j < len(text) and text[j] in " \t#":
                j += 1
            out.append("\n" if j < len(text) and text[j] == "\n" else " ")
            origin.append(i)
            i = j
            continue
        out.append(text[i])
        origin.append(i)
        i += 1
    return "".join(out), origin


def hits():
    """Every phrase the rule finds that ALLOW does not keep, as (file, line, phrase, context)."""
    found = []
    for name in _files():
        if name.startswith(VERBATIM):
            continue  # verbatim source files, quoted as their publishers wrote them, are not prose
        text = (ROOT / name).read_text(encoding="utf-8")
        folded, origin = _folded(text)
        for match in RULE.finditer(folded):
            start, end = match.span()
            if _kept(folded, start, end, match.group(0)):
                continue
            context = folded[max(0, start - 50) : end + 30].replace("\n", " ")
            found.append((name, text.count("\n", 0, origin[start]) + 1, match.group(0), context))
        found += _emphasis(name, text)
        found += _backrefs(name, text)
    return found


def _kept(folded, start, end, phrase):
    """Whether ALLOW keeps the `phrase` found at folded[start:end]: a snippet that holds it lies beside it."""
    return any(
        snippet.find(phrase) >= 0 and folded.find(snippet, max(0, start - len(snippet)), end + len(snippet)) >= 0
        for snippet, _ in ALLOW
    )


def _backrefs(name, text):
    """Each closing back-reference in the prose, as (file, line, phrase, context): a Markdown file's code blocks
    and code spans are left out, and its headings are read."""
    prose = _prose(text, blank_headings=False) if name.endswith(".md") else text
    folded, origin = _folded(prose)
    found = []
    for match in BACKREF.finditer(folded):
        start, end = match.span()
        if _kept(folded, start, end, match.group(0)):
            continue
        context = folded[max(0, start - 50) : end + 30].replace("\n", " ")
        found.append((name, text.count("\n", 0, origin[start]) + 1, match.group(0), context))
    return found


def _emphasis(name, text):
    """Bold, run-in labels, italic emphasis and callouts, as (file, line, phrase, context)."""
    found = []
    if name.startswith(VERBATIM):
        return found  # verbatim source files are not prose
    if name.endswith(".md"):
        prose = _prose(text)
        for match in BOLD.finditer(prose):
            line = text.count("\n", 0, match.start()) + 1
            found.append((name, line, "bold", match.group(0)[:80].replace("\n", " ")))
        labels = []
        for match in RUN_IN.finditer(prose):
            labels.append(match.span())
            line = text.count("\n", 0, match.start()) + 1
            found.append((name, line, "run-in label", match.group(0).strip()[:80]))
        for match in ITALIC.finditer(prose) if not name.startswith(BOOK) else ():
            inner = match.group(1) or match.group(2)
            if any(start <= match.start() < end for start, end in labels):
                continue  # found as a run-in label
            if not inner[0].islower() or len(inner) <= 3:
                continue  # a title, a name or a symbol
            if DEFINED_AFTER.match(prose, match.end()) or DEFINED_BEFORE.search(prose, 0, match.start()):
                continue  # a term at its definition
            line = text.count("\n", 0, match.start()) + 1
            found.append((name, line, "italic emphasis", match.group(0)[:80]))
    elif name.endswith((".html", ".js")):
        for match in HTML_BOLD.finditer(text):
            found.append((name, text.count("\n", 0, match.start()) + 1, "bold", match.group(0)))
    checked = _prose(text) if name.endswith(".md") else text
    for match in CALLOUT.finditer(checked):
        line = text.count("\n", 0, match.start()) + 1
        found.append((name, line, "callout", text.splitlines()[line - 1].strip()[:80]))
    return found


def _prose(text, blank_headings=True):
    """`text` with its code blocks, code spans and escapes blanked, and its headings too unless `blank_headings`
    is false.

    Each blanked character becomes a space (an "x" in a code span), so a match keeps its place in `text`.
    """
    out, fence = [], None
    for line in text.split("\n"):
        opened = FENCE.match(line)
        if fence or opened:
            if fence and line.strip().startswith(fence):
                fence = None
            elif not fence:
                fence = opened.group(1)
            out.append(" " * len(line))
        elif blank_headings and line.lstrip().startswith("#"):
            out.append(" " * len(line))
        else:
            out.append(line)
    prose = re.sub(r"(`+).+?\1", _blanked, "\n".join(out), flags=re.S)
    prose = re.sub(r"\$\$.*?\$\$|\$[^$\n]*\$", _blanked, prose, flags=re.S)  # math is not a marker
    return re.sub(r"\\[*_]", "  ", prose)


def _blanked(match):
    """A code span's text with every character but a line break made an "x": it keeps its place and its
    width, and a bold or italic phrase around code still has words in it."""
    return re.sub(r"[^\n]", "x", match.group(0))


def main(argv):
    """Run the scan `argv` asks for, print each hit and their count; the exit code."""
    if argv[1:] != ["scan"]:
        print(__doc__)
        return 2
    found = hits()
    for name, line, phrase, context in found:
        print(f"{name}:{line}: {phrase!r} in …{context}…")
    print(f"{len(found)} hits")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
