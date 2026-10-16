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
    Dimension,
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


# The constants the engine reads, each with its source, as one record (owner's item 97 (1)).
# The edition the engine uses is CODATA 2022. Each measured value cites its own page of the NIST
# CODATA site, where its standard uncertainty is printed (Value?mu0, Value?me and so on); the
# pages name the edition as "2022 CODATA recommended values". The journal paper: the DOI resolves
# to APS, NIST hosts it as cuu/pdf/RevModPhys.97.025002.pdf, and arXiv 2409.03787 gives the
# authors in this order (all read 2026-10-15).
CODATA_2022_CITATION = (
    "P. J. Mohr, D. B. Newell, B. N. Taylor and E. Tiesinga, CODATA recommended values of the "
    "fundamental physical constants: 2022, Rev. Mod. Phys. 97, 025002 (2025), "
    "doi:10.1103/RevModPhys.97.025002"
)
CODATA_2022_SITE = "https://physics.nist.gov/cgi-bin/cuu/Value?"


def _codata_2022(key, where):
    return Source(CODATA_2022_CITATION, where, CODATA_2022_SITE + key)


# Defined by the SI of 2019, exact: each figure is its defining number, with no uncertainty.
CODATA_2022_DEFINED = {
    "elementary charge": decimal("1.602176634e-19", Dimension(current=1, time=1)),  # C = A s
    "Planck constant": decimal("6.62607015e-34", Dimension(mass=1, length=2, time=-1)),
    "speed of light": decimal("299792458", Dimension(length=1, time=-1)),
}
# Measured: the standard uncertainty each page prints, one standard deviation.
CODATA_2022 = {
    "magnetic constant": measured(
        "magnetic constant",
        "1.25663706127e-6",
        "2.0e-16",
        Dimension(mass=1, length=1, time=-2, current=-2),  # N/A^2
        _codata_2022("mu0", "Value?mu0: 1.256 637 061 27(20) x 10-6 N A-2"),
    ),
    "electron mass": measured(
        "electron mass",
        "9.1093837139e-31",
        "2.8e-40",
        Dimension(mass=1),
        _codata_2022("me", "Value?me: 9.109 383 7139(28) x 10-31 kg"),
    ),
    "proton mass": measured(
        "proton mass",
        "1.67262192595e-27",
        "5.2e-37",
        Dimension(mass=1),
        _codata_2022("mp", "Value?mp: 1.672 621 925 95(52) x 10-27 kg"),
    ),
    "dalton": measured(
        "dalton",
        "1.66053906892e-27",
        "5.2e-37",
        Dimension(mass=1),
        _codata_2022("ukg", "Value?ukg: 1.660 539 068 92(52) x 10-27 kg"),
    ),
    "alpha particle mass": measured(
        "alpha particle mass",
        "6.6446573450e-27",
        "2.1e-36",
        Dimension(mass=1),
        Source(
            CODATA_2022_CITATION,
            "allascii.txt, the 2022 table: 6.644 657 3450 e-27 kg",
            "https://physics.nist.gov/cuu/Constants/Table/allascii.txt",
        ),
    ),
    "gravitational constant": measured(
        "gravitational constant",
        "6.67430e-11",
        "1.5e-15",
        Dimension(length=3, time=-2, mass=-1),
        Source(
            CODATA_2022_CITATION,
            "allascii.txt, the 2022 table: 6.674 30 e-11 0.000 15 e-11 m^3 kg^-1 s^-2",
            "https://physics.nist.gov/cuu/Constants/Table/allascii.txt",
        ),
    ),
    "fine-structure constant": measured(
        "fine-structure constant",
        "7.2973525643e-3",
        "1.1e-12",
        DIMENSIONLESS,
        _codata_2022("alph", "Value?alph: 7.297 352 5643(11) x 10-3"),
    ),
}

# CODATA 2018 (Tiesinga, Mohr, Newell and Taylor, Rev. Mod. Phys. 93, 025010 (2021)), kept as
# a historical record for a figure that cites the edition it was taken from.
CODATA_2018_MU0 = measured(
    "magnetic constant (CODATA 2018)",
    "1.25663706212e-6",
    "1.9e-16",
    Dimension(mass=1, length=1, time=-2, current=-2),
    Source(
        "CODATA 2018, E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, "
        "Rev. Mod. Phys. 93, 025010 (2021)",
        "the 2018 values",
    ),
)


# IERS Conventions (2010), IERS Technical Note 36 (Petit and Luzum, eds.), chapter 1, Table 1.1:
# the numerical standards, each with its value, its standard uncertainty and its time scale. A
# geocentric figure is TCG-compatible, a heliocentric one TCB-compatible, and the astronomical unit
# TDB-compatible; the text after the table gives the TT-compatible geocentric GM, which is not
# recorded here until its digits are checked against L_G.
IERS_CITATION = (
    "IERS Conventions (2010), IERS Technical Note 36, Petit and Luzum (eds.), chapter 1"
)
IERS_SITE = "https://iers-conventions.obspm.fr/content/chapter1/icc1.pdf"


def _iers(where):
    return Source(IERS_CITATION, where, IERS_SITE)


_GM_DIM = Dimension(length=3, time=-2)  # a gravitational parameter G M, m^3/s^2
IERS_2010_TABLE_1_1 = {
    "GM of the Earth, TCG-compatible": measured(
        "GM of the Earth, TCG-compatible", "3.986004418e14", "8e5", _GM_DIM,
        _iers("Table 1.1: GM_Earth, TCG-compatible, ref. [7] Ries et al. (1992); Ries (2007) gives 4e5"),
    ),  # fmt: skip
    "GM of the Sun, TCB-compatible": measured(
        "GM of the Sun, TCB-compatible", "1.32712442099e20", "1e10", _GM_DIM,
        _iers("Table 1.1: GM_Sun, TCB-compatible, after Folkner et al. (2008)"),
    ),  # fmt: skip
    "J2 of the Earth, zero tide": measured(
        "J2 of the Earth, zero tide", "1.0826359e-3", "1e-10", DIMENSIONLESS,
        _iers("Table 1.1: J2 (zero tide)"),
    ),  # fmt: skip
    "equatorial radius of the Earth, zero tide": measured(
        "equatorial radius of the Earth, zero tide", "6378136.6", "0.1", Dimension(length=1),
        _iers("Table 1.1: a_E (zero tide)"),
    ),  # fmt: skip
    "Moon/Earth mass ratio": measured(
        "Moon/Earth mass ratio", "0.0123000371", "4e-10", DIMENSIONLESS,
        _iers("Table 1.1: mu, the Moon/Earth mass ratio"),
    ),  # fmt: skip
    "astronomical unit, TDB-compatible": measured(
        "astronomical unit, TDB-compatible", "1.49597870700e11", "3", Dimension(length=1),
        _iers("Table 1.1: au, TDB-compatible"),
    ),  # fmt: skip
}
# The two defining relations of Table 1.1 (exact by definition in the table): L_G relates TT and
# TCG, L_B relates TDB and TCB.
IERS_2010_DEFINED = {
    "L_G": decimal("6.969290134e-10", DIMENSIONLESS),
    "L_B": decimal("1.550519768e-8", DIMENSIONLESS),
}

# DE440's heliocentric GM, TDB-compatible: the JPL astro_par page's "heliocentric gravitational
# constant" prints no uncertainty, so the figure is stated, with no sigma (A0.40). A heliocentric
# scene's GM is this one (Tier 5's SUN_GM), where the TCB-compatible IERS figure above is a
# different time scale.
DE440_SUN_GM = stated(
    "GM of the Sun, TDB-compatible (DE440)",
    "1.32712440041279419e20",
    Dimension(length=3, time=-2),
    Source(
        "JPL planetary ephemeris DE440, Park et al. (2021), as the astro_par page prints it",
        "the constants table: heliocentric gravitational constant",
        "https://ssd.jpl.nasa.gov/astro_par.html",
    ),
    "the page prints no uncertainty",
)


def tt_compatible(gm_tcg):
    """A TCG-compatible geocentric GM as its TT-compatible figure, GM_TT = GM_TCG (1 - L_G), with L_G
    from IERS Table 1.1 (IERS 2010, chapter 1). The value and its sigma are both scaled in Quantity
    arithmetic, so each carries its own rounding; a geocentric scene uses this figure."""
    scale = Quantity(1.0, DIMENSIONLESS) - IERS_2010_DEFINED["L_G"]
    return Measurement(
        "GM of the Earth, TT-compatible",
        gm_tcg.value * scale,
        gm_tcg.sigma * scale,
        gm_tcg.source,
        "computed from the TCG figure: GM_TT = GM_TCG (1 - L_G)",
        gm_tcg.basis,
    )


# GRS80's defining parameters: IERS Conventions (2010), chapter 1, Table 1.2, which cites Moritz (2000),
# J. Geod. 74(1), 128 to 162. They are defining, conventional values (the chapter: "not to be mistaken for
# best estimates"), so each is exact as printed, with no uncertainty. The flattening is given as 1/f.
GRS80_CITATION = (
    "IERS Conventions (2010), IERS Technical Note 36, chapter 1, Table 1.2, after Moritz (2000), "
    "J. Geod. 74(1), 128-162"
)
GRS80_SOURCE = Source(
    GRS80_CITATION, "Table 1.2: parameters of the Geodetic Reference System GRS80", IERS_SITE
)
GRS80 = {
    "equatorial radius": stated("equatorial radius", "6378137", Dimension(length=1), GRS80_SOURCE, "defining"),
    "inverse flattening": stated("inverse flattening", "298.257222101", DIMENSIONLESS, GRS80_SOURCE, "defining"),
    "geocentric GM": stated("geocentric GM", "3.986005e14", Dimension(length=3, time=-2), GRS80_SOURCE, "with atmosphere"),
    "J2": stated("J2", "1.08263e-3", DIMENSIONLESS, GRS80_SOURCE, "defining"),
    "angular velocity": stated("angular velocity", "7.292115e-5", Dimension(time=-1), GRS80_SOURCE, "rad/s"),
}

# Mercury's heliocentric GM, TDB-compatible, DE440 (JPL astro_par page: 22031.868551 km^3/s^2, which
# prints no uncertainty; the stated figure carries none, A0.40).
DE440_MERCURY_GM = stated(
    "GM of Mercury, TDB-compatible (DE440)",
    "2.2031868551e13",
    Dimension(length=3, time=-2),
    Source(
        "JPL planetary ephemeris DE440, Park et al. (2021), as the astro_par page prints it",
        "the planetary masses table: Mercury",
        "https://ssd.jpl.nasa.gov/astro_par.html",
    ),
    "the page prints no uncertainty",
)


# The planetary GMs of JPL's DE440 (Park et al., 2021), as the astro_par page prints them in km^3/s^2 and
# here in m^3/s^2 (x 1e9). The page prints no uncertainty for them, so each is stated with no sigma (A0.40).
# A system's GM (Mars, Jupiter, Saturn, Uranus, Neptune, Pluto) includes its satellites.
DE440_CITATION = "JPL planetary ephemeris DE440, Park et al. (2021), as the astro_par page prints it"
DE440_SITE = "https://ssd.jpl.nasa.gov/astro_par.html"


def _de440(label, value, where):
    return stated(
        label,
        value,
        Dimension(length=3, time=-2),
        Source(DE440_CITATION, where, DE440_SITE),
        "the page prints no uncertainty",
    )


DE440_GM = {
    "Venus": _de440("GM of Venus (DE440)", "3.24858592e14", "the planetary masses table: Venus, 324858.592000 km^3/s^2"),
    "Mars": _de440("GM of the Mars system (DE440)", "4.2828375816e13", "the planetary masses table: Mars system, 42828.375816 km^3/s^2"),
    "Jupiter": _de440("GM of the Jupiter system (DE440)", "1.267127641e17", "the planetary masses table: Jupiter system, 126712764.100000 km^3/s^2"),
    "Saturn": _de440("GM of the Saturn system (DE440)", "3.79405848418e16", "the planetary masses table: Saturn system, 37940584.841800 km^3/s^2"),
    "Uranus": _de440("GM of the Uranus system (DE440)", "5.7945564e15", "the planetary masses table: Uranus system, 5794556.400000 km^3/s^2"),
    "Neptune": _de440("GM of the Neptune system (DE440)", "6.83652710058e15", "the planetary masses table: Neptune system, 6836527.100580 km^3/s^2"),
    "Pluto": _de440("GM of the Pluto system (DE440)", "9.755e11", "the planetary masses table: Pluto system, 975.500000 km^3/s^2"),
}


# The Galilean satellites' G M, JUP365 (R. A. Jacobson, 2021, as JPL's satellite physical parameters page
# prints it, in km^3/s^2; here in m^3/s^2 by x 1e9), with the sigma the page gives.
JUP365_CITATION = "JPL satellite physical parameters, JUP365 (R. A. Jacobson, 2021, personal communication)"
JUP365_SITE = "https://ssd.jpl.nasa.gov/sats/phys_par/"


def _jup365(name, value, sigma):
    return measured(
        f"GM of {name} (JUP365)",
        value,
        sigma,
        Dimension(length=3, time=-2),
        Source(JUP365_CITATION, f"the table: {name}, the GM and its sigma", JUP365_SITE),
    )


JUP365_GALILEAN_GM = {
    "Io": _jup365("Io", "5.95991547e12", "1.35e6"),
    "Europa": _jup365("Europa", "3.2027121e12", "1.81e6"),
    "Ganymede": _jup365("Ganymede", "9.88783275e12", "2.47e6"),
    "Callisto": _jup365("Callisto", "7.1792834e12", "3.24e6"),
}
