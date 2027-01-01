"""Front-end compiler stages shared by `lower.py` and `pipeline.py`: lex, parse, flatten, link, check.

Depends on `check`, `errors`, `expand`, `form`, `lexer`, `names`, `parser`, `syntax`, and `tables`
alone, keeping lowering and orchestration strictly acyclic.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from simulation import paths as pe_paths
from simulation.language.checker import check as check_module
from simulation.language.frontend import errors, expand, lexer, names, parser
from simulation.language.lowering import form as F
from simulation.language.frontend import syntax as S, tables

ROOT = pe_paths.repo_root()


class NotLowered(Exception):
    """A checked program that names a construct the lowering does not emit yet (E224)."""


def _sorted(found) -> tuple:
    return tuple(sorted(dict.fromkeys(found), key=errors.sort_key))


def lex_stage(text: str, file: str) -> lexer.Lexed:
    """Text to tokens (L1 to L11)."""
    return lexer.lex(text, file=file)


def parse_stage(text: str, file: str) -> parser.ParsedProgram:
    """Text to the syntax tree (sections 2.2 to 2.7). The parser lexes the text itself."""
    return parser.parse_program(text, path=file)


def _flatten(text, *, file, folder, root):
    """W1's include: replace each include line by its part's statements and bound parameter values."""
    folder = Path(folder) if folder is not None else Path(".")
    parsed = parser.parse_program(text, path=file)
    main = text.split("\n")
    flat, origin, parts = [], [], []
    cursor = 1
    for statement in parsed.tree.body.statements:
        alt = statement.alternative
        if not isinstance(alt, S.Include):
            continue
        first = statement.span.start_line
        flat.extend(main[cursor - 1 : first - 1])
        origin.extend((file, n) for n in range(cursor, first))
        found = expand._find_part(alt.name.text, folder, root)
        shown = expand._shown_path(found, root)
        data = found.read_bytes()
        parts.append(F.Source(shown, expand.part_hash(data)))
        part_text = data.decode("utf-8")
        part = parser.parse_program(part_text, path=shown).tree
        bound = {b.name.text: b for b in alt.bindings}
        lines = part_text.split("\n")
        body = list(part.body.statements)
        start = min(st.span.start_line for st in body) if body else len(lines) + 1
        edits = {}
        for st in body:
            if isinstance(st.alternative, S.Param) and st.alternative.name.text in bound:
                target = st.alternative.value.span
                binding = bound[st.alternative.name.text].value.span
                if target.start_line != target.end_line or binding.start_line != binding.end_line:
                    raise NotLowered(f"the binding of {st.alternative.name.text}: a value over two lines")
                edits[target.start_line] = (target, S.text(main, binding))
        for number in range(start, len(lines) + 1):
            line = lines[number - 1]
            if number in edits:
                target, value = edits[number]
                line = line[: target.start_col - 1] + value + line[target.end_col :]
            flat.append(line)
            origin.append((shown, number))
        cursor = statement.span.end_line + 1
    flat.extend(main[cursor - 1 :])
    origin.extend((file, n) for n in range(cursor, len(main) + 1))
    return "\n".join(flat), tuple(origin), tuple(parts)


@dataclass(frozen=True)
class Linked:
    """A parsed program with includes flattened and verified against worlds/scene.lock and names resolved."""

    file: str
    text: str
    flat: str
    origin: Optional[tuple]
    parts: tuple
    parsed: parser.ParsedProgram
    resolution: Optional[names.Resolution]
    errors: tuple
    expansion: object = None


@dataclass(frozen=True)
class _Elided:
    """A name declared by an elided fragment line (`...`): a name token with no span (B16, B26)."""

    text: str
    span: object = None


def link_stage(
    text: str,
    *,
    file: str,
    folder: Optional[Path] = None,
    root: Optional[Path] = ROOT,
    parsed: Optional[parser.ParsedProgram] = None,
    table=None,
    elided=(),
) -> Linked:
    """Parse to linked: includes verified against worlds/scene.lock (E701 to E705), names resolved (E301 to E310)."""
    folder = Path(file).parent if folder is None else Path(folder)
    table = table if table is not None else tables.load_constructs()
    parsed = parsed if parsed is not None else parse_stage(text, file)
    expansion = expand.expand(text, file=file, folder=folder, root=root)
    found = list(parsed.errors) + list(expansion.errors)
    if parsed.tree is None:
        return Linked(file, text, text, None, (), parsed, None, _sorted(found), expansion)
    flat, origin, parts, program = text, None, (), parsed
    if not (parsed.errors or expansion.errors):
        # Skip redundant flatten + re-parse when the program contains no include directives.
        if "include " in text or "\tinclude" in text:
            flat, origin, parts = _flatten(text, file=file, folder=folder, root=root)
            program = parser.parse_program(flat, path=file)
            if program.tree is None:
                return Linked(file, text, flat, origin, parts, program, None, _sorted(found + list(program.errors)), expansion)
    declared = tuple(program.declared) + tuple(_Elided(name) for name in elided)
    resolution = names.resolve(program.tree, file=file, source=flat, constructs=table, declared=declared)
    return Linked(file, text, flat, origin, parts, program, resolution, _sorted(found + list(resolution.errors)), expansion)


def check_stage(linked: Linked, *, table=None) -> check_module.Checked:
    """Linked to checked: types, units, slots, statements, counts, tiers, axes, and assumptions."""
    table = table if table is not None else tables.load_constructs()
    if linked.parsed.tree is None:
        return check_module.Checked((), {}, (), 1, "0", "0")
    checked = check_module.check(
        linked.parsed.tree,
        file=linked.file,
        source=linked.flat,
        table=table,
        resolution=linked.resolution,
    )
    return dataclasses.replace(checked, errors=tuple(e for e in checked.errors if e not in linked.errors))
