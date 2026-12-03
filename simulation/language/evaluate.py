"""The literals of the scene language, version 1 (build sprint B15a, docs/project/plans/language_spec.md section 12.2):
a number as written, with its unit and its uncertainty, read as a Quantity with its type (L13 to L15, K3, S19).

The scale of the written unit is applied once to the number's text (L13):

- a power of ten shifts the decimal point, and adds no rounding: 2.5 km is the decimal 2.5e3 m;
- another rational p/q multiplies by the engine's arithmetic, numerator first and then the denominator, so that
  10 km/h is (10 x 5) / 18 with the radius one step of binary64 (probe V15: 4.44e-16 m/s);
- an enclosure (deg, degrees) to the first power is the unit's function applied to the literal's value,
  mathematics.angles.degrees of 45 for `45 deg`, as a preset computes it (S19, section 12.5); a power of it other than
  the first multiplies by the power of the factor, mathematics.angles.degrees applied to 1: 1 deg^2 is
  (pi/180)^2 rad^2 (the fix of probe V6).

`+-` and `(quoted)` give the value a range by widening it outward (Quantity.widened_by), the radius being the
written unit's: `45 deg (quoted)` has radius 0.5 deg, 0.008726646259971648 rad (L15). The radius of `+-` takes the
value's unit where it states none, and must have the value's type (E402).

The ends form `V (L to U)` reads each number from its exact decimal scaled by the written unit's rational part:
the value nearest V, the lower end L rounded down and the upper end U rounded up, each by one rounding (K3), so
numbers.print_range's text reads back to the same three binary64 numbers. `V (exactly)` is the binary64 number
nearest V with no width, and is read by exactly; the syntax tree has no field for it yet (see the report).

E107 is on the scaled value: its magnitude at most the largest binary64 number and either zero or at least the least
subnormal, both exact (L14, A0.2). Errors come back as errors.Error records, as types.py gives them; a case the
specification does not decide raises types.Undecided, and the enclosure of a measured unit (Da) waits for the records
of B15c.

The expressions (build sprint B15b, S10 to S19): `expression` gives a syntax.Expr its type and its value in one walk, the
value by mathematics.quantity, mathematics.vector and mathematics.angles, a call by the `by` column of the function
table (S17), and the refusals E405 (a call's argument) and E406 (the engine's arithmetic refuses an operation). A
call whose `by` the engine does not define is Undecided.

Standard library, mathematics/ and the planets of simulation.uniform_field only.
"""

from __future__ import annotations

import functools
import importlib
import math
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

from mathematics.quantity import Dimension, DimensionError, Quantity, decimal
from mathematics.vector import Vector
from simulation.language import errors, syntax, tables, types, units
from simulation.uniform_field import PLANETS

MODEL_ERRORS = ("uniform_field_model_error", "turning_model_error")  # a length and a planet, an acceleration (A0.14)
PLANET_WORDS = frozenset(PLANETS)  # Word(the planets of uniform_field.PLANETS), S17's surface_pull

MAX_EXACT = Fraction(sys.float_info.max)  # L14: the largest binary64 number, exact
LEAST_EXACT = Fraction(2) ** -1074  # L14: the least subnormal, exact
_NUMBER = re.compile(r"([0-9]*)(?:\.([0-9]*))?(?:[eE]([+-]?[0-9]+))?")
_OVERFLOW_ORDER = 330  # an estimate of the order of magnitude beyond which the value is refused without exact work
_UNDERFLOW_ORDER = -340  # the same below: a named factor lies between 1e-2 and 1, so the estimate has room
_ENCLOSURE_CACHE: dict = {}


@dataclass(frozen=True)
class Literal:
    """A literal's quantity in SI with its type (S10), and for `+-` and `(quoted)` its radius in SI (L15)."""

    quantity: Quantity
    type: types.QuantityType
    radius: Quantity | None = None


class _Refused(Exception):
    """An error of the literal, raised inside the reading and returned to the caller as its error record."""

    def __init__(self, error: errors.Error):
        super().__init__(error.message)
        self.error = error


@dataclass(frozen=True)
class _Where:
    """The place of a literal: its file, its span, its text as written and the SI type it is read in."""

    file: str
    span: errors.Span
    written: str
    si: str
    table: dict


def _error(code: str, where: _Where, message: str) -> _Refused:
    return _Refused(errors.Error(code=code, primary=where.span, message=message, help=errors.CODES[code]["help"]))


def _split(text: str) -> tuple[int, int]:
    """(sig, e10) with the number's text = sig * 10^e10 (NUMBER of section 1.2: digits, a point, an exponent)."""
    match = _NUMBER.fullmatch(text)
    if match is None:
        raise ValueError(f"{text!r} is no NUMBER of the language")
    whole, fraction, exponent = match.group(1), match.group(2) or "", match.group(3)
    digits = whole + fraction
    return int(digits) if digits else 0, (int(exponent) if exponent else 0) - len(fraction)


def _is_power_of_ten(n: int) -> bool:
    return n > 0 and str(n) == "1" + "0" * (len(str(n)) - 1)


def _decimal_power(r: Fraction) -> int | None:
    """k with r = 10^k, where a power of ten shifts the decimal point (L13); None for any other rational."""
    if r.denominator == 1 and _is_power_of_ten(r.numerator):
        return len(str(r.numerator)) - 1
    if r.numerator == 1 and _is_power_of_ten(r.denominator):
        return -(len(str(r.denominator)) - 1)
    return None


def _shifted(text: str, k: int) -> str:
    """The NUMBER's text with its decimal point moved k places, as a text with an exponent: no rounding."""
    mantissa, _, exponent = text.lower().partition("e")
    return f"{mantissa}e{(int(exponent) if exponent else 0) + k}"


def _exact(sig: int, e10: int, r: Fraction, where: _Where) -> Fraction:
    """The exact scaled value sig * 10^e10 * r, refused by E107 when it is beyond binary64 (L14, A0.2)."""
    if sig == 0:
        return Fraction(0)
    estimate = len(str(sig)) - 1 + e10 + math.log10(float(r))
    if estimate > _OVERFLOW_ORDER:
        raise _overflow(where)  # far beyond the largest number: refused without the exact power of ten
    if estimate < _UNDERFLOW_ORDER:
        raise _underflow(where)
    exact = sig * r * Fraction(10) ** e10
    if abs(exact) > MAX_EXACT:
        raise _overflow(where)
    if abs(exact) < LEAST_EXACT:
        raise _underflow(where)
    return exact


def _overflow(where: _Where) -> _Refused:
    return _error(
        "E107", where,
        f"{where.written} is beyond binary64's largest number, 1.7976931348623157e308 {where.si} (A0.2)",
    )


def _underflow(where: _Where) -> _Refused:
    return _error("E107", where, f"{where.written} is beyond binary64's range (A0.2)")


def _factor(name: str, table: dict) -> Quantity:
    """The proven enclosure of an enclosure unit's factor (L12): its `by` function applied to 1 (degrees gives pi/180)."""
    row = table[name]
    if row.kind == "measured":
        raise types.Undecided(
            f"the unit {name!r} is measured: its record enters as its 3 sigma range (D13), which is build sprint B15c"
        )
    if name not in _ENCLOSURE_CACHE:
        module, _, attribute = row.by.rpartition(".")
        function = getattr(importlib.import_module(module), attribute)
        _ENCLOSURE_CACHE[name] = function(Quantity(1))
    return _ENCLOSURE_CACHE[name]


def _enclosed(name: str, value: Quantity, table: dict) -> Quantity:
    """A literal in an enclosure unit to the first power, by the unit's own function applied to the literal's value
    (S19, §12.5): `45 deg` is mathematics.angles.degrees of 45, as the presets compute it, not 45 times the enclosure
    of pi/180, whose product would round the range once more."""
    module, _, attribute = table[name].by.rpartition(".")
    return getattr(importlib.import_module(module), attribute)(value)


def _scaled(text: str, scale: units.Scale, where: _Where) -> Quantity:
    """The number of a NUMBER token scaled to SI (L13), dimensionless: the scale applied once."""
    sig, e10 = _split(text)
    try:
        _exact(sig, e10, scale.exact, where)  # E107 on the scaled value, before any arithmetic
        if sig == 0:
            value = decimal("0", Dimension())
        else:
            k = _decimal_power(scale.exact)
            if k is not None:
                value = decimal(_shifted(text, k), Dimension())
            else:
                value = decimal(text, Dimension())
                if scale.exact.numerator != 1:
                    value = value * scale.exact.numerator
                if scale.exact.denominator != 1:
                    value = value / scale.exact.denominator
        for name, power in scale.named:
            if power == 1 and where.table[name].kind == "enclosure":
                value = _enclosed(name, value, where.table)  # S19: the unit's function on the literal's value (§12.5)
            else:
                value = value * (_factor(name, where.table) ** power)
    except OverflowError:
        raise _overflow(where) from None
    if sig != 0 and scale.named and value.value == 0.0:
        raise _underflow(where)  # a named factor can take the scaled value below the least subnormal
    return value


def _unit_type(unit, table: dict):
    """The SI type and the scale of a written unit; no unit is a dimensionless number."""
    if unit is None:
        return types.QuantityType(Dimension(), 0), units.Scale()
    return types.unit_type(unit, table)


def _unit_text(unit) -> str:
    parts = []
    if unit.one is not None:
        parts.append("1")
    if unit.product is not None:
        parts.extend(_power_text(p) for p in unit.product.powers)
    text = " ".join(parts)
    if unit.below is not None:
        below = unit.below
        group = [below.power] if below.power is not None else list(below.group)
        inner = " ".join(_power_text(p) for p in group)
        text += "/" + (inner if len(group) == 1 else f"({inner})")
    return text


def _power_text(node: syntax.UnitPower) -> str:
    if node.exponent is None:
        return node.symbol.text
    minus = "-" if node.exponent.minus is not None else ""
    return f"{node.symbol.text}^{minus}{node.exponent.value.text}"


def _span(file: str, number, unit, uncertainty) -> errors.Span:
    """The span of the whole literal, from its number to the last of its parts, on one line (E1)."""
    last = uncertainty.span if uncertainty is not None else (unit.span if unit is not None else number.span)
    first = number.span
    if first.start_line != last.end_line:
        raise ValueError("a literal's span is on one line in version 1")
    return errors.Span(file, first.start_line, first.start_col, last.end_col)


def _written(number, unit) -> str:
    return number.text if unit is None else f"{number.text} {_unit_text(unit)}"


def _nearest(x: Fraction) -> float:
    """The binary64 number nearest the exact x, for |x| at most the largest one (correctly rounded by float)."""
    return float(x)


def _down(x: Fraction) -> float:
    """The largest binary64 number at or below the exact x, for |x| at most the largest one: one rounding."""
    value = _nearest(x)
    if Fraction(value) > x:
        value = math.nextafter(value, -math.inf)
    return value


def _up(x: Fraction) -> float:
    """The smallest binary64 number at or above the exact x, for |x| at most the largest one: one rounding."""
    value = _nearest(x)
    if Fraction(value) < x:
        value = math.nextafter(value, math.inf)
    return value


def _literal(number, unit, uncertainty, file: str, table: dict) -> Literal:
    span = _span(file, number, unit, uncertainty)
    vtype, vscale = _unit_type(unit, table)
    where = _Where(file, span, _written(number, unit), vtype.text(), table)
    dimension = vtype.dimension
    if uncertainty is None:
        return Literal(_scaled(number.text, vscale, where) * dimension, vtype)
    if uncertainty.plus_minus is not None:
        if uncertainty.unit is None:
            rtype, rscale = vtype, vscale  # L15: the radius takes the value's unit where it states none
        else:
            rtype, rscale = _unit_type(uncertainty.unit, table)
        if rtype != vtype:
            raise _error(
                "E402", where,
                f"the radius is in {rtype.text()}, and the value in {vtype.text()}",
            )
        base = _scaled(number.text, vscale, where) * dimension
        radius = _scaled(uncertainty.number.text, rscale, where) * dimension
        return Literal(base.widened_by(radius), vtype, radius)
    if uncertainty.quoted is not None:
        _, e10 = _split(number.text)
        radius = _scaled(f"5e{e10 - 1}", vscale, where) * dimension  # L15: half a unit in the last place written
        base = _scaled(number.text, vscale, where) * dimension
        return Literal(base.widened_by(radius), vtype, radius)
    return _ends(number, uncertainty, vtype, vscale, where)


def _ends(number, uncertainty, vtype, vscale, where: _Where) -> Literal:
    """V (L to U), K3: each end's exact decimal scaled by the rational part of the unit, rounded once in its direction."""
    if vscale.named:
        raise types.Undecided(
            "an ends form in a unit with an enclosure: the ends have no exact decimal to round (K3, L13), "
            "so the specification gives no reading"
        )
    v_sig, v_e10 = _split(number.text)
    l_sig, l_e10 = _split(uncertainty.low.text)
    u_sig, u_e10 = _split(uncertainty.high.text)
    exact_v = _exact(v_sig, v_e10, vscale.exact, where)
    exact_l = _exact(l_sig, l_e10, vscale.exact, where)
    exact_u = _exact(u_sig, u_e10, vscale.exact, where)
    if not (exact_l <= exact_v <= exact_u):
        raise _error(
            "E424", where,
            f"the value {where.written} lies outside its own ends, {uncertainty.low.text} to {uncertainty.high.text}",
        )
    if not vscale.named and _decimal_power(vscale.exact) is not None:
        # an exact scale (a power of ten): each end is the binary64 nearest its own decimal, with no widening (the
        # ruling of parity cause B); the printer writes each end as the shortest decimal that reads back to it
        quantity = Quantity.from_ends(_nearest(exact_v), _nearest(exact_l), _nearest(exact_u), vtype.dimension)
    else:
        quantity = Quantity.from_ends(_nearest(exact_v), _down(exact_l), _up(exact_u), vtype.dimension)
    return Literal(quantity, vtype)


_ENDS = re.compile(r"\s*(?P<low>\S+)\s+to\s+(?P<high>\S+)(?:\s+(?P<unit>\S.*?))?\s*")


def split_ends(text: str):
    """The parts of a written `LOW to HIGH UNIT` (the ends form, parity cause B): the two numbers and the unit's text,
    '' for a dimensionless range. None when the text is no ends form."""
    match = _ENDS.fullmatch(text)
    if match is None:
        return None
    return match.group("low"), match.group("high"), match.group("unit") or ""


def ends_quantity(low_text: str, high_text: str, unit_text: str, *, file: str, sources, env=None):
    """The quantity of the ends `LOW to HIGH UNIT` (the ends form, the ruling of parity cause B).

    Each end is the decimal its text names, scaled by the unit as `V +- H` scales it, and read as the binary64 nearest
    that decimal, with no widening. Where the unit's scale is not exact (a named factor, or a rational that is not a
    power of ten, so that the scaling rounds) the ends are the outward-rounded enclosure the unit gives, as the
    reading of `V (L to U)` gives them. The nominal value is the binary64 nearest the exact midpoint of the ends, so it
    lies in the range (A0.8).

    Returns (quantity, type, backwards): backwards is True when LOW > HIGH (E427), and then quantity is None; a
    range whose two ends are not of one quantity type returns (None, None, False)."""
    from simulation.language import expressions, lexer  # the parser reads the expression grammar

    def outcome(text):
        source = f"{text} {unit_text}".strip()
        parsed = expressions.parse_expression(lexer.lex(source, file).tokens, 0, file=file)
        return expression(parsed.node, file=file, sources=sources, env=env)

    low, high = outcome(low_text), outcome(high_text)
    if not (isinstance(low.type, types.QuantityType) and low.type == high.type):
        return None, None, False
    exact = True if not unit_text else _unit_scales_exactly(unit_text, file, sources, env)
    if exact:
        lower, upper = low.value.value, high.value.value
    else:
        lower, upper = low.value.lower, high.value.upper
    if lower > upper:
        return None, low.type, True
    nominal = float(Fraction(lower) / 2 + Fraction(upper) / 2)  # the nearest binary64 to the exact midpoint
    return Quantity.from_ends(nominal, lower, upper, low.type.dimension), low.type, False


def is_ends(items) -> bool:
    """Whether a phrase's items are the ends form, `LOW to HIGH UNIT`: an expression, the connective `to`, an expression."""
    return (len(items) == 3 and items[0].expression is not None and items[1].connective is not None
            and items[1].connective.text == "to" and items[2].expression is not None)


def _unit_scales_exactly(unit_text: str, file: str, sources, env) -> bool:
    """Whether the written unit scales exactly: one of it is a quantity with no radius (its scale a power of ten)."""
    from simulation.language import expressions, lexer

    source = f"1 {unit_text}"
    parsed = expressions.parse_expression(lexer.lex(source, file).tokens, 0, file=file)
    return expression(parsed.node, file=file, sources=sources, env=env).value.radius == 0.0


def literal(number, unit, uncertainty, *, file: str, table: dict):
    """The literal of a NUMBER token with its written unit and uncertainty (syntax.Primary's number, unit and
    uncertainty), as a Literal, or the errors.Error record of E107, E402 or E424 that refuses it.

    table maps the unit names to their rows (tables.load(1).units). A case the specification does not decide, or a
    measured unit, raises types.Undecided."""
    try:
        return _literal(number, unit, uncertainty, file, table)
    except _Refused as refusal:
        return refusal.error


def exactly(number, unit, *, file: str, table: dict):
    """V (exactly), K3: the binary64 number nearest the decimal, with no width. Read for a written unit whose scale
    is a power of ten (the decimal shifts and nothing rounds before the one rounding); any other scale is Undecided,
    since the specification gives no zero-width reading of a rounded number in it."""
    span = _span(file, number, unit, None)
    try:
        vtype, vscale = _unit_type(unit, table)
        where = _Where(file, span, _written(number, unit), vtype.text(), table)
        if vscale.named or _decimal_power(vscale.exact) is None:
            raise types.Undecided(
                "(exactly) in a unit whose scale is not a power of ten: K3 gives no zero-width reading of it"
            )
        sig, e10 = _split(number.text)
        value = _nearest(_exact(sig, e10, vscale.exact, where))
        return Literal(Quantity.from_ends(value, value, value, vtype.dimension), vtype)
    except _Refused as refusal:
        return refusal.error


_PRINTED_ENDS = re.compile(r"(\S+) \((\S+) to (\S+)\)")
_PRINTED_EXACTLY = re.compile(r"(\S+) \(exactly\)")


def _read_end(text: str, rounder) -> float:
    """One end read from its text. Fraction drops the sign of a zero, so a text `-0.0` (or `-0`) gives −0.0, the
    sign the literal keeps (B22b); every other zero, `0.0` included, gives +0.0."""
    exact = Fraction(text)
    if exact == 0 and text.lstrip().startswith("-"):
        return -0.0
    return rounder(exact)


def read_printed(text: str) -> tuple[float, float, float]:
    """(lower, value, upper) read from the text numbers.print_range writes (K3): `V`, `V (exactly)` or
    `V (L to U)`, each end by one rounding from its exact decimal (value to nearest, L down, U up)."""
    ends = _PRINTED_ENDS.fullmatch(text)
    if ends is not None:
        value_text, low_text, high_text = ends.groups()
        return (
            _read_end(low_text, _down),
            _read_end(value_text, _nearest),
            _read_end(high_text, _up),
        )
    exact = _PRINTED_EXACTLY.fullmatch(text)
    value_text = exact.group(1) if exact is not None else text
    value = _read_end(value_text, _nearest)
    return value, value, value


# ---- The expressions (build sprint B15b, S10 to S19, E405, E406) ----------------------------------------------------
#
# One walk gives an expression its type and its value together (S19): a node is typed by types.py (S10 to S13, S17),
# and its value is computed by the engine's own functions, mathematics.quantity, mathematics.vector and
# mathematics.angles. A vector is scaled by a scalar (`vector * scalar`); it is not built from component operations.
# A call goes through the `by` column of the function table (S17), on the arguments' exact values (Q8). An operation
# the arithmetic refuses is E406 at the whole operation, with the engine's message. A failed operand has type ERROR,
# and an operation on it reports nothing more (S10), so one fault is reported once.


@dataclass(frozen=True)
class WordType:
    """Word(S): one of the words of the set S (S10). Version 1 has the planets of uniform_field.PLANETS (S17)."""

    words: frozenset


@dataclass(frozen=True)
class Outcome:
    """An expression's type (a QuantityType, a VectorType, a WordType or types.ERROR), its value (a Quantity, a
    Vector or a planet's text; None where an error is reported), its span and the errors it reports."""

    type: object
    value: object
    span: syntax.Span
    errors: tuple = ()


@dataclass(frozen=True)
class _Context:
    file: str
    sources: Mapping[str, Sequence[str]]
    env: Mapping[str, Outcome]
    units: dict
    functions: dict
    readings: object = None  # the typing of a reading (B18b, S7): None outside the statements, which then need a run


@functools.lru_cache(maxsize=1)
def _loaded():
    return tables.load(1)


def expression(expr, *, file: str, sources: Mapping[str, Sequence[str]], env: Mapping[str, Outcome] | None = None,
               readings=None):
    """The Outcome of a syntax.Expr (S19), in one walk. `sources` maps each file to its lines, so that a refusal can
    quote what is written. `env` gives the values of the names in scope (lets and params), each an Outcome; a name
    not in it, a record or a quoted name is Undecided.

    `readings` (B18b) types a reading or a sample, which is a value of the run (S7): a callable given the Postfix
    node that returns its type (a QuantityType, a VectorType or types.ERROR). The walk then carries the type only: an
    Outcome whose value is None, since no value is known before the run. Without it, a reading is Undecided."""
    loaded = _loaded()
    ctx = _Context(file, sources, dict(env or {}), loaded.units, loaded.functions, readings)
    return _expr(expr, ctx)


def _known(*values) -> bool:
    """Whether every value is known: a reading's value is not, before the run (B18b)."""
    return all(value is not None for value in values)


def _errspan(ctx: _Context, span: syntax.Span) -> errors.Span:
    if span.start_line != span.end_line:
        raise ValueError("an expression's span is on one line in version 1")
    return errors.Span(ctx.file, span.start_line, span.start_col, span.end_col)


def _join(first: syntax.Span, last: syntax.Span) -> syntax.Span:
    return syntax.Span(first.start_line, first.start_col, last.end_line, last.end_col)


def _as_written(ctx: _Context, span: syntax.Span) -> str:
    """The text the span stands for, as written in the source (E1: the operands as written)."""
    line = ctx.sources[ctx.file][span.start_line - 1]
    return line[span.start_col - 1 : span.end_col]


def _fail(ctx: _Context, code: str, span: syntax.Span, message: str, help_text: str | None = None) -> errors.Error:
    return errors.Error(
        code=code,
        primary=_errspan(ctx, span),
        message=message,
        help=help_text if help_text is not None else errors.CODES[code]["help"],
    )


def _refused(span: syntax.Span, *errs) -> Outcome:
    """An Outcome of type ERROR carrying the errors it reports (S10)."""
    return Outcome(types.ERROR, None, span, tuple(errs))


def _errors_of(*outcomes: Outcome) -> tuple:
    return tuple(error for outcome in outcomes for error in outcome.errors)


def _guard(ctx: _Context, span: syntax.Span, compute):
    """compute(), where the engine's arithmetic refuses a range (A0.11, A0.2, a root below zero) it is E406 (S19).
    Returns (value, None) or (None, the Error)."""
    try:
        return compute(), None
    except (ArithmeticError, ValueError) as refusal:
        return None, _fail(ctx, "E406", span, f"the engine's arithmetic refuses this expression: {refusal}")


def _expr(node: syntax.Expr, ctx: _Context) -> Outcome:
    result = _term(node.first, ctx)
    for op, term in node.rest:
        result = _combine(result, _term(term, ctx), op, ctx)
    return result


def _term(node: syntax.Term, ctx: _Context) -> Outcome:
    result = _unary(node.first, ctx)
    for op, factor in node.rest:
        result = _combine(result, _unary(factor, ctx), op, ctx)
    return result


def _unary(node: syntax.Unary, ctx: _Context) -> Outcome:
    if node.minus is None:
        return _power(node.operand, ctx)
    inner = _unary(node.operand, ctx)
    span = _join(node.minus.span, inner.span)
    if inner.type is types.ERROR:
        return _refused(span, *inner.errors)
    return Outcome(types.negate(inner.type), -inner.value if _known(inner.value) else None, span)


def _power(node: syntax.Power, ctx: _Context) -> Outcome:
    base = _postfix(node.base, ctx)
    if node.exponent is None:
        return base
    span = _join(base.span, node.exponent.value.span)
    if base.type is types.ERROR:
        return _refused(span, *base.errors)
    sign = "-" if node.exponent.minus is not None else ""
    exponent = int(sign + node.exponent.value.text)
    result_type = types.power(base.type, exponent, span=_errspan(ctx, span))
    if isinstance(result_type, errors.Error):
        return _refused(span, result_type)
    if not _known(base.value):
        return Outcome(result_type, None, span)
    value, refusal = _guard(ctx, span, lambda: base.value**exponent)
    if refusal is not None:
        return _refused(span, refusal)
    return Outcome(result_type, value, span)


def _postfix(node: syntax.Postfix, ctx: _Context) -> Outcome:
    if node.reading.steps or node.sample is not None:
        if ctx.readings is None:
            raise types.Undecided("a reading or a sample needs a run (S19 evaluates the model; the run is separate): "
                                  "not typed without the readings table")
        result_type = ctx.readings(node)  # B18b: the table's type of the reading (S6), or ERROR where names refused it
        if result_type is types.ERROR:
            return _refused(node.span)
        return Outcome(result_type, None, node.span)
    return _primary(node.primary, ctx)


def _primary(node: syntax.Primary, ctx: _Context) -> Outcome:
    span = node.span
    if node.number is not None:
        if node.uncertainty is not None and node.uncertainty.exactly is not None:  # V (exactly), K3
            literal_value = exactly(node.number, node.unit, file=ctx.file, table=ctx.units)
        else:
            literal_value = literal(node.number, node.unit, node.uncertainty, file=ctx.file, table=ctx.units)
        if isinstance(literal_value, errors.Error):
            return _refused(span, literal_value)
        return Outcome(literal_value.type, literal_value.quantity, span)
    if node.name is not None and node.arguments is not None:
        return _call(node, ctx)
    if node.name is not None:
        text = node.name.text
        if text in ctx.env:
            bound = ctx.env[text]
            return Outcome(bound.type, bound.value, span, bound.errors)
        if text in PLANET_WORDS:
            return Outcome(WordType(PLANET_WORDS), text, span)
        raise types.Undecided(f"the name {text!r} has no value in the environment given: a let, a param or an ask "
                              f"gives one (S8, S23)")
    if node.string is not None:
        raise types.Undecided("a quoted name (Text) has no operation in S11 or S13: not in B15b")
    if node.record is not None:
        raise types.Undecided("a dataset record in an expression: its operations are not in S11 or S13 (B15c)")
    return _parenthesis(node, ctx)


def _parenthesis(node: syntax.Primary, ctx: _Context) -> Outcome:
    span = node.span
    if len(node.items) == 1:
        if node.unit is not None:
            raise types.Undecided("a unit after a grouping gives no reading in G12: not in B15b")
        inner = _expr(node.items[0], ctx)
        return Outcome(inner.type, inner.value, span, inner.errors)
    outs = [_component(item, ctx) for item in node.items]
    if any(out.type is types.ERROR for out in outs):
        return _refused(span, *_errors_of(*outs))
    if node.unit is not None:
        unit_type, unit_scale = types.unit_type(node.unit, ctx.units)
        component_types = [types.multiply(out.type, unit_type, span=_errspan(ctx, span)) for out in outs]
    else:
        unit_scale = None
        component_types = [out.type for out in outs]
    vector_type = types.vector(component_types, span=_errspan(ctx, span))
    if isinstance(vector_type, errors.Error):
        return _refused(span, vector_type)
    values = [out.value for out in outs]
    if not _known(*values):  # a vector of readings: typed, its value known after the run (B18b)
        return Outcome(vector_type, None, span)
    if unit_scale is not None:  # the unit multiplies every component (S13, G12): its scale, and its dimension
        values = [_apply_scale(value, unit_scale, ctx) * unit_type.dimension for value in values]
    return Outcome(vector_type, Vector(*values), span)


def _component(node, ctx: _Context) -> Outcome:
    """A vector's component: an expression, or the ends form `LOW to HIGH UNIT` (parity cause B), read as the range of
    the phrase's ends form (ends_quantity)."""
    if not isinstance(node, syntax.Component):
        return _expr(node, ctx)
    span = node.span
    parts = split_ends(_source_text(ctx, span))
    if parts is None:
        raise types.Undecided("an ends form in a vector takes two numbers, LOW to HIGH UNIT (parity cause B): the "
                              "text here is another expression")
    quantity, qtype, backwards = ends_quantity(parts[0], parts[1], parts[2], file=ctx.file, sources=ctx.sources,
                                               env=ctx.env)
    if backwards:
        return _refused(span, _fail(ctx, "E427", span, f"the ends are written backwards: {parts[0]} is above "
                                    f"{parts[1]}", errors.CODES["E427"]["help"]))
    if quantity is None:
        raise types.Undecided("the two ends of a vector's component are not in one quantity type: the ends form "
                              "takes one type (parity cause B)")
    return Outcome(qtype, quantity, span)


def _source_text(ctx: _Context, span: syntax.Span) -> str:
    """The written text of a span on one line (version 1), as the source has it."""
    line = ctx.sources[ctx.file][span.start_line - 1]
    return line[span.start_col - 1 : span.end_col]


def _apply_scale(value, scale: units.Scale, ctx: _Context):
    """A computed value multiplied by a written unit's scale (L13): its exact rational part, then its named factors."""
    if scale.exact != 1:
        value = value * scale.exact.numerator
        if scale.exact.denominator != 1:
            value = value / scale.exact.denominator
    for name, power in scale.named:
        value = value * (_factor(name, ctx.units) ** power)
    return value


def _combine(left: Outcome, right: Outcome, op: syntax.Token, ctx: _Context) -> Outcome:
    """left OP right for + - * / (S11, S13): the type by types.py, the value by the engine (S19)."""
    whole = _join(left.span, right.span)
    if left.type is types.ERROR or right.type is types.ERROR:
        return _refused(whole, *_errors_of(left, right))
    operator = _errspan(ctx, op.span)
    if op.text in ("+", "-"):
        result_type = types.add(left.type, right.type, span=operator)
        if isinstance(result_type, errors.Error):
            return _refused(whole, result_type)
        if not _known(left.value, right.value):
            return Outcome(result_type, None, whole)
        value = left.value + right.value if op.text == "+" else left.value - right.value
        return Outcome(result_type, value, whole)
    if op.text == "*":
        result_type = types.multiply(left.type, right.type, span=operator)
        if isinstance(result_type, errors.Error):
            return _refused(whole, result_type)
        if not _known(left.value, right.value):
            return Outcome(result_type, None, whole)
        value, refusal = _guard(ctx, whole, lambda: _product(left.value, right.value))
        if refusal is not None:
            return _refused(whole, refusal)
        return Outcome(result_type, value, whole)
    result_type = types.divide(left.type, right.type, span=operator)
    if isinstance(result_type, errors.Error):
        return _refused(whole, result_type)
    if not _known(left.value, right.value):
        return Outcome(result_type, None, whole)
    value, refusal = _guard(ctx, whole, lambda: _quotient(left.value, right.value))
    if refusal is not None:
        return _refused(whole, refusal)
    return Outcome(result_type, value, whole)


def _product(a, b):
    """A product, its vector (if any) on the left: `vector * scalar` (S19); no component operations."""
    if isinstance(a, Vector):
        return a * b
    if isinstance(b, Vector):
        return b * a
    return a * b


def _quotient(a, b):
    """a / b: a quantity over a quantity, or a vector times the reciprocal of the quantity (scalar times vector)."""
    if isinstance(a, Vector):
        return a * (Quantity(1.0) / b)
    return a / b


# ---- Values of the answers (W6): the operations of an expression on the values its readings give (B25, B25b's
# next sprint). The types are checked where the program is; these are the engine's own operations, applied to
# quantities and vectors, each reading's range carried through (a reading's range is its own: two readings of one body
# at one moment are independent ranges, which is sound and widens the answer).


def combine_values(op: str, a, b):
    """a OP b for + - * / (S11, S13) on two values, as _combine applies the engine's operations. A refusal of the
    engine's arithmetic raises (ArithmeticError, ValueError, DimensionError) for the caller to report as E406."""
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return _product(a, b)
    return _quotient(a, b)


def negate_value(a):
    """-a (S13): a quantity or a vector, its sign changed."""
    return -a


def power_value(a, exponent: int):
    """a to the integer power (S11): the engine's power of a quantity (exponent as the program writes it)."""
    return a**exponent


def function_slots(node: syntax.Primary) -> list:
    """The argument expressions of a call, in the function table's order (S17). The program is checked, so each call
    has every argument."""
    name = node.name.text
    slots = _bind(name, node.arguments, _loaded().functions[name])
    if any(slot is None for slot in slots):
        raise types.Undecided(f"{name} gives no argument for one of its slots: no value to answer with (S17)")
    return slots


def call_value(name: str, values: list):
    """The function table's row for `name` applied to the values of its arguments (S17): the engine's function named
    by the row's `by`, as _call applies it."""
    row = _loaded().functions[name]
    try:
        function = _resolve(row.by)
    except AttributeError:
        raise types.Undecided(f"{name}'s row names {row.by}, which the engine does not define (S17)") from None
    return function(*values)


# ---- Calls (S17): the function table's arguments, their types, and the `by` of each row ----------------------------

_WANT = {
    ("polar", 0): "a quantity",
    ("polar", 1): "an angle",
    ("sqrt", 0): "a quantity whose exponents are all even",
    ("sin", 0): "an angle",
    ("cos", 0): "an angle",
    ("tan", 0): "an angle",
    ("exp", 0): "a number with no unit",
    ("log", 0): "a number with no unit",
    ("norm", 0): "a vector",
    ("dot", 0): "a vector",
    ("dot", 1): "a vector",
    ("cross", 0): "a vector of 3 components",
    ("cross", 1): "a vector of 3 components",
    ("angle", 0): "a vector",
    ("angle", 1): "a vector",
    ("surface_pull", 0): "a planet",
    ("hull", 0): "a quantity",
    ("hull", 1): "a quantity of the first one's dimension",
    ("uniform_field_model_error", 0): "a length",
    ("uniform_field_model_error", 1): "a planet",
    ("turning_model_error", 0): "a length",
    ("turning_model_error", 1): "a planet",
}


def _is_angle(t) -> bool:
    return isinstance(t, types.QuantityType) and t.dimension == Dimension() and t.angle == 1


def _even(t) -> bool:
    if not isinstance(t, types.QuantityType) or t.angle % 2:
        return False
    try:
        t.dimension.root()
    except DimensionError:
        return False
    return True


def _accepts(name: str, index: int, t) -> bool:
    """Whether the argument's type is the one S17 gives the function's argument."""
    quantity = isinstance(t, types.QuantityType)
    if name == "polar":
        return quantity if index == 0 else _is_angle(t)
    if name == "sqrt":
        return _even(t)
    if name == "hull":
        return quantity
    if name in ("sin", "cos", "tan"):
        return _is_angle(t)
    if name in ("exp", "log"):
        return quantity and t.dimension == Dimension() and t.angle == 0
    if name == "cross":
        return isinstance(t, types.VectorType) and t.n == 3
    if name == "surface_pull" or (name in MODEL_ERRORS and index == 1):
        return isinstance(t, WordType) and t.words == PLANET_WORDS
    if name in MODEL_ERRORS:
        return quantity and t.dimension == Dimension(length=1) and t.angle == 0
    return isinstance(t, types.VectorType)  # norm, dot, angle


_BASE_WORDS = (
    ("a length", Dimension(length=1)),
    ("a time", Dimension(time=1)),
    ("a mass", Dimension(mass=1)),
    ("a temperature", Dimension(temperature=1)),
    ("a current", Dimension(current=1)),
)


def type_words(t) -> str:
    """A type in words, as the messages name it (E1): an angle, a number with no unit, a length, or a quantity in its
    unit; a vector as its components' type."""
    if isinstance(t, WordType):
        return "a planet"
    if isinstance(t, types.VectorType):
        return f"a vector of {t.n} components in {t.component().text()}"
    if t.angle == 0 and t.dimension == Dimension():
        return "a number with no unit"
    if t.angle == 1 and t.dimension == Dimension():
        return "an angle"
    for symbol, base in _BASE_WORDS:
        if t.angle == 0 and t.dimension == base:
            return symbol
    return f"a quantity in {t.text()}"


def _resolve(path: str):
    """The object a dotted path names (the `by` of a row): the longest importable module, then its attributes."""
    parts = path.split(".")
    for cut in range(len(parts) - 1, 0, -1):
        try:
            module = importlib.import_module(".".join(parts[:cut]))
        except ModuleNotFoundError:
            continue
        obj = module
        for attribute in parts[cut:]:
            obj = getattr(obj, attribute)
        return obj
    raise LookupError(f"no engine function at {path!r}")


def call_shape(node: syntax.Primary, *, file: str, sources: Mapping[str, Sequence[str]]) -> tuple:
    """The errors of a call's count of arguments (E425, at the call) and of its named arguments (E426, at each
    argument the function does not list), against the function table (S17). The call's name is in the table."""
    loaded = _loaded()
    ctx = _Context(file, sources, {}, loaded.units, loaded.functions)
    name = node.name.text
    listed = [argument.name for argument in loaded.functions[name].args]
    arguments = node.arguments.items
    errs = [
        _fail(ctx, "E426", argument.span, f"{name} has no argument named {argument.name.text}.",
              f"one of the names {name}'s signature lists: {', '.join(listed)}.")
        for argument in arguments
        if argument.name is not None and argument.name.text not in listed
    ]
    if len(arguments) != len(listed):
        errs.append(_fail(
            ctx, "E425", node.span,
            f"{name} takes {len(listed)} {'argument' if len(listed) == 1 else 'arguments'}, "
            f"and this call gives {len(arguments)}.",
            f"the arguments {name}'s signature lists: {', '.join(listed)}.",
        ))
    return tuple(errs)


def _bind(name: str, args: syntax.Arguments, row) -> list:
    """The argument nodes in the signature's order: positional ones in turn, named ones (G13) by their names. call_shape
    has checked the count and the names; an argument that fills a slot already filled is Undecided (no code is given)."""
    names = [argument.name for argument in row.args]
    slots: list = [None] * len(names)
    for argument in args.items:
        if argument.name is not None:
            index = names.index(argument.name.text)
            node = argument.assigned
        else:
            index = next(i for i, slot in enumerate(slots) if slot is None)
            node = argument.expression
        if slots[index] is not None:
            raise types.Undecided(f"{name} gives its argument {names[index]} twice: no code is given for it")
        slots[index] = node
    return slots


def _call(node: syntax.Primary, ctx: _Context) -> Outcome:
    name = node.name.text
    if name not in ctx.functions:
        raise types.Undecided(f"no function {name!r} in the function table: names are not checked in this sprint")
    row = ctx.functions[name]
    shape = call_shape(node, file=ctx.file, sources=ctx.sources)
    if shape:
        return _refused(node.span, *shape)
    slots = _bind(name, node.arguments, row)
    outs = [_expr(slot, ctx) for slot in slots]
    if any(out.type is types.ERROR for out in outs):
        return _refused(node.span, *_errors_of(*outs))
    errs = []
    for index, out in enumerate(outs):
        if not _accepts(name, index, out.type):
            written = _as_written(ctx, slots[index].span)
            errs.append(_fail(
                ctx, "E405", slots[index].span,
                f"{name} takes {_WANT[(name, index)]}, and {written} is {type_words(out.type)}",
                f"give {name} {_WANT[(name, index)]}",
            ))
    if errs:
        return _refused(node.span, *errs)
    if name in ("dot", "angle") and outs[0].type.n != outs[1].type.n:
        return _refused(node.span, _fail(
            ctx, "E410", slots[1].span,
            f"the vectors have {outs[0].type.n} and {outs[1].type.n} components",
        ))
    if name == "hull" and (outs[0].type.dimension != outs[1].type.dimension or outs[0].type.angle != outs[1].type.angle):
        return _refused(node.span, _fail(
            ctx, "E409", slots[1].span,
            f"the two sides differ in type: {outs[0].type.text()} and {outs[1].type.text()}",
        ))  # a range of one type (S17)
    result_type = _call_type(name, [out.type for out in outs])
    if not _known(*[out.value for out in outs]):  # a call on readings: typed, its value known after the run (B18b)
        return Outcome(result_type, None, node.span)
    try:
        function = _resolve(row.by)
    except AttributeError:
        raise types.Undecided(
            f"{name}'s row names {row.by}, which the engine does not define: no function to call (S17)"
        ) from None
    value, refusal = _guard(ctx, node.span, lambda: _pure_call(name, function, [out.value for out in outs]))
    if refusal is not None:
        return _refused(node.span, refusal)
    return Outcome(result_type, value, node.span)


# The function table's calls are kept on the exact values of their arguments (section 10.8): every function is pure
# (S19), so a call with the same arguments has the same value, and is evaluated once, its value reused (the same
# object, so the engine's identity holds, as run.py's pool says). The key is each argument's exact bits; an argument
# with no exact key is not kept, and its call is made each time.
_PURE: dict = {}
_PURE_LIMIT = 4096  # the memo is cleared past this many calls, so a long session holds a bounded number


def _exact_key(value):
    if isinstance(value, Quantity):
        d = value.dimension
        return ("quantity", value.value.hex(), value.lower.hex(), value.upper.hex(),
                d.length, d.time, d.mass, d.temperature, d.current)
    if isinstance(value, Vector):
        keys = tuple(_exact_key(component) for component in value.components)
        return None if any(key is None for key in keys) else ("vector", keys)
    if isinstance(value, float):
        return ("float", value.hex())
    if value is None or isinstance(value, (bool, int, str)):
        return (type(value).__name__, value)
    return None


def _pure_call(name: str, function, values: list):
    """function(*values), made once for each exact set of argument values (section 10.8, S19)."""
    keys = [_exact_key(value) for value in values]
    if any(key is None for key in keys):
        return function(*values)
    key = (name, tuple(keys))
    if key not in _PURE:
        if len(_PURE) >= _PURE_LIMIT:
            _PURE.clear()
        _PURE[key] = function(*values)
    return _PURE[key]


def _call_type(name: str, arg_types: list):
    """The result type of S17's row for the arguments' types."""
    if name == "polar":
        return types.VectorType(2, arg_types[0].dimension, arg_types[0].angle)
    if name == "sqrt":
        return types.QuantityType(arg_types[0].dimension.root(), arg_types[0].angle // 2)
    if name in ("sin", "cos", "tan", "exp", "log", "riccioli_drag_shift"):
        return types.QuantityType(Dimension(), 0)
    if name in ("norm", "hull"):
        return types.QuantityType(arg_types[0].dimension, arg_types[0].angle)
    if name == "dot":
        u, w = arg_types
        return types.QuantityType(u.dimension * w.dimension, u.angle + w.angle)
    if name == "cross":
        u, w = arg_types
        return types.VectorType(3, u.dimension * w.dimension, u.angle + w.angle)
    if name == "angle":
        return types.QuantityType(Dimension(), 1)
    return types.QuantityType(Dimension(length=1, time=-2), 0)  # surface_pull: m s^-2 (S17)
