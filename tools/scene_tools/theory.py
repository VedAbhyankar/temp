"""`theory FILE` (milestone A3 of docs/project/plans/action_language.md): checks and runs a program, reads its states,
and prints the theory of the tree it fits: the cheapest node whose every limit up to the Core Theory has its leading
correction below the precision the run needs, edge by edge with the numbers, each cheaper node with the parameter that
rules it out, and a warning where the program names a cheaper theory. `--precision METRES` sets the precision in
place of the run's own; `--map` prints the run's validity map (milestone A4), each theory's stretch and each
crossing with its margin; `--verify` runs it in every candidate theory the engine steps, measures neighbours
apart and picks the lowest within the precision, the estimated model error beside the measured. A program that holds an error is printed as `check` prints it, exit 1.

Standard library and simulation/language only.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from simulation.language import pipeline
from simulation.language.analysis import regime


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py theory", description="The theory of the tree a world fits.")
    parser.add_argument("file", metavar="FILE")
    parser.add_argument("--precision", type=float, default=None, metavar="METRES")
    parser.add_argument("--verify", action="store_true", help="run every stepped candidate theory and measure them")
    parser.add_argument("--map", action="store_true", help="the run's validity map: each theory's stretch, each crossing")
    args = parser.parse_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"theory: {args.file}: no such file.", file=sys.stderr)
        return 2
    if args.map or args.verify:
        text, checked = (regime.map_for_program(path) if args.map else
                         regime.verify_for_program(path, args.precision))
        if checked.errors:
            print(pipeline.report_text(checked))
            return 1
        print(text)
        return 0
    inference, checked = regime.for_program(path, args.precision)
    if checked.errors:
        print(pipeline.report_text(checked))
        return 1
    print(inference.text())
    return 0
