"""`stage NAME FILE` prints the output of one stage: lex, parse, link, check, action (the ActionWorld
as tables), lower (`--json` prints the whole form)
or run. The stages before NAME run first. An error stops the chain and is printed. See docs/language/stages.md.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from scene_tools import run as run_command
from scene_tools import show
from simulation.language import action_view, lower, pipeline


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py stage", description="Print the output of one stage.")
    parser.add_argument("name", choices=pipeline.STAGES)
    parser.add_argument("file", metavar="FILE")
    parser.add_argument("--json", action="store_true", help="lower: the whole form as JSON")
    args = parser.parse_intermixed_args(argv)
    path = Path(args.file)
    text = path.read_text(encoding="utf-8")
    sources = {args.file: tuple(text.split("\n"))}
    if args.name == "lex":
        lexed = pipeline.lex_stage(text, args.file)
        print("\n".join(show.lex_lines(lexed) + _errors(lexed.errors, sources, args.file)))
        return 1 if lexed.errors else 0
    if args.name == "parse":
        parsed = pipeline.parse_stage(text, args.file)
        print("\n".join(show.parse_lines(parsed, text) + _errors(parsed.errors, sources, args.file)))
        return 1 if parsed.errors else 0
    linked = pipeline.link_stage(text, file=args.file, folder=path.parent)
    if linked.errors:
        print("\n".join(show.error_lines(linked.errors, sources, args.file)))
        return 1
    if args.name == "link":
        print("\n".join(show.link_lines(linked)))
        return 0
    checked = pipeline.check_stage(linked)
    found = checked.errors
    if args.name == "check" or found:
        print("\n".join(show.error_lines(found, sources, args.file)))
        return 1 if found else 0
    if args.name == "action":
        try:
            world = pipeline.action_stage(linked, checked=checked)
        except lower.LowerError as refusal:
            print("\n".join(show.error_lines(refusal.errors, sources, args.file)))
            return 1
        except lower.NotLowered as waiting:
            print(f"not lowered: {waiting}")
            return 1
        if isinstance(world, str):
            print(f"not through the action: {world}")
            return 0
        print("\n".join(action_view.lines(world)))
        return 0
    if args.name == "lower":
        print("\n".join(show.lower_lines(pipeline.lower_stage(linked, checked=checked), args.json)))
        return 0
    return run_command.run([args.file])


def _errors(found, sources, file) -> list:
    return [""] + show.error_lines(found, sources, file) if found else []
