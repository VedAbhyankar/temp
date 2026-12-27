"""The types of the scene language, version 1, for units and quantities: Q(D, k) and V(n, D, k) (S10), the type of a
written unit (L12, L13), and the operations of S11 and S13.

An operation returns its type, the error record of E1 (errors.Error) where the rule refuses it, or ERROR where an
operand already has the type Error (S10: no operation on Error reports again). Where the specification does not
decide a case, the operation raises Undecided and names the case; nothing is designed around it.

The dimension D is the engine's mathematics.quantity.Dimension. The angle exponent k is an integer (D6).
"""

from __future__ import annotations

from dataclasses import dataclass

from mathematics.quantity import Dimension
from simulation.language import errors, units


class Undecided(Exception):
    """A case the specification does not decide; the sprint stops at it and reports the lines."""


@dataclass(frozen=True)
class QuantityType:
    """Q(D, k): a quantity with dimension D and angle exponent k (S10)."""

    dimension: Dimension
    angle: int

    def text(self) -> str:
        """The unit the type stands for, as the messages write it: SI units, the radian in the numerator after them
        (`m rad/s`, `rad/s`, `m^2/(s^2 K)`)."""
        return _unit_text(self.dimension, self.angle)


@dataclass(frozen=True)
class VectorType:
    """V(n, D, k): a vector of n components, each a Q(D, k) (S10)."""

    n: int
    dimension: Dimension
    angle: int

    def component(self) -> QuantityType:
        return QuantityType(self.dimension, self.angle)


class _ErrorType:
    """The type of an expression already refused (S10): it absorbs every operation."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __repr__(self) -> str:
        return "ERROR"


ERROR = _ErrorType()

Type = QuantityType | VectorType | _ErrorType


def _power(symbol: str, exponent: int) -> str:
    return symbol if exponent == 1 else f"{symbol}^{exponent}"


def _unit_text(dimension: Dimension, angle: int) -> str:
    numerator, denominator = [], []
    base = (
        ("kg", dimension.mass),
        ("m", dimension.length),
        ("s", dimension.time),
        ("A", dimension.current),
        ("K", dimension.temperature),
        ("rad", angle),
    )
    for symbol, power in base:
        if power > 0:
            numerator.append(_power(symbol, power))
        elif power < 0:
            denominator.append(_power(symbol, -power))
    top = " ".join(numerator) or "1"
    if not denominator:
        return top
    bottom = denominator[0] if len(denominator) == 1 else "(" + " ".join(denominator) + ")"
    return f"{top}/{bottom}"


def unit_type(unit, table: dict) -> tuple:
    """The type and the scale of a written unit (syntax.Unit): its dimension, its angle exponent (the sum of the
    rows' angle exponents times their powers, S12) and its Scale (L13). `table` maps names to rows."""
    dimension = Dimension()
    angle = 0
    scale = units.Scale()
    for row, power in units.unit_parts(unit, table):
        dimension = dimension * units.dimension_of(row) ** power
        angle += row.angle * power
        scale = scale * units.scale_of(row) ** power
    return QuantityType(dimension, angle), scale


def _error(code: str, span: errors.Span, message: str) -> errors.Error:
    return errors.Error(code=code, primary=span, message=message, help=errors.CODES[code]["help"])


def _written(t) -> str:
    """A type as E409 writes it: a quantity by its unit, a vector of n components as V(n, its component's unit)."""
    if isinstance(t, VectorType):
        return f"V({t.n}, {t.component().text()})"
    return t.text()


def _e409(a, b, span: errors.Span) -> errors.Error:
    # The table's message is "the two sides differ in type: U and U'" (E409): a dimension, an angle's exponent, or a
    # quantity against a vector.
    return _error("E409", span, f"the two sides differ in type: {_written(a)} and {_written(b)}")


def _e410(n: int, m: int, span: errors.Span) -> errors.Error:
    # The table's message is "the vectors have N and N' components" (E410).
    return _error("E410", span, f"the vectors have {n} and {m} components")


def _e404(span: errors.Span) -> errors.Error:
    return _error("E404", span, errors.CODES["E404"]["message"])


def _is_error(*types) -> bool:
    return any(t is ERROR for t in types)


def add(a, b, *, span: errors.Span):
    """a + b and a - b (S11, S13). Two quantities of one type give that type; two types that differ in dimension or
    in angle exponent are refused (E409); two vectors of different n are refused (E410)."""
    if _is_error(a, b):
        return ERROR
    if isinstance(a, QuantityType) and isinstance(b, QuantityType):
        if a == b:
            return a
        return _e409(a, b, span)
    if isinstance(a, VectorType) and isinstance(b, VectorType):
        if a.n != b.n:
            return _e410(a.n, b.n, span)
        if a == b:
            return a
        return _e409(a, b, span)  # E409 covers every sum whose two sides differ in type (12.5, B15b)
    return _e409(a, b, span)  # a quantity and a vector differ in type


def multiply(a, b, *, span: errors.Span):
    """a * b (S11, S13): Q times Q is Q; a scalar times a vector or a vector times a scalar is a vector; two
    vectors give E404."""
    if _is_error(a, b):
        return ERROR
    if isinstance(a, VectorType) and isinstance(b, VectorType):
        return _e404(span)
    if isinstance(a, QuantityType) and isinstance(b, QuantityType):
        return QuantityType(a.dimension * b.dimension, a.angle + b.angle)
    quantity, vector = (a, b) if isinstance(a, QuantityType) else (b, a)
    return VectorType(vector.n, quantity.dimension * vector.dimension, quantity.angle + vector.angle)


def divide(a, b, *, span: errors.Span):
    """a / b (S11, S13): Q over Q is Q; a vector over a quantity is a vector; a quantity over a vector and a vector
    over a vector give E404."""
    if _is_error(a, b):
        return ERROR
    if isinstance(a, QuantityType) and isinstance(b, QuantityType):
        return QuantityType(a.dimension / b.dimension, a.angle - b.angle)
    if isinstance(a, VectorType) and isinstance(b, QuantityType):
        return VectorType(a.n, a.dimension / b.dimension, a.angle - b.angle)
    return _e404(span)


def power(a, exponent, *, span: errors.Span):
    """a ^ n for an integer literal n (S11): Q(D^n, nk); a vector's power gives E404. A rational exponent p/q (rule
    5.3a) needs each base exponent of D, and the angle's count, times p to be a multiple of q: (m^2/s^2)^(3/2) is
    m^3/s^3, and m^(1/2) is E402."""
    from fractions import Fraction
    if _is_error(a):
        return ERROR
    if isinstance(exponent, Fraction) and exponent.denominator == 1:
        exponent = int(exponent)
    if isinstance(exponent, bool) or not isinstance(exponent, (int, Fraction)):
        raise TypeError(f"a power is a whole or a rational number, not {exponent!r}")
    if isinstance(a, VectorType):
        return _e404(span)
    if isinstance(exponent, Fraction):
        p, q = exponent.numerator, exponent.denominator
        d = a.dimension
        powers = (d.length, d.time, d.mass, d.temperature, d.current)
        if any((e * p) % q for e in powers) or (a.angle * p) % q:
            return errors.Error("E402", span, f"{d} to the power {p}/{q} is no dimension: each base exponent times "
                                f"{p} must be a multiple of {q} (rule 5.3a).",
                                "raise a quantity whose dimension takes the power, or make it dimensionless first")
        from mathematics.quantity import Dimension
        length, time, mass, temperature, current = (e * p // q for e in powers)
        return QuantityType(Dimension(length, time, mass=mass, temperature=temperature, current=current),
                            a.angle * p // q)
    return QuantityType(a.dimension**exponent, a.angle * exponent)


def negate(a):
    """-a (S11, S13): the type is kept."""
    return a


def vector(components, *, span: errors.Span):
    """The vector literal of n >= 2 components (S13): V(n, D, k) when every component has the type Q(D, k), and
    E403 when two components differ in type. A component of type Error gives ERROR."""
    components = list(components)
    if len(components) < 2:
        raise ValueError("a vector literal has two or more components (S13)")
    if any(c is ERROR for c in components):
        return ERROR
    if not all(isinstance(c, QuantityType) for c in components):
        raise Undecided("a vector component that is not a quantity: S13 gives only the quantity case")
    first = components[0]
    if all(c == first for c in components):
        return VectorType(len(components), first.dimension, first.angle)
    return _error("E403", span, errors.CODES["E403"]["message"])
