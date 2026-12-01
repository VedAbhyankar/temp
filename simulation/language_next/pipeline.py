"""Sprint B26 of docs/project/plans/language_spec.md (section 12.2): the pipeline the commands of tools/world_next.py run.

check(text) gives a program's errors (E1, E3): the parse's, the checks of lower.diagnose (names, tiers and axes, values,
slots and calls, statements, counts), the expansion of expand.expand (parts, params, sweeps), and, where none of these
holds, the lowering's refusals (E224). A program with no error gives its form, or the reason its lowering waits for
(an include or a sweep, whose members the run builds, W1). format_text(text) is the canonical text of a program (K1 to
K9) or None where the parse holds an error (T3: such a program is left as written).

Standard library and the sibling modules of simulation/language_next only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from simulation.language_next import errors, expand, form as F, lower, parser, printer, tables

ROOT = Path(__file__).resolve().parents[2]
FAILED = "the program has an error, so it is not lowered"


@dataclass(frozen=True)
class Checked:
    """A program's report: its errors in the order of their spans, the sources of the files they name, its form where
    it lowers (else None, with the reason in `lowering`)."""

    file: str
    errors: tuple
    sources: dict = field(default_factory=dict)
    form: Optional[F.Form] = None
    lowering: str = ""


def check(text: str, *, file: str, folder: Optional[Path] = None, root: Optional[Path] = ROOT,
          fragment: bool = False) -> Checked:
    """The report of a program read from `file`: parts and params are read from `folder` (the including file's
    folder, the file's own by default) and the lock from `root`. With `fragment` the program is an example of the
    specification, whose stop lies in the lines the `...` stands for: its no-stop error E604 is not reported (B16)."""
    folder = Path(file).parent if folder is None else Path(folder)
    table = tables.load_constructs()
    found = list(lower.diagnose(text, file=file, table=table))
    expansion = expand.expand(text, file=file, folder=folder, root=root)
    found += list(expansion.errors)
    sources = {file: tuple(text.split("\n")), **dict(expansion.sources)}
    found = sorted(dict.fromkeys(found), key=errors.sort_key)
    if fragment:
        found = [error for error in found if error.code != "E604"]
    if found:
        return Checked(file, tuple(found), sources, None, FAILED)
    try:
        lowered = lower.lower(text, file=file, table=table)
    except lower.LowerError as refusal:
        rest = tuple(e for e in refusal.errors if not (fragment and e.code == "E604"))
        if not rest:
            return Checked(file, (), sources, None, "the program is a fragment and has no stop to lower")
        return Checked(file, rest, sources, None, FAILED)
    except lower.NotLowered as waiting:
        return Checked(file, (), sources, None, str(waiting))
    return Checked(file, (), sources, lowered, "")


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
    form = checked.form
    if form is None:
        return [f"  not lowered: {checked.lowering}."] if checked.lowering else []
    lines = [f"  tier {form.tier.stated if form.tier.stated is not None else form.tier.needed}"
             f"{', stated' if form.tier.stated is not None else ', not stated'}; "
             f"the constructs need tier {form.tier.needed}.",
             f"  axes {form.axes}; {len(form.calls)} calls: " + "; ".join(
                 f"phase {phase}, {sum(1 for c in form.calls if c.phase == phase)}"
                 for phase in sorted({c.phase for c in form.calls})) + "."]
    labels = ", ".join(w.label for w in form.watches)
    lines.append(f"  watches: {labels or 'none'}.")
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


def parse_errors(text: str, file: str = "program.scene") -> tuple:
    """The lexical and syntactic errors of a program (phases 1 and 2), sorted by span."""
    return tuple(parser.parse_program(text, path=file).errors)
