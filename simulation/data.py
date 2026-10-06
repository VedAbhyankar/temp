"""Measured data: what experiments and observations found, each figure with its source.

A measured figure keeps the standard uncertainty its source states. A theory's prediction,
a proven range, is compared with it in standard uncertainties, and the verdict is labelled
statistical: no measurement proves a range. Conventions: docs/DATA.md.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, decimal, require

SIGMAS = 3  # a measured range spans three standard uncertainties either side (A0.40)
DISCOVERY = 5  # beyond five, a theory disagrees with a measurement (A0.40)
# The normal distribution's upper quartile, 0.674489750196081743...: a probable error is this
# many standard deviations. The radius covers the float's own rounding.
QUARTILE = Quantity(0.6744897501960817, DIMENSIONLESS, radius=1e-16)
KINDS = ("standard", "probable")
VERDICTS = ("agrees", "in tension", "disagrees")


class Source:
    """Where figures come from: the full citation, and the table, page or file within it."""

    __slots__ = ("citation", "where", "url")

    def __init__(self, citation, where="", url=""):
        self.citation, self.where, self.url = citation, where, url

    def __repr__(self):
        return f"Source({self.citation!r}, {self.where!r})"


class Measurement:
    """A measured figure: its value and standard uncertainty `sigma` (quantities), its source."""

    __slots__ = ("label", "value", "sigma", "source", "note")

    def __init__(self, label, value, sigma, source, note=""):
        self.label, self.value, self.sigma = label, value, sigma
        self.source, self.note = source, note

    @property
    def range(self):
        """The value widened by SIGMAS standard uncertainties either side (A0.40)."""
        return self.value.widened_by(self.sigma * SIGMAS)

    def __repr__(self):
        return f"Measurement({self.label!r}, {self.value} +- {self.sigma.value:g})"


def measured(label, value, uncertainty, dimension, source, kind="standard", note=""):
    """A Measurement from the figures as the source prints them, as decimal texts.

    kind: "standard", the uncertainty is one standard deviation;
          "probable", a probable error, as older sources give: sigma = PE / 0.6745 (A0.40).
    """
    if kind not in KINDS:  # A0.40
        raise ValueError(f"an uncertainty is one of {KINDS}, not {kind!r} (A0.40)")
    spread = decimal(uncertainty, dimension)
    if spread.lower <= 0.0:  # A0.40: a measurement with no uncertainty is a definition
        raise ValueError(f"a measured figure has an uncertainty above zero, not {uncertainty}")
    sigma = spread if kind == "standard" else spread / QUARTILE
    return Measurement(label, decimal(value, dimension), sigma, source, note)


class Comparison:
    """A prediction set beside a measurement.

    separation: |prediction - measured| / sigma at the nominal values;
    least: the smallest separation the prediction's proven range allows;
    verdict: "agrees" (least <= SIGMAS), "disagrees" (least > DISCOVERY), else "in tension".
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
    """Measurements from one source, by label, with a key, a title and a note on provenance."""

    __slots__ = ("key", "title", "source", "measurements", "note")

    def __init__(self, key, title, source, measurements, note=""):
        self.key, self.title, self.source = key, title, source
        self.measurements = {m.label: m for m in measurements}
        self.note = note

    def __getitem__(self, label):
        return self.measurements[label]

    def __repr__(self):
        return f"Dataset({self.key!r}, {len(self.measurements)} measurements)"
