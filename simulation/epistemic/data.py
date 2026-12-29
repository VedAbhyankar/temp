"""Measured data: what experiments and observations found, each figure with its source.

A measured figure keeps the standard uncertainty its source states. A theory's prediction,
a proven range, is compared with it in standard uncertainties, and the verdict is labelled
statistical: no measurement proves a range. Conventions: docs/guides/data.md.
"""

import math

from mathematics.core.quantity import Quantity, decimal, require, sqrt
from physics.kinematics.records import (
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
MODEL_BASES = ("first omitted term", "sourced estimate", "fit residual")  # A0.40, DATA.md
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


class ModelError:
    """A truncated theory's own error, a labelled standard uncertainty in the prediction's dimension.

    size: a quantity at or above zero, in the prediction's dimension;
    basis: "first omitted term" (the size of the next term, where it is computed),
    "sourced estimate" (an estimate of its size taken from a cited source, the residual being
    judged excluded as a source) or "fit residual" (a fitted model's residual standard
    deviation); source: where the size comes from, in words (A0.40, docs/guides/data.md,
    "A model's own error")."""

    __slots__ = ("size", "basis", "source")

    def __init__(self, size, basis, source):
        if not isinstance(size, Quantity):
            raise TypeError(f"a model error is a quantity, not {size!r}")
        if basis not in MODEL_BASES:  # A0.40: the basis is one of the three, so it is labelled
            raise ValueError(f"a model error's basis is one of {MODEL_BASES}, not {basis!r} (A0.40)")
        if size.lower < 0.0:  # A0.40: a standard uncertainty is not below zero
            raise ValueError(f"a model error is at or above zero, not {size!r} (A0.40)")
        if not source:  # A0.40: no figure without its source
            raise ValueError("a model error names its source (A0.40)")
        self.size, self.basis, self.source = size, basis, source

    def __repr__(self):
        return f"ModelError({self.size}, {self.basis!r})"


class Comparison:
    """A prediction set beside a measurement.

    separation: |prediction - measured| / sigma at the nominal values;
    least: the smallest separation the prediction's proven range allows;
    verdict: "agrees" (least <= SIGMAS), "disagrees" (least > DISCOVERY), else "in tension";
    "undecided" with no sigma (separation and least None). Beside an upper limit, separation
    and least are |prediction| over the limit, and the verdict "allowed" (least <= 1) or
    "excluded".
    sigma: the measurement's standard uncertainty; model_error: the ModelError given, or None;
    combined: sqrt(sigma^2 + m^2), the uncertainty the separation is read in (None without a
    model error, or without a sigma).
    """

    __slots__ = (
        "theory", "prediction", "measurement", "separation", "least", "verdict",
        "sigma", "model_error", "combined",
    )  # fmt: skip

    def __init__(
        self, theory, prediction, measurement, separation, least, verdict,
        sigma=None, model_error=None, combined=None,
    ):  # fmt: skip
        self.theory, self.prediction, self.measurement = theory, prediction, measurement
        self.separation, self.least, self.verdict = separation, least, verdict
        self.sigma, self.model_error, self.combined = sigma, model_error, combined

    def __repr__(self):
        return f"Comparison({self.theory!r}, {self.measurement.label!r}: {self.verdict})"


def compare(theory, prediction, measurement, model_error=None):
    """How far a theory's prediction lies from a measurement, in its standard uncertainties.

    The verdict is statistical (A0.40): agreement within SIGMAS, disagreement beyond DISCOVERY.

    model_error: a ModelError of a truncated theory. Its size m and the measured sigma are
    standard uncertainties of independent errors, so the separation is read in
    sigma_c = sqrt(sigma^2 + m^2) (JCGM 100:2008, section 5.1.2). A measured bound has no sigma:
    the model error then widens the prediction's range by m, one standard uncertainty.
    """
    require(prediction, measurement.value.dimension, "a prediction")
    if model_error is not None:
        require(model_error.size, measurement.value.dimension, "a model error")
    if isinstance(measurement, UpperLimit):  # A0.40: some value allowed lies below the bound
        if model_error is not None:  # A0.40: the model's error widens what the prediction allows
            prediction = prediction.widened_by(model_error.size)
        share = abs(prediction) / measurement.value
        least = max(share.lower, 0.0)
        verdict = "allowed" if least <= 1.0 else "excluded"
        return Comparison(theory, prediction, measurement, share.value, least, verdict)
    if measurement.sigma is None:  # A0.40: a figure with no known uncertainty decides nothing
        return Comparison(theory, prediction, measurement, None, None, "undecided",
                          None, model_error)  # fmt: skip
    sigma = measurement.sigma
    combined = None
    if model_error is not None:  # A0.40: independent errors add in quadrature
        combined = sqrt(sigma * sigma + model_error.size * model_error.size)
        sigma = combined
    # data.md: the least separation is the one the prediction's range allows. A value range that is a
    # least count (HUYGENS_FALL's) is sigma's own figure, and counting it too would count one error
    # twice, so such a value enters at its nominal figure. A decimal's own enclosure, the few ulps of
    # binary64 that hold the printed figure, is no uncertainty and stays: "0.70" is not a binary64
    # number, and a separation of exactly 3 sigma in the decimals stays at 3 (LEONARDOS_QUARTER).
    value = measurement.value
    representation = 4.0 * math.ulp(abs(value.value)) if value.value else 0.0
    if (value.upper - value.lower) / 2.0 > representation:
        value = Quantity(value.value, value.dimension)
    ratio = abs(prediction - value) / sigma
    least = max(ratio.lower, 0.0)
    if least <= SIGMAS:  # A0.40: some value the prediction allows lies within SIGMAS sigma
        verdict = "agrees"
    elif least > DISCOVERY:  # A0.40: every value it allows lies beyond DISCOVERY sigma
        verdict = "disagrees"
    else:
        verdict = "in tension"
    return Comparison(theory, prediction, measurement, ratio.value, least, verdict,
                      measurement.sigma, model_error, combined)  # fmt: skip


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
