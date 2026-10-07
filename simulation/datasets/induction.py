"""What Faraday, Weber and Kohlrausch, Kerst and the copper-pipe experimenters found when a
changing magnetic field drove a current: the data Tier 11b's trigger and presets set beside
Faraday's law.

Each figure is copied as its source prints it, units and all, and converted in code. A
figure no search could trace stays out, listed in docs/sources/TO_READ.md. Faraday, Lenz and
Henry printed patterns with no figure; the lesson tells them as history. Conventions:
docs/DATA.md.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    decimal,
)
from simulation.data import Dataset, Measurement, Source, stated

KILOGRAM = Dimension(mass=1)
OHM_METRE = Dimension(length=3, time=-3, mass=1, current=-2)  # resistivity, kg m^3/(s^3 A^2)
INCH = decimal("0.0254", METRE)  # exact, by the international yard and pound agreement of 1959
MEGAELECTRONVOLT = decimal("1.602176634e-13", Dimension(length=2, time=-2, mass=1))  # SI 2019

FARADAY_1832 = Source(
    "M. Faraday, 'Experimental Researches in Electricity', First Series, 'On the induction of "
    "electric currents', Philosophical Transactions of the Royal Society 122, 125-162 (1832), "
    "read 24 November 1831; the laboratory diary, 29 August 1831",
    where="paragraphs 27 to 30, the welded iron ring wound with two coils, 'the ring six "
    "inches in external diameter' (§27), read on 2026-10-07 in the printed text, the Internet "
    "Archive's scan philtrans01461252; the diary to read",
    url="https://doi.org/10.1098/rstl.1832.0006",
)
WEBER_KOHLRAUSCH = Source(
    "R. Kohlrausch and W. Weber, experiment of 1855-56, as quoted by J. C. Maxwell, 'A "
    "dynamical theory of the electromagnetic field', Philosophical Transactions of the Royal "
    "Society 155, 459-512 (1865); the quotation found through M. Longair, 'A commentary on "
    "Maxwell (1865)', Phil. Trans. R. Soc. A 373, 20140473 (2015)",
    where="Maxwell's part VI, the electromagnetic theory of light, §96, p. 499: 'v = "
    "310,740,000 metres per second is the number of electrostatic units in one "
    "electromagnetic unit of electricity', read on 2026-10-07 in the Internet Archive's scan "
    "philtrans00041514; their own paper of 1857 to read",
    url="https://doi.org/10.1098/rsta.2014.0473",
)
LEVIN_2006 = Source(
    "Y. Levin, F. L. da Silveira and F. B. Rizzato, 'Electromagnetic braking: a simple "
    "quantitative model', American Journal of Physics 74(9), 815-817 (2006), arXiv "
    "physics/0603270",
    where="section III: the copper pipe, the three magnets and the three times of passage, "
    "and Table I, the field at a magnet's face (393, 501 and 516 mT for one, two and three "
    "magnets); read on 2026-10-07 in arXiv physics/0603270v2, no uncertainty printed",
    url="https://arxiv.org/abs/physics/0603270",
)
KERST_1940 = Source(
    "D. W. Kerst, 'Acceleration of electrons by magnetic induction', Physical Review 58(9), 841 "
    "(1940)",
    where="the electrons' energy, 2.3 MeV, reached on 15 July 1940 at the University of "
    "Illinois (search summaries: the Smithsonian's record of the betatron and Kerst's "
    "biography; the paper's own figure to read)",
    url="https://doi.org/10.1103/PhysRev.58.841",
)


def _inches(label, inches, source, note=""):
    """A length Faraday printed in inches, held in metres, its sigma unknown (A0.40)."""
    return Measurement(label, decimal(inches, DIMENSIONLESS) * INCH, None, source, note, "unknown")


INDUCTION = Dataset(
    "INDUCTION",
    "Faraday's ring, a speed from two bench constants, a magnet in a copper pipe, the betatron",
    FARADAY_1832,
    [
        _inches(
            "Faraday's ring, external diameter", "6", FARADAY_1832,
            note="A welded ring of soft iron wound with two coils of copper wire, one to a "
            "battery, one to a galvanometer. At the moment the battery's circuit was made the "
            "galvanometer swung and settled back; at the moment it was broken it swung the "
            "other way; none while the battery's current was steady.",
        ),
        stated(
            "ratio of the electromagnetic to the electrostatic unit of charge", "310740000",
            METRE_PER_SECOND, WEBER_KOHLRAUSCH,
            note="A ratio of two measures of one charge, with the dimensions of a speed. Their "
            "uncertainty is unread, so the figure is history and every comparison undecided.",
        ),
        stated("copper pipe, resistivity", "1.75e-8", OHM_METRE, LEVIN_2006),
        stated("copper pipe, length", "1.7", METRE, LEVIN_2006),
        stated("copper pipe, inner radius", "7.85e-3", METRE, LEVIN_2006),
        stated("copper pipe, wall thickness", "1.9e-3", METRE, LEVIN_2006),
        stated("neodymium magnet, mass of one", "6e-3", KILOGRAM, LEVIN_2006),
        stated("neodymium magnet, radius", "6.35e-3", METRE, LEVIN_2006),
        stated("neodymium magnet, height of one", "6.35e-3", METRE, LEVIN_2006),
        stated("time of passage, one magnet", "22.9", SECOND, LEVIN_2006),
        stated("time of passage, two magnets stuck together", "26.7", SECOND, LEVIN_2006),
        stated("time of passage, three magnets stuck together", "23.7", SECOND, LEVIN_2006),
        Measurement(
            "betatron, electrons' kinetic energy", decimal("2.3", DIMENSIONLESS) * MEGAELECTRONVOLT,
            None, KERST_1940, "the first induction accelerator's electrons", "unknown",
        ),
        Measurement(
            "betatron, radius of the orbit's tube", decimal("0.075", METRE), None, KERST_1940,
            "the circular tube's radius, 7.5 cm, from search summaries of the paper's account; "
            "the orbit's own radius and the guide field at it to read", "unknown",
        ),
    ],
    note="Faraday's ring, MacLatchy, Backman and Bogan's pipe (Am. J. Phys. 61, 1096 (1993)) "
    "and the disc, Lenz's, Henry's and Thomson's reports: docs/sources/TO_READ.md, Tier 11b.",
)  # fmt: skip
