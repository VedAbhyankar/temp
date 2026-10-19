"""Tier 16c's units: the doublet is held in SI, m^-1, and is 100 times its figure in cm^-1, read through the named conversion.

The review of 16c found the doublet held in cm^-1 under the dimension m^-1, a factor 100 that no dimension check sees.
This test fails if the factor is lost again."""

import pytest

from engine.tier0_kinematics_scalar.quantity import Dimension
from engine.tier16c_thomas import spin_orbit as so


def test_a_doublet_held_in_si_is_a_hundred_times_its_value_in_cm_inverse():
    q = so.doublet(thomas=True)
    assert q.dimension == Dimension(length=-1)
    assert q.value == pytest.approx(100.0 * so.doublet_cm(thomas=True), rel=1e-15)
    assert so.wavenumber_cm(q.value) == pytest.approx(so.doublet_cm(thomas=True), rel=1e-15)
    assert q.value == pytest.approx(36.503, abs=1e-3)  # 0.365030 cm^-1, the Thomas half's leading order


def test_the_record_converts_on_entry_to_si():
    assert so.wavenumber_si(0.3658881) == pytest.approx(36.58881, rel=1e-15)
    assert so.wavenumber_cm(36.58881) == pytest.approx(0.3658881, rel=1e-15)
