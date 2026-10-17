"""Measurements that exclude the alternate universes of batch 2: a G that changes in time,
inertia that depends on direction. Figures are copied as printed and converted in code.

Lunar laser ranging times laser pulses to the reflectors Apollo 11, 14 and 15 and Lunokhod 2
left on the Moon, since 1969, to a few centimetres in 385 000 km. A G that changes moves
the Moon's orbit as G changes (G a kept, Kepler's period going as 1 / G²), and the fit of
the Moon's orbit to 35 years of ranges finds no change. The Hughes-Drever experiments watch
the nuclear spin of lithium-7 precess in the Earth's field as the Earth turns the field's
direction against the Galaxy: an inertia that depends on direction would split the line.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, decimal
from simulation.data import Dataset, Measurement, Source, upper_limit

JULIAN_YEAR = decimal("31557600", SECOND)  # 365.25 days of 86400 s, the astronomers' year
BILLION_YEARS = JULIAN_YEAR * 1e9

WILLIAMS_2004 = Source(
    "J. G. Williams, S. G. Turyshev and D. H. Boggs, 'Progress in Lunar Laser Ranging Tests "
    "of Relativistic Gravity', Phys. Rev. Lett. 93, 261101 (2004), doi "
    "10.1103/PhysRevLett.93.261101",
    where="the abstract: Ġ/G = (4 ± 9) × 10⁻¹³ yr⁻¹, one standard deviation",
    url="https://doi.org/10.1103/PhysRevLett.93.261101",
)
PLANCK_2018 = Source(
    "Planck Collaboration, 'Planck 2018 results. VI. Cosmological parameters', Astron. "
    "Astrophys. 641, A6 (2020), doi 10.1051/0004-6361/201833910",
    where="Table 2, the column TT,TE,EE+lowE+lensing+BAO: the age of the universe 13.787 ± 0.020 Gyr (the column "
    "without BAO, Tier 18a's record in cosmology.py, prints 13.797 ± 0.023)",
    url="https://doi.org/10.1051/0004-6361/201833910",
)
DREVER_1961 = Source(
    "R. W. P. Drever, 'A search for anisotropy of inertial mass using a free precession "
    "technique', Phil. Mag. 6, 683-687 (1961), doi 10.1080/14786436108238361; with V. W. "
    "Hughes, H. G. Robinson and V. Beltran-Lopez, 'Upper Limit for the Anisotropy of "
    "Inertial Mass from Nuclear Resonance Experiments', Phys. Rev. Lett. 4, 342 (1960)",
    where="Δm/m < 5 × 10⁻²³ for Drever, < 10⁻²⁰ for Hughes et al., as quoted by A. F. "
    "Rañada, 'Pioneer acceleration and variation of light speed: experimental situation', "
    "arXiv:gr-qc/0402120 (2004); Drever's full text not read here; lithium-7's line, no shift "
    "above 0.04 Hz",
    url="https://doi.org/10.1080/14786436108238361",
)

ALTERNATE_LAWS = Dataset(
    "ALTERNATE_LAWS",
    "Limits on a changing G and on inertia that depends on direction",
    WILLIAMS_2004,
    [
        Measurement(
            "Lunar laser ranging, Ġ/G",
            decimal("4e-13", DIMENSIONLESS) / JULIAN_YEAR,
            decimal("9e-13", DIMENSIONLESS) / JULIAN_YEAR,
            WILLIAMS_2004,
            note="Printed per year, converted here at 31 557 600 s a year.",
        ),
        Measurement(
            "The age of the universe",
            decimal("13.787", DIMENSIONLESS) * BILLION_YEARS,
            decimal("0.020", DIMENSIONLESS) * BILLION_YEARS,
            PLANCK_2018,
            note="Printed in Gyr. Dirac's G ∝ 1 / t gives Ġ/G = -1 / t now.",
        ),
        upper_limit(
            "Drever, the anisotropy of inertia Δm/m",
            "5e-23",
            "",
            DIMENSIONLESS,
            DREVER_1961,
            note="The largest share by which a nucleon's inertia may differ between directions; "
            "a bound as Rañada (2004) quotes it, no confidence printed with it.",
        ),
    ],
    note="Lunar laser ranging gives a standard uncertainty; Drever's figure is a bound.",
)
