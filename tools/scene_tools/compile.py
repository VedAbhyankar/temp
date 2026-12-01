"""`compile FILE.scene [-o FILE.form.json]` (the toolchain's first step): checks and lowers a program and writes its object,
the form as JSON with the externals it leaves unresolved by name (the parts and their hashes, the dataset records, the
functions). A program with an error writes no file: its errors are printed as `check` prints them, exit 1; a program that
does not lower yet (a sweep, W1) gives its reason, exit 2. See docs/language/tools/toolchain.md.

Standard library and simulation/language only.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from simulation.language import pipeline, toolchain


def default_output(source: Path, suffix: str) -> Path:
    return source.with_name(source.stem + suffix)


def compile_file(path: Path, output=None, *, quiet=False):
    """(status, object path or None) of one program: its object written, or its errors printed."""
    checked, obj = toolchain.compile_text(path.read_text(encoding="utf-8"), file=str(path), folder=path.parent)
    if checked.errors:
        print(pipeline.report_text(checked))
        print(pipeline.summary_text(checked))
        return (2 if checked.compiler_failed else 1), None
    if obj is None:
        print(f"compile: {path}: {checked.lowering}.", file=sys.stderr)
        return 2, None
    target = Path(output) if output else default_output(path, ".form.json")
    target.write_text(toolchain.dumps(obj), encoding="utf-8")
    if not quiet:
        found = obj["externals"]
        print(f"{path}: compiled to {target}: {len(obj['form']['calls'])} calls, {len(found['parts'])} parts, "
              f"{len(found['records'])} records, {len(found['functions'])} functions to resolve.")
    return 0, target


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py compile", description="Compile a program to its object file.")
    parser.add_argument("file", metavar="FILE")
    parser.add_argument("-o", "--output", metavar="FILE.form.json", help="the object file (default: beside FILE)")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"compile: {args.file}: no such file.", file=sys.stderr)
        return 2
    return compile_file(path, args.output)[0]
