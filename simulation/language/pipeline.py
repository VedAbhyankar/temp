"""The stages of the scene language. Each stage takes the output of the stage before it (docs/language/stages.md).

    stage    input                          output
    lex      program text                   tokens, lexical errors                         lexer.Lexed
    parse    program text                   syntax tree, syntax errors                     parser.ParsedProgram
    link     syntax tree                    parts in place, names resolved, link errors    Linked
    check    linked program                 errors of types, units, tiers, assumptions     tuple of errors.Error
    lower    checked program                intermediate form (Scene calls, action IR)     form.Form
    run      form                           run to the stop, answers                       Ran

lint is apart from the chain: it reads a program with no error and gives what is legal but looks wrong (Lint each).

check(text) runs lex to lower in one call and returns Checked: every error of the first four stages, sorted by span,
and the form where there is no error. The checks run on the partial tree after a parse error, so one call reports the
errors of every line. A failure of the compiler is E901 on the first line of the program.

A fragment (an example of the specification whose `...` stands for lines) is checked with `fragment` (E604, no stop,
is not reported) or `declare` (the names the elided lines declare).

Standard library and the sibling modules of simulation/language only.
"""

from __future__ import annotations

import difflib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from simulation.language import action, errors, expand, form as F, lexer, lower, names, parser, printer, tables

ROOT = Path(__file__).resolve().parents[2]
STAGES = ("lex", "parse", "link", "check", "lower", "run")
FAILED = "the program has an error"
FRAGMENT_REASON = "a fragment is checked and not lowered"
SUPPRESSED_BY_FRAGMENT = ("E604",)


# ---- lex and parse --------------------------------------------------------------------------------------------------


def lex_stage(text: str, file: str) -> lexer.Lexed:
    """Text to tokens (L1 to L11)."""
    return lexer.lex(text, file=file)


def parse_stage(text: str, file: str) -> parser.ParsedProgram:
    """Text to the syntax tree (sections 2.2 to 2.7). The parser lexes the text itself."""
    return parser.parse_program(text, path=file)


# ---- link -------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Linked:
    """A parsed program with its includes replaced by the parts' statements (each part checked against
    worlds/scene.lock) and its names resolved.

    flat: the text with the parts in place; origin: (file, line) of each line of flat; parts: F.Source of each part;
    parsed: the parse of flat; resolution: names.Resolution; errors: the parse's, the parts' and the names' errors."""

    file: str
    text: str
    flat: str
    origin: Optional[tuple]
    parts: tuple
    parsed: parser.ParsedProgram
    resolution: Optional[names.Resolution]
    errors: tuple
    expansion: object = None


def link_stage(text: str, *, file: str, folder: Optional[Path] = None, root: Optional[Path] = ROOT,
               parsed: Optional[parser.ParsedProgram] = None, table=None, elided=()) -> Linked:
    """Parse to linked: includes resolved against worlds/scene.lock (E701 to E705), names resolved (E301 to E310)."""
    folder = Path(file).parent if folder is None else Path(folder)
    table = table if table is not None else tables.load_constructs()
    parsed = parsed if parsed is not None else parse_stage(text, file)
    expansion = expand.expand(text, file=file, folder=folder, root=root)
    found = list(parsed.errors) + list(expansion.errors)
    if parsed.tree is None:
        return Linked(file, text, text, None, (), parsed, None, _sorted(found), expansion)
    flat, origin, parts, program = text, None, (), parsed
    if not (parsed.errors or expansion.errors):
        flat, origin, parts = lower._flatten(text, file=file, folder=folder, root=root)
        program = parser.parse_program(flat, path=file)
        if program.tree is None:
            return Linked(file, text, flat, origin, parts, program, None, _sorted(found + list(program.errors)),
                          expansion)
    declared = tuple(program.declared) + tuple(lower._Elided(name) for name in elided)
    resolution = names.resolve(program.tree, file=file, source=flat, constructs=table, declared=declared)
    return Linked(file, text, flat, origin, parts, program, resolution, _sorted(found + list(resolution.errors)),
                  expansion)


# ---- check, lower ----------------------------------------------------------------------------------------------


def _lowering(linked: Linked, table, elided=()):
    return lower._Lowering(linked.parsed, linked.text, linked.file, table, linked.flat, linked.origin, linked.parts,
                           elided=elided)


def check_stage(linked: Linked, *, table=None, elided=()) -> tuple:
    """Linked to the errors of types, units, slots, statements, counts, tiers, axes and assumptions (the link's
    errors not repeated)."""
    if linked.parsed.tree is None:
        return ()
    table = table if table is not None else tables.load_constructs()
    found = _lowering(linked, table, elided).checks(strict=False)
    return _sorted(e for e in found if e not in linked.errors)


def lower_stage(linked: Linked, *, table=None):
    """A checked program to its form: the Scene calls in their order (I1 to I3); Tiers 0 and 1 pass through the action
    IR (action.through). A program with sweeps gives a family: one (key, form) per member."""
    table = table if table is not None else tables.load_constructs()
    if lower.has_sweep(linked.text, file=linked.file):
        return lower.lower_family(linked.text, file=linked.file, table=table,
                                  folder=Path(linked.file).parent, root=ROOT)
    form = _lowering(linked, table).form()
    form, _world = action.through(form)
    return form


# ---- the front end in one call ------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Checked:
    """lex to lower in one call: the errors by span, the sources of the files they name, the form (None where the
    program has an error, with the reason in `lowering`), and a sweep's family."""

    file: str
    errors: tuple
    sources: dict = field(default_factory=dict)
    form: Optional[F.Form] = None
    lowering: str = ""
    family: tuple = ()

    @property
    def compiler_failed(self) -> bool:
        return any(error.code == "E901" for error in self.errors)


def check(text: str, *, file: str, folder: Optional[Path] = None, root: Optional[Path] = ROOT,
          fragment: bool = False, declare: tuple = ()) -> Checked:
    """Run lex, parse, link, check and lower on a program read from `file`. Parts are read from `folder` (the file's
    folder by default) and the lock from `root`."""
    folder = Path(file).parent if folder is None else Path(folder)
    table = tables.load_constructs()
    sources = {file: tuple(text.split("\n"))}
    try:
        linked = link_stage(text, file=file, folder=folder, root=root, table=table, elided=tuple(declare))
        found = list(linked.errors) + list(check_stage(linked, table=table, elided=tuple(declare)))
        if any(error.primary.file != file for error in found) and linked.expansion is not None:
            sources.update(linked.expansion.sources)
        if fragment:
            found = [error for error in found if error.code not in SUPPRESSED_BY_FRAGMENT]
        found = _sorted(found)
        if found:
            return Checked(file, found, sources, None, FAILED)
        if fragment or declare:
            return Checked(file, (), sources, None, FRAGMENT_REASON)
        try:
            lowered = lower_stage(linked, table=table)
        except lower.LowerError as refusal:
            return Checked(file, tuple(refusal.errors), sources, None, FAILED)
        except lower.NotLowered as waiting:
            return Checked(file, (), sources, None, str(waiting))
        if isinstance(lowered, tuple):
            return Checked(file, (), sources, None, "", lowered)
        return Checked(file, (), sources, lowered, "")
    except Exception as exc:  # the compiler's own failure: E901 on the first line
        return Checked(file, (_compiler_error(file, text, exc),), sources, None, "the compiler failed")


def _sorted(found) -> tuple:
    return tuple(sorted(dict.fromkeys(found), key=errors.sort_key))


def _compiler_error(file: str, text: str, exc: BaseException) -> errors.Error:
    first = text.split("\n", 1)[0]
    span = errors.Span(file, 1, 1, max(1, len(first)))
    message = f"the compiler failed on this line: {type(exc).__name__}: {exc}"
    return errors.Error("E901", span, message, errors.CODES["E901"]["help"])


def report_text(checked: Checked) -> str:
    """The errors in the text form of E1; past 50, `and N errors more`."""
    return errors.format_report(checked.errors, checked.sources)


def summary_text(checked: Checked) -> str:
    """`FILE: N errors.`"""
    return f"{checked.file}: {len(checked.errors)} errors."


def record_lines(checked: Checked) -> list:
    """A program with no error as key-value lines: tier, axes, calls by phase, watches, film, defaults."""
    from simulation.language.table import columns, keys
    if checked.family:
        return keys([("family", ", ".join(key for key, _form in checked.family))])
    form = checked.form
    if form is None:
        return keys([("lowered", f"no: {checked.lowering}")]) if checked.lowering else []
    stated = form.tier.stated
    phases = " ".join(f"{phase}:{sum(1 for c in form.calls if c.phase == phase)}"
                      for phase in sorted({c.phase for c in form.calls}))
    pairs = [("tier", f"{stated if stated is not None else '-'} (needs {form.tier.needed})"),
             ("axes", form.axes), ("calls", f"{len(form.calls)}  by phase {phases}"),
             ("watches", " ".join(w.label for w in form.watches) or "-")]
    if form.film is not None:
        film = form.film
        size = "{}x{}".format(*film.size) if film.size is not None else "1920x1080"
        pairs.append(("film", f"{len(film.shots)} shots, {len(film.captions)} captions, {len(film.stills)} stills, "
                              f"{film.fps if film.fps is not None else 60} fps, {size}"))
    lines = keys(pairs)
    if form.defaults:
        lines += ["defaults"] + ["  " + line for line in
                                 columns(None, [(d.slot if d.slot == d.construct else f"{d.construct}.{d.slot}", _plain(d.value), d.assumption)
                                                for d in form.defaults])]
    return lines


def _plain(value) -> str:
    for name in ("word", "text", "n"):
        if hasattr(value, name):
            return str(getattr(value, name))
    if hasattr(value, "on"):
        return "on" if value.on else "off"
    if hasattr(value, "value"):
        return repr(value.value)
    return str(value)


# ---- the canonical form and lint -------------------------------------------------------------------------------


def format_text(text: str, file: str = "program.scene") -> Optional[str]:
    """The canonical text of a program (K1 to K9), or None where its parse holds an error or the printer refuses its
    tree."""
    parsed = parser.parse_program(text, path=file)
    if parsed.errors or parsed.tree is None:
        return None
    try:
        return printer.write_program(parsed.tree, tables.load_constructs())
    except printer.PrinterError:
        return None


@dataclass(frozen=True)
class Lint:
    """A finding of lint: its kind, its line (0 for the whole file), and what it found."""

    kind: str
    line: int
    text: str


def lint(text: str, *, file: str, folder: Optional[Path] = None) -> tuple:
    """What is legal but looks wrong, in a program with no error:
    format: a line the canonical form writes differently (the first such line);
    default: a setting the program leaves to the Scene's default (integrator, metric, ...), with its assumption;
    unused: a let, param or watch that no statement reads."""
    checked = check(text, file=file, folder=folder)
    if checked.errors:
        return ()
    found = []
    canonical = format_text(text, file)
    if canonical is not None and canonical != text:
        diff = difflib.SequenceMatcher(None, text.split("\n"), canonical.split("\n"))
        first = next((op for op in diff.get_opcodes() if op[0] != "equal"), None)
        if first is not None:
            found.append(Lint("format", first[1] + 1, "not in canonical form (world.py fmt)"))
    if checked.form is not None:
        for d in checked.form.defaults:
            found.append(Lint("default", 0, f"{d.construct} {_plain(d.value)}: the Scene's default ({d.assumption})"))
    found.extend(_unused(text, file))
    return tuple(found)


def _unused(text: str, file: str) -> list:
    """The lets, params and watches that no other line names."""
    import re
    parsed = parser.parse_program(text, path=file)
    if parsed.tree is None:
        return []
    from simulation.language import syntax as S
    lines = text.split("\n")
    out = []
    for statement in parsed.tree.body.statements:
        alt = statement.alternative
        if isinstance(alt, (S.Let, S.Param)):
            name, kind = alt.name.text, "let" if isinstance(alt, S.Let) else "param"
        elif isinstance(alt, S.Watch) and alt.rest is not None and alt.rest.target is not None:
            name, kind = alt.head.text, "watch"
        else:
            continue
        own = statement.span.start_line
        pattern = re.compile(rf"(?<![\w.]){re.escape(name)}(?!\w)")
        if not any(pattern.search(line.split("#", 1)[0]) for n, line in enumerate(lines, start=1) if n != own):
            out.append(Lint("unused", own, f"{kind} {name} is not read"))
    return out
