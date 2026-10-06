"""Measured exponents of real two-dimensional magnets, and computed constants of the Ising
model that the presets set beside the engine's runs.

The magnets' order parameter vanishes at T_c as (1 - T/T_c)^beta. Three layered crystals and
an iron film one atom thick are set against the exact beta = 1/8 of Onsager's lattice and the
1/2 of Weiss's mean field. The exponents are copied as Taroni, Bramwell and Holdsworth
tabulate them from the original papers, the figure in parentheses the uncertainty in the
last digit, read as one standard deviation. The computed constants (a critical coupling in
three axes, a critical value of Binder's cumulant) are numerical results with their stated
uncertainties: measurements of the model by computation, labelled so.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from simulation.data import Dataset, Source, measured

TARONI = Source(
    "A. Taroni, S. T. Bramwell and P. C. W. Holdsworth, 'Universal window for two-dimensional "
    "critical exponents', Journal of Physics: Condensed Matter 20, 275233 (2008); arXiv:0802.0480",
    where="Table A1 (layered magnets, neutron diffraction) and Table A2 (epitaxial films)",
    url="https://arxiv.org/abs/0802.0480",
)


def _tabulated(original, where):
    return Source(f"{original}; as tabulated by Taroni, Bramwell and Holdsworth (2008)", where,
                  TARONI.url)  # fmt: skip


K2COF4 = _tabulated(
    "H. Ikeda and K. Hirakawa, 'Neutron scattering study of two-dimensional Ising nature of "
    "K2CoF4', Solid State Communications 14, 529 (1974)",
    "Table A1: beta = 0.123(8) over 1e-1 > 1 - T/T_c > 8e-4, T_c = 107.85 K, an antiferromagnet",
)
RB2COF4 = _tabulated(
    "E. J. Samuelsen, 'Experimental study of the two-dimensional Ising antiferromagnet "
    "Rb2CoF4', Physical Review Letters 31, 936 (1973)",
    "Table A1: beta = 0.119(8) over 1e-1 > 1 - T/T_c > 2e-4, T_c = 102.96 K",
)
FE_ON_W110 = _tabulated(
    "H. J. Elmers, J. Hauschild, H. Hoeche, U. Gradmann, H. Bethge, D. Heuer and U. Koehler, "
    "'Submonolayer magnetism of Fe(110) on W(110)', Physical Review Letters 73, 898 (1994)",
    "Table A2: 0.8 monolayers of iron on tungsten (110), beta = 0.124(1) over "
    "1e-1 > 1 - T/T_c > 4e-3, T_c = 221.1(1) K, by spin-polarized low-energy electron diffraction",
)
FERRENBERG = Source(
    "A. M. Ferrenberg, J. Xu and D. P. Landau, 'Pushing the limits of Monte Carlo simulations "
    "for the three-dimensional Ising model', Physical Review E 97, 043301 (2018)",
    where="the abstract: K_c = J/kT_c = 0.221 654 626(5) for the simple cubic lattice, from "
    "Wolff clusters on lattices of 16^3 to 1024^3 spins",
    url="https://arxiv.org/abs/1806.03558",
)
MALAKIS = Source(
    "A. Malakis, N. G. Fytas and G. Guelpinar, 'Critical Binder cumulant and universality: "
    "Fortuin-Kasteleyn clusters and order-parameter fluctuations', Physical Review E 89, "
    "042103 (2014); arXiv:1310.4911",
    where="Table I: U* = 0.61067(24) for the square lattice with periodic boundaries and "
    "aspect ratio 1, beside Kamieniarz and Bloete's transfer-matrix 0.61069 (1993)",
    url="https://arxiv.org/abs/1310.4911",
)

ISING = Dataset(
    "ISING",
    "The Ising model's exponent beta in real magnets, and its computed constants",
    TARONI,
    [
        measured("beta of K2CoF4", "0.123", "0.008", DIMENSIONLESS, K2COF4),
        measured("beta of Rb2CoF4", "0.119", "0.008", DIMENSIONLESS, RB2COF4),
        measured("beta of an iron monolayer on W(110)", "0.124", "0.001", DIMENSIONLESS, FE_ON_W110),
        measured(
            "critical coupling of the simple cubic lattice",
            "0.221654626",
            "0.000000005",
            DIMENSIONLESS,
            FERRENBERG,
            note="A computation: the model measured by Monte Carlo, with its statistical error.",
        ),
        measured(
            "critical Binder cumulant of the square torus",
            "0.61067",
            "0.00024",
            DIMENSIONLESS,
            MALAKIS,
            note="A computation: Swendsen and Wang's clusters on lattices up to 1024^2.",
        ),
    ],
    note="The magnets' exponents are measurements, each from neutron or electron diffraction; "
    "the two constants are computations, and are labelled so in every comparison.",
)
