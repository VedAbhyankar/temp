"""Sprint B26 of docs/project/plans/language_spec.md (section 12.2): the pipeline the commands of tools/world.py run.

check(text) gives a program's errors (E1, E3): the parse's, the expansion's (parts, params, sweeps: expand.expand) and
the checks of lower.diagnose (names, tiers and axes, values, slots and calls, statements, counts), run on the partial
tree after a parse error (E3.3). A program with no error gives its form, or the reason its lowering waits for. A
failure of the compiler itself is E901 (E7), printed on the program's first line, and the exit status is 2.

A fragment is an example of the specification (B16): its stop and its undeclared names lie in the lines its `...`
stands for. With `fragment`, E604 (no stop) is not reported, since those lines hold the stop; with `declare`, the names
given are declared by those lines, as tests/test_language_names.py declares them. Nothing else is suppressed.

format_text(text) is the canonical text of a program (K1 to K9) or None where the parse holds an error (T3).

Standard library and the sibling modules of simulation/language only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from simulation.language import action, errors, expand, form as F, lower, parser, printer, tables

ROOT = Path(__file__).resolve().parents[2]
FAILED = "the program has an error, so it is not lowered"
FRAGMENT_REASON = ("the program is a fragment: its stop and its declared names lie in the lines its `...` stands for, "
                   "so it is checked and not lowered")
SUPPRESSED_BY_FRAGMENT = ("E604",)  # the stop: a fragment's stop lies in the elided lines (B16)


@dataclass(frozen=True)
class Checked:
    """A program's report: its errors in the order of their spans, the sources of the files they name, its form where
    it lowers (else None, with the reason in `lowering`)."""

    file: str
    errors: tuple
    sources: dict = field(default_factory=dict)
    form: Optional[F.Form] = None
    lowering: str = ""
    family: tuple = ()  # a program with sweeps: one (key, form) per member (lower.lower_family, W1)

    @property
    def compiler_failed(self) -> bool:
        return any(error.code == "E901" for error in self.errors)


def check(text: str, *, file: str, folder: Optional[Path] = None, root: Optional[Path] = ROOT,
          fragment: bool = False, declare: tuple = ()) -> Checked:
    """The report of a program read from `file`: parts and params are read from `folder` (the file's own folder by
    default) and the lock from `root`. See the module's notes for `fragment` and `declare`."""
    folder = Path(file).parent if folder is None else Path(folder)
    table = tables.load_constructs()
    sources = {file: tuple(text.split("\n"))}
    try:
        found = list(lower.diagnose(text, file=file, table=table, folder=folder, root=root, elided=tuple(declare)))
        if any(error.primary.file != file for error in found):
            sources.update(expand.expand(text, file=file, folder=folder, root=root).sources)
        if fragment:
            found = [error for error in found if error.code not in SUPPRESSED_BY_FRAGMENT]
        found = sorted(dict.fromkeys(found), key=errors.sort_key)
        if found:
            return Checked(file, tuple(found), sources, None, FAILED)
        if fragment or declare:
            return Checked(file, (), sources, None, FRAGMENT_REASON)
        return _lowered(text, file, folder, root, table, sources)
    except Exception as exc:  # the compiler's own failure: E901, the program's first line (E7)
        return Checked(file, (_compiler_error(file, text, exc),), sources, None, "the compiler failed")


def _lowered(text, file, folder, root, table, sources) -> Checked:
    if lower.has_sweep(text, file=file):
        try:
            family = lower.lower_family(text, file=file, table=table, folder=folder, root=root)
        except lower.LowerError as refusal:
            return Checked(file, tuple(refusal.errors), sources, None, FAILED)
        except lower.NotLowered as waiting:
            return Checked(file, (), sources, None, str(waiting))
        return Checked(file, (), sources, None, "", family)
    try:
        lowered = lower.lower(text, file=file, table=table, folder=folder, root=root)
    except lower.LowerError as refusal:
        return Checked(file, tuple(refusal.errors), sources, None, FAILED)
    except lower.NotLowered as waiting:
        return Checked(file, (), sources, None, str(waiting))
    lowered, _world = action.through(lowered)  # A1: Tiers 0 and 1 run through the action IR, bit for bit today's calls
    lowered = action.with_its_integrator(lowered)  # A1: a world of the action's rows names the step it is taken by
    return Checked(file, (), sources, lowered, "")


def _compiler_error(file: str, text: str, exc: BaseException) -> errors.Error:
    first = text.split("\n", 1)[0]
    span = errors.Span(file, 1, 1, max(1, len(first)))
    message = f"the compiler failed on this line: {type(exc).__name__}: {exc}"
    return errors.Error("E901", span, message, errors.CODES["E901"]["help"])


def report_text(checked: Checked) -> str:
    """The error block of a report (E1, E3): every error in the text form, then `and N errors more` past 50."""
    return errors.format_report(checked.errors, checked.sources)


def summary_text(checked: Checked) -> str:
    """The summary line that check prints after the errors (T2): `FILE: language 1, 0 errors.` or `FILE: N errors.`"""
    if checked.errors:
        return f"{checked.file}: {len(checked.errors)} errors."
    return f"{checked.file}: language 1, 0 errors."


def record_lines(checked: Checked) -> list:
    """The summary of a program with no error (T2): the tier, the axes, the calls by phase, the watches, and the
    default records (S35), each with its assumption. A program that does not lower says why, in a line."""
    if checked.family:
        keys = ", ".join(key for key, _form in checked.family)
        return [f"  a family of {len(checked.family)} members (sweep): {keys}."]
    form = checked.form
    if form is None:
        return [f"  not lowered: {checked.lowering}."] if checked.lowering else []
    stated = form.tier.stated is not None
    lines = [f"  tier {form.tier.stated if stated else form.tier.needed}"
             f"{', stated' if stated else ', not stated'}; the constructs need tier {form.tier.needed}.",
             f"  axes {form.axes}; {len(form.calls)} calls: " + "; ".join(
                 f"phase {phase}, {sum(1 for c in form.calls if c.phase == phase)}"
                 for phase in sorted({c.phase for c in form.calls})) + "."]
    labels = ", ".join(w.label for w in form.watches)
    lines.append(f"  watches: {labels or 'none'}.")
    if form.film is not None:
        film = form.film

        def count(n, word):
            return f"{n} {word}{'' if n == 1 else 's'}"

        size = "{} x {}".format(*film.size) if film.size is not None else "1920 x 1080"
        lines.append(f"  film: {count(len(film.shots), 'shot')}, {count(len(film.captions), 'caption')}, "
                     f"{count(len(film.stills), 'still')}, {film.fps if film.fps is not None else 60} fps, {size}"
                     f"{'' if film.shots else ', the default shot'}.")
    if form.defaults:
        lines.append("  defaults:")
        lines.extend(f"    {d.sentence} ({d.assumption})" for d in form.defaults)
    return lines


def format_text(text: str, file: str = "program.scene") -> Optional[str]:
    """The canonical text of a program (K1 to K9), or None where its parse holds an error or the printer refuses its
    tree (PrinterError: a word the table does not hold)."""
    parsed = parser.parse_program(text, path=file)
    if parsed.errors or parsed.tree is None:
        return None
    try:
        return printer.write_program(parsed.tree, tables.load_constructs())
    except printer.PrinterError:
        return None


def is_language_1(text: str) -> bool:
    """A program is the new language's when its first line is `language 1` (the switch of section 11.3 reads it)."""
    return text.split("\n", 1)[0].strip() == "language 1"
