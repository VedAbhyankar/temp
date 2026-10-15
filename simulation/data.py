"""Measured data: what experiments and observations found, each figure with its source.

A measured figure keeps the standard uncertainty its source states. A theory's prediction,
a proven range, is compared with it in standard uncertainties, and the verdict is labelled
statistical: no measurement proves a range. Conventions: docs/DATA.md.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    Quantity,
    decimal,
    require,
    sqrt,
)

SIGMAS = 3  # a measured range spans three standard uncertainties either side (A0.40)
DISCOVERY = 5  # beyond five, a theory disagrees with a measurement (A0.40)
# The normal distribution's upper quartile, 0.674489750196081743...: a probable error is this
# many standard deviations. The radius covers the float's own rounding.
QUARTILE = Quantity(0.6744897501960817, DIMENSIONLESS, radius=1e-16)
KINDS = ("standard", "probable", "maximum")
# sqrt(3): a stated maximum a, read as a rectangular distribution, has sigma = a / sqrt(3)
# (JCGM 100:2008, section 4.3.7). The radius covers the float's own rounding.
ROOT_THREE = Quantity(1.7320508075688772, DIMENSIONLESS, radius=2.3e-16)
VERDICTS = ("agrees", "in tension", "disagrees", "undecided")
MODEL_BASES = ("first omitted term", "sourced estimate", "fit residual")  # A0.40, DATA.md
LIMIT_VERDICTS = ("allowed", "excluded")  # a prediction beside an upper limit (A0.40)


class Source:
    """Where figures come from: the full citation, and the table, page or file within it."""

    __slots__ = ("citation", "where", "url")

    def __init__(self, citation, where="", url=""):
        self.citation, self.where, self.url = citation, where, url

    def __repr__(self):
        return f"Source({self.citation!r}, {self.where!r})"


class Measurement:
    """A measured figure: its value and standard uncertainty `sigma` (quantities), its source.

    basis: where sigma comes from: "stated" by the source, a "probable" error converted, or
    "scatter about <model>", estimated from a table's scatter (DATA.md). sigma is None for
    a figure printed without an uncertainty and with no scatter to estimate one from: a
    historical statement, which every comparison leaves undecided."""

    __slots__ = ("label", "value", "sigma", "source", "note", "basis")

    def __init__(self, label, value, sigma, source, note="", basis="stated"):
        self.label, self.value, self.sigma = label, value, sigma
        self.source, self.note, self.basis = source, note, basis

    @property
    def range(self):
        """The value widened by SIGMAS standard uncertainties either side (A0.40)."""
        if self.sigma is None:  # A0.40: no uncertainty known, so no measured range
            raise ValueError(f"{self.label} was printed without an uncertainty: it has no range")
        return self.value.widened_by(self.sigma * SIGMAS)

    def __repr__(self):
        return f"Measurement({self.label!r}, {self.value} +- {self.sigma.value:g})"


def measured(label, value, uncertainty, dimension, source, kind="standard", note=""):
    """A Measurement from the figures as the source prints them, as decimal texts.

    kind: "standard", the uncertainty is one standard deviation;
          "probable", a probable error, as older sources give: sigma = PE / 0.6745;
          "maximum", a bound the error stays within: sigma = a / sqrt(3) (A0.40).
    """
    if kind not in KINDS:  # A0.40
        raise ValueError(f"an uncertainty is one of {KINDS}, not {kind!r} (A0.40)")
    spread = decimal(uncertainty, dimension)
    if spread.lower <= 0.0:  # A0.40: a measurement with no uncertainty is a definition
        raise ValueError(f"a measured figure has an uncertainty above zero, not {uncertainty}")
    if kind == "standard":
        sigma = spread
    elif kind == "probable":
        sigma = spread / QUARTILE
    else:  # A0.40: a maximum a, the rectangular distribution's sigma = a / sqrt(3)
        sigma = spread / ROOT_THREE
    return Measurement(label, decimal(value, dimension), sigma, source, note, kind)


def stated(label, value, dimension, source, note=""):
    """A figure as its source prints it, with no uncertainty and none to be estimated: a
    historical statement. Set beside a prediction it gives no verdict (A0.40, DATA.md)."""
    return Measurement(label, decimal(value, dimension), None, source, note, "unknown")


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


class UpperLimit:
    """A measured bound: the size of a quantity lies below `value` at the source's
    `confidence` (a decimal text, or "" where the source states none). A prediction beside
    it is "allowed" or "excluded" (A0.40)."""

    __slots__ = ("label", "value", "confidence", "source", "note")
    sigma = None
    basis = "upper limit"

    def __init__(self, label, value, confidence, source, note=""):
        self.label, self.value, self.confidence = label, value, confidence
        self.source, self.note = source, note

    def __repr__(self):
        return f"UpperLimit({self.label!r}, below {self.value})"


def upper_limit(label, value, confidence, dimension, source, note=""):
    """An UpperLimit from the figures as the source prints them, as decimal texts (A0.40); a
    bound printed as a fraction, Maxwell's 1/21600, is given as the quantity worked from it."""
    bound = value if isinstance(value, Quantity) else decimal(value, dimension)
    if bound.lower <= 0.0:  # A0.40: a bound on a size is above zero
        raise ValueError(f"an upper limit on a size is above zero, not {value}")
    return UpperLimit(label, bound, confidence, source, note)


class ModelError:
    """A truncated theory's own error, a labelled standard uncertainty in the prediction's dimension.

    size: a quantity at or above zero, in the prediction's dimension;
    basis: "first omitted term" (the size of the next term, where it is computed),
    "sourced estimate" (an estimate of its size taken from a cited source, the residual being
    judged excluded as a source) or "fit residual" (a fitted model's residual standard
    deviation); source: where the size comes from, in words (A0.40, docs/DATA.md,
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
    ratio = abs(prediction - measurement.value) / sigma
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
