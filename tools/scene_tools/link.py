"""`link FILE` runs lex, parse and link. It prints the parts put in place (each checked against worlds/scene.lock) and
the names declared, or the errors. Exit status: 0 linked; 1 an error.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from scene_tools import show
from simulation.language import pipeline


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py link", description="Resolve the parts and the names.")
    parser.add_argument("file", metavar="FILE")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    text = path.read_text(encoding="utf-8")
    linked = pipeline.link_stage(text, file=args.file, folder=path.parent)
    if linked.errors:
        sources = {args.file: tuple(text.split("\n"))}
        if linked.expansion is not None:
            sources.update(linked.expansion.sources)
        print("\n".join(show.error_lines(linked.errors, sources, args.file)))
        return 1
    print("\n".join(show.link_lines(linked)))
    return 0
