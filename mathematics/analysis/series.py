"""Sums over a whole-number index: the `sum` of the equation row (annex C.7).

`value(f, low, high)` is f(low) + f(low + 1) + ... + f(high). With `high` None it is the sum of the series from `low`
on, taken until it converges (A10.46). The terms are read in blocks of BLOCK; M_k is the sum of |f| over block k. Where
the terms' size falls geometrically from there on, M_(k+j) <= M_k r^j with r = M_k / M_(k-1) < 1, so the omitted tail
is at most M_k r / (1 - r), a geometric series. The sum stops when that bound is below rtol |S|, rtol the run's own
tolerance for its integrals (mathematics.kronrod.RTOL). The fall is inferred from the last two blocks and unproven: the
remainder is a labelled estimate. A series whose terms fall as a power of n does not reach the tolerance within LIMIT
terms and is refused, as is one whose terms do not fall.
"""

TIER = (10, "")  # the tier that introduced this module: the equation row's sums over a discrete index

import math

from mathematics.analysis import kronrod

BLOCK = 16
LIMIT = 1_000_000  # A10.46: the terms a sum may hold


class SeriesError(ValueError):
    """A sum whose limits are no whole numbers, or one that does not reach its tolerance."""


def _whole(x):
    n = round(x)
    if abs(x - n) > 1e-9 * max(1.0, abs(x)):
        raise SeriesError(f"a sum's limit is a whole number, not {x:.12g} (A10.46)")
    return n


def total(f, low, high=None, rtol=None):
    """(S, the remainder's estimate) of the sum of f(n) over n from low to high, or on to convergence (A10.46)."""
    rtol = kronrod.RTOL[0] if rtol is None else rtol
    first = _whole(low)
    last = None if high is None else _whole(high)
    try:
        if last is not None:
            if last - first + 1 > LIMIT:
                raise SeriesError(f"a sum of {last - first + 1} terms is past the {LIMIT} a sum may hold (A10.46)")
            return math.fsum(f(float(n)) for n in range(first, last + 1)), 0.0
        block_sums, before, n = [], None, first
        while n - first < LIMIT:
            block = [f(float(k)) for k in range(n, n + BLOCK)]
            n += BLOCK
            block_sums.append(math.fsum(block))
            size = math.fsum(abs(t) for t in block)
            if before is not None and (size < before or size == 0.0):
                r = size / before if before > 0.0 else 0.0
                tail = 0.0 if size == 0.0 else size * r / (1.0 - r)
                partial = math.fsum(block_sums)
                if tail <= rtol * abs(partial) and (size > 0.0 or before == 0.0):
                    return partial, tail
            before = size
    except (ZeroDivisionError, OverflowError) as error:
        raise SeriesError(f"a term of the sum from {first} leaves its domain ({error}) (A10.46)") from None
    raise SeriesError(f"the sum from {first} does not reach a relative remainder of {rtol:.0e} in {LIMIT} terms "
                      "(A10.46)")


def value(f, low, high=None):
    """The sum alone, at the present tolerance (the form an emitted expression calls)."""
    return total(f, low, high)[0]
