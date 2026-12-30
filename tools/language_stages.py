"""Write docs/language/stages.md: the stages of the scene language, each with its input, its output and the output of
`world.py stage NAME` on worlds/tier0/BALL_DROP.scene. `--check` exits 1 when the page is not current.

    python tools/language_stages.py [--check]
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "docs" / "language" / "stages.md"
PROGRAM = "worlds/tier0/BALL_DROP.scene"
ROD = "worlds/general/ROD_PENDULUM.scene"  # a world of the action's own rows, shown at the action stage
LEX_LINES = 24

STAGES = (
    ("lex", "the program text (UTF-8)", "tokens with their spans, comments as trivia, lexical errors E102 to E108",
     "simulation/language/frontend/lexer.py",
     "The lexer reads one line at a time. It gives each token its class from the tables (keyword, unit, name, number, "
     "string, label, assumption, operator) and its span. It emits INDENT and DEDENT from the indentation."),
    ("parse", "the program text", "the syntax tree (simulation/language/frontend/syntax.py), syntax errors E200 to E218",
     "simulation/language/frontend/parser.py, expressions.py",
     "The parser builds one node for each statement. After an error it continues at the next line. "
     "The output below shows one row for each statement: its first line, its node and its source."),
    ("link", "the syntax tree", "the program with each part in place, the declared names, errors E301 to E310 and "
     "E701 to E705", "simulation/language/frontend/expand.py, names.py",
     "Link replaces each `include` with the statements of the part. It checks the hash of each part against "
     "worlds/scene.lock. It then resolves each name to its declaration."),
    ("check", "the linked program", "errors of types and units (E4xx), tiers and assumptions (E5xx), counts (E6xx), "
     "records (E71x), action rows (E44x)", "simulation/language/checker/check.py, statements.py, stance.py, defaults.py, "
     "records.py, evaluate.py",
     "Check gives every value its type and unit. It checks each slot against the construct table, each tier against "
     "the tier the program states, and each bend against the assumptions registry. No output means no error."),
    ("action", "the checked program", "the ActionWorld: the coordinates, the terms of L, the constraints, the "
     "non-variational parts, the Euler-Lagrange equations, the integrator", "simulation/language/lowering/action.py, "
     "action_view.py, simulation/action_world.py",
     "The action stage reads the program as mechanics states it: a configuration space, an action on it and "
     "constraints. Each body is a particle, and each field, force and spring is a term of L. The stage labels each "
     "part that no term of L gives as non-variational. It eliminates each holonomic constraint by a generalized "
     "coordinate. It writes the Euler-Lagrange equations where the terms have a known form, else M, Q and q'' at "
     "the start. Lower makes the Scene calls from this world."),
    ("lower", "the checked program", "the form: the Scene calls in phase order, the watches, the questions, the "
     "defaults (`--json` gives the whole form)", "simulation/language/lowering/lower.py, form.py, action.py",
     "Lower turns each construct into Scene calls through the construct table. The programs of Tiers 0 to 9 pass "
     "through the action IR (action.through) where the IR holds them. The calls run in six phases: settings, bodies, links, forces, "
     "watches, stop."),
    ("run", "the form", "the run to the stop: each watch's time with its range, each answer, each evidence",
     "simulation/language/analysis/run.py, answers.py",
     "Run makes the calls on a new Scene, runs it to the stop and answers the questions from the record of the run. "
     "Each time is an enclosure: low and high are the ends of its range."),
)


def _out(*args) -> str:
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "world.py"), *args], cwd=ROOT, capture_output=True,
                          text=True, check=False)
    return done.stdout.rstrip("\n")


def page() -> str:
    source = (ROOT / PROGRAM).read_text(encoding="utf-8").rstrip("\n")
    out = ["# The stages", "",
           "A program passes through seven stages. Each stage takes the output of the stage before it. An error stops "
           "the chain after the stage that finds it.", "",
           "| Stage | Input | Output | Code |", "|---|---|---|---|"]
    out += [f"| {name} | {inp} | {outp} | {code} |" for name, inp, outp, code, _ in STAGES]
    out += ["", "Lint is not part of the chain. It reads a program that has no error and reports what is legal but "
            "looks wrong.", "",
            "| Command | Stages |", "|---|---|",
            "| `world.py stage NAME FILE` | the stages up to NAME; prints the output of NAME |",
            "| `world.py link FILE` | lex, parse, link |",
            "| `world.py build FILE` | lex to lower; resolves the externals; writes FILE.world |",
            "| `world.py run FILE` | lex to run (or run alone, for FILE.world) |",
            "| `world.py lint FILE` | lex to lower, then lint |",
            "| `world.py fmt FILE` | lex, parse; writes the canonical form |", "",
            f"The outputs below are from `{PROGRAM}`:", "", "```scene", source, "```", ""]
    for number, (name, _inp, _outp, _code, text) in enumerate(STAGES, start=1):
        shown = _out("stage", name, PROGRAM)
        note = ""
        if name == "lex":
            lines = shown.split("\n")
            note = f" (the first {LEX_LINES} of {len(lines) - 1} tokens)"
            shown = "\n".join(lines[:LEX_LINES + 1])
        out += [f"## {number}. {name}", "", text, "", f"`python tools/world.py stage {name} {PROGRAM}`{note}:", "",
                "```text", shown, "```", ""]
        if name == "action":
            rod = (ROOT / ROD).read_text(encoding="utf-8").rstrip("\n")
            out += [f"The same stage on `{ROD}`. A rod holds the bob, so the world keeps one angle:", "", "```scene", rod,
                    "```", "", f"`python tools/world.py stage action {ROD}`:", "", "```text",
                    _out("stage", "action", ROD), "```", ""]
    out += ["## 8. lint", "",
            "Lint reports three kinds of finding. `format`: a line that the canonical form writes differently. "
            "`default`: a setting that the program leaves to the Scene's default, with its assumption. "
            "`unused`: a let, param or watch that no other line reads. A `format` or `unused` finding gives exit "
            "status 1.", "", f"`python tools/world.py lint {PROGRAM}`:", "", "```text", _out("lint", PROGRAM), "```",
            ""]
    return "\n".join(out)


def main(argv) -> int:
    text = page()
    if "--check" in argv:
        current = PAGE.read_text(encoding="utf-8") if PAGE.exists() else ""
        return 0 if current == text else 1
    PAGE.write_text(text, encoding="utf-8")
    print(PAGE.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
