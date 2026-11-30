"""The literals of the scene language, version 1 (build sprint B15a, docs/project/plans/language_spec.md section 12.2):
a number as written, with its unit and its uncertainty, read as a Quantity with its type (L13 to L15, K3, S19).

The scale of the written unit is applied once to the number's text (L13):

- a power of ten shifts the decimal point, and adds no rounding: 2.5 km is the decimal 2.5e3 m;
- another rational p/q multiplies by the engine's arithmetic, numerator first and then the denominator, so that
  10 km/h is (10 x 5) / 18 with the radius one step of binary64 (probe V15: 4.44e-16 m/s);
- an enclosure (deg, degrees) multiplies by its proven factor, mathematics.angles.degrees applied to 1, once,
  and a power of it is the power of that factor: 1 deg^2 is (pi/180)^2 rad^2 (the fix of probe V6).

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

Standard library and mathematics/ only, as in every module of simulation/.
"""

from __future__ import annotations

import importlib
import math
import re
import sys
from dataclasses import dataclass
from fractions import Fraction

from mathematics.quantity import Dimension, Quantity, decimal
from simulation.language_next import errors, syntax, types, units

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
    quantity = Quantity.from_ends(_nearest(exact_v), _down(exact_l), _up(exact_u), vtype.dimension)
    return Literal(quantity, vtype)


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


def read_printed(text: str) -> tuple[float, float, float]:
    """(lower, value, upper) read from the text numbers.print_range writes (K3): `V`, `V (exactly)` or
    `V (L to U)`, each end by one rounding from its exact decimal (value to nearest, L down, U up)."""
    ends = _PRINTED_ENDS.fullmatch(text)
    if ends is not None:
        value_text, low_text, high_text = ends.groups()
        return (
            _down(Fraction(low_text)),
            _nearest(Fraction(value_text)),
            _up(Fraction(high_text)),
        )
    exact = _PRINTED_EXACTLY.fullmatch(text)
    value_text = exact.group(1) if exact is not None else text
    value = _nearest(Fraction(value_text))
    return value, value, value
