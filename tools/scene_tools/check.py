"""`check FILE ...` (T2): each program's errors in the form of E1, sorted by span, at most 50 and then the count of the
rest; then the summary line; a clean program prints its record. `--json` prints one object a line for each error and
one object for the summary. The exit status is 1 where a program holds an error, else 0.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from simulation.language_next import errors, pipeline


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world_next.py check", description="Check each program's errors (T2).")
    parser.add_argument("files", nargs="+", metavar="FILE")
    parser.add_argument("--json", action="store_true", help="print the errors as JSON, one object a line")
    parser.add_argument("--fragment", action="store_true",
                        help="the program is an example of the specification: its stop lies in elided lines (E604)")
    parser.add_argument("--declare", action="append", default=[], metavar="NAME",
                        help="a name the elided lines declare (repeatable)")
    args = parser.parse_intermixed_args(argv)
    worst = 0
    for name in args.files:
        path = Path(name)
        checked = pipeline.check(path.read_text(encoding="utf-8"), file=name, folder=path.parent,
                                 fragment=args.fragment, declare=tuple(args.declare))
        if checked.compiler_failed:
            worst = 2
        elif checked.errors and worst == 0:
            worst = 1
        if args.json:
            for line in errors.format_json(checked.errors):
                print(line)
            _shown, rest = errors.select(checked.errors)
            print(json.dumps({"file": name, "errors": len(checked.errors), "rest": rest, "language": 1},
                             ensure_ascii=False))
            continue
        if checked.errors:
            print(pipeline.report_text(checked))
        print(pipeline.summary_text(checked))
        if not checked.errors:
            for line in pipeline.record_lines(checked):
                print(line)
    return worst
