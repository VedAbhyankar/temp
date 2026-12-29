"""`build FILE ...` runs lex, parse, link, check and lower, resolves the externals, and writes FILE.world beside each
program (`-o` names it for one file; `--no-write` writes nothing). Exit status: 0 built; 1 an error in a program;
2 the compiler failed or the command line is wrong.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from scene_tools import show
from simulation.language.frontend import errors
from simulation.language import pipeline
from simulation.language.lowering import toolchain
from simulation.language.frontend.table import keys


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py build", description="Build each program to FILE.world.")
    parser.add_argument("files", nargs="+", metavar="FILE")
    parser.add_argument("-o", "--output", metavar="FILE.world")
    parser.add_argument("--no-write", action="store_true", help="check and link; write nothing")
    parser.add_argument("--root", metavar="DIR", default=str(toolchain.ROOT), help="the folder of worlds/scene.lock")
    args = parser.parse_intermixed_args(argv)
    if args.output and len(args.files) > 1:
        print("build: -o takes one FILE.", file=sys.stderr)
        return 2
    status = 0
    for name in args.files:
        status = max(status, _one(Path(name), args))
    return status


def _one(path: Path, args) -> int:
    if not path.exists():
        print(f"build: {path}: no such file.", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")
    checked, artifact, problems = toolchain.build_text(text, file=str(path), folder=path.parent, root=Path(args.root))
    if checked.errors:
        print("\n".join(show.error_lines(checked.errors, checked.sources, str(path))))
        return 2 if checked.compiler_failed else 1
    if problems:
        print(errors.format_report(problems, {}) + f"\n{path}: {len(problems)} errors.")
        return 1
    if artifact is None:
        print("\n".join(keys([("file", path), ("built", f"no: {checked.lowering}")])))
        return 0
    if args.no_write:
        print("\n".join(keys([("file", path), ("built", "checked, not written")])))
        return 0
    target = Path(args.output) if args.output else path.with_name(path.stem + ".world")
    target.write_text(toolchain.dumps(artifact), encoding="utf-8")
    print("\n".join(keys([("file", path), ("built", f"{target} ({target.stat().st_size} B)")])
                    + pipeline.record_lines(checked)))
    return 0
