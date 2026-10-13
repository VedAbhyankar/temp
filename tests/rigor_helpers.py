"""Helpers for the rigour sweep's tests (S1 onward)."""

from decimal import Decimal


def holds(q, exact):
    """True when q's range [q.lower, q.upper] holds exact, a Decimal (or its text) to 60 digits.

    Decimal(float) is the float's binary value exactly, and a comparison of Decimals is exact,
    so no rounding enters the test.
    """
    exact = Decimal(exact)
    return Decimal(q.lower) <= exact <= Decimal(q.upper)
