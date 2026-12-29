"""`principles FILE` (section 3 of docs/project/plans/action_language.md): checks and runs a program, then prints its
principles report, read from its action: the symmetries and what they keep (each verdict checked over the run), the
framework's invariance, well-posedness, the non-variational parts, the regime and the assumptions. A program that
holds an error is printed as `check` prints it, exit 1; one the action does not hold yet says why, exit 2.

Standard library and simulation/language only.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from simulation.language import pipeline
from simulation.language.analysis import principles


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py principles", description="The principles report of a world.")
    parser.add_argument("file", metavar="FILE")
    args = parser.parse_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"principles: {args.file}: no such file.", file=sys.stderr)
        return 2
    sections, checked = principles.for_program(path)
    if checked.errors:
        print(pipeline.report_text(checked))
        return 1
    if sections is None:
        print(f"principles: {args.file}: the action does not hold this program yet ({checked.lowering or 'its calls'}).")
        return 2
    print(principles.text(sections))
    return 0
