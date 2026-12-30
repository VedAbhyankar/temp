"""Write docs/language/pipeline.html: the stages of the scene language, each with the real output of `world.py stage`
for two programs, every column explained, and each line of the program linked to the rows it produced.

    python tools/language/build_pipeline_page.py [--check]

The page is generated from runs: the outputs are read from tools/world.py at the time of the build.
A word of an output that the glossary below does not explain is reported on stderr (the glossary then needs the word).
`--check` exits 1 when the page is not current.
"""

from __future__ import annotations

import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "docs" / "language" / "pipeline.html"
PROGRAMS = (("BALL_DROP", "worlds/tier0/BALL_DROP.scene", "a ball let go 20 m up"),
            ("ROD_PENDULUM", "worlds/general/ROD_PENDULUM.scene", "a bob on a rod"))
STAGES = ("lex", "parse", "link", "check", "action", "emit", "lower", "run")
MAX_WIDTH = 170      # a longer output line is cut here, its cut length said
CODE_LINES = 30      # the emitted code's lines shown

# ---- what each stage says about itself -----------------------------------------------------------------------------

INTRO = {
    "lex": ("Reads the text letter by letter and cuts it into tokens: the smallest meaningful pieces, such as a word, a "
            "number, a unit or a string. It is the step that turns a file into a list a machine can walk through.",
            "the program text", "a list of tokens, each with the line and column where it starts"),
    "parse": ("Groups the tokens into statements and gives each statement a node: this line is a body, that line is a "
              "watch. The nodes together are the syntax tree, the program's grammar made visible. Nothing is checked "
              "for meaning yet.",
              "the tokens", "one node for each statement, with its first line and its source"),
    "link": ("Pastes in the parts that an `include` names (checking each against its recorded hash), then finds, for "
             "each name that the program declares, where it is declared. Afterwards a use of `Ball` can only mean one "
             "thing.",
             "the syntax tree", "the program with its parts in place, and the table of declared names"),
    "check": ("Gives every value its type and its unit, and checks that each statement has the slots it needs, that the "
              "tier the program states is enough for what it uses, and that each bent assumption is registered. "
              "Metres added to seconds fail here, before any physics is run.",
              "the linked program", "a count of errors, each with its code and line; none means the chain goes on"),
    "action": ("Reads the program as a mechanics problem: the coordinates, the terms of the Lagrangian L = T - U, the "
               "constraints, and the Euler-Lagrange equations they give. A rod that holds a bob is removed by choosing "
               "an angle as the one coordinate. This is where the physics of the program is stated in its own words.",
               "the checked program", "the world as an action: coordinates, L, constraints, equations of motion, the "
               "integrator and why it fits"),
    "emit": ("Differentiates L symbolically and writes one step of the integrator as straight-line code in interval "
             "arithmetic, so each number carries a low and a high end. The equations are exact rationals; the code is "
             "what the machine runs. The output is shown cut: the full text is long.",
             "the action world", "the equations as formulas, and the code of init, step and observe"),
    "lower": ("Turns each statement into one call on the engine's Scene, in a fixed order of phases (settings first, "
              "then bodies, links, forces, watches, the stop). The calls are the program with every default written "
              "out.",
              "the checked program", "the table of engine calls, with the settings the program left to defaults"),
    "run": ("Makes the calls on a new Scene and steps it until the stop. Each watch gives a time as a range, low to "
            "high, and each piece of evidence in the program is compared with the run.",
            "the engine calls", "the time of each watch with its range, and a verdict on each evidence line"),
}

# ---- the words of the outputs --------------------------------------------------------------------------------------
# HEAD: a column title or a label at the start of a line; VAL: a word that stands as a value in a column.

HEAD = {
    "lex": {
        "at": "Where the token starts: line:column, both counted from 1.",
        "kind": "The class the token gets from the language's tables.",
        "text": "The token as written in the file.",
    },
    "parse": {
        "line": "The first line of the statement in the program. `+N` after the node: the statement continues with N "
                "lines indented below it.",
        "node": "The kind of syntax-tree node the statement became.",
        "source": "The statement as written, cut where it is long.",
    },
    "link": {
        "parts": "How many included parts were pasted in (an include is a program fragment that has its own hash).",
        "names": "How many names the program declares.",
        "kind": "What the name stands for: a body, a watch, a constraint.",
        "name": "The name as written.",
        "at": "File and line where the name is declared.",
    },
    "check": {},
    "action": {
        "theory": "The theory the program works in and its action: the integral that is made stationary.",
        "node": "The theory's name, as the language knows it.",
        "action": "The action S: the integral over time whose stationary paths are the motions (Hamilton's principle).",
        "axes": "The number of spatial axes (2 is a plane, 3 is space).",
        "coordinates": "Where each body is and how it is held.",
        "name": "The body's name.",
        "space": "The space the body moves in (plane, space or line).",
        "held": "How the body is held: free, or by a constraint that removes a degree of freedom.",
        "place": "Start position, in metres.",
        "velocity": "Start velocity, in metres per second.",
        "mass": "Mass of the body.",
        "generalized": "The coordinates the equations are written in, and their count (degrees of freedom, dof).",
        "lagrangian": "The terms of L = T - U.",
        "part": "T is the kinetic energy; U is a potential energy.",
        "kind": "What the term or constraint is.",
        "expression": "The term as a formula.",
        "constraints": "The conditions that tie coordinates together.",
        "what": "The condition as an equation.",
        "handled": "How the compiler removed it: eliminated means one coordinate was chosen so that it always holds.",
        "non-variational": "Parts of the world that no term of L gives, such as a friction force. `none` means L is the "
                           "whole world.",
        "euler-lagrange": "The equations of motion that follow from making the action stationary.",
        "equation": "The equation of motion of one coordinate.",
        "with": "The values the symbols take.",
        "check": "The same acceleration at the start, written by hand against the compiled one, and their gap.",
        "structure": "The general form M q'' = Q_U + Q_R + (velocity terms), evaluated at the start.",
        "q": "The generalized coordinate.",
        "M_ii": "Mass matrix entry for the coordinate.",
        "Q_U": "Generalized force from the potential.",
        "Q_R": "Generalized force from the other forces that do work.",
        "q''": "The acceleration of the coordinate at the start, with its uncertainty.",
        "integrator": "The method that steps the equations in time.",
        "method": "The integrator.",
        "why": "The reason it fits this world, with the assumption id.",
        "subsystems": "Separate parts of the world that do not interact.",
    },
    "emit": {
        "emitted": "The world's kind, the step size h, and the state variables the code carries.",
        "program": "How many interval operations each routine has: init sets the start, step takes one step, observe "
                   "reads the watched quantity, jacobian is for the symplectic check.",
        "frames": "The groups of state variables that make one body's coordinates.",
        "equations": "The world's equations as formulas, from symbolic differentiation.",
        "state": "The variables the step updates.",
        "coordinates": "Which generalized coordinate each q is.",
        "U": "Potential energy as a formula.",
        "T": "Kinetic energy as a formula.",
        "Q0": "Generalized force of coordinate 0: minus the derivative of U.",
        "M": "Mass matrix: the second derivative of T with respect to the velocity.",
        "where": "Names of sub-expressions that the formulas above repeat.",
        "constants": "The numbers the code uses; each is held as the exact value of a 64-bit float.",
        "code": "The code the machine runs. Each variable is a pair lN, hN: the low and the high end of its range.",
    },
    "lower": {
        "tier": "The tier the program states and the tier its constructs need.",
        "axes": "Number of spatial axes.",
        "calls": "How many engine calls, and how many are in each phase (phase:count).",
        "watches": "The watches the program declares.",
        "defaults": "Settings the program left unwritten, filled by the language, each with its assumption id.",
        "n": "The call's number in the order they run.",
        "phase": "The phase of the call: 2 settings, 3 bodies, 5 watches, 6 the stop.",
        "call": "The Scene method called.",
        "arguments": "The call's arguments, with units dropped to the engine's base units (metres, seconds, kilograms).",
    },
    "run": {
        "program": "The file that ran.",
        "stop": "The stop the run ran to.",
        "watch": "The watches that fired.",
        "t": "The time the watch fired, in seconds.",
        "low": "Lower end of the time's range: the true time is not below it.",
        "high": "Upper end of the time's range.",
        "label": "`proven` if the range is a proven enclosure, `estimated` if it rests on an error estimate.",
        "verdict": "The comparison with the evidence line in the program.",
        "prediction": "The run's prediction of the quantity the evidence measures.",
        "record": "The recorded measurement.",
        "σ": "The standard uncertainty of the record.",
        "sep/σ": "Distance between prediction and record, in units of σ.",
        "model": "The model's own error: the size of what the theory leaves out.",
        "combined": "The record's σ and the model error combined.",
        "evidence": "The program's evidence line.",
        "domain": "Whether the theory's own assumptions held over the run.",
    },
}
HEAD["lower"]["watches"] = HEAD["lower"]["watches"]

VAL = {
    "lex": {
        "KEYWORD": "A reserved word that opens a statement.", "STRING": "Text between quotes.",
        "NEWLINE": "End of a line.", "INDENT": "The line is indented further than the one before: a block begins.",
        "DEDENT": "The indent returns: a block ends.", "NAME": "A word that is not reserved: a body, a field, a "
        "setting.", "NUMBER": "A number as written.", "UNIT": "A unit of measure.", "LPAREN": "An opening bracket.",
        "RPAREN": "A closing bracket.", "COMMA": "A comma.", "OP": "An operator.", "COLON": "A colon.",
        "LABEL": "A label that a watch or a question defines.", "ASSUMPTION": "A reference to a registered assumption.",
        "EQ": "An equals sign.", "ARROW": "An arrow.", "MINUS": "A minus sign.", "STAR": "A multiplication sign.",
        "SLASH": "A division sign.", "CARET": "A power sign.", "PLUS": "A plus sign.", "DOT": "A dot.",
        "COMPARE": "A comparison sign.",
    },
    "parse": {
        "Header": "The scene's title and its notes.", "Tier": "The tier the program states.",
        "Construct": "A statement made by a construct word (body, planet, axes ...).",
        "Watch": "A watch: a moment to record.", "Stop": "The condition that ends the run.",
        "Evidence": "A measured number to compare with the run.", "ModelError": "A named model error carried to the "
        "result.", "Let": "A named value.", "Param": "A named parameter.", "Include": "A part pasted in.",
    },
    "lower": {
        "set_axes": "Sets the number of axes.", "set_step_size": "Sets the time step dt.",
        "set_planet": "Chooses the planet whose pull acts near the ground.",
        "carry_model_error": "Records a model error for the result to carry.",
        "add_body": "Puts a body in the scene.", "add_action_system": "Puts a world given as an action in the scene.",
        "watch_position": "Watches a position coordinate until it reaches a value.",
        "watch_velocity": "Watches a velocity coordinate until it reaches a value.",
        "stop_when": "Ends the run when the watch fires.",
        "step_by_action": "Makes the body's steps those of its action (Stormer-Verlet).",
        "proven": "The range is a proven enclosure.", "estimated": "The range rests on an error estimate.",
        "agrees": "Prediction and record agree within 3 combined σ.",
    },
}

# What the principles and theory outputs say, section by section (one line each).
SECTION = {
    "The theory": "Which theory the world is in, how time and interaction work in it, and that motion is a stationary "
                  "action.",
    "Symmetries and what they keep (Noether)": "Each symmetry of L and the quantity it conserves, checked against the "
                                               "run: start and stop values and their drift.",
    "The framework's invariance": "Whether the world has Galilean invariance, and what breaks it (here the planet, held "
                                  "fixed).",
    "Work and energy": "The work done on each body against its change of kinetic energy.",
    "Phase space (Hamilton)": "The Hamiltonian H and its drift; for the step, whether it keeps phase-space area "
                              "(symplectic).",
    "Well-posedness": "Whether the equations have a unique solution: positive masses make T positive definite.",
    "Constraints": "Each constraint and how it acts (ideal ones do no work).",
    "The non-variational parts": "Parts that no term of L gives.",
    "The regime": "How far the theory is from the next one: each small parameter, its largest value in the run, and the "
                  "position error it causes.",
    "The assumptions": "Every assumption the run rests on: principle, limit or idealization, with its id.",
    "theory map": "The theory the run used, the run's own position accuracy (the widest range at the stop), then one row "
                  "for each step from that theory to the next, with the small parameter of the step, its largest "
                  "value in the run, the correction it brings and that correction as a position error.",
}
HEAD_PR = {
    "theory": "The theory's name.", "relativity": "The form of relativity assumed.",
    "interaction": "How bodies act on one another.", "motion": "What fixes the motion.",
    "body": "The body, or `the world` for the whole system.", "symmetry": "A transformation that leaves L unchanged.",
    "verdict": "`promised` if L's form gives the symmetry; `broken` if it does not.",
    "keeps": "The quantity the symmetry conserves.", "start": "Its value at the start.", "stop": "Its value at the stop.",
    "drift": "Stop minus start: the numerical error of the conservation.", "note": "A remark on the row.",
    "Galilean": "Whether the body's world is Galilean invariant.", "breaks": "What breaks it.",
    "E start J": "Energy at the start, in joules.", "E stop J": "Energy at the stop.", "dE J": "The change.",
    "since s": "The time since which the work is summed.", "term": "A work term: a force's work, the total, or dT.",
    "J": "Its value, in joules, with uncertainty.", "work-energy theorem": "Whether work equals the change of T.",
    "H start J": "The Hamiltonian at the start.", "H stop J": "At the stop.", "kept": "Whether H is conserved.",
    "H is": "What H equals here.", "H": "The definition of H.", "step": "The integrator.",
    "defect": "How far one step is from symplectic.", "det Phi - 1": "Phase-space area change of one step.",
    "Liouville": "Area of a loop of states, before and after.", "masses": "Positivity of the masses.",
    "kind": "The kind of the row.", "what": "The constraint.", "effect": "Its effect on the motion.",
    "none": "Nothing of this kind in the world.", "precision": "The run's position accuracy.", "steps": "The integrator.",
    "id": "The assumption id.", "assumption": "The assumption's text.", "t in L": "Whether L depends on time.",
    "law": "The law that applies.", "param": "The small parameter of the step.", "max": "Its largest value in the run.",
    "correction": "The size of the correction the next theory adds.", "error": "That correction as a position error.",
    "edge": "The step between two theories.", "theory": "The theory.",
}
HEAD_PR.update({"Newtonian": "A theory step: the small parameter and its error bound."})

# ---- running ------------------------------------------------------------------------------------------------------


def world(*args) -> str:
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "world.py"), *args], cwd=ROOT, capture_output=True,
                          text=True, check=False)
    return (done.stdout or done.stderr).rstrip("\n")


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def key_words(lines: list) -> dict:
    """Which program lines a word of an output points to: names declared, values of settings, quoted titles."""
    out = {}
    for n, text in enumerate(lines, start=1):
        s = text.strip()
        if not s or s.startswith("#"):
            continue
        for q in re.findall(r'"([^"]{6,})"', s):
            out.setdefault(("str", q[:40]), set()).add(n)
        words = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", s)
        first = words[0] if words else ""
        if first in ("body", "particle", "anchor", "watch", "constraint", "let", "param", "evidence") and len(words) > 1:
            out.setdefault(("w", words[1]), set()).add(n)
        if first in ("planet", "theory") and len(words) > 1:
            out.setdefault(("w", words[1]), set()).add(n)
        if first == "step":
            out.setdefault(("num", re.sub(r"\D", "", s.split()[1]) if len(s.split()) > 1 else ""), set())
            out.setdefault(("w", "step"), set())
        if first == "stop" and len(words) > 2:
            out.setdefault(("w", words[2]), set()).add(n)
        if first in ("axes", "tier", "step", "stop"):
            out.setdefault(("kw", first), set()).add(n)
    return out


class Mapper:
    def __init__(self, source: list, lower_json: dict):
        self.source = source
        self.keys = key_words(source)
        self.calls = lower_json.get("calls", []) if isinstance(lower_json, dict) else []
        self.kw_lines = {k[1]: v for k, v in self.keys.items() if k[0] == "kw"}

    def by_words(self, text: str) -> set:
        found = set()
        words = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text))
        for (kind, k), lines in self.keys.items():
            if kind == "w" and k in words:
                found |= lines
            elif kind == "str" and k in text:
                found |= lines
        if re.search(r"\bh = 0\.001 s|dt=0\.001|\bstep\b.*0\.001", text):
            found |= self.kw_lines.get("step", set())
        return found

    def call_lines(self, index: int) -> set:
        if 0 <= index < len(self.calls):
            m = re.search(r":(\d+):", self.calls[index].get("span", ""))
            return {int(m.group(1))} if m else set()
        return set()


# ---- one stage's output, as rows -----------------------------------------------------------------------------------


def shorten(stage: str, text: str) -> tuple:
    lines = text.split("\n")
    notes = []
    if stage == "lex":
        pass
    if stage == "emit" and "code (Python)" in lines:
        at = lines.index("code (Python)")
        cut = len(lines) - (at + 1 + CODE_LINES)
        if cut > 0:
            lines = lines[:at + 1 + CODE_LINES]
            notes.append(f"The code is cut to its first {CODE_LINES} lines; {cut} more lines follow in the full output.")
    out = []
    cutwide = 0
    for ln in lines:
        if len(ln) > MAX_WIDTH:
            cutwide += 1
            ln = ln[:MAX_WIDTH] + f" ... [{len(ln) - MAX_WIDTH} more characters]"
        out.append(ln)
    if cutwide:
        notes.append(f"{cutwide} long lines are cut to {MAX_WIDTH} characters.")
    return out, notes


def render(stage: str, lines: list, head: dict, val: dict, mapper: Mapper, used: set, missing: set) -> str:
    rows = []
    header = None  # (indent, [titles])
    sections = []
    for i, line in enumerate(lines):
        if not line.strip():
            rows.append('<div class="row"> </div>')
            header = None
            continue
        indent = len(line) - len(line.lstrip(" "))
        body = line.strip()
        # which program lines the row came from
        refs = set()
        m = None
        if stage == "lex" and (m := re.match(r"(\d+):\d+", body)):
            refs = {int(m.group(1))}
        elif stage == "parse" and (m := re.match(r"(\d+)\s+(\S+?)(?: \+(\d+))?\s{2,}", body)):
            first = int(m.group(1))
            refs = set(range(first, first + 1 + int(m.group(3) or 0)))
        elif stage == "link" and (m := re.search(r":(\d+)$", body)):
            refs = {int(m.group(1))}
        elif stage == "lower" and (m := re.match(r"(\d+)\s+\d+\s+\w+", body)):
            refs = mapper.call_lines(int(m.group(1)))
        elif stage in ("action", "emit", "lower", "run", "principles", "theory"):
            refs = mapper.by_words(body)
        cells = None
        titles = []
        if header and indent >= header[0] and len(header[1]) >= 2:
            cells = re.split(r"\s{2,}", body, maxsplit=len(header[1]) - 1)
        if cells is None or len(cells) < 2 or (stage != "lex" and header and all(c in head for c in cells[:2])):
            cells = re.split(r"\s{2,}", body, maxsplit=3 if stage != "lex" else 2)
        # the header row of a table: its cells are all known titles
        is_head = len(cells) >= 2 and all(c.split(" ")[0] in head or c in head for c in cells)
        if is_head:
            header = (indent, cells)
            titles = [head.get(c) or head.get(c.split(" ")[0]) for c in cells]
            used.update(c for c in cells if c in head)
        elif header and indent >= header[0] and len(cells) >= 2:
            titles = []
            for j, c in enumerate(cells):
                t = val.get(c)
                if t is None and j < len(header[1]):
                    t = head.get(header[1][j])
                titles.append(t)
                if c in val:
                    used.add(c)
        else:
            if indent == 0:
                header = None
            titles = []
            for j, c in enumerate(cells):
                t = head.get(c) if j == 0 else val.get(c)
                if t is None and j == 0:
                    t = head.get(c.split(" ")[0])
                titles.append(t)
                if j == 0 and t:
                    used.add(c if c in head else c.split(" ")[0])
        parts = []
        # re-find the cells' positions so that spacing is kept
        pos = 0
        for c, t in zip(cells, titles):
            at = body.find(c, pos)
            if at < 0:
                break
            if at > pos:
                parts.append(esc(body[pos:at]))
            cls = ' class="tip"' if t else ""
            ttl = f' title="{esc(t)}"' if t else ""
            parts.append(f"<span{cls}{ttl}>{esc(c)}</span>")
            pos = at + len(c)
        parts.append(esc(body[pos:]))
        if not any(titles) and not refs and indent == 0 and len(cells) == 1:
            sections.append(body)
        data = f' data-lines="{" ".join(str(x) for x in sorted(refs))}"' if refs else ""
        rows.append(f'<div class="row{" has" if refs else ""}"{data}>{" " * indent}{"".join(parts)}</div>')
    return "\n".join(rows)


def legend(head: dict, val: dict, used: set) -> str:
    items = [(k, v) for k, v in head.items() if k in used] + [(k, v) for k, v in val.items() if k in used]
    if not items:
        return ""
    return ("<dl class=\"legend\">" + "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in items) + "</dl>")


def principles_block(stage: str, text: str, mapper: Mapper, head: dict) -> str:
    """The principles and theory outputs: each section with its one line, then the rows."""
    lines = text.split("\n")
    blocks = []
    cur = None
    if stage == "theory":  # one table: the theory, the precision, then a row for each edge
        lines = ["theory map"] + ["  " + ln for ln in lines]
    for ln in lines:
        if ln and not ln.startswith(" "):
            if cur:
                blocks.append(cur)
            cur = (ln, [])
        elif cur:
            cur[1].append(ln)
        else:
            cur = (ln, [])
    if cur:
        blocks.append(cur)
    out = []
    for title, rest in blocks:
        key = title
        what = SECTION.get(key)
        if stage == "theory" and key not in SECTION:
            what = None
        raw = [title] + rest
        used = set()
        body = render(stage, raw, head, {}, mapper, used, set())
        note = f'<p class="sec">{esc(what)}</p>' if what else ""
        if not what:
            print(f"pipeline: no one-line for {stage} section {title!r}", file=sys.stderr)
        out.append(f'<div class="block">{note}<div class="out">{body}</div></div>')
    return "\n".join(out)


def program_panes(name: str, path: str, blurb: str) -> tuple:
    source = (ROOT / path).read_text(encoding="utf-8").rstrip("\n").split("\n")
    lower_json = {}
    try:
        lower_json = json.loads(world("stage", "lower", "--json", path))
    except Exception:
        pass
    mapper = Mapper(source, lower_json)
    code = "".join(f'<div class="src" data-line="{n}"><span class="no">{n}</span><span class="tx">{esc(t) or " "}</span>'
                   f"</div>" for n, t in enumerate(source, start=1))
    panes = {}
    for stage in STAGES:
        text = world("stage", stage, path)
        lines, notes = shorten(stage, text)
        used = set()
        body = render(stage, lines, HEAD[stage], VAL.get(stage, {}), mapper, used, set())
        if stage == "check" and "0 errors" in text:
            body += ('<div class="row"> </div><div class="row">No error: each line has a type and a unit, and the '
                     "program may go on to the next stage.</div>")
        note = "".join(f'<p class="cut">{esc(n)}</p>' for n in notes)
        count = sum(1 for _ in lines)
        panes[stage] = (f'<div class="out">{body}</div>{note}<p class="cut">{count} lines of output shown.</p>',
                        f'<h4>What each column and field means</h4>{legend(HEAD[stage], VAL.get(stage, {}), used)}')
    after = {}
    for kind in ("principles", "theory"):
        after[kind] = principles_block(kind, world(kind, path), mapper, HEAD_PR)
    return code, panes, after


def page() -> str:
    progs = []
    for name, path, blurb in PROGRAMS:
        code, panes, after = program_panes(name, path, blurb)
        progs.append((name, path, blurb, code, panes, after))
    out = [HEAD_HTML]
    out.append('<nav class="switch">Program: ' + "".join(
        f'<button class="prog" data-prog="{p[0]}">{esc(p[0])}.scene <small>{esc(p[2])}</small></button>' for p in progs)
        + "</nav>")
    for idx, (name, path, blurb, code, panes, after) in enumerate(progs):
        out.append(f'<section class="program" id="prog-{name}" data-prog="{name}"'
                   f'{"" if idx == 0 else " hidden"}>')
        out.append(f'<div class="cols"><div class="left"><h2>The program</h2><p class="path">{esc(path)}</p>'
                   f'<p class="hint">Click a line: the rows that came from it light up in every stage.</p>'
                   f'<div class="code">{code}</div></div><div class="right"><h2>The stages</h2><div class="tabs">')
        out.append("".join(f'<button class="tab" data-stage="{s}">{i}. {s}</button>'
                           for i, s in enumerate(STAGES, start=1)))
        out.append('<button class="tab" data-stage="after">9. result and principles</button></div>')
        for s in STAGES:
            what, inp, outp = INTRO[s]
            out.append(f'<div class="pane" data-stage="{s}" hidden><div class="intro"><p>{esc(what)}</p>'
                       f'<p><b>In:</b> {esc(inp)}</p><p><b>Out:</b> {esc(outp)}</p></div>'
                       f'<p class="cmd">python tools/world.py stage {s} {esc(path)}</p>{panes[s][0]}{panes[s][1]}'
                       "</div>")
        out.append('<div class="pane" data-stage="after" hidden><div class="intro"><p>After the run: the result, and '
                   "two reports the engine writes from the run: the principles (which laws the run obeyed, which "
                   "assumptions it rests on) and the theory map (how far the answer is from the next theory). Each "
                   "section has one line saying what it reports.</p></div>"
                   f'<h3>The run\'s result</h3><p class="sec">The stop, then the time of each watch with its range, '
                   f"then a verdict for each evidence line (see stage 8).</p>"
                   f'{panes["run"][0]}'
                   f'<h3>The principles</h3><p class="cmd">python tools/world.py principles {esc(path)}</p>'
                   f'{after["principles"]}<h3>The theory map</h3><p class="cmd">python tools/world.py theory '
                   f'{esc(path)}</p>{after["theory"]}</div>')
        out.append("</div></div></section>")
    out.append(TAIL_HTML)
    return "\n".join(out)


HEAD_HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>The pipeline of the scene language</title>
<style>
:root{--ink:#1d2330;--mut:#59606e;--line:#d9dde3;--bg:#fff;--soft:#f5f7fa;--hi:#fff1b8;--acc:#1f5fbf}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
header.top{padding:20px 24px 8px;max-width:1500px;margin:auto}
h1{font-size:26px;margin:0 0 6px}h2{font-size:18px;margin:0 0 6px}h3{font-size:17px;margin:20px 0 4px}h4{font-size:15px;margin:18px 0 6px}
.lede{color:var(--mut);max-width:80ch;margin:0 0 8px}
.switch{max-width:1500px;margin:auto;padding:6px 24px}
button{font:inherit;cursor:pointer}
.prog{border:1px solid var(--line);background:var(--soft);padding:6px 12px;border-radius:6px;margin-right:6px}
.prog small{color:var(--mut)}.prog.on{background:var(--acc);color:#fff;border-color:var(--acc)}.prog.on small{color:#dbe6fa}
.cols{display:grid;grid-template-columns:minmax(360px,5fr) 8fr;gap:20px;max-width:1500px;margin:auto;padding:8px 24px 40px}
@media(max-width:900px){.cols{grid-template-columns:1fr}}
.left,.right{min-width:0}
.left{position:sticky;top:0;align-self:start;max-height:100vh;overflow:auto}
@media(max-width:900px){.left{position:static;max-height:none}}
.path,.cmd{font:13px ui-monospace,Menlo,monospace;color:var(--mut);margin:2px 0 8px}
.hint{color:var(--mut);margin:0 0 8px;font-size:14px}
.code{border:1px solid var(--line);border-radius:6px;font:13.5px/1.55 ui-monospace,Menlo,monospace;background:#fff;overflow:auto}
.src{display:flex;cursor:pointer;white-space:pre}.src:hover{background:var(--soft)}
.src .no{flex:0 0 3em;text-align:right;padding-right:10px;color:#8a909c;user-select:none;background:var(--soft)}
.src .tx{padding-left:8px}.src.sel{background:var(--hi)}
.tabs{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0 10px}
.tab{border:1px solid var(--line);background:var(--soft);padding:5px 10px;border-radius:6px;font-size:14px}
.tab.on{background:var(--acc);color:#fff;border-color:var(--acc)}
.intro{background:var(--soft);border-left:4px solid var(--acc);padding:6px 14px;margin:0 0 10px;border-radius:4px}
.intro p{margin:6px 0}
.out{border:1px solid var(--line);border-radius:6px;padding:8px 4px;font:13px/1.5 ui-monospace,Menlo,monospace;overflow:auto;background:#fff;margin:4px 0}
.row{white-space:pre;padding:0 10px}.row.has{cursor:default}.row.hl{background:var(--hi)}
.tip{border-bottom:1px dotted #8a909c;cursor:help}
.tip:hover{background:#dce9ff}
.legend{display:grid;grid-template-columns:max-content 1fr;gap:3px 14px;font-size:14px;margin:0}
.legend dt{font:13px ui-monospace,Menlo,monospace;color:var(--ink);font-weight:600}.legend dd{margin:0;color:var(--ink)}
.cut,.sec{color:var(--mut);font-size:14px;margin:4px 0}.sec{color:var(--ink)}
.block{margin:8px 0}
.tab .n{opacity:.7}
</style></head><body>
<header class="top"><h1>The pipeline of the scene language</h1>
<p class="lede">A program is text. Before the engine can run it, the text passes through eight stages, each reading the
output of the one before. This page shows the real output of each stage for two programs. Click a stage to see its
output. Hover a word of the output to read what it means. Click a line of the program to see which rows came from it.</p>
<p class="lede">Generated by <code>tools/language/build_pipeline_page.py</code> from runs of <code>tools/world.py</code>; it is
regenerated when the stages change.</p></header>
"""

TAIL_HTML = """<script>
(function(){
var prog=null, stage='lex';
function sections(){return document.querySelectorAll('section.program')}
function showProg(name){prog=name;sections().forEach(function(s){s.hidden=s.dataset.prog!==name});
 document.querySelectorAll('.prog').forEach(function(b){b.classList.toggle('on',b.dataset.prog===name)});showStage(stage);try{sessionStorage.setItem('p',name)}catch(e){}}
function showStage(st){stage=st;sections().forEach(function(s){
 s.querySelectorAll('.pane').forEach(function(p){p.hidden=p.dataset.stage!==st});
 s.querySelectorAll('.tab').forEach(function(t){t.classList.toggle('on',t.dataset.stage===st)});});}
function pick(sec,line){var on=sec.querySelector('.src[data-line="'+line+'"]').classList.contains('sel');
 sec.querySelectorAll('.src.sel').forEach(function(e){e.classList.remove('sel')});
 sec.querySelectorAll('.row.hl').forEach(function(e){e.classList.remove('hl')});
 if(on)return;
 sec.querySelector('.src[data-line="'+line+'"]').classList.add('sel');
 sec.querySelectorAll('.row[data-lines]').forEach(function(r){
  if((' '+r.dataset.lines+' ').indexOf(' '+line+' ')>=0)r.classList.add('hl')});
 var first=sec.querySelector('.pane:not([hidden]) .row.hl'); if(first&&first.scrollIntoView){first.scrollIntoView({block:'nearest'})}}
document.querySelectorAll('.prog').forEach(function(b){b.addEventListener('click',function(){showProg(b.dataset.prog)})});
document.querySelectorAll('.tab').forEach(function(b){b.addEventListener('click',function(){showStage(b.dataset.stage)})});
document.querySelectorAll('.src').forEach(function(e){e.addEventListener('click',function(){pick(e.closest('section'),e.dataset.line)})});
var h=location.hash.replace('#',''),parts=h.split('/');
var first=document.querySelector('.prog').dataset.prog;
var start=parts[0]&&document.getElementById('prog-'+parts[0])?parts[0]:first;
if(parts[1])stage=parts[1];
showProg(start);
if(parts[2]){pick(document.getElementById('prog-'+start),parts[2])}
})();
</script></body></html>
"""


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
