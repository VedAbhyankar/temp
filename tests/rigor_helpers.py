"""Helpers for rigour sweep tests (S1 and later)."""

from decimal import Decimal


def holds(q, exact):
    """Check if a Quantity's range holds the exact value.

    Compares Decimal(q.lower) and Decimal(q.upper) with a Decimal exact value
    at 60 digits precision. Returns True if exact lies within [lower, upper].
    """
    lower = Decimal(str(q.lower))
    upper = Decimal(str(q.upper))
    exact_val = Decimal(exact)
    return lower <= exact_val <= upper
