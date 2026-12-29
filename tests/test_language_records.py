"""Build sprint B15c of docs/project/plans/language_spec.md (section 12.2): the records of D13. `dataset KEY "label"` is a
Record(D, k) (S16), and in a slot that takes a quantity it enters as its 3σ range (Measurement.range, A0.40). E711 to
E714 are read on real records of simulation/datasets; the golden case of E713 is read from tests/language/golden/.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from mathematics.core.quantity import Quantity
from physics.kinematics.records import UpperLimit
from simulation import datasets
from simulation.language.frontend import errors, records
from simulation.language.frontend.records import DatasetRecord, RecordType

GOLDEN = Path(__file__).parent / "language" / "golden"
SPAN = errors.Span("moon.scene", 4, 8, 59)

# Real records of simulation/datasets, found by kind (checked by the tests below).
STATED = ("BETHE_1947", "the prefactor of eq. (12)")  # a statement: no sigma
UPPER = ("INVERSE_SQUARE", "Cavendish's bound on |delta|")  # an upper limit
MEASURED = ("ALPHA_DECAY", "Po-210 half-life, s")  # a figure with its standard uncertainty


def _dataset(key):
    return next(d for d in datasets.DATASETS if d.key == key)


def test_a_record_is_the_dataset_key_label_and_type_of_the_measurement():
    found = records.record(*MEASURED, span=SPAN)
    assert isinstance(found, DatasetRecord)
    assert (found.key, found.label) == MEASURED
    assert found.measurement is _dataset(MEASURED[0])[MEASURED[1]]
    assert found.type == RecordType(found.measurement.value.dimension)


def test_a_record_of_a_statement_stays_a_record_in_evidence():
    found = records.record(*STATED, span=SPAN)
    assert isinstance(found, DatasetRecord)
    assert found.measurement.sigma is None


def test_a_record_of_an_upper_limit_stays_a_record_in_evidence():
    found = records.record(*UPPER, span=SPAN)
    assert isinstance(found, DatasetRecord)
    assert isinstance(found.measurement, UpperLimit)


def test_the_angle_exponent_of_a_record_is_zero():
    found = records.record(*MEASURED, span=SPAN)
    assert found.type.angle == 0 == records.ANGLE_EXPONENT


def test_a_record_of_a_measured_figure_enters_a_slot_as_its_three_sigma_range():
    measurement = _dataset(MEASURED[0])[MEASURED[1]]
    rng = records.range_in_slot(*MEASURED, span=SPAN)
    assert isinstance(rng, Quantity)
    assert rng.dimension == measurement.value.dimension
    sigma = measurement.sigma.value
    centre = measurement.value.value
    assert rng.value == centre
    # Measurement.range widens the value by 3 sigma either side, outward (A0.8): the ends hold the 3 sigma spread.
    assert rng.lower <= centre - 3 * sigma
    assert rng.upper >= centre + 3 * sigma
    assert rng.lower > centre - 3.001 * sigma
    assert rng.upper < centre + 3.001 * sigma


def test_the_range_in_a_slot_is_the_measurements_own_range():
    measurement = _dataset(MEASURED[0])[MEASURED[1]]
    rng, expected = records.range_in_slot(*MEASURED, span=SPAN), measurement.range
    # Quantities are never compared with == (A0.9): the three numbers of each are compared.
    assert (rng.value, rng.lower, rng.upper) == (expected.value, expected.lower, expected.upper)


def test_E711_names_a_key_that_is_no_dataset_with_the_nearest_keys():
    found = records.record("ALPHA_DECAi", "Po-210 half-life, s", span=SPAN)
    assert isinstance(found, errors.Error)
    assert found.code == "E711"
    assert found.primary == SPAN
    assert found.message == "ALPHA_DECAi is no dataset of simulation/datasets"
    assert found.help == "the nearest keys: ALPHA_DECAY, THIRD_LAW, ANTIMATTER"


def test_E711_lists_the_nearest_keys_first_by_edits():
    assert records._nearest_keys("BALMER_1885")[0] == "BALMER_1885"
    assert len(records._nearest_keys("NOT_A_DATASET")) == records.NEAREST_KEYS


def test_E711_is_given_in_a_slot_too():
    found = records.range_in_slot("NO_SUCH", "x", span=SPAN)
    assert isinstance(found, errors.Error) and found.code == "E711"


def test_E712_names_a_label_the_dataset_has_not_with_its_labels():
    found = records.record(MEASURED[0], "no such label", span=SPAN)
    assert isinstance(found, errors.Error)
    assert found.code == "E712"
    assert found.message == f'the dataset {MEASURED[0]} has no measurement "no such label"'
    assert found.help.startswith('its labels: "')
    assert f'"{MEASURED[1]}"' in found.help


def test_E713_refuses_a_statement_printed_with_no_uncertainty_as_a_range():
    found = records.range_in_slot(*STATED, span=SPAN)
    assert isinstance(found, errors.Error)
    assert found.code == "E713"
    assert found.primary == SPAN
    assert found.message == f'the measurement "{STATED[1]}" was printed with no uncertainty (A0.40)'
    assert found.help == "a measurement with its σ, or a stated range"


def test_E714_refuses_an_upper_limit_as_a_range_and_tests_it_before_the_missing_sigma():
    found = records.range_in_slot(*UPPER, span=SPAN)
    assert isinstance(found, errors.Error)
    assert found.code == "E714"
    assert found.message == f'the measurement "{UPPER[1]}" is an upper limit'
    assert found.help == "a measurement with its σ"


def test_E714_is_not_E713_for_an_upper_limit_though_its_sigma_is_none():
    assert _dataset(UPPER[0])[UPPER[1]].sigma is None
    assert records.range_in_slot(*UPPER, span=SPAN).code == "E714"


def test_the_golden_E713_message_begins_with_the_clause_the_records_give():
    text = (GOLDEN / "E713_measurement_no_sigma.out").read_text(encoding="utf-8")
    label = "the Moon's mass, Book III"  # the golden's own label; its dataset is not in the catalogue
    # The golden names its scene file E713_measurement_no_sigma.scene where the spec's example names moon.scene.
    assert text.startswith("E713_measurement_no_sigma.scene:3:8-59: error E713: ")
    assert f'the measurement "{label}" was printed with no uncertainty' in " ".join(text.split())


def test_the_golden_E713_dataset_is_not_in_the_catalogue_so_the_records_give_E711():
    found = records.range_in_slot("NEWTON_PRINCIPIA", "the Moon's mass, Book III", span=SPAN)
    assert isinstance(found, errors.Error) and found.code == "E711"


def test_the_golden_E713_span_is_the_dataset_expression_of_its_line():
    scene = (GOLDEN / "E713_measurement_no_sigma.scene").read_text(encoding="utf-8").splitlines()
    line = scene[2]
    assert line[7:59] == 'dataset NEWTON_PRINCIPIA "the Moon\'s mass, Book III"'


def test_the_golden_E713_case_with_a_real_statement_gives_the_same_code_and_span():
    found = records.range_in_slot(*STATED, span=SPAN)
    assert found.code == "E713" and found.primary.file == "moon.scene"
    assert (found.primary.line, found.primary.first, found.primary.last) == (4, 8, 59)


def test_each_code_of_the_records_is_in_the_table_of_section_4_4():
    for code in ("E711", "E712", "E713", "E714"):
        assert code in errors.CODES
        assert errors.CODES[code]["phase"] == "data"


def test_every_dataset_of_the_catalogue_gives_a_record_for_each_of_its_labels():
    count = 0
    for dataset in datasets.DATASETS:
        for label in dataset.measurements:
            found = records.record(dataset.key, label, span=SPAN)
            assert isinstance(found, DatasetRecord)
            count += 1
    assert count == sum(len(d.measurements) for d in datasets.DATASETS)


@pytest.mark.parametrize("pair", [STATED, UPPER, MEASURED])
def test_each_real_kind_is_found_in_the_catalogue(pair):
    assert pair[1] in _dataset(pair[0]).measurements
