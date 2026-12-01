"""The params, the sweeps and the parts of the scene language, version 1 (build sprint B21, docs/project/plans/
language_spec.md section 3.7 and W1 of section 7.1).

- A param's value lies in its range, ends included (S40, E731); a sweep's members lie in the range (S41, E732).
- A sweep `LOW to HIGH by STEP` has the members LOW + i STEP, computed from the decimals as written (S42): each member
  is an exact decimal in the written unit, and its count m + 1 is whole only where the span is a whole number of steps
  (E734). The product of the sweeps has at most SWEEP_LIMIT members (S43, D21, E733), a param is swept by one sweep
  (E735), and find does not search a swept param (E736).
- `include PART with NAME = V` reads the part from the including file's folder, then from worlds/parts/ (S44, E701);
  its hash is checked against the lock file worlds/scene.lock (S45, D20: E702 where it differs, E705 where it has no
  entry); a binding names a param of the part (E704) and its value lies in the param's range (E731). A part holds no
  include (G3), so the include graph has depth one (S46); `cycle` finds a cycle of any graph and reports it as E703.

The expansion of W1 gives the statements of the program with each include replaced by its part's statements (their
spans stay in the part's file), and the family of the program: one member for each combination of the sweeps' members,
the first sweep varying slowest, each keyed by the program's file name and its values (`LAUNCH_ANGLES[elevation=30 deg]`).
A program with an error stands for no family (its members are empty).

Choices the specification leaves, recorded in the sprint's report: a range is compared, and its members computed, only
when its ends are written in one unit text (`deg` and `degrees` are two texts); an end written with another form (a
vector, a sum, a call) is undecided, and the check waits for the run; the two examples of E734's help are the two least
divisors of the span, in the written unit, that give three to nine steps; a hash is shown in a message by its first and
last four hexadecimal digits, as the spec's example shows; the members of several sweeps are keyed with ", " between
the values.

Standard library and simulation.language_next only.
"""

from __future__ import annotations

import dataclasses
import hashlib
import itertools
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Mapping, Optional, Sequence

from simulation.language_next import errors, parser
from simulation.language_next import syntax as S

SWEEP_LIMIT = 1000  # D21: at most 1000 members of a program's sweeps (S43, E733)
LOCK = Path("worlds") / "scene.lock"  # the lock file, from the repository's root (S45, D20)
PARTS = Path("worlds") / "parts"  # the second folder a part is read from (S44)
STEPS_SHOWN = (3, 9)  # the least and the greatest count of steps a divisor of the span gives in E734's help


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
class Member:
    """One member of the family: the value of each swept param, its key (`FILE[name=value, ...]`)."""

    key: str
    values: Mapping[str, Written]


@dataclass(frozen=True)
class Expansion:
    """The statements of a program after W1's expansion, the sources of the program and of its parts, the family's
    members (empty where there is no sweep or the program has an error) and the errors of the expansion."""

    statements: tuple
    sources: Mapping[str, tuple]
    members: tuple
    errors: tuple


@dataclass(frozen=True)
class _Swept:
    """A sweep's count of members (None where undecided), its members (None where not generated: over the limit or with
    an error), and its errors."""

    name: str
    count: Optional[int]
    members: Optional[tuple]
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


def _quotient_text(value: Fraction) -> str:
    """A quotient as E734's message writes it: three decimals, with `...` where it does not end within them."""
    whole = value.numerator // value.denominator
    rest = value - whole
    digits = ""
    for _ in range(3):
        rest *= 10
        digit = rest.numerator // rest.denominator
        digits += str(digit)
        rest -= digit
    if rest == 0:
        tail = digits.rstrip("0")
        return f"{whole}.{tail}" if tail else str(whole)
    return f"{whole}.{digits}..."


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


def _joined(first: S.Span, last: S.Span) -> S.Span:
    return S.Span(first.start_line, first.start_col, last.end_line, last.end_col)


def _error(code: str, file: str, span: S.Span, message: str, help_text: str, secondary=()) -> errors.Error:
    return errors.Error(code, _at(file, span), message, help_text, tuple(secondary))


# ---- the checks of params and sweeps --------------------------------------------------------------------------------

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


def _member_error(name: str, value: Written, low: Written, high: Written, file: str) -> Optional[errors.Error]:
    """E732 for a member of a sweep outside the range (S41)."""
    if _outside(value, low, high) is not True:
        return None
    return _error(
        "E732", file, value.span,
        f"the member {value.show()} lies outside {name}'s range, {low.show()} to {high.show()}.",
        "give members within the range, or widen the range.",
    )


def _divisor_examples(span: Fraction, unit: str) -> str:
    """Two divisors of an integer span that give three to nine steps, in the written unit, for E734's help."""
    if span <= 0 or span.denominator != 1:
        return ""
    whole = span.numerator
    found = [d for d in range(1, whole + 1)
             if whole % d == 0 and STEPS_SHOWN[0] <= whole // d <= STEPS_SHOWN[1]][:2]
    return " or ".join(f"{d} {unit}".rstrip() for d in found)


def _range_sweep(sweep: S.Sweep, file: str, sources, bounds) -> _Swept:
    name = sweep.name.text
    low = written(sweep.first, file=file, sources=sources)
    high = written(sweep.end, file=file, sources=sources)
    step = written(sweep.step, file=file, sources=sources)
    if low is None or high is None or step is None or not low.unit == high.unit == step.unit:
        return _Swept(name, None, None, ())
    if step.value <= 0 or high.value < low.value:
        return _Swept(name, None, None, ())
    quotient = (high.value - low.value) / step.value
    span = _joined(sweep.first.span, sweep.step.span)
    if quotient.denominator != 1:
        span_value = high.value - low.value
        examples = _divisor_examples(span_value, low.unit)
        how = f"such as {examples}, or write the members as a list" if examples else "or write the members as a list"
        error = _error(
            "E734", file, span,
            f"{low.show()} to {high.show()} by {step.show()} does not end on {high.show()}: "
            f"({high.text} - {low.text}) / {step.text} is {_quotient_text(quotient)}",
            f"choose a step that divides the span, {how}.",
        )
        return _Swept(name, None, None, (error,))
    count = int(quotient) + 1
    errs = []
    if bounds is not None:
        for end, expr in ((low, sweep.first), (high, sweep.end)):
            error = _member_error(name, end, *bounds, file)
            if error is not None:
                errs.append(error)
    members = None
    if count <= SWEEP_LIMIT and not errs:
        members = tuple(
            Written(low.value + i * step.value, decimal_text(low.value + i * step.value), low.unit, sweep.first.span)
            for i in range(count)
        )
    return _Swept(name, count, members, tuple(errs))


def _list_sweep(sweep: S.Sweep, file: str, sources, bounds) -> _Swept:
    name = sweep.name.text
    values = [written(expr, file=file, sources=sources) for expr in (sweep.first, *sweep.rest)]
    if any(value is None for value in values):
        return _Swept(name, None, None, ())
    errs = []
    if bounds is not None:
        errs = [err for value in values if (err := _member_error(name, value, *bounds, file)) is not None]
    count = len(values)
    members = tuple(values) if count <= SWEEP_LIMIT and not errs else None
    return _Swept(name, count, members, tuple(errs))


def sweep_members(sweep: S.Sweep, *, file: str, sources, bounds=None) -> _Swept:
    """The members of one sweep, its count and its errors (S41, S42); `bounds` is the param's (low, high) or None."""
    if sweep.end is None:
        return _list_sweep(sweep, file, sources, bounds)
    return _range_sweep(sweep, file, sources, bounds)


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
    """The part's file: the including file's folder first, then worlds/parts/ (S44)."""
    folders = [Path(folder)] + ([Path(root) / PARTS] if root is not None else [])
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
    """W1: the program's parts included and checked, its params and sweeps checked, and its family of members.
    `folder` is the including file's folder; `root` is the repository's root (worlds/scene.lock and worlds/parts/), or
    None where the program has no parts."""
    parsed = parser.parse_program(text, path=file)
    errs = list(parsed.errors)
    sources = {file: tuple(text.splitlines())}
    if parsed.tree is None:
        return Expansion((), sources, (), tuple(errs))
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
    bounds = {}
    for alt, where in placed:
        if isinstance(alt, S.Param):
            low, high = _bounds(alt, where, sources)
            if low is not None:
                bounds[alt.name.text] = (low, high)
    swept = _check_sweeps(statements, file, sources, bounds, errs)
    _check_product(swept, file, errs)
    _check_finds(statements, file, errs)
    members = _family(swept, file, errs)
    return Expansion(tuple(statements), sources, members, tuple(errs))


def _check_product(swept, file, errs) -> None:
    """E733: the sweeps' members, in their product, at most SWEEP_LIMIT (S43). The error sits on the sweep whose
    members first pass the limit, and gives the whole product; it is not raised while a count is undecided."""
    if any(result.count is None for _, result in swept):
        return
    total = 1
    for alt, result in swept:
        total *= result.count
        if total > SWEEP_LIMIT:
            errs.append(_error(
                "E733", file, alt.name.span,
                f"the sweeps give {_product(swept)} members, above {SWEEP_LIMIT}.",
                "give fewer members: a larger step, or fewer values.",
            ))
            return


def _product(swept) -> int:
    total = 1
    for _, result in swept:
        total *= result.count
    return total


def _check_sweeps(statements, file, sources, bounds, errs) -> list:
    seen: dict = {}
    swept = []
    for alt in statements:
        if not isinstance(alt, S.Sweep):
            continue
        name = alt.name.text
        if name in seen:
            errs.append(_error(
                "E735", file, alt.name.span,
                f"{name} is swept twice.",
                "give each param one sweep.",
                [errors.Span(file, seen[name].name.span.start_line, seen[name].name.span.start_col,
                             seen[name].name.span.end_col, f"the first sweep of {name}")],
            ))
            continue
        seen[name] = alt
        result = sweep_members(alt, file=file, sources=sources, bounds=bounds.get(name))
        errs.extend(result.errors)
        swept.append((alt, result))
    return swept


def _check_finds(statements, file, errs) -> None:
    """E736: find searches no swept param (S27)."""
    swept_names = {alt.name.text for alt in statements if isinstance(alt, S.Sweep)}
    for alt in statements:
        if isinstance(alt, S.Find) and alt.name.text in swept_names:
            errs.append(_error(
                "E736", file, alt.name.span,
                f"{alt.name.text} is swept, so find cannot search it.",
                "search an unswept param, or remove the sweep.",
            ))


def _family(swept, file, errs) -> tuple:
    """The family of the program (S41, W1): one member for each combination of the sweeps' members, the first sweep
    varying slowest. Empty where the program has an error or a sweep's members are not decided."""
    if errs or not swept:
        return ()
    counts = [result.count for _, result in swept]
    if any(count is None for count in counts):
        return ()
    total = 1
    for count in counts:
        total *= count
    if total > SWEEP_LIMIT:
        return ()
    stem = Path(file).stem
    lists = [result.members for _, result in swept]
    if any(members is None for members in lists):
        return ()
    names = [alt.name.text for alt, _ in swept]
    members = []
    for combo in itertools.product(*lists):
        values = dict(zip(names, combo))
        label = ", ".join(f"{name}={value.show()}" for name, value in values.items())
        members.append(Member(f"{stem}[{label}]", values))
    return tuple(members)
