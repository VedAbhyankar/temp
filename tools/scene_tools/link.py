"""`link FILE.form.json [-o FILE.world]` (the toolchain's second step): resolves every external of an object and writes
the artifact: each part is checked against worlds/scene.lock (E706), each dataset record is copied in whole (E715), each
function is looked up in the function table (E707), and the engine's stamp (the git commit and the hash of its packages)
is written in. An unresolved external is an error with its code, exit 1, and no file. `--root DIR` names the folder whose
worlds/scene.lock is read (default: the repository's). See docs/language/tools/toolchain.md.

Standard library and simulation/language only.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from simulation.language import errors, toolchain


def default_output(source: Path) -> Path:
    name = source.name[: -len(".form.json")] if source.name.endswith(".form.json") else source.stem
    return source.with_name(name + ".world")


def link_file(path: Path, output=None, *, root=toolchain.ROOT, quiet=False):
    """(status, artifact path or None) of one object: the artifact written, or the link errors printed."""
    try:
        obj = toolchain.loads(path.read_text(encoding="utf-8"), "object")
        found, problems = toolchain.link(obj, root=Path(root))
    except (toolchain.ToolchainError, KeyError, TypeError, ValueError) as refusal:
        print(f"link: {path}: {refusal}", file=sys.stderr)
        return 2, None
    if problems:
        print(errors.format_report(problems, {}))
        print(f"{path}: {len(problems)} errors.")
        return 1, None
    target = Path(output) if output else default_output(path)
    target.write_text(toolchain.dumps(found), encoding="utf-8")
    if not quiet:
        print(f"{path}: linked to {target}: {len(found['parts'])} parts, {len(found['records'])} records, "
              f"engine {found['engine']['commit'][:10]}.")
    return 0, target


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py link", description="Link an object file into a .world artifact.")
    parser.add_argument("file", metavar="FILE.form.json")
    parser.add_argument("-o", "--output", metavar="FILE.world", help="the artifact (default: beside FILE)")
    parser.add_argument("--root", metavar="DIR", default=str(toolchain.ROOT), help="the folder holding worlds/scene.lock")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"link: {args.file}: no such file.", file=sys.stderr)
        return 2
    return link_file(path, args.output, root=args.root)[0]
