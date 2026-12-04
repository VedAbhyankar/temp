"""`fmt FILE ...` rewrites each program in the canonical form (K1 to K9) and prints the name of each file it changes.
A program with a lexical or syntax error is left as written, and its errors are printed (exit 1). `lint` reports a
program that is not in canonical form and writes nothing.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from scene_tools import show
from simulation.language import pipeline


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py fmt", description="Write each program in the canonical form.")
    parser.add_argument("files", nargs="+", metavar="FILE")
    args = parser.parse_intermixed_args(argv)
    status = 0
    for name in args.files:
        path = Path(name)
        text = path.read_text(encoding="utf-8")
        canonical = pipeline.format_text(text, name)
        if canonical is None:
            parsed = pipeline.parse_stage(text, name)
            print("\n".join(show.error_lines(parsed.errors, {name: tuple(text.split("\n"))}, name)))
            status = 1
            continue
        if canonical != text:
            path.write_text(canonical, encoding="utf-8")
            print(name)
    return status
