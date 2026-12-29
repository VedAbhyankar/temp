"""What Faraday, Weber and Kohlrausch, Kerst and the copper-pipe experimenters found when a
changing magnetic field drove a current: the data Tier 11b's trigger and presets set beside
Faraday's law.

Each figure is copied as its source prints it, units and all, and converted in code. A
figure no search could trace stays out, listed in docs/project/sources/TO_READ.md. Faraday, Lenz and
Henry printed patterns with no figure; the lesson tells them as history. Conventions:
docs/guides/data.md.
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    decimal,
)
from simulation.epistemic.data import Dataset, Measurement, Source, stated

KILOGRAM = Dimension(mass=1)
OHM_METRE = Dimension(length=3, time=-3, mass=1, current=-2)  # resistivity, kg m^3/(s^3 A^2)
TESLA = Dimension(mass=1, time=-2, current=-1)  # the magnetic field, kg/(s^2 A)
INCH = decimal("0.0254", METRE)  # exact, by the international yard and pound agreement of 1959
MEGAELECTRONVOLT = decimal("1.602176634e-13", Dimension(length=2, time=-2, mass=1))  # SI 2019

FARADAY_1832 = Source(
    "M. Faraday, 'Experimental Researches in Electricity', First Series, 'On the induction of "
    "electric currents', Philosophical Transactions of the Royal Society 122, 125-162 (1832), "
    "read 24 November 1831; the laboratory diary, 29 August 1831",
    where="paragraphs 27 to 30, the welded iron ring wound with two coils (the ring's six "
    "inches from the Royal Institution's account of the ring, found by search; the paragraph "
    "numbers from memory, to read)",
    url="https://doi.org/10.1098/rstl.1832.0006",
)
WEBER_KOHLRAUSCH = Source(
    "R. Kohlrausch and W. Weber, experiment of 1855-56, as quoted by J. C. Maxwell, 'A "
    "dynamical theory of the electromagnetic field', Philosophical Transactions of the Royal "
    "Society 155, 459-512 (1865); the quotation found through M. Longair, 'A commentary on "
    "Maxwell (1865)', Phil. Trans. R. Soc. A 373, 20140473 (2015)",
    where="Maxwell's part VI, the electromagnetic theory of light: 'the number of electrostatic "
    "units in one electromagnetic unit of electricity ... 310,740,000 metres per second' "
    "(search summaries of Longair's commentary; their own paper of 1857 to read)",
    url="https://doi.org/10.1098/rsta.2014.0473",
)
LEVIN_2006 = Source(
    "Y. Levin, F. L. da Silveira and F. B. Rizzato, 'Electromagnetic braking: a simple "
    "quantitative model', American Journal of Physics 74(9), 815-817 (2006), arXiv "
    "physics/0603270",
    where="section III, 'Demonstration and discussion', and its Table I, read in the arXiv "
    "version 2 (6 September 2006), its LaTeX source: the pipe, the magnets and the three "
    "times in the section's first paragraph; the fields at a flat face and the speeds in "
    "Table I; the model in section II, eqs. (2) to (10), and section III, eqs. (11) to (13). "
    "The paper gives no uncertainty for any figure, so each figure's least count is a unit "
    "of its last printed digit (docs/guides/data.md); its mass, '6g', is printed to 1 g",
    url="https://arxiv.org/abs/physics/0603270v2",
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
        stated("copper pipe, resistivity", "1.75e-8", OHM_METRE, LEVIN_2006,
               note="Printed as 'conductivity rho = 1.75 x 10^-8 Ohm m', from Kochkin and "
               "Chirkevitch's Prontuario de fisica elementar (MIR, Moscow, 1986); the unit is a "
               "resistivity's. Least count 0.01e-8 Ohm m."),
        stated("copper pipe, length", "1.7", METRE, LEVIN_2006, note="Least count 0.1 m."),
        stated("copper pipe, inner radius", "7.85e-3", METRE, LEVIN_2006,
               note="Printed 'radius a = 7.85mm', the internal radius of section II. Least count "
               "0.01 mm."),
        stated("copper pipe, wall thickness", "1.9e-3", METRE, LEVIN_2006, note="Least count 0.1 mm."),
        stated("neodymium magnet, mass of one", "6e-3", KILOGRAM, LEVIN_2006,
               note="Printed '6g': least count 1 g, a sixth of the figure."),
        stated("neodymium magnet, radius", "6.35e-3", METRE, LEVIN_2006, note="Least count 0.01 mm."),
        stated("neodymium magnet, height of one", "6.35e-3", METRE, LEVIN_2006,
               note="Least count 0.01 mm."),
        stated("time of passage, one magnet", "22.9", SECOND, LEVIN_2006,
               note="Timed by a stop watch. Least count 0.1 s."),
        stated("time of passage, two magnets stuck together", "26.7", SECOND, LEVIN_2006,
               note="Least count 0.1 s."),
        stated("time of passage, three magnets stuck together", "23.7", SECOND, LEVIN_2006,
               note="Least count 0.1 s."),
        stated("field at the centre of a flat face, one magnet", "0.393", TESLA, LEVIN_2006,
               note="Table I, 393 mT, read by a Phywe digital teslameter with its probe in contact "
               "with the face. Least count 1 mT."),
        stated("field at the centre of a flat face, two magnets stuck together", "0.501", TESLA,
               LEVIN_2006, note="Table I, 501 mT. Least count 1 mT."),
        stated("field at the centre of a flat face, three magnets stuck together", "0.516", TESLA,
               LEVIN_2006, note="Table I, 516 mT. Least count 1 mT."),
        stated("terminal speed measured, one magnet", "7.4e-2", METRE_PER_SECOND, LEVIN_2006,
               note="Table I, v_exp = L/T. Least count 0.1e-2 m/s."),
        stated("terminal speed measured, two magnets stuck together", "6.4e-2", METRE_PER_SECOND,
               LEVIN_2006, note="Table I, v_exp = L/T. Least count 0.1e-2 m/s."),
        stated("terminal speed measured, three magnets stuck together", "7.2e-2", METRE_PER_SECOND,
               LEVIN_2006, note="Table I, v_exp = L/T. Least count 0.1e-2 m/s."),
        stated("terminal speed of the paper's model, one magnet", "7.3e-2", METRE_PER_SECOND,
               LEVIN_2006, note="Table I, v_theory: the paper's two-monopole model, its eq. (13), "
               "a model's output. Least count 0.1e-2 m/s."),
        stated("terminal speed of the paper's model, two magnets stuck together", "5.8e-2",
               METRE_PER_SECOND, LEVIN_2006, note="Table I, v_theory, eq. (13). Least count 0.1e-2 m/s."),
        stated("terminal speed of the paper's model, three magnets stuck together", "6.9e-2",
               METRE_PER_SECOND, LEVIN_2006, note="Table I, v_theory, eq. (13). Least count 0.1e-2 m/s."),
        Measurement(
            "betatron, electrons' kinetic energy", decimal("2.3", DIMENSIONLESS) * MEGAELECTRONVOLT,
            None, KERST_1940, "the first induction accelerator's electrons", "unknown",
        ),
    ],
    note="Faraday's ring, MacLatchy, Backman and Bogan's pipe (Am. J. Phys. 61, 1096 (1993)) "
    "and the disc, Lenz's, Henry's and Thomson's reports: docs/project/sources/TO_READ.md, Tier 11b.",
)  # fmt: skip
