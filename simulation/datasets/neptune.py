"""The planet beyond Uranus as Le Verrier and Adams predicted it: their elements, masses and
epochs, and Le Verrier's own residuals. Each figure as its source prints it; read on 2026-10-07.

Le Verrier's elements are read in the Comptes rendus 23 (1846), in the Internet Archive's scan
of the volume (identifier comptesrendusheb23acad), pages 428 to 438, each figure checked on the
page image (leaves n441, n445 and n446) where the OCR text garbled it: the mass 1/9300, the
bounds on the mass 1/14500 and 1/4700, the eccentricities 1/8 and 1/5.

Adams's elements of October 1845 are read in Airy's 'Account of some circumstances historically
connected with the discovery of the planet exterior to Uranus', Memoirs of the Royal
Astronomical Society 16 (1847), p. 395, in the Internet Archive's scan of the volume
(memoirsroyalast01socigoog); his two hypotheses in his own memoir of 1846 (explanationobse00Adam),
pp. 18 and 25, checked on the page images. Challis's account is read in the Monthly Notices 7,
145-148 (paper-doi-10_1093_mnras_7_9_145).

None prints an uncertainty for a predicted element: each is a statement (A0.40). Le Verrier's
residuals of his theory are statements too; their scatter is used only as an estimate of the
observations' precision, labelled (docs/guides/data.md, rule 3).

Conventions: docs/guides/data.md.
"""

from mathematics.core.quantity import DIMENSIONLESS
from simulation.epistemic.data import Dataset, Source, stated

LE_VERRIER_AUGUST = Source(
    "U. J. Le Verrier, 'Sur la planete qui produit les anomalies observees dans le mouvement "
    "d'Uranus. Determination de sa masse, de son orbite et de sa position actuelle', Comptes "
    "rendus hebdomadaires des seances de l'Academie des sciences 23, 428-438 (31 August 1846)",
    "p. 432: the elements, longitudes from the equinox of 1 January 1847, distances in the "
    "Earth's mean distance, the Sun's mass unity; pp. 434-436: the bounds; p. 437: the residuals",
    "https://archive.org/details/comptesrendusheb23acad",
)
AIRY_1847 = Source(
    "G. B. Airy, 'Account of some circumstances historically connected with the discovery of "
    "the planet exterior to Uranus', Memoirs of the Royal Astronomical Society 16, 385-414 "
    "(1847), read to the Society on 13 November 1846",
    "p. 395: letter No. 11, the paper Adams left at Greenwich on one of the last days of "
    "October 1845; p. 398: Le Verrier's place of 1 June 1846, 'about 325 deg'",
    "https://archive.org/details/memoirsroyalast01socigoog",
)
ADAMS_1846 = Source(
    "J. C. Adams, 'An explanation of the observed irregularities in the motion of Uranus, on "
    "the hypothesis of disturbances caused by a more distant planet', Appendix to the Nautical "
    "Almanac for 1851 (London, 1846); reprinted in Memoirs of the RAS 16, 427-460 (1847)",
    "p. 18, art. 31: Hypothesis I, a/a' = 0.5; p. 25, art. 48: Hypothesis II, a/a' = 0.515; "
    "p. 30, art. 57: Uranus's mean distance 19.191",
    "https://archive.org/details/explanationobse00Adam",
)
CHALLIS_1846 = Source(
    "J. Challis, 'Account of observations at the Cambridge Observatory for detecting the planet "
    "exterior to Uranus', Monthly Notices of the RAS 7, 145-149 (1846)",
    "p. 148: the planet observed on 4 and 12 August 1846, found on comparison after Galle",
    "https://archive.org/details/paper-doi-10_1093_mnras_7_9_145",
)

ELEMENTS = {
    "Le Verrier": {
        "source": LE_VERRIER_AUGUST,
        "epoch": "1847 January 1",
        "a_au": "36.154",
        "period_years": "217.387",
        "e": "0.10761",
        "perihelion_deg": ("284", "45"),
        "mean_longitude_deg": ("318", "47"),
        "mass_over_sun": ("1", "9300"),
    },
    "Adams, October 1845": {
        "source": AIRY_1847,
        "epoch": "1845 October 1",
        "a_au": "38.4",
        "motion_deg_per_365_25_days": ("1", "30.9"),
        "e": "0.1610",
        "perihelion_deg": ("315", "55"),
        "mean_longitude_deg": ("323", "34"),
        "mass_over_sun": ("0.0001656", "1"),
    },
    "Adams, Hypothesis II (September 1846)": {
        "source": ADAMS_1846,
        "epoch": "1846 October 6",
        "a_over_uranus": "0.515",
        "e": "0.120615",
        "perihelion_deg": ("299", "11"),
        "mean_longitude_deg": ("323", "2"),
        "mass_over_sun": ("0.00015003", "1"),
    },
}
ADAMS_URANUS_A_AU = "19.191"  # Adams, art. 57, the mean distance he used for Uranus

# Le Verrier's p. 437: computed minus observed longitude of Uranus, arcseconds, for his theory
# with the new planet. The first ancient row is printed "1790": the text above it (p. 431)
# names Flamsteed's observation of 23 December 1690, and the year is read as 1690.
LE_VERRIER_MODERN = (
    ("1781-1782", "2.3"), ("1783-1784", "0.1"), ("1785-1788", "-1.2"), ("1789-1790", "-3.4"),
    ("1791-1792", "0.3"), ("1793-1794", "-0.5"), ("1795-1797", "-1.0"), ("1797-1801", "0.9"),
    ("1802-1804", "0.8"), ("1804-1806", "0.8"), ("1807-1808", "2.1"), ("1808-1810", "0.8"),
    ("1811-1813", "-0.5"), ("1813-1815", "-0.9"), ("1816-1817", "0.4"), ("1818-1820", "0.4"),
    ("1821-1823", "0.9"), ("1824-1827", "-5.4"), ("1828-1830", "-2.2"), ("1835", "-0.8"),
    ("1835-1836", "2.3"), ("1837-1838", "2.5"), ("1839-1840", "2.2"), ("1841-1842", "-0.2"),
    ("1842-1844", "-0.4"), ("1844-1845", "-0.3"),
)  # fmt: skip
LE_VERRIER_ANCIENT = (
    ("1690, Flamsteed, one observation", "-19.9"),
    ("1712 and 1715, Flamsteed, four", "5.5"),
    ("1750, Lemonnier, two", "-7.4"),
    ("1753 and 1756, Mayer and Bradley, two", "-4.0"),
    ("1764, Lemonnier, one", "4.9"),
    ("1768 and 1769, Lemonnier, eight", "3.7"),
)


def degrees(whole, minutes):
    """A longitude printed as degrees and minutes, in degrees."""
    return float(whole) + float(minutes) / 60.0


def mass_over_sun(name):
    """Planet-to-Sun mass ratio M_planet / M_Sun for planet `name` from Le Verrier's table (dimensionless)."""
    top, bottom = ELEMENTS[name]["mass_over_sun"]
    return float(top) / float(bottom)


NEPTUNE = Dataset(
    "neptune",
    "The planet beyond Uranus, predicted: Le Verrier's and Adams's figures (1845-1846)",
    LE_VERRIER_AUGUST,
    [
        stated("Le Verrier's longitude of 1 June 1846 for 1 January 1847, in degrees", "325",
               DIMENSIONLESS, AIRY_1847, "'about 325 deg', 'an error of 10 deg ... is not "
               "probable' (Airy's summary)"),
        stated("Le Verrier's mass of the planet, the Sun's mass unity", str(1 / 9300),
               DIMENSIONLESS, LE_VERRIER_AUGUST, "printed 1/9300"),
        stated("Le Verrier's least mass, the Sun's unity", str(1 / 14500), DIMENSIONLESS,
               LE_VERRIER_AUGUST, "printed 1/14500, p. 436"),
        stated("Le Verrier's greatest mass, the Sun's unity", str(1 / 4700), DIMENSIONLESS,
               LE_VERRIER_AUGUST, "printed 1/4700, p. 436"),
        stated("Le Verrier's least semi-major axis, in AU", "35.04", DIMENSIONLESS,
               LE_VERRIER_AUGUST, "p. 434"),
        stated("Le Verrier's greatest semi-major axis, in AU", "37.90", DIMENSIONLESS,
               LE_VERRIER_AUGUST, "p. 434"),
        stated("Le Verrier's window to search, western edge, in degrees", "321",
               DIMENSIONLESS, LE_VERRIER_AUGUST, "p. 436"),
        stated("Le Verrier's window to search, eastern edge, in degrees", "335",
               DIMENSIONLESS, LE_VERRIER_AUGUST, "p. 436, for an eccentricity up to 1/8"),
        stated("Adams's mass of the planet, October 1845, the Sun's unity", "0.0001656",
               DIMENSIONLESS, AIRY_1847),
        stated("Adams's heliocentric longitude of the planet, 4 August 1846, from Challis's "
               "places, in degrees", str(degrees("326", "39")), DIMENSIONLESS, CHALLIS_1846,
               "326 deg 39' as printed, distance 30.05"),
    ],
    "Statements: no source prints an uncertainty for a predicted element (A0.40).",
)
