"""Heavy and light falling together, measured: Newton's pendulums and MICROSCOPE.

Newton hung equal weights of nine substances in two equal boxes on threads of 11 feet and
saw them swing together "for a long time": a difference of matter "less than the
thousandth part of the whole" would have shown. MICROSCOPE compared a platinum and a
titanium mass falling together round the Earth for two and a half years. Both measure
the Eotvos ratio eta = 2 |a1 - a2| / |a1 + a2| of two bodies falling at one place.
Figures are copied as printed and converted in code.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal, sqrt
from engine.tier2_dynamics.units import KILOGRAM
from simulation.data import Dataset, Measurement, Source, stated, upper_limit

NEWTON_1729 = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, translated by A. Motte, "
    "London: Benjamin Motte (1729), Book III, Proposition VI, Theorem VI",
    where="Book III, Prop. VI: 'two wooden boxes, round and equal', 'equal threads of 11 "
    "feet', 'I could manifestly have discovered a difference of matter less than the "
    "thousandth part of the whole, had any such been'",
    url="https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_"
    "(1729)/Proposition_6:_Gravitation_towards_every_Planet",
)
TOUBOUL_2022 = Source(
    "P. Touboul et al. (MICROSCOPE Collaboration), 'MICROSCOPE mission: final results of "
    "the test of the Equivalence Principle', Physical Review Letters 129, 121102 (2022), "
    "arXiv 2209.15487",
    where="the abstract: eta(Ti, Pt) = [-1.5 +- 2.3 (stat) +- 1.5 (syst)] x 10^-15 at 1 "
    "sigma in statistical errors",
    url="https://arxiv.org/abs/2209.15487",
)
TOUBOUL_2017 = Source(
    "P. Touboul et al., 'MICROSCOPE mission: first results of a space test of the "
    "Equivalence Principle', Physical Review Letters 119, 231101 (2017), arXiv 1712.01176",
    where="Table I, 'Main test-mass physical properties measured in the laboratory': SUEP, "
    "the inner mass of Pt/Rh, 0.401706 kg, the outer of Ti/Al, 0.300939 kg",
    url="https://arxiv.org/abs/1712.01176",
)

# The paper prints its statistical and systematic uncertainties apart; their sum in
# quadrature is the combined standard uncertainty (JCGM 100:2008, section 5.1.2).
STATISTICAL = decimal("2.3e-15", DIMENSIONLESS)
SYSTEMATIC = decimal("1.5e-15", DIMENSIONLESS)

FALLING = Dataset(
    "FALLING",
    "Bodies of different matter falling together: Newton's pendulums and MICROSCOPE",
    NEWTON_1729,
    [
        upper_limit(
            "Newton's pendulums, eta",
            "0.001",
            "",
            DIMENSIONLESS,
            NEWTON_1729,
            note="Equal weights of gold and wood, and seven other substances, swung together: "
            "no difference of a thousandth. Newton states no confidence.",
        ),
        Measurement(
            "MICROSCOPE, eta(Ti, Pt)",
            decimal("-1.5e-15", DIMENSIONLESS),
            sqrt(STATISTICAL * STATISTICAL + SYSTEMATIC * SYSTEMATIC),
            TOUBOUL_2022,
            "The statistical 2.3 and systematic 1.5 parts in 10^15 added in quadrature: "
            "2.75 x 10^-15.",
            "stated",
        ),
        stated(
            "MICROSCOPE's platinum mass",
            "0.401706",
            KILOGRAM,
            TOUBOUL_2017,
            note="The inner test mass of the instrument SUEP, Pt/Rh, weighed before launch.",
        ),
        stated(
            "MICROSCOPE's titanium mass",
            "0.300939",
            KILOGRAM,
            TOUBOUL_2017,
            note="The outer test mass of SUEP, Ti/Al, weighed before launch.",
        ),
    ],
    note="Newton's figure is a bound with no stated confidence; MICROSCOPE's a standard "
    "uncertainty. The masses enter Aristotle's prediction and are printed without one.",
)
