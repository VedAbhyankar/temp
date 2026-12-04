"""The scene language's command line (section 12.1 of docs/project/plans/language_spec.md).

    python tools/world.py check FILE ...   each program's errors in E1's form, or its record (T2)
    python tools/world.py fmt FILE ...     each program in the canonical form (T3)
    python tools/world.py lower FILE       the intermediate form as JSON (T8)
    python tools/world.py explain FILE     a checked program read back in sentences (T4)
    python tools/world.py explain CODE     an error code's page (T5)
    python tools/world.py bends [ID]       the assumptions a scene may bend, or one at length (T6)
    python tools/world.py pin [PART ...]   write worlds/scene.lock; pin --check exits 1 on a change (T7)
    python tools/world.py compile FILE     check and lower a program to its object file, FILE.form.json (toolchain)
    python tools/world.py link FILE        resolve an object's externals into the artifact, FILE.world (toolchain)
    python tools/world.py build FILE       compile and link in one: FILE.scene to FILE.world (toolchain)
    python tools/world.py run FILE         check, run to the stop, print the watches and the answers (T8); a .world too
    python tools/world.py ask FILE EXPR    answer one expression on one run (T8); --each reads them (T8)
    python tools/world.py open FILE        check a program, then open the sandbox with it (--run, --screenshot PATH); a .world too
    python tools/world.py find FILE        run the search of a find statement (W10), its cells in a record
    python tools/world.py render FILE --out DIR   render the program's film (the film statements, or the default film) (T12)
    python tools/world.py principles FILE  the principles report: symmetries and what they keep, invariance, the regime
    python tools/world.py theory FILE      the theory of the tree a world fits, edge by edge (--precision METRES)

Each command is the module tools/scene_tools/COMMAND.py. The writer of a preset as a program (`write`) is retired (K1).
The exit status is 0 when the work is done, 1 when a program holds an error, and 2 when the command line is malformed
or the compiler cannot do the work. Standard library and simulation/language only: run from the repository's
root with the project's interpreter.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

COMMANDS = ("check", "fmt", "lower", "explain", "bends", "pin", "compile", "link", "build", "render", "run", "ask", "open", "find",
            "principles", "theory")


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
