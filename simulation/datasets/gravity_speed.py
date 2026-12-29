"""How fast gravitation travels, as it was bounded: Laplace's lower limit of 1805 on the speed
of a pull carried by a fluid, and the arrival of GW170817's gravitational waves and of its gamma
rays together (D11c.8, D11c.9), the data Tier 11c sets beside a pull that acts at once and one
that goes at light's speed.

Both figures are read in their sources: Laplace's in the scan of his Traité IV, the
gravitational-wave bound in the published paper (its arXiv copy, 1710.05834). A bound on a
speed is an upper limit on a ratio: Laplace's, on c / c_g; the gravitational-wave bound, on
|c_g - c| / c. Conventions: docs/guides/data.md.
"""

from mathematics.core.quantity import DIMENSIONLESS, decimal
from simulation.epistemic.data import Dataset, Source, upper_limit

ONE = decimal("1", DIMENSIONLESS)

LAPLACE_1805 = Source(
    "P.-S. Laplace, Traité de mécanique céleste, Tome IV (Paris, Courcier, an XIII = 1805), "
    "Livre X, ch. VII, no. 22, pp. 325-326",
    where="'on trouve la vitesse du fluide gravifique environ sept millions de fois plus grande "
    "que celle de la lumière', were the Moon's whole secular equation, 31.424757'',"
    " due to the fluid's finite speed; since it is due almost wholly to the change in the Earth's "
    "eccentricity (Livre VI), 'on doit supposer au fluide gravifique, une vitesse au moins cent "
    "millions de fois plus grande que celle de la lumière' (read in the scan; the preface, "
    "p. xxvi, and the contents, p. xxxix, say the same)",
    url="https://archive.org/details/traitdemcaniquec04lapl",
)
GW170817 = Source(
    "B. P. Abbott et al. (LIGO Scientific Collaboration, Virgo Collaboration, Fermi GBM and "
    "INTEGRAL), 'Gravitational waves and gamma-rays from a binary neutron star merger: GW170817 "
    "and GRB 170817A', Astrophys. J. Lett. 848, L13 (2017), section 4.1, eq. (1), p. 6",
    where="-3e-15 <= dv / v_EM <= +7e-16, dv = v_GW - v_EM, from the gamma rays' lag of "
    "(+1.74 +- 0.05) s over D = 26 Mpc, the lower end of the 90% credible interval of the "
    "distance; the upper side assumes the two left together, the lower side the gamma rays "
    "10 s after the waves (read in the paper, arXiv 1710.05834)",
    url="https://doi.org/10.3847/2041-8213/aa920c",
)

GRAVITY_SPEED = Dataset(
    "GRAVITY_SPEED",
    "Limits on the speed of gravitation",
    LAPLACE_1805,
    [
        upper_limit(
            "Laplace 1805: c / c_g of a pull carried by a finite stream",
            ONE / decimal("7000000", DIMENSIONLESS),
            "",
            DIMENSIONLESS,
            LAPLACE_1805,
            note="the speed at least 7e6 c, as a ratio below 1/7e6: the bound that asks only that "
            "the fluid's effect not exceed the whole secular equation, 31.424757'' centesimal in a "
            "century (10.18'' sexagesimal), light's speed entering through the aberration, 62.5'' "
            "centesimal (20.25''); Laplace's own "
            "'au moins cent millions' rests on his lunar theory taking almost all of it. His model "
            "is the impulse of a fluid streaming toward the attracting body, whose aberration in "
            "the attracted body's motion brakes it; a pull aimed at the retarded place is another "
            "model, set beside this bound by analogy: both add a part F v / c_g across the line "
            "of centres, the fluid's against the motion and the retarded place's with it",
        ),
        upper_limit(
            "GW170817: |c_g - c| / c of gravitational waves",
            "0.000000000000003",
            "D at the lower end of its 90% credible interval; emission 0 to 10 s apart assumed",
            DIMENSIONLESS,
            GW170817,
            note="the larger of the two sides, -3e-15 and +7e-16, read as a bound on the size; "
            "it limits the speed of waves; a steady pull's direction is another matter",
        ),
    ],
    note="Both figures read in their sources (docs/project/sources/TO_READ.md, D11c.8 and D11c.9, closed).",
)
