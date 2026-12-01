"""Sprint B37 of docs/project/plans/language_spec.md (section 12.2): the search of W10, `find P where E = T within TOL`.

find(text, file=...) reads the program's one `find` statement and its param P, then runs the inverse search of the
language's section 8 on P's range: a cell is the program with P's value replaced by the cell, a quantity whose ends are
the cell's (`let P = MID UNIT (LOW to HIGH)`, the find line removed). Its run gives E over the whole cell, and
f = E - T holds f(p) for every p in the cell. A cell whose f excludes zero is discarded, with its f in the record. A
cell whose f holds zero and lies within ±TOL meets the goal. Any other such cell is halved, until it meets the goal or
the search can go no finer: the cell is no wider than P's own value's radius, or its ends cannot be written in 17
significant digits (E109). At the bound of D21 (1000 programs) the search reports the cells still open.

The cells are visited breadth first, so the record lists the cells of each level in the order of their ends. The
answer is a Search: its cells in order of their low ends, each with E's range over the cell, f's range, its status
("meets", "excluded", "open", or "halved" where a cell was split) and the label of its run ("proven" or "estimated", answers.py), and the count of programs.

Standard library and the sibling modules of simulation/language_next only (E is read from the answers of the run).
"""

from __future__ import annotations

import re
from collections import deque
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Optional

from simulation.language_next import answers, errors, evaluate, expand, parser, pipeline, run as runner
from simulation.language_next import syntax as S

BUDGET = 1000  # D21: at most 1000 programs in one search (W10)
DIGITS = 17  # E109: a number is written with at most 17 significant digits
MEETS, EXCLUDED, OPEN, HALVED = "meets", "excluded", "open", "halved"
_NUMBER_UNIT = re.compile(r"^(-?\d+(?:\.\d+)?)\s+(\S+)$")  # a written bound: a decimal and its unit, nothing else


class SearchError(Exception):
    """The search cannot run: the program has an error, or its find or param is not in the form W10 reads."""

    def __init__(self, reason: str, found=()):
        super().__init__(reason)
        self.errors = tuple(found)


@dataclass(frozen=True)
class Cell:
    """One cell of P's range: its ends (in P's unit, exact), E's range over it, f's range, its status and its label."""

    low: Fraction
    high: Fraction
    e_low: float
    e_high: float
    f_low: Optional[float]
    f_high: Optional[float]
    status: str
    label: str = "proven"


@dataclass(frozen=True)
class Search:
    """The result of a find: the parameter, the goal (E, T, TOL, in SI), the unit of P, the cells of the record in order
    of their low ends, the count of programs run, and whether the bound stopped the search with cells still open."""

    param: str
    unit: str
    quantity: str
    target: float
    tolerance: float
    cells: tuple
    programs: int
    bounded: bool = False
    errors: tuple = field(default=())

    @property
    def meets(self) -> tuple:
        return tuple(cell for cell in self.cells if cell.status == MEETS)

    @property
    def open(self) -> tuple:
        return tuple(cell for cell in self.cells if cell.status == OPEN)


@dataclass(frozen=True)
class _Goal:
    param: str
    quantity: str
    target: object  # a Quantity (T)
    tolerance: object  # a Quantity (TOL)
    unit: str
    low: Fraction
    high: Fraction
    own_radius: float  # P's own value's radius, in P's unit: the search can go no finer than this


def find(text: str, *, file: str, folder: Optional[Path] = None, root=pipeline.ROOT, budget: int = BUDGET) -> Search:
    """The search of the program's one find statement (W10). Raises SearchError where the program has an error or the
    statement is not one the search reads (a param's range written as NUMBER UNIT, a quantity named by an ask)."""
    checked = pipeline.check(text, file=file, folder=folder, root=root)
    if checked.errors:
        raise SearchError("the program has an error, so it is not searched", checked.errors)
    parsed = parser.parse_program(text, path=file)
    statements = [_alt(node) for node in parsed.tree.body.statements]
    finds = [alt for alt in statements if isinstance(alt, S.Find)]
    if len(finds) != 1:
        raise SearchError(f"the program holds {len(finds)} find statements; the search reads one")
    goal = _goal(finds[0], statements, file, checked.sources)
    lines = text.split("\n")
    search = _Searcher(text, lines, finds[0], goal, file=file, folder=folder, root=root, budget=budget)
    return search.run()


def _alt(node):
    return getattr(node, "alternative", node)


def _goal(alt: S.Find, statements, file, sources) -> _Goal:
    param = next((a for a in statements if isinstance(a, S.Param) and a.name.text == alt.name.text), None)
    if param is None:
        raise SearchError(f"find searches {alt.name.text}, which is no param of the program")
    low, unit_low = _written(param.low, sources, file)
    high, unit_high = _written(param.high, sources, file)
    _, unit_value = _written(param.value, sources, file)
    if not (unit_low == unit_high == unit_value):
        raise SearchError("the param's range and value are written in one unit, the search's unit")
    value = evaluate.expression(param.value, file=file, sources=sources).value
    number = _number(param.value, sources, file)
    per_unit = value.value / number if number else 0.0  # SI per written unit (the factor of P's unit)
    own = value.radius / abs(per_unit) if per_unit else 0.0
    quantity = _text(alt.quantity, sources, file)
    target = evaluate.expression(alt.target, file=file, sources=sources).value
    tolerance = evaluate.expression(alt.tolerance, file=file, sources=sources).value
    return _Goal(alt.name.text, quantity, target, tolerance, unit_value, low, high, own)


def _written(expr, sources, file) -> tuple[Fraction, str]:
    """A bound written as a decimal and its unit (`10 deg`): the exact decimal and the unit's text."""
    match = _NUMBER_UNIT.match(_text(expr, sources, file))
    if match is None:
        raise SearchError(f"the search needs a param's bounds written as a number and a unit, not {_text(expr, sources, file)}")
    return Fraction(match.group(1)), match.group(2)


def _number(expr, sources, file) -> float:
    return float(_written(expr, sources, file)[0])


def _text(expr, sources, file) -> str:
    span = expr.span
    line = sources[file][span.start_line - 1]
    return line[span.start_col - 1:span.end_col].strip()


def _digits(value: Fraction) -> int:
    """The significant digits of an exact decimal, as written (its leading zeros left out)."""
    return len(expand.decimal_text(value).lstrip("-").replace(".", "").lstrip("0")) or 1


class _Searcher:
    """The breadth-first bisection of W10 on P's range, one program per cell."""

    def __init__(self, text, lines, find_alt, goal: _Goal, *, file, folder, root, budget):
        self.text, self.lines, self.find_alt, self.goal = text, lines, find_alt, goal
        self.file, self.folder, self.root, self.budget = file, folder, root, budget
        self.programs = 0
        self.cells: list = []

    def run(self) -> Search:
        queue = deque([(self.goal.low, self.goal.high)])
        bounded = False
        while queue:
            low, high = queue.popleft()
            if self.programs >= self.budget:
                bounded = True
                self.cells.append(Cell(low, high, float("nan"), float("nan"), None, None, OPEN))
                continue
            cell, halves = self._visit(low, high)
            self.cells.append(cell)
            if halves:
                queue.extend(halves)
        self.cells.sort(key=lambda c: c.low)
        target = self.goal.target
        return Search(self.goal.param, self.goal.unit, self.goal.quantity, target.value, self.goal.tolerance.value,
                      tuple(self.cells), self.programs, bounded)

    def _visit(self, low: Fraction, high: Fraction):
        e_low, e_high, label = self._range(low, high)
        target, tol = self.goal.target, self.goal.tolerance.value
        f_low, f_high = e_low - target.upper, e_high - target.lower
        if f_low > 0.0 or f_high < 0.0:
            return Cell(low, high, e_low, e_high, f_low, f_high, EXCLUDED, label), ()
        if -tol <= f_low and f_high <= tol:
            return Cell(low, high, e_low, e_high, f_low, f_high, MEETS, label), ()
        mid = (low + high) / 2
        if high - low <= self.goal.own_radius or not self._writable(low, high, mid):
            return Cell(low, high, e_low, e_high, f_low, f_high, OPEN, label), ()
        return Cell(low, high, e_low, e_high, f_low, f_high, HALVED, label), ((low, mid), (mid, high))

    def _writable(self, low, high, mid) -> bool:
        return all(_digits(x) <= DIGITS for x in (low, high, mid, (high - low) / 2))

    def _range(self, low: Fraction, high: Fraction):
        """E's range over the cell (E's ends, in SI) and its label: the run of the cell's program, one per cell (W10)."""
        self.programs += 1
        mid = (low + high) / 2
        cell_text = self._program(low, high, mid)
        checked = pipeline.check(cell_text, file=self.file, folder=self.folder, root=self.root)
        if checked.errors or checked.form is None:
            raise SearchError("a cell's program does not lower", checked.errors)
        result = runner.run(checked.form)
        if not result.ok:
            raise SearchError("a cell's program does not run", result.errors)
        for got in answers.answer_questions(result, checked.form):
            if got.name == self.goal.quantity:
                if not got.ok:
                    raise SearchError(f"{self.goal.quantity} is not answered on a cell", (got.error,))
                value = got.value
                return value.lower, value.upper, got.label
        raise SearchError(f"find reads {self.goal.quantity}, which no ask of the program names")

    def _program(self, low: Fraction, high: Fraction, mid: Fraction) -> str:
        """The program with P's param line replaced by the cell and the find line removed (W10)."""
        half = (high - low) / 2  # the cell's ends as a value and its half-width, both exact decimals (E109)
        cell = f"let {self.goal.param} = {expand.decimal_text(mid)} {self.goal.unit} " \
               f"+- {expand.decimal_text(half)} {self.goal.unit}"
        out = []
        param_line = self._line_of(S.Param)
        find_line = self.find_alt.span.start_line
        for number, line in enumerate(self.lines, start=1):
            if number == find_line:
                continue
            out.append(cell if number == param_line else line)
        return "\n".join(out)

    def _line_of(self, kind) -> int:
        parsed = parser.parse_program(self.text, path=self.file)
        for node in parsed.tree.body.statements:
            alt = _alt(node)
            if isinstance(alt, kind) and alt.name.text == self.goal.param:
                return alt.span.start_line
        raise SearchError(f"no param {self.goal.param} in the program")


def report_lines(search: Search) -> list:
    """The record in text: each cell's ends, E's range over it, f's range, its status and its label (W10)."""
    lines = [f"find {search.param} where {search.quantity} = {search.target:g} within {search.tolerance:g}: "
             f"{search.programs} programs" + (", stopped at the bound with cells open" if search.bounded else "") + "."]
    for cell in search.cells:
        span = f"[{expand.decimal_text(cell.low)} {search.unit}, {expand.decimal_text(cell.high)} {search.unit}]"
        if cell.f_low is None:
            lines.append(f"  {span}: open, not run")
            continue
        lines.append(f"  {span}: {search.quantity} in [{cell.e_low:.6g}, {cell.e_high:.6g}], f in "
                     f"[{cell.f_low:.3g}, {cell.f_high:.3g}]: {cell.status} ({cell.label})")
    return lines
