"""`open FILE` checks a program (or reads a FILE.world) and opens the sandbox with it. A program with an error prints
its errors and does not open (exit 1). `--run` runs it to its stop. `--screenshot PATH` saves the window to PATH and
exits (QT_QPA_PLATFORM=offscreen works).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from simulation.language import pipeline


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py open", description="Check a program, then open the sandbox.")
    parser.add_argument("file", metavar="FILE")
    parser.add_argument("--run", action="store_true", help="run the scene to its stop on opening")
    parser.add_argument("--screenshot", metavar="PATH", help="save the window to PATH and exit")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"open: {args.file}: no such file.", file=sys.stderr)
        return 2
    if path.suffix == ".world":
        from simulation.language.lowering import toolchain

        try:
            toolchain.read_artifact(path.read_text(encoding="utf-8"))
        except toolchain.ToolchainError as refusal:
            print(f"open: {args.file}: {refusal}.", file=sys.stderr)
            return 2
        from viz.__main__ import main as sandbox

        options = ["--world", args.file]
        options += ["--run"] if args.run else []
        options += ["--screenshot", args.screenshot] if args.screenshot else []
        return sandbox(options)
    checked = pipeline.check(path.read_text(encoding="utf-8"), file=args.file, folder=path.parent)
    if checked.compiler_failed:
        print(pipeline.report_text(checked))
        return 2
    if checked.errors:
        print(pipeline.report_text(checked))
        print(pipeline.summary_text(checked))
        return 1
    if checked.form is None:
        print(f"open: {args.file}: not lowered yet: {checked.lowering}.", file=sys.stderr)
        return 2
    from viz.__main__ import main as sandbox

    options = ["--program", args.file]
    options += ["--run"] if args.run else []
    options += ["--screenshot", args.screenshot] if args.screenshot else []
    return sandbox(options)
