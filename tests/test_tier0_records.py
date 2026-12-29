"""The records of measured figures live in Tier 0's engine; simulation/epistemic/data.py re-exports them.

Re-opening 20 of Tier 0 (docs/notes/tier_notes/tier0.md): the record constructors moved from
simulation/epistemic/data.py into physics/kinematics/records.py, and every name the
simulation layer imported before still imports.
"""

from mathematics.core import quantity
from physics.kinematics import records
from mathematics.core.quantity import METRE, Quantity
from simulation.epistemic import data


def test_simulation_data_re_exports_the_engine_records_by_identity():
    assert data.measured is records.measured
    assert data.stated is records.stated
    assert data.upper_limit is records.upper_limit
    assert data.Source is records.Source
    assert data.Measurement is records.Measurement
    assert data.UpperLimit is records.UpperLimit
    assert data.SIGMAS == records.SIGMAS == 3
    assert data.ROOT_THREE is records.ROOT_THREE
    assert records.quoted is quantity.quoted


def test_a_record_built_in_the_engine_carries_its_source_value_uncertainty_and_convention():
    source = records.Source("Test, A. (1900) Test Journal 1", "table 1", "https://example.org/t1")
    gauge = records.measured("gauge", "9.81", "0.02", METRE, source, note="a test figure")
    assert gauge.source is source and gauge.label == "gauge"
    assert gauge.value.value == 9.81 and gauge.sigma.value == 0.02
    assert gauge.basis == "standard" and gauge.note == "a test figure"
    low, high = gauge.range.lower, gauge.range.upper
    assert low <= 9.81 - 3 * 0.02 and high >= 9.81 + 3 * 0.02  # three standard uncertainties
    maximum = records.measured("bound", "10", "0.3", METRE, source, kind="maximum")
    assert abs(maximum.sigma.value - 0.3 / 3**0.5) < 1e-15  # A0.40: a / sqrt(3)
    assert maximum.basis == "maximum"


def test_a_record_built_in_the_engine_round_trips_through_the_simulation_readers():
    source = records.Source("Test, A. (1900) Test Journal 1", "table 1")
    gauge = records.measured("gauge", "9.81", "0.02", METRE, source)
    printed = records.stated("printed", "9.8", METRE, source)
    limit = records.upper_limit("limit", "0.5", "95 %", METRE, source)
    dataset = data.Dataset("test", "A test set", source, [gauge, printed, limit])
    assert dataset["gauge"] is gauge and dataset["gauge"].source is source
    agreeing = data.compare("theory", Quantity(9.80, METRE), dataset["gauge"])
    assert agreeing.measurement is gauge and agreeing.verdict == "agrees"
    assert data.compare("theory", Quantity(9.80, METRE), dataset["printed"]).verdict == "undecided"
    assert data.compare("theory", Quantity(0.2, METRE), dataset["limit"]).verdict == "allowed"
    assert data.compare("theory", Quantity(0.9, METRE), dataset["limit"]).verdict == "excluded"
