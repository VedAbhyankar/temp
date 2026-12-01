"""`build FILE.scene [-o FILE.world]` (the usual command): compile, then link, as `cc -o` does. The object is made in
memory unless `--keep-object` writes it beside the artifact. A program with an error writes nothing, exit 1; an
unresolved external is a link error, exit 1. See docs/language/tools/toolchain.md.

Standard library and simulation/language only.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from scene_tools import compile as compile_step
from scene_tools import link as link_step
from simulation.language import toolchain


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py build", description="Compile and link a program to a .world artifact.")
    parser.add_argument("file", metavar="FILE.scene")
    parser.add_argument("-o", "--output", metavar="FILE.world", help="the artifact (default: beside FILE)")
    parser.add_argument("--keep-object", action="store_true", help="also write FILE.form.json beside the artifact")
    parser.add_argument("--root", metavar="DIR", default=str(toolchain.ROOT), help="the folder holding worlds/scene.lock")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"build: {args.file}: no such file.", file=sys.stderr)
        return 2
    target = Path(args.output) if args.output else path.with_name(path.stem + ".world")
    with tempfile.TemporaryDirectory() as scratch:
        object_file = target.with_name(target.stem + ".form.json") if args.keep_object else Path(scratch) / "object.form.json"
        status, made = compile_step.compile_file(path, object_file, quiet=True)
        if status:
            return status
        status, artifact = link_step.link_file(made, target, root=args.root, quiet=True)
        if status:
            return status
    print(f"{path}: built {target} ({target.stat().st_size} bytes).")
    return 0
