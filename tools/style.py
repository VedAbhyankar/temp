"""The project's word style (docs/STYLE.md), as a scan.

    python3 tools/style.py scan      every tracked text file; exit 1 on a hit, each listed as file:line

The scan finds:

- "X, not Y", "not X, but Y", "no X but Y", "rather than" and "instead of";
- "not just", "not only" and "not merely";
- a foil, "X, never Y" or "and never";
- honestly, genuinely, genuine, actually, truly, really, simply and merely;
- staged framing: "for exactly this reason", "answers this question", "one and only one", "this is exactly why".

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
TEXT = (".py", ".md", ".txt", ".toml")
SKIP = (
    "CLAUDE.md",  # the user's own instructions
    "Physics Engine From Scratch — Tiered Build Specification.md",  # the spec, quoted as written
    "docs/guide/",  # built from the code and the registries, which are scanned at their source
    "tools/style.py",  # the rule itself, which names every phrase it bans
    "docs/reference/",  # the owner's reference style guides, quoted verbatim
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
    ('"Estimated, not proven" becomes', "the style sheet's example of a rewrite"),
    ('"A force, not a field" becomes', "the style sheet's example of a rewrite"),
    ('"Rather than accumulate, it computes" becomes', "the style sheet's example of a rewrite"),
    ("once made, never changes", "a rule: a quantity and a vector are immutable"),
    ("and never replaced or removed", "a rule: the telemetry registry only grows (A1.12)"),
    ("chosen before a run and never changes", "a rule: a mass is fixed during a run (A2.1)"),
    ("setRowVisible(row, not vector)", "Python's not"),
    (
        "They are never the subject of a sentence and never stand in for the statement.",
        "the style sheet's own rule",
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
        name.startswith("docs/guide/pages/") or name == "docs/guide/index.template.html"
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
    allowed = [snippet for snippet, _ in ALLOW]
    found = []
    for name in _files():
        text = (ROOT / name).read_text(encoding="utf-8")
        folded, origin = _folded(text)
        for match in RULE.finditer(folded):
            start, end = match.span()
            if any(
                snippet.find(match.group(0)) >= 0
                and folded.find(snippet, max(0, start - len(snippet)), end + len(snippet)) >= 0
                for snippet in allowed
            ):
                continue
            context = folded[max(0, start - 50) : end + 30].replace("\n", " ")
            found.append((name, text.count("\n", 0, origin[start]) + 1, match.group(0), context))
    return found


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
