"""The stages of the scene language (docs/language/stages.md): lex, parse, link, check, action, lower, then run.

check(text) runs lex to lower in one call and returns Checked: every error, sorted by span, and the form where there
is no error. The checks run on the partial tree after a parse error, so one call reports the errors of every line. A
failure of the compiler is E901 on the first line. A fragment (a specification example with `...`) is checked with
`fragment` or `declare`. lint() reads a program with no error and reports format, default and unused findings.
"""

from __future__ import annotations

import dataclasses
import difflib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from simulation.language.lowering import action, form as F, lower
from simulation.language.checker import check as check_module
from simulation.language.frontend import errors, expand, lexer, names, parser
from simulation.language.frontend import printer, tables
from simulation.language.analysis import run_core
from simulation.language.stages import (  # noqa: F401
    ROOT,
    Linked,
    _Elided,
    check_stage,
    lex_stage,
    link_stage,
    parse_stage,
)

STAGES = ("lex", "parse", "link", "check", "action", "emit", "lower", "run")
FAILED = "the program has an error"
FRAGMENT_REASON = "a fragment is checked and not lowered"
SUPPRESSED_BY_FRAGMENT = ("E604",)


def action_stage(linked: Linked, *, table=None, checked=None):
    """A checked program to its ActionWorld (simulation/language/lowering/action.py): the world a form of today's rows reads
    as, or the world of the action's own rows; the IR's reason (a str) where it does not hold the program yet."""
    table = table if table is not None else tables.load_constructs()
    checked = checked if checked is not None else check_stage(linked, table=table)
    form = lower._Lowering(linked, checked, table).form()
    made, world = action.through(form)
    if not isinstance(world, str):
        return world
    call = next((c for c in made.calls if c.method == "add_action_system"), None)
    return world if call is None else action.decode(call.args["system"].value.args["text"].text)



def emit_stage(linked: Linked, *, table=None, checked=None):
    """A checked program to its emitted step (simulation/language/codegen/emit.py): the world's equations by symbolic
    differentiation and one step of its integrator as straight-line interval code. Raises emit.NotEmitted with the
    reason where the stage does not hold the world yet."""
    from simulation.language.codegen import emit
    table = table if table is not None else tables.load_constructs()
    checked = checked if checked is not None else check_stage(linked, table=table)
    form = lower._Lowering(linked, checked, table).form()
    return emit.emit_form(form, Path(linked.file).stem if getattr(linked, "file", None) else "the world")

def lower_stage(linked: Linked, *, table=None, checked=None):
    """A checked program to its form: the Scene calls in their order (I1 to I3); Tiers 0 and 1 pass through the action
    IR (action.through)."""
    table = table if table is not None else tables.load_constructs()
    checked = checked if checked is not None else check_stage(linked, table=table)
    form = lower._Lowering(linked, checked, table).form()
    form, _world = action.through(form)
    return action.with_its_integrator(form)  # A10.9: a world of the action's rows names the step it is taken by


# ---- the front end in one call ------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Checked:
    """lex to lower in one call: the errors by span, the sources of the files they name, the form (None where the
    program has an error, with the reason in `lowering`)."""

    file: str
    errors: tuple
    sources: dict = field(default_factory=dict)
    form: Optional[F.Form] = None
    lowering: str = ""

    @property
    def compiler_failed(self) -> bool:
        return any(error.code == "E901" for error in self.errors)


def check(text: str, *, file: str, folder: Optional[Path] = None, root: Optional[Path] = ROOT,
          fragment: bool = False, declare: tuple = ()) -> Checked:
    """Run lex, parse, link, check and lower on a program read from `file`. Parts are read from `folder` (the file's
    folder by default) and the lock from `root`."""
    folder = Path(file).parent if folder is None else Path(folder)
    sources = {file: tuple(text.split("\n"))}
    if not fragment and not declare:
        from simulation.language.lowering import handover  # rule 6.4.6: a world that starts from another world's state
        try:
            prepared = handover.prepare(
                text, file=file, folder=folder, root=root, check_fn=check, run_fn=run_core.run, default_root=ROOT
            )
        except Exception as exc:  # the compiler's own failure: E901 on the first line
            return Checked(file, (_compiler_error(file, text, exc),), sources, None, "the compiler failed")
        if prepared is not None:
            if prepared.errors:
                return Checked(file, _sorted(prepared.errors), sources, None, FAILED)
            inner = check(prepared.text, file=file, folder=folder, root=root)
            moved = _sorted(prepared.map_error(e) for e in inner.errors)
            form = _form_moved(inner.form, prepared) if inner.form is not None else None
            return Checked(file, moved, {**inner.sources, **sources}, form, inner.lowering)
    table = tables.load_constructs()
    try:
        linked = link_stage(text, file=file, folder=folder, root=root, table=table, elided=tuple(declare))
        try:
            checked = check_stage(linked, table=table)
        except Exception:  # noqa: BLE001
            if linked.errors:  # the check failed on a name the link refused (a let named as a unit, E303): the
                # link's errors are the program's, and the failure that follows from them is no fault of the compiler
                return Checked(file, _sorted(linked.errors), sources, None, FAILED)
            raise
        found = list(linked.errors) + list(checked.errors)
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
            lowered = lower_stage(linked, table=table, checked=checked)
        except lower.LowerError as refusal:
            return Checked(file, tuple(refusal.errors), sources, None, FAILED)
        except lower.NotLowered as waiting:
            return Checked(file, (), sources, None, str(waiting))
        return Checked(file, (), sources, lowered, "")
    except Exception as exc:  # the compiler's own failure: E901 on the first line
        return Checked(file, (_compiler_error(file, text, exc),), sources, None, "the compiler failed")


def _form_moved(form, prepared):
    """A form lowered from a program with its hand-over written in (rule 6.4.6), its spans moved to the program as
    written, so that a refusal of the run names the line the author wrote."""
    def moved(span):
        if not span:
            return span
        head, _, tail = span.rpartition(":")
        name, _, line = head.rpartition(":")
        if name != prepared.file or not line.isdigit():
            return span
        return f"{name}:{prepared.original_line(int(line))}:{tail}"

    def call(c):
        args = {k: dataclasses.replace(a, span=moved(a.span)) for k, a in c.args.items()}
        return dataclasses.replace(c, span=moved(c.span), args=args)

    questions = tuple(dataclasses.replace(q, span=moved(q.span)) for q in form.questions)
    header = dict(form.header)
    header["handed"] = F.Text(f"{Path(prepared.source).name} at {prepared.moment}"
                              + (" (estimated)" if prepared.estimated else ""))
    return dataclasses.replace(form, calls=tuple(call(c) for c in form.calls), questions=questions, header=header)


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
    from simulation.language.frontend.table import columns, keys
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
    from simulation.language.frontend import syntax as S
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
