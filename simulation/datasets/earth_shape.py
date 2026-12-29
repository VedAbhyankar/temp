"""The Earth's shape: how flat the turning Earth is, as Huygens and Newton predicted it, as
Maupertuis's expedition measured a degree of it, and as it is known today (docs/project/plans/
scenarios.md).

Huygens (1690) took every part of the Earth to weigh toward its centre alone, and found the
equator's diameter to the axis "comme 578 a 577", the weight to the centrifugal effort at the
equator being "comme 289 a 1". Newton (Principia, Book III, Prop. XIX) took every part to pull
every other, and found the diameters "as 230 to 229", from the same 1 to 289. Both read on
2026-10-07: Huygens from the Internet Archive's text layer of the 1690 Leiden printing, p.
156; Newton from Wikisource's validated transcription of Motte's translation, 1846, p. 407.

Maupertuis's book (1738) gives the degree of the meridian at the polar circle, 57437.9 toises,
beside Picard's degree in France, 57060 toises, read from the Internet Archive's scan. The
latitude of Picard's arc is not printed beside it, so the flattening the two degrees imply is
not worked here (docs/project/sources/TO_READ.md).

Today's figures are the IERS Conventions (2010), Table 1.1: the equatorial radius, J2 and the
flattening, each with its standard uncertainty; the Earth's rate of turning is GRS80's nominal
value, Table 1.2. Conventions: docs/guides/data.md.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, decimal
from simulation.epistemic.data import Dataset, Measurement, Source, measured, stated

HUYGENS_1690 = Source(
    "C. Huygens, Discours de la cause de la pesanteur, printed with the Traite de la lumiere "
    "(Leiden: P. van der Aa, 1690)",
    where="p. 156: 'le diametre e a de la Terre, est a son axe p q, comme ... ou comme 578 a "
    "577, car la raison de [la pesanteur] a n estoit comme 289 a 1'. Read from the Internet "
    "Archive's text layer",
    url="https://archive.org/details/bub_gb_X9PKaZlChggC",
)
NEWTON_PROP_XIX = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, tr. A. Motte (New York: "
    "D. Adee, 1846), Book III, Prop. XIX",
    where="p. 407: 'the centrifugal force of every part is to the weight of the same part as 1 "
    "to 289 ... and therefore the diameter of the earth at the equator, is to its diameter from "
    "pole to pole as 230 to 229'. Read from Wikisource's validated transcription",
    url="https://en.wikisource.org/wiki/Page:Newton%27s_Principia_(1846).djvu/413",
)
MAUPERTUIS_1738 = Source(
    "P.-L. M. de Maupertuis, La figure de la terre, determinee par les observations de "
    "Messieurs de Maupertuis, Clairaut, Camus, Le Monnier ... faites par ordre du Roy au cercle "
    "polaire (Paris: Imprimerie royale, 1738)",
    where="pp. 115-116: 'la longueur du degre du Meridien qui coupe le Cercle Polaire, est de "
    "57437,9 toises', 'plus long de 377,9 toises, que celui ... que M. Picard a determine de "
    "57060 toises'; p. 84: the pole's height at Kittis 66 deg 48' 20''; the arc "
    "Tornea to Kittis 57' 28'',67. Read from the Internet Archive's text layer",
    url="https://archive.org/details/lafiguredelater00maupgoog",
)
IERS_2010 = Source(
    "G. Petit and B. Luzum (eds.), IERS Conventions (2010), IERS Technical Note 36, chapter 1",
    where="Table 1.1: a_E = 6378136.6 m (0.1 m), J2 = 1.0826359e-3 (1e-10), 1/f = 298.25642 "
    "(0.00001), GM = 3.986004418e14 m^3/s^2 (8e5), zero-tide values; Table 1.2 (GRS80): the "
    "nominal mean angular velocity 7.292115e-5 rad/s. Read from the chapter's PDF, 2026-10-07",
    url="https://iers-conventions.obspm.fr/content/chapter1/icc1.pdf",
)

INVERSE_FLATTENING = ("298.25642", "0.00001")  # IERS 2010, 1/f and its uncertainty
EQUATORIAL_RADIUS = ("6378136.6", "0.1")  # m
J2 = ("1.0826359e-3", "1e-10")


def _flattening():
    """The flattening f from IERS's 1/f: f = 1 / (1/f), sigma_f = sigma_(1/f) f^2."""
    inverse = decimal(INVERSE_FLATTENING[0], DIMENSIONLESS)
    value = decimal("1", DIMENSIONLESS) / inverse
    sigma = decimal(INVERSE_FLATTENING[1], DIMENSIONLESS) * value * value
    return Measurement(
        "IERS 2010: the Earth's flattening",
        value,
        sigma,
        IERS_2010,
        note="printed as 1/f = 298.25642 (0.00001); f and its sigma worked here, sigma_f = "
        "sigma_(1/f) f^2",
    )


def ratio_flattening(longer, shorter):
    """A flattening printed as a ratio of diameters, longer to shorter: f = 1 - shorter/longer."""
    one = decimal("1", DIMENSIONLESS)
    return one - decimal(shorter, DIMENSIONLESS) / decimal(longer, DIMENSIONLESS)


HUYGENS_RATIO = ("578", "577")  # the equator's diameter to the axis, as printed
NEWTON_RATIO = ("230", "229")


EARTH_SHAPE = Dataset(
    "EARTH_SHAPE",
    "The Earth's flattening and radius (IERS) and Maupertuis's degree at the polar circle",
    IERS_2010,
    [
        _flattening(),
        measured("IERS 2010: the equatorial radius", *EQUATORIAL_RADIUS, METRE, IERS_2010),
        measured("IERS 2010: J2", *J2, DIMENSIONLESS, IERS_2010),
        stated("Maupertuis 1738: the degree at the polar circle", "57437.9", DIMENSIONLESS,
               MAUPERTUIS_1738, note="in toises"),
        stated("Picard's degree in France, as Maupertuis gives it", "57060", DIMENSIONLESS,
               MAUPERTUIS_1738, note="in toises"),
    ],  # fmt: skip
    note="IERS's flattening, radius and J2 carry their standard uncertainties; Maupertuis's "
    "degrees, in toises, are statements. Huygens's and Newton's printed ratios are "
    "predictions, held as HUYGENS_RATIO and NEWTON_RATIO.",
)
