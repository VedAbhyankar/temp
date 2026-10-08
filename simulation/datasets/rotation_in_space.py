"""Bodies turning in three axes, as measured: Toutatis's tumble by radar, the Moon's free
libration and its moment differences by laser ranging, the Earth's figure and the precession
of the equinoxes, and Hipparchus's bound on the precession.

Figures are copied as the sources print them and converted in code: a day is 86 400 s, an
arcsecond pi / 648 000 rad, a Julian century 36 525 days.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from engine.tier1_vectors.angles import PI
from simulation.data import Dataset, Measurement, Source, measured, stated

DAY = Quantity(86400.0, SECOND)
ARCSECOND = PI / 648000.0  # rad
JULIAN_CENTURY = DAY * 36525.0
GM = Dimension(length=3, time=-2)

HUDSON_OSTRO = Source(
    "R. S. Hudson and S. J. Ostro, 'Shape and Non-Principal Axis Spin State of Asteroid 4179 "
    "Toutatis', Science 270, 84-86 (1995)",
    where="the abstract, read through OpenAlex: the dimensions 4.60 x 2.40 x 1.92 km, the "
    "period 5.41 days about the long axis and the 7.35 days 'average for long-axis "
    "precession'. The text, with the uncertainties, was not reached (docs/sources/TO_READ.md)",
    url="https://doi.org/10.1126/science.270.5233.84",
)
RAMBAUX_WILLIAMS = Source(
    "N. Rambaux and J. G. Williams, 'The Moon's Physical Librations and Determination of Their "
    "Free Modes', Celestial Mechanics and Dynamical Astronomy 109, 85-100 (2011)",
    where="the free libration in longitude in the DE421 librations: 1056.13 days, 1.296 "
    "arcseconds, no uncertainty given; read in the author's manuscript, hal-00588671",
    url="https://doi.org/10.1007/s10569-010-9314-2",
)
WILLIAMS_2014 = Source(
    "J. G. Williams, A. S. Konopliv, D. H. Boggs et al., 'Lunar Interior Properties from the "
    "GRAIL Mission', Journal of Geophysical Research: Planets 119, 1546-1578 (2014)",
    where="Table 3, p. 1553: gamma = (B - A)/C = (227.7317 +/- 0.0042) x 10^-6, DE430 fit; "
    "read in the HAL copy, hal-02458600",
    url="https://doi.org/10.1002/2013JE004559",
)
MOON_FACTS = Source(
    "D. R. Williams, 'Moon Fact Sheet', NASA Space Science Data Coordinated Archive",
    where="the sidereal orbit period, 27.3217 days",
    url="https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html",
)
IERS_TABLE_1_1 = Source(
    "G. Petit and B. Luzum (eds.), IERS Conventions (2010), IERS Technical Note No. 36, "
    "chapter 1 (version of 2017/11/06)",
    where="Table 1.1, IERS numerical standards: H = 3273795 x 10^-9 +/- 1 x 10^-9, J2 = "
    "1.0826359 x 10^-3 +/- 1 x 10^-10, mu = 0.0123000371 +/- 4 x 10^-10, GM_sun = "
    "1.32712442099 x 10^20 +/- 1 x 10^10 m^3/s^2, epsilon_0 = 84381.40600 +/- 0.00100 arcsec",
    url="https://iers-conventions.obspm.fr/content/chapter1/icc1.pdf",
)
IERS_PRECESSION = Source(
    "G. Petit and B. Luzum (eds.), IERS Conventions (2010), IERS Technical Note No. 36, "
    "chapter 5",
    where="eq. (5.39): psi_A = 5038.481507 arcsec t - ..., t in Julian centuries from J2000, "
    "the IAU 2006 precession of the equator (Capitaine et al. 2003); section 5.6.2: the IAU "
    "2000 correction to the rate, -0.29965 +/- 0.00040 arcsec a century",
    url="https://iers-conventions.obspm.fr/content/chapter5/icc5.pdf",
)
PTOLEMY = Source(
    "Ptolemy, Almagest VII.2, tr. G. J. Toomer, Ptolemy's Almagest (Princeton, 1998), p. 328, "
    "quoting Hipparchus's 'On the length of the year'",
    where="'not less than 1/100th of a degree' a year, 'in the 300 years ... not less than "
    "3 degrees'; read as quoted in Wikipedia, 'Axial precession' (2026-10-08), the "
    "translation itself not reached: a secondary reading",
)


def _days(label, text, source, note=""):
    return Measurement(label, decimal(text, DIMENSIONLESS) * DAY, None, source, note, "unknown")


ROTATION_IN_SPACE = Dataset(
    "ROTATION_IN_SPACE",
    "Bodies turning in three axes: Toutatis, the Moon's libration, the Earth's precession",
    IERS_TABLE_1_1,
    [
        stated("Toutatis's long side", "4.60e3", METRE, HUDSON_OSTRO),
        stated("Toutatis's middle side", "2.40e3", METRE, HUDSON_OSTRO),
        stated("Toutatis's short side", "1.92e3", METRE, HUDSON_OSTRO),
        _days("Toutatis's period about its long axis", "5.41", HUDSON_OSTRO),
        _days("Toutatis's long axis round L, the average period", "7.35", HUDSON_OSTRO),
        measured("The Moon's gamma = (B - A)/C", "227.7317e-6", "0.0042e-6", DIMENSIONLESS,
                 WILLIAMS_2014),  # fmt: skip
        _days("The Moon's free libration in longitude, the period", "1056.13", RAMBAUX_WILLIAMS),
        Measurement("The Moon's free libration in longitude, the amplitude",
                    decimal("1.296", DIMENSIONLESS) * ARCSECOND, None, RAMBAUX_WILLIAMS,
                    "no uncertainty given", "unknown"),  # fmt: skip
        _days("The Moon's sidereal month", "27.3217", MOON_FACTS),
        measured("The Earth's dynamical flattening H", "3273795e-9", "1e-9", DIMENSIONLESS,
                 IERS_TABLE_1_1),  # fmt: skip
        measured("The Earth's J2", "1.0826359e-3", "1e-10", DIMENSIONLESS, IERS_TABLE_1_1),
        measured("The Moon-Earth mass ratio", "0.0123000371", "4e-10", DIMENSIONLESS,
                 IERS_TABLE_1_1),  # fmt: skip
        measured("The Sun's GM", "1.32712442099e20", "1e10", GM, IERS_TABLE_1_1),
        Measurement("The obliquity of the ecliptic at J2000.0",
                    decimal("84381.40600", DIMENSIONLESS) * ARCSECOND,
                    decimal("0.00100", DIMENSIONLESS) * ARCSECOND, IERS_TABLE_1_1),  # fmt: skip
        Measurement("The precession of the equator, its rate at J2000.0",
                    decimal("5038.481507", DIMENSIONLESS) * ARCSECOND / JULIAN_CENTURY,
                    decimal("0.00040", DIMENSIONLESS) * ARCSECOND / JULIAN_CENTURY,
                    IERS_PRECESSION,
                    "The sigma is the one IERS states for the IAU 2000 correction to the rate, "
                    "measured by VLBI, taken here as the rate's own."),  # fmt: skip
        Measurement("Hipparchus: the equinoxes move not less than 1/100 degree a year",
                    decimal("36", DIMENSIONLESS) * ARCSECOND / (DAY * 365.25), None, PTOLEMY,
                    "A lower bound with no uncertainty: 36 arcseconds a year. Ptolemy's own "
                    "figure, 2 deg 40 min in about 265 years, is the same 1 degree a century.",
                    "unknown"),  # fmt: skip
    ],
    note="Each uncertainty is a standard uncertainty, one standard deviation; a row with none "
    "was printed without one.",
)
