"""The dataset records of the scene language, version 1 (language_spec.md S16, D13; build sprint B15c, section 12.2).

`dataset KEY "label"` names one measurement of one dataset of simulation/datasets. Its type is Record(D, k): D the
measurement's dimension, k its angle exponent (0 here: the engine's Dimension holds no angle, and a dataset states its
angle in radians by its own code). In `evidence` the record stays a DatasetRecord. In a slot that takes a quantity it
enters as its 3σ range (Measurement.range, A0.40, D13): a measurement printed with no uncertainty is refused there
(E713), and an upper limit is refused there (E714).

Each operation returns its value, or the error record of E1 (errors.Error) where the rule refuses it, as types.py does.
Standard library, simulation/datasets and mathematics/ only: no Scene is made here.
"""

from __future__ import annotations

from dataclasses import dataclass

from mathematics.quantity import Dimension
from physics.kinematics.records import Measurement, UpperLimit
from simulation import datasets
from simulation.language_next import errors

ANGLE_EXPONENT = 0  # k of Record(D, k): the Dimension holds no angle, so a dataset's measurement has k = 0 (S16)
NEAREST_KEYS = 3  # the help of E711 lists this many keys, the nearest first (the number is the author's choice)


@dataclass(frozen=True)
class RecordType:
    """Record(D, k): a measurement of a dataset, with its σ (S10)."""

    dimension: Dimension
    angle: int = ANGLE_EXPONENT


@dataclass(frozen=True)
class DatasetRecord:
    """The value of `dataset KEY "label"` in `evidence`: the key, the label and the measurement it names."""

    key: str
    label: str
    measurement: Measurement
    type: RecordType


def _edits(a: str, b: str) -> int:
    """The Levenshtein distance of two strings: the fewest insertions, deletions and substitutions turning one into
    the other (standard library only)."""
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, start=1):
        current = [i]
        for j, y in enumerate(b, start=1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (x != y)))
        previous = current
    return previous[-1]


def _nearest_keys(key: str) -> list[str]:
    """The keys of the catalogue nearest to KEY, by edits, ties in the catalogue's order, at most NEAREST_KEYS."""
    keys = [dataset.key for dataset in datasets.DATASETS]
    ranked = sorted(keys, key=lambda name: (_edits(key, name), keys.index(name)))
    return ranked[:NEAREST_KEYS]


def _error(code: str, span: errors.Span, message: str, help_text: str | None = None) -> errors.Error:
    return errors.Error(
        code=code,
        primary=span,
        message=message,
        help=errors.CODES[code]["help"] if help_text is None else help_text,
    )


def record(key: str, label: str, *, span: errors.Span):
    """`dataset KEY "label"` as a DatasetRecord, or the error: E711 (no dataset KEY), E712 (no measurement "label")."""
    by_key = {dataset.key: dataset for dataset in datasets.DATASETS}
    if key not in by_key:  # E711: the key names no dataset of simulation/datasets
        listed = ", ".join(_nearest_keys(key))
        return _error("E711", span, f"{key} is no dataset of simulation/datasets", f"the nearest keys: {listed}")
    dataset = by_key[key]
    if label not in dataset.measurements:  # E712: the dataset has no measurement of that label
        labels = ", ".join(f'"{name}"' for name in dataset.measurements)
        return _error("E712", span, f'the dataset {key} has no measurement "{label}"', f"its labels: {labels}")
    measurement = dataset.measurements[label]
    return DatasetRecord(key, label, measurement, RecordType(measurement.value.dimension))


def range_in_slot(key: str, label: str, *, span: errors.Span):
    """The record of `dataset KEY "label"` in a slot that takes a quantity: its 3σ range as a Quantity (A0.40, D13),
    or the error: E711, E712 as in record(); E714 for an upper limit; E713 for a measurement printed with no
    uncertainty. The upper limit is tested first: its sigma is None as well."""
    found = record(key, label, span=span)
    if isinstance(found, errors.Error):
        return found
    measurement = found.measurement
    if isinstance(measurement, UpperLimit):  # E714: a bound is no range
        return _error("E714", span, f'the measurement "{label}" is an upper limit')
    if measurement.sigma is None:  # E713: a figure with no σ has no range in a scene (A0.40)
        return _error("E713", span, f'the measurement "{label}" was printed with no uncertainty (A0.40)')
    return measurement.range

