"""What was measured of light in matter: the data Tier 11d's presets set beside Snell's,
Fresnel's and Young's predictions (the register D11d.1 to D11d.11 of docs/plans/tier11d.md).

Each figure is copied as its source prints it. Ptolemy's table is printed without an
uncertainty; its sigma is estimated from its scatter about Snell's law with water's index
fitted to it, labelled so, and the residuals' pattern is the finding. A figure whose source
could not be read stays labelled in its note, and is listed in docs/sources/TO_READ.md.
Conventions: docs/DATA.md.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, Quantity, decimal
from engine.tier11d_optics import functions
from engine.tier11d_optics.indices import Dispersion, sellmeier
from simulation.data import Dataset, Source, scatter_estimated, stated

PTOLEMY = Source(
    "Ptolemy, Optics, Book V (2nd century), in the translation of A. M. Smith, 'Ptolemy's "
    "theory of visual perception: an English translation of the Optics', Transactions of the "
    "American Philosophical Society 86(2) (1996)",
    where="Book V, the table of refraction from air into water (the eight pairs from search "
    "summaries; the page to read)",
    url="https://doi.org/10.2307/3231951",
)
NEWTON_OPTICKS = Source(
    "I. Newton, Opticks: or, a Treatise of the Reflexions, Refractions, Inflexions and Colours "
    "of Light (London, 1704)",
    where="Book II, Part I, Observation 6: the air's thickness at the brightest parts of the "
    "first six rings (from search summaries of the text)",
    url="https://www.gutenberg.org/ebooks/33504",
)
YOUNG_1802 = Source(
    "T. Young, 'On the theory of light and colours', the Bakerian Lecture read 12 November "
    "1801, Philosophical Transactions of the Royal Society 92, 12-48 (1802)",
    where="the table of the lengths of undulations in air, in parts of an inch (from search "
    "summaries; the violet entries to read)",
    url="https://doi.org/10.1098/rstl.1802.0004",
)
ARAGO = Source(
    "A. Fresnel, 'Memoire sur la diffraction de la lumiere', and F. Arago's report on the prize "
    "of the Academie des Sciences for 1818 (awarded 1819)",
    where="Arago's observation of a bright spot in the shadow of a disc 2 mm across fixed to "
    "glass with wax (from search summaries; the report's printing to read)",
    url="https://gallica.bnf.fr/",
)
DESCARTES = Source(
    "R. Descartes, Les Meteores, appended to the Discours de la methode (Leiden, 1637)",
    where="Discourse 8, the greatest radius of the primary rainbow (from search summaries)",
    url="https://gallica.bnf.fr/",
)
SCHOTT_N_BK7 = Source(
    "SCHOTT AG, optical glass data sheet N-BK7 (517642.251)",
    where="n_d, n_e and nu_d from a search summary of the data sheet; the Sellmeier "
    "coefficients B1 to C3 from memory, confirmed by reproducing all three printed figures "
    "to their last digit (the sheet itself to read)",
    url="https://refractiveindex.info/?shelf=glass&book=BK7&page=SCHOTT",
)
WATER_PLACEHOLDER = Source(
    "the refractive index of water at 589 nm and 20 °C as commonly tabulated, standing for "
    "IAPWS, 'Release on the refractive index of ordinary water substance as a function of "
    "wavelength, temperature and pressure' (1997)",
    where="unverified, from memory: a labelled placeholder until the IAPWS formulation is read",
    url="https://www.iapws.org/release.html",
)

# D11d.1: Ptolemy's eight pairs, incidence and refraction in degrees, as printed.
PTOLEMY_INCIDENCE = ("10", "20", "30", "40", "50", "60", "70", "80")
PTOLEMY_REFRACTION = ("8", "15.5", "22.5", "29", "35", "40.5", "45.5", "50")
# D11d.2: the air's thickness at the brightest parts of the first six rings, inch / 178 000.
NEWTON_RING_ODD_PARTS = (1, 3, 5, 7, 9, 11)
NEWTON_RING_UNIT_INCH = "178000"  # the denominator, as printed
INCH = decimal("0.0254", METRE)  # exact, by the international yard and pound agreement, 1959
# D11d.3: Young's lengths of an undulation in air, in inches.
YOUNG_UNDULATIONS = (("extreme red", "0.0000266"), ("red", "0.0000256"), ("yellow", "0.0000227"))
# D11d.6: N-BK7, SCHOTT's Sellmeier coefficients (C in square micrometres) and its range.
N_BK7_STRENGTHS = ("1.03961212", "0.231792344", "1.01046945")
N_BK7_RESONANCES_UM2 = ("0.00600069867", "0.0200179144", "103.560653")
N_BK7_RANGE_UM = ("0.3", "2.5")


def snell_refraction(incidence_degrees, n):
    """Snell's refraction angle in degrees from air into a medium of index n."""
    angle = functions.PI * incidence_degrees / 180.0
    return functions.degrees(functions.asin(functions.sin(angle) / n))


def ptolemy_fitted_index():
    """Water's index fitted to Ptolemy's table: least squares of r = ln(table / Snell), the
    residuals DATA.md uses, by a search in steps of 1e-5 (a float, the fit's own figure)."""

    def misfit(n):
        total = 0.0
        for i, r in zip(PTOLEMY_INCIDENCE, PTOLEMY_REFRACTION):
            snell = math.degrees(math.asin(math.sin(math.radians(float(i))) / n))
            total += math.log(float(r) / snell) ** 2
        return total

    return min((misfit(1.2 + k * 1e-5), 1.2 + k * 1e-5) for k in range(20000))[1]


def _ptolemy():
    n = Quantity(ptolemy_fitted_index())
    predictions = [snell_refraction(Quantity(float(i)), n) for i in PTOLEMY_INCIDENCE]
    labels = [f"Ptolemy's refraction at {i} degrees" for i in PTOLEMY_INCIDENCE]
    return scatter_estimated(
        labels, PTOLEMY_REFRACTION, DIMENSIONLESS, "Snell's law, n fitted", predictions, 1,
        PTOLEMY, note="degrees; printed without an uncertainty; sigma from the scatter about "
        "Snell's law with n fitted to the table, so it cannot test Snell's law",
    )  # fmt: skip


def n_bk7():
    """N-BK7's index against the vacuum wavelength, by SCHOTT's Sellmeier formula (A11.62)."""
    strengths = [decimal(b, DIMENSIONLESS) for b in N_BK7_STRENGTHS]
    resonances = [decimal(c, METRE * METRE) * 1e-12 for c in N_BK7_RESONANCES_UM2]
    low, high = (decimal(x, METRE) * 1e-6 for x in N_BK7_RANGE_UM)
    return Dispersion("N-BK7", sellmeier(strengths, resonances), low, high)


OPTICS = Dataset(
    "OPTICS",
    "Light in matter: refraction, rings, undulations, the spot and the bow",
    PTOLEMY,
    _ptolemy()
    + [
        stated(
            f"Newton's ring {k}, air's thickness in inches",
            str(k),
            DIMENSIONLESS,
            NEWTON_OPTICKS,
            note=f"{k}/178000 of an inch: the numerator; no uncertainty",
        )
        for k in NEWTON_RING_ODD_PARTS
    ]
    + [
        stated(
            f"Young's undulation, {colour}",
            value,
            DIMENSIONLESS,
            YOUNG_1802,
            note="inches; Young drew it from Newton's rings",
        )
        for colour, value in YOUNG_UNDULATIONS
    ]
    + [
        stated("Arago's disc diameter", "0.002", METRE, ARAGO,
               note="a bright spot seen at the centre of its shadow: an observation"),
        stated("Descartes's primary bow radius", "2507", DIMENSIONLESS, DESCARTES,
               note="minutes of arc: 41°47' as printed, 41 x 60 + 47; a computation from his index"),
        stated("N-BK7 n_d", "1.51680", DIMENSIONLESS, SCHOTT_N_BK7, note="at 587.6 nm"),
        stated("N-BK7 n_e", "1.51872", DIMENSIONLESS, SCHOTT_N_BK7, note="at 546.1 nm"),
        stated("N-BK7 nu_d", "64.17", DIMENSIONLESS, SCHOTT_N_BK7, note="the Abbe number"),
        stated("water n at 589 nm, 20 °C", "1.3330", DIMENSIONLESS, WATER_PLACEHOLDER,
               note="a labelled placeholder: unverified"),
    ],  # fmt: skip
    note="Ptolemy's sigma is estimated from scatter; the rest are statements without an "
    "uncertainty, which every comparison leaves undecided. Several citations are from search "
    "summaries or memory, each said in its source's 'where'.",
)
