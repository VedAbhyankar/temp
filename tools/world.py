"""Run a world written in the scene language, or print a preset as one.

    python tools/world.py run FILE.scene    compile the program, run it to its stop, print the readings
    python tools/world.py write KEY         print the preset KEY as a program
    python tools/world.py check FILE.scene  compile the program only: its defaults, its notes, its tier
    python tools/world.py open FILE.scene   compile the program and open the sandbox with its Scene installed

The compiler (simulation/language/) makes the Scene's own calls and computes no physics; the readings
are printed by tools/run_preset.py's report, as the sandbox would show them. Standard library and the
project's Python only: run from the repository root with the project's interpreter.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from simulation.language.compile import compile_program  # noqa: E402
from simulation.language.lexer import LanguageError  # noqa: E402
from simulation.language.program import program_of, unlowered  # noqa: E402
from run_preset import readings, report  # noqa: E402


def compile_file(path):
    text = Path(path).read_text(encoding="utf-8")
    return compile_program(text, path=str(path))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="compile, run to the stop, print the readings")
    run.add_argument("file")
    check = commands.add_parser("check", help="compile only; print the defaults and notes")
    check.add_argument("file")
    open_ = commands.add_parser("open", help="compile, and open the sandbox with the program's Scene installed")
    open_.add_argument("file")
    open_.add_argument("--run", action="store_true", help="run to the stop on opening")
    open_.add_argument("--screenshot", help="save the window to this PNG and exit (QT_QPA_PLATFORM=offscreen)")
    write = commands.add_parser("write", help="print a preset as a program")
    write.add_argument("key")
    args = parser.parse_args(argv)
    if args.command == "open":  # the sandbox shows a refusal in its message area, at its line and column
        from viz.__main__ import main as sandbox

        options = ["--program", args.file] + (["--run"] if args.run else [])
        options += ["--screenshot", args.screenshot] if args.screenshot else []
        return sandbox(options)
    try:
        if args.command == "write":
            text = program_of(args.key)
            print(text, end="")
            for line in unlowered(text):
                print(f"# (the writer) {line[2:]}", file=sys.stderr)
            return 0
        compiled = compile_file(args.file)
    except LanguageError as error:
        print(error, file=sys.stderr)
        return 1
    print(f"tier {compiled.tier}, axes {compiled.axes}")
    for line in compiled.defaults:
        print(f"  default: {line}")
    for line in compiled.notes:
        print(f"  note: {line}")
    if args.command == "check":
        return 0
    scene = compiled.scene
    stopped = scene.run()
    print(f"stopped: {stopped}; t = {scene.time.value:.6g} s")
    report(scene, args.file)
    for row in readings.model_errors(scene):  # A0.40: the truncated theories the program carries, as run_preset prints
        print(f"  model error: {row['label']}: {row['size']['value']:.3g} ({row['basis']}): {row['source']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
