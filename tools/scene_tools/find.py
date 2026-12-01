"""`find FILE` (W10): runs the program's one `find` statement, the search of section 8 of the language spec, and prints
its record: each cell's ends, E's range over it, f's range, its status and its label (search.report_lines). A program
with an error is printed as `check` prints it, exit 1; a program with no `find` statement gives the search's reason, exit 2. The search
is bounded (D21, 1000 programs); a search that stops at the bound says the cells still open.

Standard library and simulation/language_next only.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from simulation.language_next import pipeline, search


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world_next.py find", description="Run the search of a find statement (W10).")
    parser.add_argument("file", metavar="FILE")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"find: {args.file}: no such file.", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")
    checked = pipeline.check(text, file=args.file, folder=path.parent)
    if checked.errors:
        print(pipeline.report_text(checked))
        print(pipeline.summary_text(checked))
        return 2 if checked.compiler_failed else 1
    try:
        found = search.find(text, file=args.file, folder=path.parent)
    except search.SearchError as refusal:
        print(f"find: {args.file}: {refusal}", file=sys.stderr)
        return 2
    for line in search.report_lines(found):
        print(line)
    return 0
