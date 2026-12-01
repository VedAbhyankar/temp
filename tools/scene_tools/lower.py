"""`lower FILE` (T8): the intermediate form of a checked program printed as JSON (I5), with two spaces of indent. A
program with an error prints its errors as `check` does and exits 1. A program that does not lower yet (an include or
a sweep, W1) gives its reason on the standard error and exits 2.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from simulation.language_next import form as F
from simulation.language_next import pipeline


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world_next.py lower", description="Print the intermediate form (T8).")
    parser.add_argument("file", metavar="FILE")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    checked = pipeline.check(path.read_text(encoding="utf-8"), file=args.file, folder=path.parent)
    if checked.errors:
        print(pipeline.report_text(checked))
        print(pipeline.summary_text(checked))
        return 2 if checked.compiler_failed else 1
    if checked.form is None:
        print(f"lower: {args.file}: {checked.lowering}.", file=sys.stderr)
        return 2
    print(F.form_to_json(checked.form, indent=2))
    return 0
