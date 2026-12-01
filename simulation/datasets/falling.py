"""Heavy and light falling together, measured: Newton's and Bessel's pendulums, Eotvos's
torsion balance, the Eot-Wash balance and MICROSCOPE; and the active mass against the passive,
Kreuzer's balance and the Moon.

Newton hung equal weights of nine substances in two equal boxes on threads of 11 feet and
saw them swing together "for a long time": a difference of matter "less than the
thousandth part of the whole" would have shown. MICROSCOPE compared a platinum and a
titanium mass falling together round the Earth for two and a half years. Both measure
the Eotvos ratio eta = 2 |a1 - a2| / |a1 + a2| of two bodies falling at one place.
Figures are copied as printed and converted in code.
"""

from mathematics.quantity import DIMENSIONLESS, decimal, sqrt
from mathematics.units_dynamics import KILOGRAM
from physics.kinematics.records import least_count_sigma
from simulation.data import Dataset, Measurement, Source, measured, stated, upper_limit
from simulation.datasets.moon_test import PARIS_LINE

NEWTON_1729 = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, translated by A. Motte, "
    "London: Benjamin Motte (1729), Book III, Proposition VI, Theorem VI",
    where="Book III, Prop. VI: 'two wooden boxes, round and equal', 'equal threads of 11 "
    "feet', 'I could manifestly have discovered a difference of matter less than the "
    "thousandth part of the whole, had any such been'",
    url="https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_"
    "(1729)/Proposition_6:_Gravitation_towards_every_Planet",
)
BESSEL_1832 = Source(
    "F. W. Bessel, 'Versuche ueber die Kraft, mit welcher die Erde Koerper von verschiedener "
    "Beschaffenheit anzieht', Annalen der Physik 101 (Poggendorff's vol. 25), 401-417 (1832), "
    "from Astronomische Nachrichten 10, 97 (1833)",
    where="p. 414: 'es findet sich nirgends ein Unterschied, welcher den sechszigtausendsten "
    "Theil des Ganzen betruege'; the seconds pendulum at Koenigsberg, 440.8154 Paris lines",
    url="https://doi.org/10.1002/andp.18321010702",
)
FISCHBACH_2019 = Source(
    "E. Fischbach, 'The Eotvos paradox: the enduring significance of Eotvos' most famous "
    "paper', arXiv 1901.11163 (2019), reading R. v. Eotvos, D. Pekar and E. Fekete, "
    "Annalen der Physik 373, 11-66 (1922), doi 10.1002/andp.19223730903",
    where="Table 1, the eleven differences 10^9 Delta kappa; eq. (2.2), their mean "
    "(-1.9 +- 2.4) x 10^-9",
    url="https://arxiv.org/abs/1901.11163",
)
SCHLAMMINGER_2008 = Source(
    "S. Schlamminger, K.-Y. Choi, T. A. Wagner, J. H. Gundlach and E. G. Adelberger, 'Test "
    "of the equivalence principle using a rotating torsion balance', Physical Review Letters "
    "100, 041101 (2008), arXiv 0712.0607",
    where="the abstract: eta_Earth,Be-Ti = (0.3 +- 1.8) x 10^-13",
    url="https://doi.org/10.1103/PhysRevLett.100.041101",
)
WILL_2014 = Source(
    "C. M. Will, 'The confrontation between general relativity and experiment', Living "
    "Reviews in Relativity 17, 4 (2014), section 3.7.3",
    where="Kreuzer (1968): fluorine and bromine compared 'to a precision of 5 parts in 10^5'; "
    "Bartlett and van Buren (1986), eq. (72): the active over the passive mass of aluminium "
    "and of iron equal to within 4 x 10^-12",
    url="https://doi.org/10.12942/lrr-2014-4",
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
    "Bodies of different matter falling together, and active against passive mass",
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
        upper_limit(
            "Bessel's pendulums, eta",
            decimal("1", DIMENSIONLESS) / decimal("60000", DIMENSIONLESS),
            "",
            DIMENSIONLESS,
            BESSEL_1832,
            note="Twelve substances in one hollow brass cylinder: no seconds pendulum differs "
            "from one length by a sixty-thousandth part. Bessel states no confidence.",
        ),
        Measurement(
            "Bessel's seconds pendulum at Koenigsberg",
            decimal("440.8154", DIMENSIONLESS) * PARIS_LINE,
            # least count 0.0001 of a line (the last printed digit): sigma = PARIS_LINE 1e-4 / (2 sqrt 3)
            least_count_sigma(PARIS_LINE * decimal("0.0001", DIMENSIONLESS)),
            BESSEL_1832,
            "Printed in Paris lines, a line 1/864 of a toise of 1.949036 m: 0.994404 m, "
            "g = pi^2 L / s^2.",
            "least count",
        ),
        Measurement(
            "Eotvos, Pekar and Fekete, mean Delta kappa",
            decimal("-1.9e-9", DIMENSIONLESS),
            decimal("2.4e-9", DIMENSIONLESS),
            FISCHBACH_2019,
            "The eleven pairs' mean, their scatter added in quadrature to each pair's error.",
            "stated",
        ),
        Measurement(
            "Eot-Wash, eta(Be, Ti)",
            decimal("0.3e-13", DIMENSIONLESS),
            decimal("1.8e-13", DIMENSIONLESS),
            SCHLAMMINGER_2008,
            "Beryllium and titanium on a turning torsion balance, toward the Earth.",
            "stated",
        ),
        upper_limit(
            "Kreuzer, active over passive mass, fluorine and bromine",
            "5e-5",
            "",
            DIMENSIONLESS,
            WILL_2014,
            note="The pull of a Teflon cylinder against a liquid of equal passive mass density.",
        ),
        upper_limit(
            "Lunar laser ranging, active over passive mass, aluminium and iron",
            "4e-12",
            "",
            DIMENSIONLESS,
            WILL_2014,
            note="Bartlett and van Buren: an offset Moon would push itself along its orbit.",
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
        # printed to the milligram: least count 10^-6 kg, sigma 1e-6 / (2 sqrt 3) kg
        measured(
            "MICROSCOPE's platinum mass",
            "0.401706",
            "0.000001",
            KILOGRAM,
            TOUBOUL_2017,
            kind="least count",
            note="The inner test mass of the instrument SUEP, Pt/Rh, weighed before launch. "
            "Least count one milligram; the table's own uncertainty, if it prints one, was not read.",
        ),
        measured(
            "MICROSCOPE's titanium mass",
            "0.300939",
            "0.000001",
            KILOGRAM,
            TOUBOUL_2017,
            kind="least count",
            note="The outer test mass of SUEP, Ti/Al, weighed before launch. "
            "Least count one milligram; the table's own uncertainty, if it prints one, was not read.",
        ),
    ],
    note="Newton's, Bessel's and the active-mass figures are bounds with no stated "
    "confidence; Eotvos's mean, Eot-Wash's and MICROSCOPE's are standard uncertainties. "
    "Bessel's pendulum and MICROSCOPE's two masses carry the least count of their printed "
    "digits. The masses enter Aristotle's prediction.",
)
