#!/usr/bin/env python3
"""The sources that could not be verified, listed so that the owner can find each document.

    python3 tools/book/unverified_sources.py build      writes docs/project/sources/UNVERIFIED.md

The files are read through git, from a list of refs (default: HEAD, origin/wip/history-skeleton and every
origin/wip/history-skel-lane* branch). Each path is taken from the first ref in the list that holds it. The scan
reads the Markdown under docs/ and the rows of docs/project/sources/TO_READ.md whose state is "out", "unread", "to read"
or "untraced". It also reads the register rows of the tier plans, docs/project/plans/tier*.md: a table whose first column is
Id and that has a Source column, and a row with a cell that says "unverified", "to read", "unread", "out", "untraced"
or "search summar". Such a row gives its Source cell as a work, and its figure or claim cell as the claim it would
settle. The scan finds two things: the works that could not be opened, once each across the files (a bullet of a
Sources or References section marked unverified, a TO_READ row's source, a plan register row's source, or a work a
sentence names as unopened), and the sentences that say a claim is unverified. A plan's work that matches a work
already listed, by its text or its DOI, is merged into that work. Only Markdown is read, so the HTML pages of
docs/book/history are not. Standard library only.
"""

import argparse
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
OUT = "docs/project/sources/UNVERIFIED.md"
TO_READ = "docs/project/sources/TO_READ.md"
HEAD = "HEAD"
SKELETON = "origin/wip/history-skeleton"
LANE_BRANCHES = "origin/wip/history-skel-lane"
NODES = "docs/book/history/nodes/"
GENERATED = re.compile(r"\A<!--\s*generated", re.IGNORECASE)
UNVERIFIED = re.compile(r"unverified", re.IGNORECASE)
STATE = re.compile(r"(out|unread|to read|untraced)\b", re.IGNORECASE)
TIER_PLAN = re.compile(r"docs/project/plans/tier\d")
# A register row is open when one of its cells holds an open state. A Source cell that names no work ("—",
# "unidentified", "a search summary whose source was not identified") gives no document to find.
REGISTER_OPEN = re.compile(r"\b(unverified|to read|unread|out|untraced|search summar)", re.IGNORECASE)
NO_WORK = re.compile(
    r"[\W_]*\Z|the same\b|.*\b(unidentified|not identified|untraced|not traced)\b", re.IGNORECASE
)
DOI_LINK = re.compile(r"doi\.org/(10\.\S+)", re.IGNORECASE)
SOURCES_HEADING = re.compile(r"sources|references|bibliograph", re.IGNORECASE)
# A sentence ends at a full stop, a "!" or a "?" before a capital, a bracket, a quotation mark, an asterisk or a
# digit. A full stop after an abbreviation (Phys. Rev., J. Acoust.) does not end one.
SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\[\"“*\d])")
ABBREVIATION_END = re.compile(
    r"\b(?:[A-Z]|Phys|Rev|Am|Acad|Sci|Proc|Soc|Lett|Ann|Eur|Astron|Hist|Math|Mech|Trans|Nat|Imp|Comment|Brit"
    r"|Inst|Fr|Ed|vol|ed|al|pp|no|St|Dr|Mr|Co|Ltd|Inc|Cf|cf|eds|trans|Bull|Rep|Ser|Vol|Nr)\.$"
)
FRAGMENT = 30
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
# The note an entry gives in parentheses, "(unverified: the full text was not opened)".
NOTE = re.compile(r"\(\s*[^()]*unverified[^()]*\)", re.IGNORECASE)
# A work a sentence names as unopened: "since Smith's 1996 translation could not be opened".
SINCE = re.compile(
    r",?\s*\b(?:since|because)\s+(.+?)\s+(?:could not be opened|was not opened|was not read|has no text)\b",
    re.IGNORECASE,
)
UNOPENED = re.compile(r"could not be opened|not opened|not read|no text", re.IGNORECASE)
AREAS = {
    "history": "History road-tree nodes, by lane folder",
    "plans": "Tier plans and registers",
    "notes": "Tier notes",
    "book": "Book dossiers",
    "to_read": "Figures still to read from TO_READ.md",
    "other": "Other documents",
}
TITLE = "Sources that could not be verified"
INTRO = (
    "This list names the sources that the project could not verify, in two parts. Part 1 helps the owner find "
    "the documents. It gives one row for each work, with the claim that the work would settle and the files that "
    "cite it. Part 2 gives the claims. It quotes each sentence that calls a claim unverified, with its file and line. "
    "The counts table gives the works and the claims of each area, and counts a work once, in its first area."
)
REBUILD = (
    "A script writes this page, and the next build removes changes that you make here. To build it again, run "
    "`python3 tools/book/unverified_sources.py build` from the root of the repository."
)
PLACE = (
    "When you find a scan or a PDF of a work, put it in `docs/project/sources/`. Give it the Entry id of the work "
    "in Part 1 and its extension (for example, `the-aryabhatiya-of-aryabhata-clark-1930.pdf`). The agents read the "
    "files there."
)


class Mention(NamedTuple):
    """A work a place in a file names as unopened, with the claim it would settle and the links on the line."""

    area: str
    work: str
    why: str
    links: tuple
    path: str
    ref: str
    register: str = ""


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


def fold(text):
    """Text with its accents removed, as plain ASCII."""
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")


def clean(text):
    """Text with its spaces collapsed, and no space before a mark of punctuation."""
    text = " ".join(text.split())
    return re.sub(r"\s+([,.;:)])", r"\1", text).strip()


def shorten(text, limit=200):
    """The text in at most about limit characters, cut at a word and ended with dots when it is cut."""
    text = clean(text)
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."


def plain(text):
    """The text of a line with its Markdown links reduced to their labels and its list mark removed.

    A source's own "X, not Y" phrasing is stated positively here, as docs/guides/project-style.md asks: ", not read" becomes
    ", unread", which keeps the line's meaning.
    """
    text = LINK.sub(r"\1", text.replace("\\|", "|"))
    text = re.sub(r"^\s*(?:#+\s+|[-+]\s+|\d+[.)]\s+)", "", text)
    text = re.sub(r", not read\b", ", unread", text)
    return clean(text)


def links_of(line):
    """The links the line already gives: its URLs, and its DOIs as doi.org links."""
    found = [url.rstrip(".,;:") for url in URL.findall(line)]
    found += ["https://doi.org/" + doi.rstrip(".,;:") for doi in DOI.findall(line)]
    return tuple(dict.fromkeys(found))


def sentences(text):
    """The sentences of a plain text. A fragment under FRAGMENT characters is joined to its neighbour."""
    found, start = [], 0
    for match in SENTENCE_BREAK.finditer(text):
        if ABBREVIATION_END.search(text[start : match.start()]):
            continue
        found.append(text[start : match.start()])
        start = match.end()
    found.append(text[start:])
    merged = []
    for part in (clean(piece) for piece in found):
        if not part:
            continue
        if merged and (len(merged[-1]) < FRAGMENT or len(part) < FRAGMENT):
            merged[-1] = f"{merged[-1]} {part}"
        else:
            merged.append(part)
    return merged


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


def is_state_row(path, cells, header):
    """Whether a row of TO_READ has a state among out, unread, to read and untraced."""
    if path != TO_READ or header is None or "state" not in header:
        return False
    index = header.index("state")
    return index < len(cells) and bool(STATE.match(cells[index].strip()))


def table_fields(cells, header):
    """The work, the label, the claim and the note of a TO_READ-style row, each column read by its header's words.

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


def is_register_row(path, cells, header):
    """Whether a row is a register row of a tier plan: Id first, a Source column, and an open cell."""
    return (
        TIER_PLAN.match(path) is not None
        and header is not None
        and header[:1] == ["id"]
        and any(re.match(r"source|reference|work|citation", name) for name in header)
        and any(REGISTER_OPEN.search(cell) for cell in cells)
    )


def register_fields(cells, header):
    """The work (the Source cell), the register id and the claim (the figure or claim cell) of a register row."""
    label, work, claim = "", "", ""
    for index, cell in enumerate(cells):
        name = header[index] if index < len(header) else ""
        text = plain(cell)
        if name == "id":
            label = text
        elif re.search(r"figure|missing|claim", name):
            claim = text
        elif re.match(r"source|reference|work|citation", name):
            work = text
    return work, label, claim


def work_and_why(sentence):
    """The work a sentence names as unopened, or None, and the claim the sentence makes without that work."""
    match = SINCE.search(sentence)
    if match:
        # A named work has a capital letter (Smith's, Graham); "the text" and "its text" name no document.
        work = clean(match.group(1))
        if re.search(r"[A-Z]", work) and len(work) >= 8:
            return work, clean(sentence[: match.start()] + sentence[match.end() :])
        return None, clean(sentence)
    note = NOTE.search(sentence)
    if note and note.start() > 0 and UNOPENED.search(sentence) and CITED.search(sentence):
        work = clean(URL.sub("", sentence[: note.start()])).rstrip(":").strip()
        if len(work) >= 15:
            return work, clean(sentence[note.start() :])
    return None, clean(sentence)


def bullet_fields(line):
    """The work a bullet of a Sources section names, minus its unverified note, and the note as the claim."""
    text = plain(line)
    note = NOTE.search(text)
    body = NOTE.sub("", text)
    kept = [part for part in sentences(clean(body)) if not UNVERIFIED.search(part)]
    why = (
        note.group(0).strip("()")
        if note
        else " ".join(part for part in sentences(text) if UNVERIFIED.search(part))
    )
    return clean(" ".join(kept)).rstrip("."), clean(why)


def scan_file(path, ref, text):
    """The mentions of unopened works a file gives, and its claims as (line, sentence), in line order."""
    lines = text.splitlines()
    rows = {number: (cells, header) for number, cells, header in table_rows(lines)}
    area = area_of(path)
    mentions, claims = [], []
    in_sources = False
    previous_work = previous_register = ""
    for number, line in enumerate(lines, 1):
        if line.startswith("#"):
            in_sources = bool(SOURCES_HEADING.search(line))
        links = links_of(line)
        if number in rows:
            cells, header = rows[number]
            if is_register_row(path, cells, header):
                work, label, claim = register_fields(cells, header)
                # "the same" names the work of the row above, as the TO_READ tables do.
                if re.match(r"the same\b", work, re.IGNORECASE) and previous_register:
                    work = previous_register
                if work and not NO_WORK.match(work):
                    previous_register = work
                    # A row whose id is a dash is cited by its line in the plan.
                    register = label if label and not NO_WORK.match(label) else f"line {number}"
                    mentions.append(Mention(area, work, shorten(claim), links, path, ref, register))
            if is_state_row(path, cells, header):
                work, label, claim, note = table_fields(cells, header)
                why = f"{label}: {claim}" if label and claim else label or claim or note
                # "the same" and "the same Scholium" name the work of the row above, so they take its name.
                if re.match(r"the same\b", work, re.IGNORECASE) and previous_work:
                    work = f"{previous_work} ({work})"
                elif work:
                    previous_work = work
                if work:
                    mentions.append(Mention(area, work, shorten(why), links, path, ref))
            if not UNVERIFIED.search(line):
                continue
            source = " ".join(plain(cell) for cell in cells if cell)
        else:
            if not UNVERIFIED.search(line):
                continue
            if in_sources and line.startswith("- "):
                work, why = bullet_fields(line)
                if work:
                    mentions.append(Mention(area, work, shorten(why), links, path, ref))
                claims.append((number, plain(line)))
                continue
            source = plain(line)
        for sentence in sentences(source):
            if not UNVERIFIED.search(sentence):
                continue
            claims.append((number, sentence))
            work, why = work_and_why(sentence)
            if work:
                mentions.append(Mention(area, work, shorten(why), links, path, ref))
    return mentions, claims


def area_of(path):
    """The area a path belongs to."""
    if path == TO_READ:
        return "to_read"
    if path.startswith("docs/book/history/"):
        return "history"
    if path.startswith("docs/project/plans/"):
        return "plans"
    if path.startswith("docs/notes/tier_notes/"):
        return "notes"
    if path.startswith("docs/book/"):
        return "book"
    return "other"


def doi_of(link):
    """The DOI a doi.org link names, lower case, or None."""
    match = DOI_LINK.search(link)
    return match.group(1).rstrip(".,;:)").lower() if match else None


def citation_of(mention):
    """The file a mention comes from, with its ref when that is not HEAD and its register id when it has one."""
    notes = [] if mention.ref == HEAD else [mention.ref]
    if mention.register:
        notes.append(mention.register)
    return f"{mention.path} ({', '.join(notes)})" if notes else mention.path


def collect(sources):
    """The distinct works, each with the files that cite it, and every claim, from every file read.

    The plans come last, so that a work a plan's register shares with a work already listed (by its text, or by its
    DOI) is merged into that work, and cited there.
    """
    works, claims, by_doi = {}, [], {}
    for path, ref, text in sorted(sources, key=lambda source: area_of(source[0]) == "plans"):
        mentions, found = scan_file(path, ref, text)
        for number, sentence in found:
            claims.append((area_of(path), path, ref, number, sentence))
        for mention in mentions:
            dois = [doi for doi in map(doi_of, mention.links) if doi]
            key = re.sub(r"[^a-z0-9]", "", fold(mention.work).lower())
            if key not in works:
                key = next((by_doi[doi] for doi in dois if doi in by_doi), key)
            record = works.get(key)
            if record is None:
                record = works[key] = {
                    "area": mention.area,
                    "work": mention.work,
                    "why": mention.why,
                    "links": [],
                    "cited": [],
                }
            for doi in dois:
                by_doi.setdefault(doi, key)
            record["links"] += [link for link in mention.links if link not in record["links"]]
            citation = citation_of(mention)
            if citation not in record["cited"]:
                record["cited"].append(citation)
    return works, claims


def assign_ids(works):
    """A stable, file-name-safe id for each work: its words folded to a dash-joined slug, numbered when repeated."""
    counts = {}
    for record in works.values():
        base = (
            re.sub(r"[^a-z0-9]+", "-", fold(record["work"]).lower()).strip("-")[:60].rstrip("-")
            or "work"
        )
        counts[base] = counts.get(base, 0) + 1
        record["id"] = base if counts[base] == 1 else f"{base}-{counts[base]}"


def esc(text):
    """A cell's text with its pipes escaped."""
    return text.replace("|", "\\|")


def render(works, claims):
    """The page: the intro, the counts, Part 1 (the works to find) and Part 2 (the claims, by file)."""
    order = list(AREAS)
    work_counts = {area: 0 for area in AREAS}
    claim_counts = {area: 0 for area in AREAS}
    for record in works.values():
        work_counts[record["area"]] += 1
    for area, *_ in claims:
        claim_counts[area] += 1
    out = [f"# {TITLE}", "", INTRO, "", REBUILD, "", PLACE, "", "## Counts", ""]
    out += ["| Area | Works | Claims left open |", "| --- | ---: | ---: |"]
    out += [f"| {AREAS[area]} | {work_counts[area]} | {claim_counts[area]} |" for area in order]
    out += [f"| Total | {len(works)} | {len(claims)} |", ""]
    out += ["## Part 1: Documents to find", ""]
    out += [
        "| Entry id | Work (author, title, year as written) | Why it is needed | Link tried | Cited in | Found |"
    ]
    out += ["| --- | --- | --- | --- | --- | --- |"]
    for record in sorted(works.values(), key=lambda r: order.index(r["area"])):
        out.append(
            f"| {record['id']} | {esc(record['work'])} | {esc(record['why'])} "
            f"| {esc(' '.join(record['links']))} | {esc(', '.join(record['cited']))} |  |"
        )
    out += ["", "## Part 2: Claims left open", ""]
    for area in order:
        mine = sorted((c for c in claims if c[0] == area), key=lambda c: (c[1], c[3]))
        if not mine:
            continue
        out += [f"### {AREAS[area]}", ""]
        for path in dict.fromkeys(c[1] for c in mine):
            ref = next(c[2] for c in mine if c[1] == path)
            label = path if ref == HEAD else f"{path} (on {ref})"
            out += [f"#### {label}", ""]
            out += ["| Line | The claim, quoted |", "| ---: | --- |"]
            out += ["| " + str(c[3]) + " | " + c[4].replace("|", "\\|") + " |" for c in mine if c[1] == path]
            out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def build(refs):
    """Writes docs/project/sources/UNVERIFIED.md and prints the works and the claims per area."""
    refs = checked_refs(refs)
    works, claims = collect(read_sources(refs))
    assign_ids(works)
    (ROOT / OUT).write_text(render(works, claims), encoding="utf-8")
    for area, title in AREAS.items():
        n_works = sum(1 for record in works.values() if record["area"] == area)
        n_claims = sum(1 for claim in claims if claim[0] == area)
        print(f"{title}: works {n_works}, claims {n_claims}")
    print(f"total: works {len(works)}, claims {len(claims)}; wrote {OUT}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="List the sources that could not be verified.")
    commands = parser.add_subparsers(dest="command", required=True)
    cmd = commands.add_parser("build", help="write docs/project/sources/UNVERIFIED.md")
    cmd.add_argument(
        "--refs",
        nargs="+",
        help="the refs to read, the first holding a file wins (default: HEAD, the skeleton, the lane branches)",
    )
    args = parser.parse_args(argv)
    build(args.refs or default_refs())


if __name__ == "__main__":
    main()
