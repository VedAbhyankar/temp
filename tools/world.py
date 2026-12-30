"""The scene language's command line (docs/language/stages.md, docs/language/tools/toolchain.md).

    world.py build FILE ...        lex, parse, link, check, lower; write FILE.world
    world.py lint FILE ...         what is legal but looks wrong: format, defaults, unused names
    world.py link FILE             the parts and the names, resolved
    world.py run FILE              run to the stop: watches and answers (FILE.scene or FILE.world)
    world.py fmt FILE ...          rewrite in the canonical form
    world.py stage NAME FILE       the output of one stage: lex, parse, link, check, lower, run
    world.py pin [PART ...]        write worlds/scene.lock; --check exits 1 on a change
    world.py open FILE             the sandbox with the program installed
    world.py render FILE --out DIR  the film of the program
    world.py theory FILE           the theory of the tree the run fits
    world.py principles FILE       the principles report of the world's action
    world.py phase FILE [--out PATH] [--pairs NAME ...]  the directed phase diagram: a (q, p) panel for each degree of freedom
    world.py exec FILE [--out DIR] [--no-video] [--audio]  compile, solve, and write solution.json, CSV, phase.svg, player.html, and MP4
    world.py ask PROMPT [--backend mlx|hf] [--out DIR] [--exec]  invoke the .scene AI model with compiler self-repair

Each command is the module tools/scene_tools/COMMAND.py. Exit status: 0 done, 1 an error in a program, 2 the compiler
failed or the command line is wrong.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

COMMANDS = ("build", "lint", "link", "run", "fmt", "stage", "pin", "open", "render", "theory", "principles", "phase", "exec", "ask")


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in COMMANDS:
        print(f"usage: world.py {{{','.join(COMMANDS)}}} ...", file=sys.stderr)
        return 2
    module = importlib.import_module(f"scene_tools.{argv[0]}")
    try:
        return module.run(argv[1:])
    except SystemExit as exit_:  # argparse: a malformed command line exits 2
        return int(exit_.code or 0)


if __name__ == "__main__":
    sys.exit(main())
