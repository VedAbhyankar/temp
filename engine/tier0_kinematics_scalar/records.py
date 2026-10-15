"""Records of measured figures: each with its source, its value and its standard uncertainty.

A measured figure keeps the standard uncertainty its source states. A proven range is
built from it with SIGMAS standard uncertainties either side (A0.40). The constructors
here take a figure as its source prints it, as decimal text, and read the uncertainty's
kind; the comparisons with a theory and the data sets stay in simulation/data.py, which
re-exports every name below so that existing imports keep working. Conventions:
docs/DATA.md.

This module is Tier 0's (re-opening 20 in docs/tier_notes/tier0.md): a record needs only the
arithmetic of `quantity`, and the engine's constants (CODATA) read from it.
"""

from engine.tier0_kinematics_scalar.quantity import (  # noqa: F401  (quoted is re-exported)
    DIMENSIONLESS,
    Quantity,
    decimal,
    quoted,
)

SIGMAS = 3  # a measured range spans three standard uncertainties either side (A0.40)
# The normal distribution's upper quartile, 0.674489750196081743...: a probable error is this
# many standard deviations. The radius covers the float's own rounding.
QUARTILE = Quantity(0.6744897501960817, DIMENSIONLESS, radius=1e-16)
KINDS = ("standard", "probable", "maximum")
# sqrt(3): a stated maximum a, read as a rectangular distribution, has sigma = a / sqrt(3)
# (JCGM 100:2008, section 4.3.7). The radius covers the float's own rounding.
ROOT_THREE = Quantity(1.7320508075688772, DIMENSIONLESS, radius=2.3e-16)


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
