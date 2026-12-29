#!/usr/bin/env python3
"""Writes the scoreboard table of docs/project/plans/status.md from the worklist, the newest logs, git and the presets.

The rows this script owns are rewritten in place: the presets, the scene language's coverage, the newest night
suite (its files not passing and its size), the worklist's totals over every tier (bare math calls, docstrings past
six lines, the presets' checks, lesson passages with no figure, rigour backlog items), and the book's chapter maps on
main. Every other row is kept as it stands. A row's date is the date its figure was read: a log's stamp, or the date
of HEAD for a figure read from the source.

    tools/bench/scoreboard.py           rewrite the table in status.md
    tools/bench/scoreboard.py --check   exit 1 if the table on disk is stale
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import worklist as W  # noqa: E402

HANDOVER = ROOT / "docs" / "project" / "plans" / "status.md"  # the scoreboard lives in the status document
INTRO = "The scoreboard, each figure read"
HEADER = ["| Measure | Value | Date | Read from |", "| --- | --- | --- | --- |"]
RENAMED = {"Docstrings past 12 lines": "Docstrings past six lines"}
BOOK_CHAPTERS = 46  # docs/book/OUTLINE.md's chapters
BOOK_INTERLUDES = 7  # and its interludes


def git(*args):
    """The output of a git command in this checkout."""
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True
    ).stdout.strip()


def table_span(lines):
    """The first and last index (end exclusive) of the scoreboard table, or None when it is not there."""
    intro = next((i for i, line in enumerate(lines) if line.startswith(INTRO)), None)
    if intro is None:
        return None
    start = next((i for i in range(intro, len(lines)) if lines[i].startswith("| Measure |")), None)
    if start is None:
        return None
    end = start
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return start, end


def parse_rows(lines):
    """The data rows of the table as [measure, value, date, read from]."""
    rows = []
    for line in lines:
        cells = [c.strip() for c in line.strip()[1:-1].split("|")]
        if cells[0] in ("Measure",) or set(cells[0]) <= {"-", " "}:
            continue
        rows.append(cells)
    return rows


def figures(data):
    """Each owned row as (measure, value, date, read-from override or None), in the table's order."""
    head = git("log", "-1", "--format=%cs")
    blocks = list(data["tiers"].values())
    plain = sum(len(b["math"]["plain"]) for b in blocks)
    inside = sum(len(b["math"]["bound"]) for b in blocks)
    docstrings = sum(len(b["long_docstrings"]) for b in blocks)
    explainers = sum(len(b["presets"]["explainer"]) for b in blocks)
    moments = sum(len(b["presets"]["moment"]) for b in blocks)
    literal = sum(len(b["presets"]["literal_g"]) for b in blocks)
    unlinked = sum(len(b["presets"]["unlinked"]) for b in blocks)
    no_figure = sum(len(b["no_figure"]) for b in blocks)
    backlog = sum(len(b["backlog"]) for b in blocks)
    rows = [
        ("Presets", str(data["sources"]["presets"]), head, None),
    ]
    coverage = data["coverage"]
    if coverage:
        counts = {s: 0 for s in W.STATES}
        for _, _, state in coverage["rows"]:
            counts[state] = counts.get(state, 0) + 1
        total = len(coverage["rows"])
        value = (
            f"{counts['whole']} of {total} ({counts['partly']} partly, "
            f"{counts['does not compile']} does not compile, {counts['writer fails']} writer fails)"
        )
        rows.append(("Presets the scene language says whole", value, coverage["date"], None))
    night = data["night"]
    if night:
        rows.append(
            (
                "Failing tests known",
                f"{night['not_passing']} files not passing, of {night['files']} run",
                night["date"],
                None,
            )
        )
        hours = night["cpu_hours"]
        suite = f"{night['files']} files" + (f", {hours:.1f} CPU hours" if hours is not None else "")
        rows.append(("The suite", suite, night["date"], f"`logs/{night['dir']}/`"))
    rows.append(
        (
            "Docstrings past six lines",
            str(docstrings),
            head,
            "`tools/bench/worklist.py --json`",
        )
    )
    maps = [p for p in git("ls-files", "docs/book/maps").splitlines() if re.search(r"ch\d+\.md$", p)]
    rows.append(
        (
            "The book",
            f"{len(maps)} chapter maps on main, rewritten in the owner's order, of {BOOK_CHAPTERS} chapters "
            f"and {BOOK_INTERLUDES} interludes",
            head,
            "`git ls-files docs/book/maps` (the chapter maps)",
        )
    )
    rows += [
        (
            "Bare `math` calls",
            f"{plain} plain floats, {inside} inside a proven bound",
            head,
            "`tools/bench/worklist.py --json`",
        ),
        ("Explainers missing a template section", str(explainers), head, "`tools/bench/worklist.py --json`"),
        ("Presets with no moment line", str(moments), head, "`tools/bench/worklist.py --json`"),
        ("Presets with a literal 9.8 or 9.81", str(literal), head, "`tools/bench/worklist.py --json`"),
        ("Presets not linked from their lesson", str(unlinked), head, "`tools/bench/worklist.py --json`"),
        ("Lesson passages with no figure (heuristic)", str(no_figure), head, "`tools/bench/worklist.py --json`"),
        ("Rigour backlog items naming a tier", str(backlog), head, "`tools/bench/worklist.py --json`"),
    ]
    return rows


def new_table(lines, rows):
    """The table's lines with its owned rows replaced; the other rows kept, in their order."""
    old = parse_rows(lines)
    owned = {name: (name, value, date, override) for name, value, date, override in rows}
    out, seen = [], set()
    for measure, value, date, read_from in old:
        measure = RENAMED.get(measure, measure)
        if measure in owned:
            _, new_value, new_date, override = owned[measure]
            out.append([measure, new_value, new_date, override or read_from])
            seen.add(measure)
        else:
            out.append([measure, value, date, read_from])
    for measure, (name, value, date, override) in owned.items():
        if measure not in seen:
            out.append([name, value, date, override or ""])
    return HEADER + [f"| {m} | {v} | {d} | {r} |" for m, v, d, r in out]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="exit 1 if the table on disk is stale")
    args = parser.parse_args(argv)
    tiers = W.load_tiers()
    labels = [label for label, _ in tiers]
    data = W.collect(labels, dict(tiers))
    text = HANDOVER.read_text(encoding="utf-8")
    lines = text.split("\n")
    span = table_span(lines)
    if span is None:
        print("status.md has no scoreboard table under its intro", file=sys.stderr)
        return 2
    start, end = span
    table = new_table(lines[start:end], figures(data))
    if args.check:
        if lines[start:end] != table:
            print("status.md's scoreboard is stale: run tools/bench/scoreboard.py", file=sys.stderr)
            return 1
        print("status.md's scoreboard is current")
        return 0
    lines[start:end] = table
    HANDOVER.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {len(table) - 2} rows to status.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
