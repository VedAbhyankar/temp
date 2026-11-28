"""The docs/ layout as a script: every path under docs/ moves to its new home, and every reference to a moved path is rewritten.

    python tools/docs_layout.py              move every file, rewrite every reference
    python tools/docs_layout.py --dry-run    say what would change, change nothing
    python tools/docs_layout.py --table      print the table as Markdown rows, with the file count of each row

LAYOUT is the whole decision. A row maps a folder (every file beneath it keeps its path inside the folder) or one
file to its new home, and gives its reason in one line. A row for a file beats the row of its folder. Every tracked
file under docs/ must fall under a row; a file that falls under none stops the script. The script is re-runnable and
idempotent: a second run finds every file at its home and every reference rewritten, and changes nothing.

What it does, in order:

1. checks that every tracked file under docs/ falls under a row of LAYOUT;
2. rewrites, in memory, every tracked text file that names a moved path: a relative link in Markdown or HTML
   (`](...)`, `href`, `src`) that resolves to a moved file, a repository path `docs/...` in text, and the
   `"docs" / "name"` and `"docs", "name"` forms in code;
3. `git mv`s each file to its home, and writes the rewritten text there.

Two kinds of file keep their text: this script, whose table holds the old paths, and the archive (docs/project/plans/
archive/), whose plans are the record of how they were written. Standard library only.
"""

import argparse
import posixpath
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# fmt: off
# LAYOUT-BEGIN
# (old folder or file, new folder or file, why). A folder row moves every file beneath it.
LAYOUT = [
    ("docs/ASSUMPTIONS.md", "docs/notes/ASSUMPTIONS.md", "the index of every tier's assumptions, generated from the registries: part of the engineering record"),
    ("docs/RIGOR_AUDIT.md", "docs/notes/RIGOR_AUDIT.md", "the findings of the rigour audit, written by tools/rigor_audit.py: part of the engineering record"),
    ("docs/UNIVERSES.md", "docs/notes/UNIVERSES.md", "the alternate universes and the law each one bends: part of the engineering record"),
    ("docs/tier_notes", "docs/notes/tier_notes", "the lessons of each tier: the engineering record each tier is judged by"),
    ("docs/assumptions", "docs/notes/assumptions", "the per-tier assumption tables, generated from the registries: part of the engineering record"),
    ("docs/rigor", "docs/notes/rigor", "the per-tier rigour audits: part of the engineering record"),
    ("docs/walkthrough", "docs/lab/walkthrough", "the walkthrough of each tier's runs: read at the sandbox beside the presets"),
    ("docs/guide", "docs/lab/guide", "the guide pages and their build output, built by tools/build_guide.py: read at the sandbox"),
    ("docs/assets", "docs/lab/assets", "the recorded sweep and the figure of the Tier 13a cylinder preset: the sandbox's data, shown with the preset"),
    ("docs/lab", "docs/lab", "unchanged: the lab's own notes on performance, language coverage and feedback"),
    ("docs/history", "docs/book/history", "the road-tree of physics is the book's history: built by tools/build_history.py and read beside the book"),
    ("docs/book", "docs/book", "unchanged: the book, its sources, its build and its data"),
    ("docs/guides", "docs/guides", "unchanged: the guides, the project's binding rules"),
    ("docs/plans", "docs/project/plans", "how the project is run: plans, status, decisions and the owner's notes"),
    ("docs/plans/tier8.md", "docs/project/plans/archive/tier8.md", "archived: Tier 8 is on main and its plan is the record of a closed tier"),
    ("docs/plans/tier9.md", "docs/project/plans/archive/tier9.md", "archived: Tier 9 is on main and its plan is the record of a closed tier"),
    ("docs/plans/tier10.md", "docs/project/plans/archive/tier10.md", "archived: Tier 10 is on main and its plan is the record of a closed tier"),
    ("docs/plans/tier11a.md", "docs/project/plans/archive/tier11a.md", "archived: Tier 11a is on main and its plan is the record of a closed tier"),
    ("docs/plans/tier11b.md", "docs/project/plans/archive/tier11b.md", "archived: Tier 11b is on main and its plan is the record of a closed tier"),
    ("docs/plans/tier11c.md", "docs/project/plans/archive/tier11c.md", "archived: Tier 11c is on main and its plan is the record of a closed tier"),
    ("docs/plans/tier11d.md", "docs/project/plans/archive/tier11d.md", "archived: Tier 11d is on main and its plan is the record of a closed tier"),
    ("docs/plans/tier12.md", "docs/project/plans/archive/tier12.md", "archived: Tier 12 is on main and its plan is the record of a closed tier"),
    ("docs/plans/tier13b.md", "docs/project/plans/archive/tier13b.md", "archived: Tier 13b is on main and its plan is the record of a closed tier"),
    ("docs/plans/next_session.md", "docs/project/plans/archive/next_session.md", "archived: the handoff prompt of the session of 2026-10-13, which has run"),
    ("docs/reviews", "docs/project/reviews", "the reviews of finished work: how the project is run and checked"),
    ("docs/sources", "docs/project/sources", "the source register and the list of unverified sources: how the research is run"),
    ("docs/reference", "docs/project/reference", "the owner's reference style guides, kept as given: how the project is run"),
    ("docs/README.md", "docs/README.md", "unchanged: the sitemap of docs/"),
    ("docs/notes", "docs/notes", "unchanged: the engineering record's own README and its folders"),
    ("docs/project", "docs/project", "unchanged: how the project is run, and its own README"),
]
# LAYOUT-END
# fmt: on

RULES = {old: new for old, new, _ in LAYOUT}
ARCHIVE = "docs/project/plans/archive"
SKIP = {"tools/docs_layout.py"}
TEXT_SUFFIXES = {".py", ".md", ".html", ".json", ".yml", ".yaml", ".sh", ".js", ".css", ".txt", ".svg"}
LINK_SUFFIXES = {".md", ".html"}
TOKEN_RE = re.compile(r"(?<![\w.-])docs/[A-Za-z0-9_./\-]*")
CODE_RE = re.compile(r"\"docs\"((?:\s*[/,]\s*\"[A-Za-z0-9_.\-]+\")+)")
SEGMENT_RE = re.compile(r"([/,])\s*\"([A-Za-z0-9_.\-]+)\"")
LINK_RE = re.compile(r"""\]\((?P<md>[^)\s]+)\)|\b(?:href|src)=(?P<q>["'])(?P<html>[^"']+?)(?P=q)""")


def run(*command):
    return subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True).stdout


def rule_of(path):
    """The row of LAYOUT that holds a path: its own row, or the row of its longest folder; None if no row holds it."""
    parts = path.split("/")
    for depth in range(len(parts), 0, -1):
        key = "/".join(parts[:depth])
        if key in RULES:
            return key
    return None


def home(path):
    """The new home of a path; a path under no row (outside docs/) stays where it is."""
    key = rule_of(path)
    if key is None:
        return path
    return RULES[key] + path[len(key):]


def rewrite_token(match):
    token = match.group(0)
    core = token.rstrip("./")
    new = home(core)
    return new + token[len(core):] if new != core else token


def rewrite_code(match):
    segments = SEGMENT_RE.findall(match.group(1))
    old = "docs/" + "/".join(name for _, name in segments)
    new = home(old)
    if new == old:
        return match.group(0)
    out = '"docs"'
    for index, name in enumerate(new.split("/")[1:]):
        separator = segments[min(index, len(segments) - 1)][0]
        out += f' / "{name}"' if separator == "/" else f', "{name}"'
    return out


def rewrite_links(text, source_old, source_new, exists):
    """Relative links that resolve to a moved path, re-expressed from the file's new folder."""

    def fix(match):
        target = match.group("md") if match.group("md") is not None else match.group("html")
        if re.match(r"[A-Za-z][\w+.-]*:", target) or target.startswith(("#", "/")):
            return match.group(0)
        body = re.match(r"([^#?]*)(.*)$", target)
        path, rest = body.group(1), body.group(2)
        bare = path.rstrip("/")
        if not bare:
            return match.group(0)
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source_old), bare))
        if resolved.startswith("..") or not exists(resolved):
            return match.group(0)
        new_rel = posixpath.relpath(home(resolved), posixpath.dirname(source_new) or ".")
        if new_rel == posixpath.normpath(bare):
            return match.group(0)
        new_target = new_rel + ("/" if path.endswith("/") else "") + rest
        if match.group("md") is not None:
            return f"]({new_target})"
        attribute = match.group(0).split("=")[0]
        return f"{attribute}={match.group('q')}{new_target}{match.group('q')}"

    return LINK_RE.sub(fix, text)


def rewrite_text(text, source_old, source_new, exists):
    if Path(source_old).suffix in LINK_SUFFIXES:
        text = rewrite_links(text, source_old, source_new, exists)
    text = TOKEN_RE.sub(rewrite_token, text)
    return CODE_RE.sub(rewrite_code, text)


def tracked():
    return [p for p in run("git", "ls-files", "-z").split("\0") if p]


def counts(docs):
    """How many tracked files each row holds."""
    held = {key: 0 for key in RULES}
    for path in docs:
        held[rule_of(path)] += 1
    return held


def table(docs):
    held = counts(docs)
    print("| Old | New | Files | Why |")
    print("| --- | --- | ---: | --- |")
    for old, new, why in LAYOUT:
        print(f"| `{old}` | `{new}` | {held[old]} | {why} |")
    places = {}
    for path in docs:
        place = "/".join(home(path).split("/")[:2]) if home(path).count("/") >= 2 else home(path)
        places[place] = places.get(place, 0) + 1
    print()
    for place in sorted(places):
        print(f"`{place}`: {places[place]} files")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--dry-run", action="store_true", help="say what would change, change nothing")
    parser.add_argument("--table", action="store_true", help="print the table as Markdown rows")
    arguments = parser.parse_args()

    files = tracked()
    docs = [path for path in files if path.startswith("docs/")]
    uncovered = [path for path in docs if rule_of(path) is None]
    if uncovered:
        raise SystemExit(f"no row of LAYOUT holds: {', '.join(uncovered)}")
    if arguments.table:
        table(docs)
        return

    existing = set(files)
    for path in files:
        parts = path.split("/")
        existing.update("/".join(parts[:depth]) for depth in range(1, len(parts)))

    def exists(path):
        return path in existing

    moves = [(path, home(path)) for path in docs if home(path) != path]
    rewritten = {}
    for path in files:
        suffix = Path(path).suffix
        if suffix not in TEXT_SUFFIXES or path in SKIP or home(path).startswith(ARCHIVE + "/"):
            continue
        if path.startswith(ARCHIVE + "/"):
            continue
        source = (ROOT / path).read_text(encoding="utf-8")
        text = rewrite_text(source, path, home(path), exists)
        if text != source or path != home(path):
            rewritten[path] = text
    print(f"{len(moves)} files to move; {sum(1 for p, t in rewritten.items() if (ROOT / p).read_text(encoding='utf-8') != t)} text files to rewrite")
    if arguments.dry_run:
        return

    for old, new in moves:
        (ROOT / new).parent.mkdir(parents=True, exist_ok=True)
        run("git", "mv", old, new)
    for old, text in rewritten.items():
        target = ROOT / home(old)
        if target.read_text(encoding="utf-8") != text:
            target.write_text(text, encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
