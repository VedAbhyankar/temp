"""The arithmetic whose bits would otherwise depend on the interpreter: sums and fused products.

Two operations give different bits on CPython 3.13 and on PyPy 3.11 when written with
Python's own tools:

- the builtin sum() of floats: CPython adds them with Neumaier's compensation from 3.12
  (Python/bltinmodule.c, builtin_sum_impl), PyPy adds them plainly, so sum([0.1] * 10) is
  1.0 on one and 0.9999999999999999 on the other;
- math.fma, the product a * b + c rounded once, which exists from Python 3.13 alone.

compensated_sum(iterable, start=0) gives CPython 3.13's sum, bit for bit, on every
interpreter (A0.44), and fma(a, b, c) gives a * b + c correctly rounded, or refuses an
input it is not proven for (A0.45).

Derivation: docs/tier_notes/tier0.md, "One result on every interpreter".
"""

import math

from engine.tier0_kinematics_scalar.quantity import _two_product

__all__ = ["compensated_sum", "fma"]

# --- sums: CPython 3.13's builtin sum, written out (A0.44) --------------------------------

_LONG_MIN, _LONG_MAX = -(2**63), 2**63 - 1  # C's long and Py_ssize_t on a 64-bit Linux or macOS


def _neumaier_sum(iterable, start=0):
    """CPython 3.13's builtin sum(iterable, start), step for step (A0.44).

    Python/bltinmodule.c, builtin_sum_impl, of CPython 3.13.16 on a 64-bit Linux or macOS,
    where C's long and Py_ssize_t hold -2**63 to 2**63 - 1, has three loops, and this is each
    of them in Python:

    1. While the running total is an int (the default start 0, or an int start inside that
       range), ints and bools are added exactly, in C, as long as each item and the total
       stay inside the range. The first item that is not an int or a bool, or that leaves
       the range, is added to the total with +, and the loop ends.
    2. If the total is then a float (a float start, or an int total plus a float item), the
       floats are added with Neumaier's compensation (Neumaier 1974, ZAMM 54, 39-51): for
       each float x, t = s + x, and the rounding error of that addition, exact by Knuth's
       two-sum with the larger operand first, (s - t) + x or (x - t) + s, is added to a
       running compensation c; then s = t. An int item inside the range is converted to the
       nearest float and added to s alone, uncompensated. At the end, or at the first item
       that is neither, c is added to s if c is nonzero and finite: a zero c keeps the sign
       of a negative zero, and an infinite or NaN c, the trace of an infinite or overflowed
       sum, is dropped so it cannot turn the sum into a NaN. That item is then added with +.
    3. Every item left is added with +, with no compensation.

    A str, bytes or bytearray start is refused, as the builtin refuses it."""
    if isinstance(start, str):
        raise TypeError("sum() can't sum strings [use ''.join(seq) instead]")
    if isinstance(start, bytes):
        raise TypeError("sum() can't sum bytes [use b''.join(seq) instead]")
    if isinstance(start, bytearray):
        raise TypeError("sum() can't sum bytearray [use b''.join(seq) instead]")
    items = iter(iterable)
    result = start
    if type(result) is int and _LONG_MIN <= result <= _LONG_MAX:  # loop 1, A0.44
        total = result
        for item in items:
            kind = type(item)
            if kind is int or kind is bool:
                b = int.__index__(item)
                if _LONG_MIN <= b <= _LONG_MAX and _LONG_MIN <= total + b <= _LONG_MAX:
                    total += b
                    continue
            result = total + item
            break
        else:
            return total
    if type(result) is float:  # loop 2, A0.44: Neumaier's compensation
        s, c = result, 0.0
        for item in items:
            if type(item) is float:
                t = s + item
                if abs(s) >= abs(item):
                    c += (s - t) + item
                else:
                    c += (item - t) + s
                s = t
                continue
            if isinstance(item, int):
                value = int.__index__(item)
                if _LONG_MIN <= value <= _LONG_MAX:
                    s += float(value)  # A0.44: an int is added uncompensated
                    continue
            if c and math.isfinite(c):
                s += c
            result = s + item
            break
        else:
            if c and math.isfinite(c):  # A0.44: a zero, infinite or NaN c is left out
                s += c
            return s
    for item in items:  # loop 3, A0.44: plain addition
        result = result + item
    return result


# Each probe tells one sum from its neighbours: plain addition gives 0.9999999999999999 for
# the first; Kahan's compensation 0.0 for the second, where Neumaier's keeps the 2.0; the
# correctly rounded sum (math.fsum) 1.0000000000000002 for the third, where Neumaier's
# compensation itself rounds to the even 1.0; a compensated int 1.0 for the fourth; and an
# unguarded compensation NaN for the fifth.
_PROBES = (
    ([0.1] * 10, 0),
    ([1.0, 1e100, 1.0, -1e100], 0),
    ([2.0**-53, 2.0**-106], 1.0),
    ([1e100, 1, -1e100], 0),
    ([math.inf, 1.0, 2.0**-60], 0),
    ([-0.0, -0.0], -0.0),
    ([1, 2, 2**63, 0.5, 0.25], 0),
)


def _builtin_is_neumaiers():
    """Whether the builtin sum gives _neumaier_sum's bits on every probe (A0.44)."""
    for items, start in _PROBES:
        found, wanted = sum(items, start), _neumaier_sum(items, start)
        if type(found) is not type(wanted) or repr(found) != repr(wanted):
            return False
        if type(found) is float and math.copysign(1.0, found) != math.copysign(1.0, wanted):
            return False
    return True


# The builtin, in C, where it is the same Neumaier sum (CPython 3.12 on), checked by the
# probes; the same steps in Python elsewhere (PyPy, CPython before 3.12). A0.44
compensated_sum = sum if _builtin_is_neumaiers() else _neumaier_sum


# --- the fused product: a * b + c rounded once (A0.45) ---------------------------------------


def _fma_fallback(a, b, c):
    """a * b + c, rounded once to the nearest binary64, ties to even, for the inputs below;
    an ArithmeticError for the rest (A0.45).

    Covered, with the proof:

    - Any operand infinite or NaN. The product of a finite number and an infinity, or of
      two infinities, is an infinity or (zero times infinity) a NaN, exactly, and so is the
      sum of an infinity and anything; so a * b + c in floating point is the exact value,
      except where a and b are finite and c infinite, when a * b might overflow and the
      exact answer is c. A NaN from operands none of which is a NaN is an invalid operation
      and raises ValueError, as math.fma does.
    - a or b zero, the others finite. The product is a zero, exact, with the sign of the
      product of the signs, and a * b + c rounds once: to c, or to a zero signed by
      IEEE 754's rule for a sum of zeros, which is the rule fma follows (IEEE 754-2019, 6.3).
    - a and b finite with 2**-450 < |a|, |b| < 2**450, c finite. Dekker's product gives
      p = fl(a * b) and e with p + e == a * b exactly (Dekker 1971, Numer. Math. 18,
      224-242; the engine's _two_product): every partial product lies between 2**-1004 and
      2**901 in size or zero, in the normal range, so none overflows or underflows. Then math.fsum((p, e, c))
      is p + e + c rounded once, ties to even: its partials are kept exact by two-sums
      (Shewchuk 1997, Discrete Comput. Geom. 18, 305-363, Theorems 7 and 10; an addition's
      error is representable even below the normal range) and summed from the top with one
      rounding and the half-even correction (CPython's Modules/mathmodule.c, math_fsum, and
      PyPy's port). No partial sum overflows: |p| < 2**900 and |e| <= 2**846, so every
      partial's exact value is below |c| + 2**901 <= 2**1024 - 2**971 + 2**901, less than
      2**1024 - 2**970, where rounding to nearest overflows. The result is never below the
      normal range unless zero: a * b is a multiple of ulp(a) ulp(b) >= 2**-1004, |a * b|
      exceeds 2**-900, and c within 2**-1022 of -a * b is itself a multiple of 2**-953 or
      coarser, so a * b + c is zero or at least 2**-1004 in size. An exact zero comes out
      +0.0, as fma gives for a nonzero product cancelled by c.

    Not covered, and refused: a nonzero a or b outside 2**-450 to 2**450, where Dekker's
    split may overflow or its error fall below the normal range (A0.45)."""
    a, b, c = float(a), float(b), float(c)
    if not (math.isfinite(a) and math.isfinite(b) and math.isfinite(c)):
        if math.isinf(c) and math.isfinite(a) and math.isfinite(b):
            return c
        result = a * b + c
        if math.isnan(result) and not (math.isnan(a) or math.isnan(b) or math.isnan(c)):
            raise ValueError("invalid operation in fma")
        return result
    if a == 0.0 or b == 0.0:
        return a * b + c
    p, e = _two_product(a, b)
    if e is None:  # A0.45: Dekker's product is exact only for 2**-450 < |a|, |b| < 2**450
        raise ArithmeticError(
            f"A0.45: fma({a!r}, {b!r}, {c!r}) has a factor outside 2**-450 to 2**450, where "
            "the fallback for math.fma (Python 3.13) is not proven correctly rounded"
        )
    return math.fsum((p, e, c))


# math.fma where the interpreter has it (Python 3.13 on); the proven fallback elsewhere. A0.45
fma = getattr(math, "fma", _fma_fallback)
