"""The link stage's expansion: the params and the parts (docs/project/plans/language_spec.md section 3.7, W1).

- A param's value lies in its range, ends included (S40, E731).
- `include PART with NAME = V` reads the part from the including file's folder, then from worlds/parts/ (S44, E701).
  Its hash is checked against worlds/scene.lock (S45, D20: E702 where it differs, E705 where it has no entry). A
  binding names a param of the part (E704), and its value lies in the param's range (E731). A part holds no include
  (G3), so the include graph has depth one (S46); `cycle` finds a cycle of any graph (E703).

A range is compared only when its ends are written in one unit text. An end written in another form (a vector, a sum,
a call) is not decided here. A hash is shown in a message by its first and last four hexadecimal digits.

Standard library and simulation.language only.
"""

from __future__ import annotations

import dataclasses
import hashlib
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Mapping, Optional, Sequence

from simulation.language.frontend import errors, parser
from simulation.language.frontend import syntax as S

LOCK = Path("worlds") / "scene.lock"  # the lock file, from the repository's root (S45, D20)
PARTS = Path("worlds") / "parts"  # the second folder a part is read from (S44)
IDEAL = PARTS / "ideal"  # the third: the library of idealized parts (decision I3)


@dataclass(frozen=True)
class Written:
    """A bare number as written (S10 with no reading): its exact decimal value in the written unit, its text as
    written, its unit's text (`deg`, `""` for none), and its span in the file."""

    value: Fraction
    text: str
    unit: str
    span: S.Span

    def show(self) -> str:
        return f"{self.text} {self.unit}" if self.unit else self.text


@dataclass(frozen=True)
class Expansion:
    """The statements of a program after W1's expansion, the sources of the program and of its parts, and the errors
    of the expansion."""

    statements: tuple
    sources: Mapping[str, tuple]
    errors: tuple


# ---- exact decimals ----------------------------------------------------------------------------------------------------

def part_hash(data: bytes) -> str:
    """The SHA-256 hash of a part's bytes, in hexadecimal (FIPS 180-4; the standard library's hashlib)."""
    return hashlib.sha256(data).hexdigest()


def abbreviate(digest: str) -> str:
    """A hash as a message shows it: its first and last four digits (the spec's E702 example)."""
    return f"{digest[:4]}...{digest[-4:]}"


def decimal_text(value: Fraction) -> str:
    """The exact decimal of a value with a terminating expansion: its denominator has only the factors 2 and 5 (S42).
    Raises ValueError otherwise, so that a member is never rounded."""
    den = value.denominator
    k = 0
    while (10**k) % den:
        k += 1
        if k > 400:
            raise ValueError(f"{value} has no terminating decimal")
    scaled = abs(value * 10**k)
    digits = str(scaled.numerator).rjust(k + 1, "0")
    text = f"{digits[:-k]}.{digits[-k:]}" if k else digits
    return f"-{text}" if value < 0 else text


# ---- reading a bare number ---------------------------------------------------------------------------------------------

def written(expr: S.Expr, *, file: str, sources: Mapping[str, Sequence[str]]) -> Optional[Written]:
    """The number an expression is when it is one number with an optional unit and sign, as written; None for any
    other expression (a sum, a product, a call, a name, a vector, a reading), which the check leaves undecided."""
    if expr.rest or expr.first.rest:
        return None
    node = expr.first.first
    sign = 1
    while isinstance(node, S.Unary):
        if node.minus is not None:
            sign = -sign
        node = node.operand
    if not isinstance(node, S.Power) or node.exponent is not None:
        return None
    postfix = node.base
    if postfix.sample is not None or (postfix.reading is not None and postfix.reading.steps):
        return None
    primary = postfix.primary
    if primary.number is None or primary.uncertainty is not None:
        return None
    number = primary.number
    line = sources[file][number.span.start_line - 1]
    unit = line[number.span.end_col : expr.span.end_col].strip()
    text = ("-" if sign < 0 else "") + number.text
    return Written(Fraction(sign) * Fraction(number.text), text, unit, expr.span)


# ---- the errors' spans ------------------------------------------------------------------------------------------------

def _at(file: str, span: S.Span, label: Optional[str] = None) -> errors.Span:
    return errors.Span(file, span.start_line, span.start_col, span.end_col, label)


def _error(code: str, file: str, span: S.Span, message: str, help_text: str, secondary=()) -> errors.Error:
    return errors.Error(code, _at(file, span), message, help_text, tuple(secondary))


# ---- the checks of params --------------------------------------------------------------------------------

def _outside(value: Written, low: Written, high: Written) -> Optional[bool]:
    """Whether a value lies outside [low, high]: exact where the three are written in one unit text, else None."""
    if not value.unit == low.unit == high.unit:
        return None
    return value.value < low.value or value.value > high.value


def _param_error(name: str, value: Written, low: Written, high: Written, file: str) -> Optional[errors.Error]:
    """E731 for a param's value or a binding, outside its range (S40, S44)."""
    if _outside(value, low, high) is not True:
        return None
    return _error(
        "E731", file, value.span,
        f"{name}'s value, {value.show()}, lies outside its range, {low.show()} to {high.show()}.",
        "give a value within the range, or widen the range.",
    )


# ---- the parts ---------------------------------------------------------------------------------------------------------

def read_lock(text: str) -> dict:
    """The lock file's entries, path to hash: one line a part, `PATH sha256:HEX`; a line starting with `#` is a comment
    (S45). A line with no sha256 hash is refused."""
    entries = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        path, _, digest = stripped.partition(" ")
        if not digest.startswith("sha256:"):
            raise ValueError(f"the lock line {stripped!r} holds no sha256 hash")
        entries[path] = digest[len("sha256:"):].strip()
    return entries


def _lock(root: Optional[Path]) -> dict:
    if root is None or not (Path(root) / LOCK).is_file():
        return {}
    return read_lock((Path(root) / LOCK).read_text(encoding="utf-8"))


def _find_part(name: str, folder: Path, root: Optional[Path]) -> Optional[Path]:
    """The part's file: the including file's folder first, then worlds/parts/ (S44), then worlds/parts/ideal/ (I3)."""
    folders = [Path(folder)] + ([Path(root) / PARTS, Path(root) / IDEAL] if root is not None else [])
    for directory in folders:
        candidate = directory / f"{name}.scene"
        if candidate.is_file():
            return candidate
    return None


def _shown_path(found: Path, root: Optional[Path]) -> str:
    """The part's path from the repository's root, as the lock file names it."""
    if root is not None:
        try:
            return found.relative_to(Path(root)).as_posix()
        except ValueError:
            pass
    return str(found)


def _include(inc: S.Include, *, file: str, sources: dict, folder: Path, root, lock: dict, errs: list) -> list:
    """The part's statements with the bindings applied (W1), each with the file it is written in, or nothing where the
    part is refused."""
    name = inc.name.text
    found = _find_part(name, folder, root)
    if found is None:
        errs.append(_error(
            "E701", file, inc.name.span,
            f"no part {name}.scene in this file's folder or in worlds/parts/.",
            "check the part's name, or place its file beside this program or in worlds/parts/.",
        ))
        return []
    shown = _shown_path(found, root)
    data = found.read_bytes()
    digest = part_hash(data)
    if shown not in lock:
        errs.append(_error(
            "E705", file, inc.name.span,
            f"the part {shown} has no entry in worlds/scene.lock.",
            "run python tools/world.py pin to pin it.",
        ))
        return []
    if lock[shown] != digest:
        errs.append(_error(
            "E702", file, inc.name.span,
            f"the part {shown} hashes to {abbreviate(digest)}, and worlds/scene.lock pins {abbreviate(lock[shown])}.",
            "read the change to the part, then run python tools/world.py pin to pin it again.",
        ))
        return []
    text = data.decode("utf-8")
    sources[shown] = tuple(text.splitlines())
    parsed = parser.parse_program(text, path=shown)
    errs.extend(parsed.errors)
    if parsed.tree is None:
        return []
    part = [_alt(node) for node in parsed.tree.body.statements]
    params = {alt.name.text: alt for alt in part if isinstance(alt, S.Param)}
    bound = {}
    for binding in inc.bindings:
        param = params.get(binding.name.text)
        if param is None:
            listed = ", ".join(params) if params else "none"
            errs.append(_error(
                "E704", file, binding.name.span,
                f"{name} has no param {binding.name.text}.",
                f"use one of the part's params: {listed}." if params else "the part has no params.",
            ))
            continue
        bound[binding.name.text] = binding
        value = written(binding.value, file=file, sources=sources)
        low, high = _bounds(param, shown, sources)
        if value is not None and low is not None and high is not None:
            error = _param_error(binding.name.text, value, low, high, file)
            if error is not None:
                errs.append(error)
    out = []
    for alt in part:
        if isinstance(alt, S.Param) and alt.name.text in bound:
            alt = dataclasses.replace(alt, value=bound[alt.name.text].value)
        elif isinstance(alt, S.Param):
            errs.extend(_check_param(alt, shown, sources))
        out.append((alt, shown))
    return out


def _alt(node):
    return getattr(node, "alternative", node)


def _bounds(param: S.Param, file: str, sources):
    low = written(param.low, file=file, sources=sources)
    high = written(param.high, file=file, sources=sources)
    if low is None or high is None:
        return None, None
    return low, high


def _check_param(param: S.Param, file: str, sources) -> list:
    """E731 for a param's own value, unless a binding replaces it (S40)."""
    low, high = _bounds(param, file, sources)
    value = written(param.value, file=file, sources=sources)
    if value is None or low is None or high is None:
        return []
    error = _param_error(param.name.text, value, low, high, file)
    return [] if error is None else [error]


def cycle(graph: Mapping[str, Sequence[str]]) -> Optional[tuple]:
    """The first cycle of a graph of parts and the parts they include, as the names along it (E703), or None. With G3 a
    part includes no part, so the include graph of a program has depth one and no cycle (S46)."""
    state: dict = {}
    stack: list = []

    def visit(node):
        state[node] = 1
        stack.append(node)
        for nxt in graph.get(node, ()):
            if state.get(nxt) == 1:
                return tuple(stack[stack.index(nxt):] + [nxt])
            if nxt not in state:
                found = visit(nxt)
                if found:
                    return found
        stack.pop()
        state[node] = 2
        return None

    for node in graph:
        if node not in state:
            found = visit(node)
            if found:
                return found
    return None


# ---- the program ------------------------------------------------------------------------------------------------------

def expand(text: str, *, file: str, folder: Path, root: Optional[Path] = None) -> Expansion:
    """W1: the program's parts included and checked, and its params checked.
    `folder` is the including file's folder; `root` is the repository's root (worlds/scene.lock and worlds/parts/), or
    None where the program has no parts."""
    parsed = parser.parse_program(text, path=file)
    errs = list(parsed.errors)
    sources = {file: tuple(text.splitlines())}
    if parsed.tree is None:
        return Expansion((), sources, tuple(errs))
    lock = _lock(root)
    placed: list = []  # (statement, the file it is written in)
    for node in parsed.tree.body.statements:
        alt = _alt(node)
        if isinstance(alt, S.Include):
            placed.extend(_include(alt, file=file, sources=sources, folder=Path(folder), root=root,
                                   lock=lock, errs=errs))
            continue
        if isinstance(alt, S.Param):
            errs.extend(_check_param(alt, file, sources))
        placed.append((alt, file))
    statements = [alt for alt, _ in placed]
    return Expansion(tuple(statements), sources, tuple(errs))
