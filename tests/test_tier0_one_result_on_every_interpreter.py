"""Tier 0: one result, bit for bit, on CPython 3.13 and on PyPy 3.11.

Python's sum() of ten 0.1s is 1.0 on CPython 3.13, which compensates the rounding of each
addition, and 0.9999999999999999 on PyPy 3.11, which adds plainly; the spinning baton's
sideways velocity, a rounding residue near 5e-14 m/s, parts by one unit in its last place
from step 750 on. compensated_sum is CPython 3.13's sum on both (A0.48). math.fma, a * b + c
rounded once, exists from Python 3.13 alone; fma is math.fma there and a proven fallback
elsewhere, which refuses the inputs it is not proven for (A0.49).

The sums are compared with the builtin on CPython, where it is the reference, over random
and adversarial inputs, through float.hex; a digest of every result, recorded from CPython,
checks the same inputs on any interpreter. The fused products are compared with an exact
rounding of the exact dyadic value a * b + c, done in integers, on any interpreter, and with
math.fma where it exists.
"""

import hashlib
import math
import random
import sys

import pytest

from engine.tier0_kinematics_scalar import portable
from engine.tier0_kinematics_scalar.portable import _fma_fallback, _neumaier_sum, fma

CPYTHON_SUM_IS_NEUMAIERS = sys.implementation.name == "cpython" and sys.version_info >= (3, 12)
needs_cpython_sum = pytest.mark.skipif(
    not CPYTHON_SUM_IS_NEUMAIERS, reason="the reference, CPython 3.12's compensated sum, is absent"
)

TINY = 5e-324  # 2**-1074, the smallest subnormal
SPECIAL = [math.inf, -math.inf, math.nan, 0.0, -0.0, TINY, -TINY, 2.0**-1022, 1.7976931348623157e308]
LONG_EDGES = [2**63 - 1, 2**63, -(2**63), -(2**63) - 1, 2**62, 2**64, 2**53 + 1, -(2**53) - 1]


def bits(x):
    """A result as its type and exact bits: float.hex keeps the sign of a zero and every digit."""
    if type(x) is float:
        return "float " + x.hex()
    return f"{type(x).__name__} {x!r}"


def outcome(function, items, start):
    """What function(items, start) gives, as bits, or the exception it raises."""
    try:
        return bits(function(items, start))
    except (TypeError, OverflowError, ValueError) as error:
        return f"raises {type(error).__name__}: {error}"


def random_float(rng):
    """A float from anywhere in the binary64 range: subnormals, huge, ordinary."""
    kind = rng.random()
    if kind < 0.05:
        return rng.choice(SPECIAL)
    if kind < 0.15:
        return rng.choice([-1, 1]) * TINY * rng.randrange(1, 2**20)  # subnormal
    if kind < 0.25:
        return rng.choice([-1.0, 1.0]) * math.ldexp(rng.random() + 0.5, rng.randrange(1000, 1024))
    return rng.choice([-1.0, 1.0]) * math.ldexp(rng.random() + 0.5, rng.randrange(-60, 60))


def sum_cases():
    """(items, start) pairs: random, cancelling, huge with tiny, subnormal, inf, nan, ints mixed."""
    rng = random.Random(20261007)
    cases = [([], 0), ([], 0.0), ([], -0.0), ([], 5), ([], 2**70), ([], [])]
    cases += [([0.1] * 10, 0), ([1.0, 1e100, 1.0, -1e100], 0), ([1e308, 1e308, -1e308], 0)]
    cases += [([-0.0], 0), ([-0.0], -0.0), ([0.0, -0.0], -0.0), ([math.inf, -math.inf], 0)]
    cases += [([math.inf, 1.0, 2.0**-60], 0), ([1, 2, 2**63, 0.5, 0.25], 0), ([True, 0.5], 0)]
    cases += [([1.5, 2**63, 0.1, 0.2], 0), ([0.1, 0.2], 2**64), ([0.1, 0.2], True)]
    cases += [([1e300, 1e300, 1e300] * 2, 0.0), ([1e308, 1e308], 0), ([0.1, 2**1100], 0)]
    for _ in range(20000):
        n = rng.randrange(0, 14)
        shape = rng.random()
        if shape < 0.3:  # floats of any size
            items = [random_float(rng) for _ in range(n)]
        elif shape < 0.5:  # cancellation: values and their near-negatives
            base = [rng.uniform(-1, 1) * 10.0 ** rng.randrange(-20, 20) for _ in range(n // 2 + 1)]
            items = base + [-x * (1 + rng.choice([0, 2.0**-52, -(2.0**-53)])) for x in base]
            items += [rng.uniform(-1, 1) * 10.0 ** rng.randrange(-40, -10)]
            rng.shuffle(items)
        elif shape < 0.65:  # huge with tiny
            items = [rng.choice([1e16, -1e16, 1e300, 2.0**53, 1.0]) for _ in range(n // 2)]
            items += [rng.choice([1.0, 0.5, 1e-16, 2.0**-60, TINY]) for _ in range(n - n // 2)]
            rng.shuffle(items)
        elif shape < 0.85:  # ints and bools among floats
            items = [
                rng.choice(
                    [rng.uniform(-1e3, 1e3), rng.randrange(-100, 100), rng.choice(LONG_EDGES),
                     rng.choice([True, False]), random_float(rng)]
                )
                for _ in range(n)
            ]
        else:  # ints alone, the counting sums
            items = [rng.choice([rng.randrange(-5, 6), rng.choice(LONG_EDGES)]) for _ in range(n)]
        start = rng.choice([0, 0, 0, 0.0, -0.0, 7, 2.5, 2**63, -(2**63), 2**63 - 1, 1e300, math.inf])
        cases.append((items, start))
    return cases


# sha256 of every case's outcome, one line each, recorded from CPython 3.13.16's builtin sum
SUM_DIGEST = "e2392ab3ef07196f01c8161f446302aa24e830cf1ecb7cd6a2cd99abb9238b4d"


@needs_cpython_sum
def test_summing_floats_gives_cpythons_builtin_sum_bit_for_bit():
    # Over 20000 random and adversarial cases, as a list and as a generator, the written-out
    # sum is the builtin's: the same type, the same bits, the same sign of zero, the same
    # NaN, and the same refusal.
    for items, start in sum_cases():
        wanted = outcome(sum, items, start)
        assert outcome(_neumaier_sum, items, start) == wanted, (items, start)
        assert outcome(_neumaier_sum, iter(items), start) == wanted, (items, start)


def test_the_same_sums_give_the_same_bits_on_this_interpreter():
    # The digest of every outcome is the one CPython's builtin gives (recorded above), so
    # PyPy's compensated_sum is checked against CPython's without CPython at hand.
    lines = "\n".join(outcome(portable.compensated_sum, i, s) for i, s in sum_cases())
    assert hashlib.sha256(lines.encode()).hexdigest() == SUM_DIGEST


def test_a_string_start_is_refused_as_the_builtin_refuses_it():
    for start in ("", b"", bytearray()):
        with pytest.raises(TypeError, match="can't sum"):
            _neumaier_sum([], start)
    assert _neumaier_sum([[1], [2]], []) == [1, 2]


def test_the_builtin_is_used_where_it_is_the_same_sum():
    # CPython from 3.12 sums floats with Neumaier's compensation in C, and its probes pass;
    # PyPy 3.11 adds plainly, and the sum written out in Python is used there (A0.48).
    assert (portable.compensated_sum is sum) == CPYTHON_SUM_IS_NEUMAIERS
    assert portable.compensated_sum([0.1] * 10) == 1.0


# --- fma ---------------------------------------------------------------------------------


def dyadic(x):
    """A finite float as (n, k) with x == n * 2**k exactly."""
    m, e = math.frexp(x)
    return int(m * 2**53), e - 53


def rounded(n, k):
    """n * 2**k rounded to the nearest binary64, ties to even; inf past the largest."""
    if n == 0:
        return 0.0
    m = abs(n)
    top = k + m.bit_length() - 1  # the exponent of the leading bit
    shift = m.bit_length() - 53 if top >= -1022 else -1074 - k  # bits to drop
    if shift > 0:
        q, r = divmod(m, 2**shift)
        half = 2 ** (shift - 1)
        if r > half or (r == half and q % 2 == 1):
            q += 1
        m, k = q, k + shift
    sign = -1.0 if n < 0 else 1.0
    if m.bit_length() + k > 1024:
        return sign * math.inf
    return sign * math.ldexp(m, k)


def exact_fma(a, b, c):
    """a * b + c rounded once, from integers: the reference on every interpreter."""
    (na, ka), (nb, kb), (nc, kc) = dyadic(a), dyadic(b), dyadic(c)
    k = min(ka + kb, kc)
    n = (na * nb) * 2 ** (ka + kb - k) + nc * 2 ** (kc - k)
    if n == 0:  # an exact zero: a sum of zeros keeps a shared sign, else +0 (IEEE 754, 6.3)
        product_negative = (math.copysign(1.0, a) < 0) != (math.copysign(1.0, b) < 0)
        if na * nb == 0 and product_negative and math.copysign(1.0, c) < 0:
            return -0.0
        return 0.0
    return rounded(n, k)


def covered_factor(rng):
    """A factor inside 2**-450 to 2**450, of either sign."""
    return rng.choice([-1.0, 1.0]) * math.ldexp(rng.random() + 0.5, rng.randrange(-448, 450))


def fma_cases():
    """(a, b, c) inside the fallback's range: random, ties a single rounding breaks, cancelling."""
    rng = random.Random(20261008)
    one_up = 1.0 + 2.0**-52
    cases = [(one_up, one_up, 2.0**-53), (one_up, one_up, -(2.0**-53)), (0.1, 10.0, -1.0)]
    cases += [(3.0, 1 / 3, -1.0), (2.0, 3.0, -6.0), (-0.0, 1.0, -0.0), (0.0, -1.0, 0.0)]
    cases += [(0.0, 5.0, -0.0), (-0.0, -2.0, -0.0), (0.0, 1e300, 1e-300), (2.0**449, 2.0**449, -1.7976931348623157e308)]
    cases += [(2.0**449, 1.5 * 2.0**449, 1.7976931348623157e308), (2.0**-449, 2.0**-449, -TINY)]
    for _ in range(20000):
        a, b = covered_factor(rng), covered_factor(rng)
        if rng.random() < 0.5:  # ordinary sizes, where the engine's products lie
            a, b = rng.uniform(-4, 4), rng.uniform(-4, 4) * 10.0 ** rng.randrange(-20, 20)
        p = a * b
        ulp = math.ulp(p)
        kind = rng.random()
        if kind < 0.3:  # p + c lands on a tie, which the product's error decides
            c = rng.choice([-1, 1]) * (rng.randrange(0, 4) + 0.5) * ulp
        elif kind < 0.5:  # cancellation: the answer is the product's error, or near it
            c = -p + rng.choice([0.0, ulp, -ulp, 2 * ulp, 0.5 * ulp])
        elif kind < 0.6:  # c far larger or far smaller
            c = rng.choice([-1.0, 1.0]) * math.ldexp(rng.random() + 0.5, rng.randrange(-1074, 1023))
        elif kind < 0.65:  # c subnormal or zero
            c = rng.choice([TINY * rng.randrange(1, 2**30), -TINY, 0.0, -0.0])
        else:
            c = rng.uniform(-1, 1) * abs(p) * 10.0 ** rng.randrange(-3, 4)
        if rng.random() < 0.02:
            a = rng.choice([0.0, -0.0])
        cases.append((a, b, c))
    return cases


def test_the_fallback_rounds_a_times_b_plus_c_once_on_every_interpreter():
    # 20000 products inside the covered range, a third of them built so that rounding the
    # product first would round the sum the other way: each result is the exact a * b + c
    # rounded once, sign of zero included.
    for a, b, c in fma_cases():
        assert _fma_fallback(a, b, c).hex() == exact_fma(a, b, c).hex(), (a, b, c)


@pytest.mark.skipif(not hasattr(math, "fma"), reason="math.fma needs Python 3.13")
def test_the_fallback_is_math_fma_bit_for_bit():
    for a, b, c in fma_cases():
        assert _fma_fallback(a, b, c).hex() == math.fma(a, b, c).hex(), (a, b, c)
    assert fma is math.fma


SPECIAL_FMA = [math.inf, -math.inf, math.nan, 0.0, -0.0, 1.0, -2.5, 1.7976931348623157e308, 2.0**500]
# What math.fma gives where an operand is infinite or NaN: 'nan', a float's hex, or an error.
SPECIAL_DIGEST = "cfa007ed927a5d2e8078bc10e36b384c5ad89b758a02b1b767df0e131eecd39f"


def special_outcome(function, a, b, c):
    try:
        x = function(a, b, c)
    except ValueError:
        return "ValueError"
    except ArithmeticError:
        return "ArithmeticError"
    return "nan" if math.isnan(x) else x.hex()


def test_infinities_and_nans_follow_ieee_as_math_fma_does():
    # Every triple of the special values that holds an infinity or a NaN: an invalid
    # operation (zero times infinity, infinity less infinity) raises ValueError, as math.fma
    # does, and a NaN in gives a NaN out.
    found = [
        special_outcome(_fma_fallback, a, b, c)
        for a in SPECIAL_FMA for b in SPECIAL_FMA for c in SPECIAL_FMA
        if not all(math.isfinite(x) for x in (a, b, c))
    ]  # fmt: skip
    if hasattr(math, "fma"):
        wanted = [
            special_outcome(math.fma, a, b, c)
            for a in SPECIAL_FMA for b in SPECIAL_FMA for c in SPECIAL_FMA
            if not all(math.isfinite(x) for x in (a, b, c))
        ]  # fmt: skip
        assert found == wanted
    assert hashlib.sha256(" ".join(found).encode()).hexdigest() == SPECIAL_DIGEST


def test_a_factor_outside_the_proven_range_is_refused():
    # Outside 2**-450 to 2**450 Dekker's split may overflow, or the product's error fall
    # below the normal range; the fallback refuses, naming A0.49, and returns no number.
    for a, b in ((2.0**450, 1.0), (1.0, 2.0**-450), (1e-310, 3.0), (1e300, 1e10)):
        with pytest.raises(ArithmeticError, match="A0.49"):
            _fma_fallback(a, b, 1.0)
