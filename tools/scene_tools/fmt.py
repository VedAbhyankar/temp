"""`fmt FILE ...` (T3): each program rewritten in the canonical form of K1 to K9, with LF line ends and one newline at its
end. `--check` writes nothing and lists each program whose text differs, exiting 1 where one does; `--diff` prints the
unified diff (difflib) and writes nothing. A program with an error of phase 1 or 2 is left as written and its errors
are printed; a program whose errors are of later phases is formatted and its errors are printed. The exit status is 1
where a program holds an error or (with --check or --diff) differs from its canonical form.
"""

from __future__ import annotations

import argparse
import difflib
from pathlib import Path

from simulation.language_next import pipeline


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world_next.py fmt", description="Format each program (T3).")
    parser.add_argument("files", nargs="+", metavar="FILE")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="list the programs not in canonical form; write nothing")
    mode.add_argument("--diff", action="store_true", help="print the unified diff to canonical form; write nothing")
    args = parser.parse_intermixed_args(argv)
    status = 0
    for name in args.files:
        path = Path(name)
        text = path.read_text(encoding="utf-8")
        checked = pipeline.check(text, file=name, folder=path.parent)
        if checked.errors:
            status = 1
            print(pipeline.report_text(checked))
            print(pipeline.summary_text(checked))
        canonical = pipeline.format_text(text, name)
        if canonical is None:
            continue  # a phase 1 or 2 error: the program stays as written
        if args.check:
            if canonical != text:
                print(name)
                status = 1
            continue
        if args.diff:
            diff = difflib.unified_diff(text.splitlines(True), canonical.splitlines(True), fromfile=name,
                                        tofile=f"{name} (canonical)")
            body = "".join(diff)
            if body:
                print(body, end="")
                status = 1
            continue
        if canonical != text:
            path.write_bytes(canonical.encode("utf-8"))
    return status
