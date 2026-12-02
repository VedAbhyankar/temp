"""`open FILE` (the sandbox): checks a program of the new language, then opens the sandbox with it, as
`python -m viz --program FILE` does. A program that holds an error prints its errors as `check` prints them and does not
open (exit 1); a program the compiler cannot check or lower yet gives its reason (exit 2). `--run` runs it to its stop on
opening; `--screenshot PATH` saves the window to PATH and exits (QT_QPA_PLATFORM=offscreen works).

`open FILE.world` opens the sandbox from a linked artifact (the toolchain's last step) with no source file: the scene
is built from the artifact's form, as it is from a program's. A damaged artifact exits 2; an artifact of another engine is
warned of and opens.

Standard library, simulation/language and, for the window, viz/ (which reads the simulation only).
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
        from simulation.language import toolchain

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
