"""Measured data: what experiments and observations found, each figure with its source.

A measured figure keeps the standard uncertainty its source states. A theory's prediction,
a proven range, is compared with it in standard uncertainties, and the verdict is labelled
statistical: no measurement proves a range. Conventions: docs/DATA.md.
"""

import math

from engine.tier0_kinematics_scalar.quantity import Quantity, decimal, require
from engine.tier0_kinematics_scalar.records import (  # noqa: F401  (re-exported, as before)
    KINDS,
    QUARTILE,
    ROOT_THREE,
    SIGMAS,
    Measurement,
    Source,
    UpperLimit,
    measured,
    quoted,
    stated,
    upper_limit,
)

DISCOVERY = 5  # beyond five, a theory disagrees with a measurement (A0.40)
VERDICTS = ("agrees", "in tension", "disagrees", "undecided")
LIMIT_VERDICTS = ("allowed", "excluded")  # a prediction beside an upper limit (A0.40)


def scatter_estimated(labels, values, dimension, model, predictions, fitted, source, note=""):
    """Measurements from a table printed without uncertainties, each sigma estimated from
    the table's scatter about a model, labelled so (A0.40, DATA.md, rule 3).

        r_i = ln(value_i / prediction_i),  s = sqrt(sum r_i^2 / (n - p)),  sigma_i = s value_i

    values: decimal texts as printed, or quantities worked in code from figures printed in
    other units (Kepler's days and sixtieths of a day). predictions: the model's values at
    each reading, as quantities, with the `fitted` parameters p fitted to this table. Such a
    sigma measures how well the readings agree with the model, so it cannot test that model."""
    readings = [v if isinstance(v, Quantity) else decimal(v, dimension) for v in values]
    for reading in readings:
        require(reading, dimension, "a reading")
    if len(readings) <= fitted:  # A0.40: no degrees of freedom left, no scatter to read
        raise ValueError(f"{len(readings)} readings leave no scatter after {fitted} fitted")
    residuals = [math.log(r.value / p.value) for r, p in zip(readings, predictions)]
    share = math.sqrt(sum(r * r for r in residuals) / (len(readings) - fitted))
    basis = f"scatter about {model}"
    return [
        Measurement(label, reading, abs(reading) * share, source, note, basis)
        for label, reading in zip(labels, readings)
    ]


class Comparison:
    """A prediction set beside a measurement.

    separation: |prediction - measured| / sigma at the nominal values;
    least: the smallest separation the prediction's proven range allows;
    verdict: "agrees" (least <= SIGMAS), "disagrees" (least > DISCOVERY), else "in tension";
    "undecided" with no sigma (separation and least None). Beside an upper limit, separation
    and least are |prediction| over the limit, and the verdict "allowed" (least <= 1) or
    "excluded".
    """

    __slots__ = ("theory", "prediction", "measurement", "separation", "least", "verdict")

    def __init__(self, theory, prediction, measurement, separation, least, verdict):
        self.theory, self.prediction, self.measurement = theory, prediction, measurement
        self.separation, self.least, self.verdict = separation, least, verdict

    def __repr__(self):
        return f"Comparison({self.theory!r}, {self.measurement.label!r}: {self.verdict})"


def compare(theory, prediction, measurement):
    """How far a theory's prediction lies from a measurement, in its standard uncertainties.

    The verdict is statistical (A0.40): agreement within SIGMAS, disagreement beyond DISCOVERY.
    """
    require(prediction, measurement.value.dimension, "a prediction")
    if isinstance(measurement, UpperLimit):  # A0.40: some value allowed lies below the bound
        share = abs(prediction) / measurement.value
        least = max(share.lower, 0.0)
        verdict = "allowed" if least <= 1.0 else "excluded"
        return Comparison(theory, prediction, measurement, share.value, least, verdict)
    if measurement.sigma is None:  # A0.40: a figure with no known uncertainty decides nothing
        return Comparison(theory, prediction, measurement, None, None, "undecided")
    ratio = abs(prediction - measurement.value) / measurement.sigma
    least = max(ratio.lower, 0.0)
    if least <= SIGMAS:  # A0.40: some value the prediction allows lies within SIGMAS sigma
        verdict = "agrees"
    elif least > DISCOVERY:  # A0.40: every value it allows lies beyond DISCOVERY sigma
        verdict = "disagrees"
    else:
        verdict = "in tension"
    return Comparison(theory, prediction, measurement, ratio.value, least, verdict)


class Dataset:
    """Measurements from one source, by label, with a key, a title and a note on provenance;
    a measurement may be an UpperLimit, or a statement with no sigma."""

    __slots__ = ("key", "title", "source", "measurements", "note")

    def __init__(self, key, title, source, measurements, note=""):
        self.key, self.title, self.source = key, title, source
        self.measurements = {m.label: m for m in measurements}
        self.note = note

    def __getitem__(self, label):
        return self.measurements[label]

    def __repr__(self):
        return f"Dataset({self.key!r}, {len(self.measurements)} measurements)"
