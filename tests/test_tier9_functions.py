"""Tests for Tier 9's proven elementary functions (exp and log).

Tier 9's exp and log have ranges proven to hold the exact value, with no
dependence on platform libm beyond correctly-rounded sqrt. S5 proves exp's
spread through the module's own exp, removing the call to math.expm1.
"""

from decimal import Decimal, localcontext

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier9_oscillation import functions
from tests.rigor_helpers import holds


def test_exp_spread_uses_no_libm(monkeypatch):
    """exp(Quantity(0.3, radius=0.2)) holds e^0.1 and e^0.5 using the module's exp.

    The test patches math.expm1 to raise, confirming that the spread computation
    calls exp(Quantity(r.radius)).upper and does not use libm.
    """
    monkeypatch.setattr("engine.tier9_oscillation.functions.math.expm1", _refused)
    result = functions.exp(Quantity(0.3, radius=0.2))
    with localcontext() as context:
        context.prec = 60
        e01, e05 = Decimal("0.1").exp(), Decimal("0.5").exp()
    assert holds(result, e01), f"{result!r} does not hold e^0.1 = {e01}"
    assert holds(result, e05), f"{result!r} does not hold e^0.5 = {e05}"


def _refused(x):
    raise RuntimeError("exp's spread must come from the module's own exp, not libm's expm1 (A9.5)")
