"""Tests for Tier 9's proven elementary functions (exp and log).

Tier 9's exp and log have ranges proven to hold the exact value, with no
dependence on platform libm beyond correctly-rounded sqrt. S5 proves exp's
spread through the module's own exp, removing the call to math.expm1.
"""

from decimal import Decimal, getcontext
import pytest

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier9_oscillation import functions
from tests.rigor_helpers import holds


def test_exp_spread_uses_no_libm(monkeypatch):
    """exp(Quantity(0.3, radius=0.2)) holds e^0.1 and e^0.5 using the module's exp.

    The test patches math.expm1 to raise, confirming that the spread computation
    calls exp(Quantity(r.radius)).upper and does not use libm.
    """
    getcontext().prec = 60

    # Patch math.expm1 in the functions module to raise
    import math
    original_expm1 = math.expm1

    def raising_expm1(x):
        raise RuntimeError("math.expm1 should not be called; exp's spread must use exp(Quantity(r.radius)).upper")

    # Temporarily replace math.expm1 in the functions module's namespace
    monkeypatch.setattr("engine.tier9_oscillation.functions.math.expm1", raising_expm1)

    # Compute exp with a range
    result = functions.exp(Quantity(0.3, radius=0.2))

    # The range should be [e^0.1, e^0.5]
    e01 = Decimal("0.1").exp()
    e05 = Decimal("0.5").exp()

    assert holds(result, e01), f"Result {result} does not hold e^0.1 = {e01}"
    assert holds(result, e05), f"Result {result} does not hold e^0.5 = {e05}"
