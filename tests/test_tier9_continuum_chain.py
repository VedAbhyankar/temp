"""Tier 9, re-opened: a chain of masses becomes a string, and the passage's error is carried (A9.29).

A free-free chain of N equal masses m at the midpoints of N cells of length a, joined by springs of
stiffness K, has the normal frequencies w_n = 2 sqrt(K/m) sin(k_n a / 2) with k_n = n pi / L, L = N a.
The string of the same length, mass per length mu = m/a and tension T = K a has w = c k_n with
c = sqrt(T/mu) = a sqrt(K/m). The relative gap 1 - sin(x)/x, x = k_n a / 2, is (k_n a)^2/24 to its
leading order, and its first omitted term is (k_n a)^4/1920 (A9.29).
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, Quantity
from engine.tier9_oscillation import chain
from engine.tier9_oscillation.assumptions import ASSUMPTIONS


def per_metre(value):
    """A wavenumber, a number of radians per metre."""
    return Quantity(value, DIMENSIONLESS) / Quantity(1.0, METRE)


def test_the_chains_gap_to_the_string_is_k_a_squared_over_24_to_its_next_order():
    for count in (4, 8, 16, 32):
        a = 1.0 / count  # the cell's length, L = N a = 1 m
        for n in (1, 2, 3):
            ka = n * math.pi / count  # k_n a, with k_n = n pi / L
            predicted, omitted = chain.string_error(per_metre(ka / a), Quantity(a, METRE))
            assert predicted.value == pytest.approx(ka * ka / 24.0, rel=1e-14)
            exact = 1.0 - math.sin(ka / 2.0) / (ka / 2.0)
            assert abs(exact - predicted.value) <= omitted.value * 1.000001
            assert omitted.value == pytest.approx(ka**4 / 1920.0, rel=1e-14)


def test_the_closed_form_frequency_ratio_is_the_string_s_times_one_minus_the_gap():
    count, n = 16, 2
    a, K, m = 1.0 / count, 3200.0, 1.0 / count
    k = n * math.pi
    ratio = math.sin(k * a / 2.0) / (k * a / 2.0)
    frequency = 2.0 * math.sqrt(K / m) * math.sin(k * a / 2.0)
    string = math.sqrt(K / m) * a * k  # c k with c = a sqrt(K/m)
    assert frequency / string == pytest.approx(ratio, rel=1e-14)


def test_a_wave_at_or_past_the_zone_edge_ka_equal_pi_is_refused_where_the_expansion_breaks():
    spacing = Quantity(0.1, METRE)
    with pytest.raises(ValueError, match="A9.29"):
        chain.string_error(per_metre(math.pi / 0.1), spacing)
    with pytest.raises(ValueError, match="A9.29"):
        chain.string_error(per_metre(4.0 / 0.1), spacing)


def test_the_assumption_is_registered_at_the_end_of_tier_9s_engine_registry():
    ids = [a.id for a in ASSUMPTIONS]
    assert ids[-1] == "A9.29"
    [law] = [a for a in ASSUMPTIONS if a.id == "A9.29"]
    assert f"{chain.__name__}.string_error" in law.enforced_by
