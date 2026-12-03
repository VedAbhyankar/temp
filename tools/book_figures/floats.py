"""Float arithmetic the figures share, written out so that every Python the book is built on gives
the same bits."""

import math


def neumaier_sum(values):
    """The sum of floats as Python's sum() forms it from 3.12 on, written out so that 3.11 gives the
    same bits: Neumaier's compensated sum (Neumaier 1974), each addition's rounding error e kept in
    c by the TwoSum of the larger magnitude first, and c added once at the end if it is nonzero and
    finite (CPython's builtin_sum_impl)."""
    total, c = 0.0, 0.0
    for x in values:
        t = total + x
        c += (total - t) + x if abs(total) >= abs(x) else (x - t) + total
        total = t
    return total + c if c and math.isfinite(c) else total
