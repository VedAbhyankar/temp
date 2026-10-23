"""Mercury's orbit and the perihelion residual that Tier 15b's preset sets its run beside.

Conventions: docs/guides/data.md. The elements are the JPL mean elements at the J2000 epoch, read from the
repository's copy of the table (simulation/datasets/files/jpl_approx_pos.txt, Table 1, 1800 to 2050).
The residual is Clemence's remaining difference of 1947, as Berche and Medina print it (arXiv:2402.04643,
Table 2); the APS page of Clemence's paper is behind a challenge and was not read.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from engine.tier5_gravitation.units import GM as GM_DIMENSION
from simulation.data import Dataset, Source, measured, stated

JPL = Source(
    "E. M. Standish and J. G. Williams, 'Approximate Positions of the Planets', JPL Solar System "
    "Dynamics, Table 1 (mean Keplerian elements, 1800 AD to 2050 AD, mean ecliptic and equinox of J2000)",
    where="Mercury: a = 0.38709927 au, e = 0.20563593 at the J2000 epoch; the table's rates and its "
    "3000 BC to 3000 AD alternative (a = 0.38709843 au, e = 0.20563661) are not used. The two "
    "alternatives change the advance by 2.5 parts in 10^6, which is 10^-4 arcseconds a century",
    url="https://ssd.jpl.nasa.gov/planets/approx_pos.html",
)
IAU_2015 = Source(
    "L. Prsa et al., 'Nominal values for selected solar and planetary quantities: IAU 2015 "
    "Resolution B3', Astronomical Journal 152, 41 (2016)",
    where="the Sun's nominal GM = 1.3271244 × 10^20 m^3 s^-2; Tier 5's SUN_GM carries the figure to "
    "twelve digits",
    url="https://doi.org/10.3847/0004-6256/152/2/41",
)
CLEMENCE = Source(
    "G. M. Clemence, 'The relativity effect in planetary motions', Reviews of Modern Physics 19, "
    "361-364 (1947)",
    where="Table 2: the observed advance 5599.74 ± 0.41 a century, the general precession 5025.645 "
    "± 0.50, the computed total 5557.18 ± 0.85 (general precession plus the planets, 531.54 ± 0.69), and the remaining difference 42.56 ± 0.94. "
    "Read as Berche and Medina print the table (arXiv:2402.04643, Table 2); the paper itself unread",
    url="https://doi.org/10.1103/RevModPhys.19.361",
)
PARK = Source(
    "R. S. Park et al., 'Precession of Mercury's perihelion from ranging to the MESSENGER spacecraft', "
    "Astronomical Journal 153, 121 (2017)",
    where="the general-relativistic contribution, 42.9799 a century, as Wikipedia's Tests of general "
    "relativity cites it; the paper itself unread",
    url="https://doi.org/10.3847/1538-3881/aa5be2",
)

MERCURY_SEMI_MAJOR_AXIS = "0.38709927"  # au, JPL Table 1 (J2000)
MERCURY_ECCENTRICITY = "0.20563593"  # JPL Table 1 (J2000)

MERCURY_PERIHELION = Dataset(
    "MERCURY_PERIHELION",
    "Mercury's orbit and the perihelion residual after the planets",
    JPL,
    [
        stated("Mercury's semi-major axis, J2000", MERCURY_SEMI_MAJOR_AXIS, DIMENSIONLESS, JPL,
               note="In astronomical units; 149 597 870 700 m exactly (IAU 2012 B2)."),  # fmt: skip
        stated("Mercury's eccentricity, J2000", MERCURY_ECCENTRICITY, DIMENSIONLESS, JPL),
        stated("the Sun's GM, IAU 2015 nominal", "1.3271244e20", GM_DIMENSION, IAU_2015,
               note="A nominal conversion constant, exact by definition and no measurement; the code reads "
               "Tier 5's SUN_GM (IERS Conventions 2010, Table 1.1); this row is read by no code."),  # fmt: skip
        measured("Clemence's advance from the planets", "531.54", "0.69", DIMENSIONLESS, CLEMENCE,
                 note="Arcseconds a century: the computed total 5557.18 ± 0.85 less the general precession "
                 "5025.645 ± 0.50, as Berche and Medina print it; read as a standard uncertainty."),  # fmt: skip
        measured(
            "Mercury's perihelion advance not explained by the planets", "42.56", "0.94",
            DIMENSIONLESS, CLEMENCE,
            note="Arcseconds a century: the observed 5599.74 less precession 5025.645 less the "
            "planets, 531.54 ± 0.69. Read as standard uncertainties (Berche and Medina's reading of "
            "Clemence's ±). General relativity's 42.98 (Park et al. 2017, 42.9799) agrees with it "
            "within 0.5 σ.",
        ),
    ],
    note="Clemence (1947) through Berche and Medina (2024); Park et al. (2017) for the relativistic figure.",
)
