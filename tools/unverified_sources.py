#!/usr/bin/env python3
"""The sources that could not be verified, listed so that the owner can find each one.

    python3 tools/unverified_sources.py build      writes docs/sources/UNVERIFIED.md

The files are read through git, from a list of refs (default: HEAD, origin/wip/history-skeleton and every
origin/wip/history-skel-lane* branch). Each path is taken from the first ref in the list that holds it. The scan
reads the Markdown under docs/, and each line that contains "unverified" is an entry. It reads the rows of
docs/sources/TO_READ.md whose state is "out", "unread", "to read" or "untraced" as entries too. Only Markdown is
read, so the HTML pages of docs/history are not. Standard library only.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
OUT = "docs/sources/UNVERIFIED.md"
TO_READ = "docs/sources/TO_READ.md"
HEAD = "HEAD"
SKELETON = "origin/wip/history-skeleton"
LANE_BRANCHES = "origin/wip/history-skel-lane"
NODES = "docs/history/nodes/"
GENERATED = re.compile(r"\A<!--\s*generated", re.IGNORECASE)
UNVERIFIED = re.compile(r"unverified", re.IGNORECASE)
STATE = re.compile(r"(out|unread|to read|untraced)\b", re.IGNORECASE)
SENTENCE_END = re.compile(r"(?<=[.;])\s+")
# A link's target or a DOI may hold one pair of balanced parentheses, as DOIs of journals with a page code do.
BALANCED = r"(?:[^\s()\[\]|<>\"'`]|\([^\s()]*\))"
LINK = re.compile(r"\[([^\]]*)\]\(" + BALANCED + r"*\)")
URL = re.compile(r"https?://" + BALANCED + r"+")
DOI = re.compile(r"\bdoi[:\s]*(10\.\d{4,9}/" + BALANCED + r"+)", re.IGNORECASE)
TABLE_SEPARATOR = re.compile(r"^\s*\|?\s*:?-{3,}")
CITED = re.compile(
    r"\(\s*(?:1[4-9]|20)\d\d\b|, (?:1[4-9]|20)\d\d\b|\bet al\.|\*[A-Z][^*\n]*\*|https?://|\bdoi\b",
    re.IGNORECASE,
)
AREAS = {
    "history": "History road-tree nodes, by lane folder",
    "plans": "Tier plans and registers",
    "notes": "Tier notes",
    "book": "Book dossiers",
    "to_read": "Figures still to read from TO_READ.md",
    "other": "Other documents",
}
INTRO = (
    "This list names every source the project could not verify when it was written. Each entry is a line of a "
    "Markdown file under docs/ that says a work is unverified, or a row of `docs/sources/TO_READ.md` whose state "
    "is out, unread, to read or untraced. The Work column gives the citation as the line gives it, and the "
    "What was not verified column gives the claim the line leaves open. The owner can find the document behind "
    "an entry, read it, and tick the Found column. Lines from a branch other than HEAD name that branch in the "
    "Where column."
)
REBUILD = (
    "This page is built by a script, so changes made here are lost at the next build. To rebuild it, run "
    "`python3 tools/unverified_sources.py build` from the repository root, after changing the sources."
)
PLACE = (
    "When a scan or a PDF of a source is found, place it in `docs/sources/` and name it after the entry's Entry "
    "id, with its extension (for example, `history-nodes-1-heavens-aryabhatiya-1.pdf`). The agents read the files "
    "there."
)


class Entry(NamedTuple):
    id: str
    area: str
    group: str
    work: str
    claim: str
    links: tuple
    path: str
    line: int
    ref: str


def git(*args):
    """The output of a git command, run in the repository, as text."""
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True)
    return result.stdout.decode("utf-8", errors="replace")


def default_refs():
    """HEAD, the skeleton branch, then every lane branch in name order."""
    branches = git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/wip/").split()
    lanes = sorted(name for name in branches if name.startswith(LANE_BRANCHES))
    return [HEAD, SKELETON, *lanes]


def checked_refs(refs):
    """The refs, each confirmed to name a commit; an unknown ref stops the build."""
    for ref in refs:
        try:
            git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
        except subprocess.CalledProcessError:
            sys.exit(f"unverified_sources: the ref {ref} does not exist; fetch it or pass --refs")
    return refs


def wanted(path):
    """Whether the scan reads a path: the Markdown under docs/, and TO_READ."""
    if path == TO_READ:
        return True
    return path.startswith("docs/") and path.endswith(".md") and path != OUT


def read_sources(refs):
    """Each wanted file as (path, ref, text), taken from the first ref in refs that holds it."""
    chosen = {}
    for ref in refs:
        for path in git("ls-tree", "-r", "--name-only", ref).splitlines():
            if wanted(path) and path not in chosen:
                chosen[path] = ref
    sources = []
    for path in sorted(chosen):
        text = git("show", f"{chosen[path]}:{path}")
        if not GENERATED.match(text):
            sources.append((path, chosen[path], text))
    return sources


def plain(text):
    """The text of a line with its Markdown links reduced to their labels and its list mark removed.

    A source's own "X, not Y" phrasing is stated positively here, as docs/STYLE.md asks: ", not read" becomes
    ", unread", which keeps the line's meaning.
    """
    text = LINK.sub(r"\1", text.replace("\\|", "|"))
    text = re.sub(r"^\s*(?:#+\s+|[-+]\s+|\d+[.)]\s+)", "", text)
    text = re.sub(r", not read\b", ", unread", text)
    return " ".join(text.split())


def links_of(line):
    """The links the line already gives: its URLs, and its DOIs as doi.org links."""
    found = [url.rstrip(".,;:") for url in URL.findall(line)]
    found += ["https://doi.org/" + doi.rstrip(".,;:") for doi in DOI.findall(line)]
    return tuple(dict.fromkeys(found))


def table_rows(lines):
    """Each table row as (line number, its cells, the header's cells in lower case or None)."""
    header = None
    for number, line in enumerate(lines, 1):
        if not line.lstrip().startswith("|"):
            header = None
            continue
        if TABLE_SEPARATOR.match(line):
            continue
        body = line.strip()[1:]
        if body.endswith("|") and not body.endswith("\\|"):
            body = body[:-1]
        cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", body)]
        following = lines[number] if number < len(lines) else ""
        if TABLE_SEPARATOR.match(following):
            header = [cell.lower() for cell in cells]
            continue
        yield number, cells, header


def table_fields(cells, header):
    """The work, the claim and the note of a table row, each column read by its header's words.

    A column headed Register, Id or Scenario labels the row; one whose heading names a figure, what is missing or a
    claim holds the claim; one headed Source, Reference, Work or Citation holds the work; any other column (a state,
    a reason) is a note. With no work column, the work is the whole row.
    """
    label, work, claim, note = [], [], [], []
    for index, cell in enumerate(cells):
        name = header[index] if header and index < len(header) else ""
        text = plain(cell)
        if not text:
            continue
        if re.fullmatch(r"register|id|scenario", name):
            label.append(text)
        elif re.search(r"figure|missing|claim", name):
            claim.append(text)
        elif re.match(r"source|reference|work|citation", name):
            work.append(text)
        else:
            note.append(text)
    if not work:
        work = [plain(" · ".join(cell for cell in cells if cell))]
    return " ".join(work), " ".join(label), " ".join(claim), "; ".join(note)


def prose_fields(line):
    """The work and the claim of a prose line: its sentences that cite a work or say it is unverified, and the latter.

    A prose line may hold a whole paragraph, so the work is the citing sentences only: a year in parentheses or
    after a comma, a titled work in italics, "et al.", a URL or a DOI.
    """
    sentences = SENTENCE_END.split(plain(line))
    keep = [
        sentence for sentence in sentences if UNVERIFIED.search(sentence) or CITED.search(sentence)
    ]
    marked = [sentence for sentence in sentences if UNVERIFIED.search(sentence)]
    return " ".join(keep), " ".join(marked)


def area_of(path):
    """The area a path belongs to, and its group name within the area."""
    if path == TO_READ:
        return "to_read", path
    if path.startswith(NODES):
        return "history", path.split("/")[3]
    if path.startswith("docs/history/"):
        return "history", path
    if path.startswith("docs/plans/"):
        return "plans", path
    if path.startswith("docs/tier_notes/"):
        return "notes", path
    if path.startswith("docs/book/"):
        return "book", path
    return "other", path


def slug(path):
    """A path as a file-name stem: docs/ dropped, every other run of characters but letters and digits made a dash."""
    stem = path[len("docs/") :] if path.startswith("docs/") else path
    stem = stem[: -len(".md")] if stem.endswith(".md") else stem
    return re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")


def entries_of(path, ref, text):
    """The entries a file gives, in line order, each with its area, group, work, claim and links."""
    lines = text.splitlines()
    rows = {number: (cells, header) for number, cells, header in table_rows(lines)}
    area, group = area_of(path)
    entries = []
    heading = ""
    for number, line in enumerate(lines, 1):
        if line.startswith("## "):
            heading = line[3:].strip()
        if number in rows:
            cells, header = rows[number]
            state = (
                path == TO_READ
                and header is not None
                and "state" in header
                and (
                    header.index("state") < len(cells)
                    and STATE.match(cells[header.index("state")].strip())
                )
            )
            if not (state or UNVERIFIED.search(line)):
                continue
            work, label, claim, note = table_fields(cells, header)
            claim = claim or " ".join(plain(cell) for cell in cells if UNVERIFIED.search(cell))
            head = f"{label}: {claim}" if label and claim else label or claim
            claim = f"{head} [{note}]" if note and head else head or note
        else:
            if not UNVERIFIED.search(line):
                continue
            work, claim = prose_fields(line)
        entries.append((number, work, claim, links_of(line)))
    name_group = heading if path == TO_READ else group
    return [
        Entry(
            id=f"{slug(path)}-{index}",
            area=area,
            group=name_group,
            work=work,
            claim=claim,
            links=links,
            path=path,
            line=number,
            ref=ref,
        )
        for index, (number, work, claim, links) in enumerate(entries, 1)
    ]


def group_order(name):
    """Groups read in lane order: a numbered lane folder by its number, other groups by name after them."""
    head = name.split("-")[0]
    return (0, int(head), name) if head.isdigit() else (1, 0, name)


def esc(text):
    """A cell's text with its pipes escaped."""
    return text.replace("|", "\\|")


def render(entries):
    """The page: the intro, a count per area, then one table per group in each area."""
    counts = {area: 0 for area in AREAS}
    for entry in entries:
        counts[entry.area] += 1
    out = [
        "# Sources that could not be verified",
        "",
        INTRO,
        "",
        REBUILD,
        "",
        PLACE,
        "",
        "| Area | Entries |",
        "| --- | --- |",
    ]
    out += [f"| {AREAS[area]} | {counts[area]} |" for area in AREAS]
    out += [f"| Total | {len(entries)} |", ""]
    for area in AREAS:
        mine = [entry for entry in entries if entry.area == area]
        if not mine:
            continue
        out += [f"## {AREAS[area]}", ""]
        for group in sorted({entry.group for entry in mine}, key=group_order):
            out += [f"### {group}", ""]
            out += [
                "| Entry | Work cited, as the line gives it | What was not verified | Link on the line | Where | Found |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
            for entry in (e for e in mine if e.group == group):
                where = f"{entry.path}, line {entry.line}"
                if entry.ref != HEAD:
                    where += f", on {entry.ref}"
                links = " ".join(entry.links)
                out.append(
                    f"| {entry.id} | {esc(entry.work)} | {esc(entry.claim)} | {esc(links)} | {esc(where)} |  |"
                )
            out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def build(refs):
    """Writes docs/sources/UNVERIFIED.md and prints the entries per area."""
    refs = checked_refs(refs)
    entries = []
    for path, ref, text in read_sources(refs):
        entries += entries_of(path, ref, text)
    (ROOT / OUT).write_text(render(entries), encoding="utf-8")
    for area, title in AREAS.items():
        print(f"{title}: {sum(1 for e in entries if e.area == area)}")
    print(f"total: {len(entries)}; wrote {OUT}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="List the sources that could not be verified.")
    commands = parser.add_subparsers(dest="command", required=True)
    cmd = commands.add_parser("build", help="write docs/sources/UNVERIFIED.md")
    cmd.add_argument(
        "--refs",
        nargs="+",
        help="the refs to read, the first holding a file wins (default: HEAD, the skeleton, the lane branches)",
    )
    args = parser.parse_args(argv)
    build(args.refs or default_refs())


if __name__ == "__main__":
    main()
