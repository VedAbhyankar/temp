"""How fast gravitation travels, as it was bounded: Laplace's lower limit of 1805 on a pull
carried by a finite stream, and the arrival of GW170817's gravitational waves and of its
gamma rays together (D11c.8, D11c.9), the data Tier 11c sets beside a pull that acts at once
and one that goes at light's speed.

Both figures are copied as search summaries print them; neither paper's own text has been
read, and docs/sources/TO_READ.md lists both. A bound on a speed is an upper limit on a
ratio: Laplace's, on c / c_g; the gravitational-wave bound, on |c_g - c| / c. Conventions:
docs/DATA.md.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from simulation.data import Dataset, Source, upper_limit

ONE = decimal("1", DIMENSIONLESS)

LAPLACE_1805 = Source(
    "P.-S. Laplace, Traité de mécanique céleste, Vol. IV (1805), Book X, ch. VII",
    where="the speed of gravity at least 7 million times light's, were gravity carried by a "
    "stream of finite speed, from the Moon's secular acceleration (as S. Carlip, 'Aberration "
    "and the speed of gravity', Phys. Lett. A 267, 81 (2000), arXiv gr-qc/9909087, quotes it; "
    "Laplace's own pages to read)",
)
GW170817 = Source(
    "B. P. Abbott et al. (LIGO Scientific Collaboration, Virgo Collaboration, Fermi GBM, "
    "INTEGRAL and others), 'Gravitational waves and gamma-rays from a binary neutron star "
    "merger: GW170817 and GRB 170817A', Astrophys. J. Lett. 848, L13 (2017)",
    where="the gamma rays came 1.74 +- 0.05 s after the waves, and the speed of gravitational "
    "waves lies within -3e-15 and +7e-16 of c, as search summaries give it (the paper's own "
    "sentence and its assumptions about the emission delay to read)",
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
            note="the speed at least 7e6 c, as a ratio below 1/7e6; it limits a pull toward "
            "the source's retarded place, which Laplace's lunar argument assumed",
        ),
        upper_limit(
            "GW170817: |c_g - c| / c of gravitational waves",
            "0.000000000000003",
            "",
            DIMENSIONLESS,
            GW170817,
            note="the larger of the two sides, -3e-15 and +7e-16, read as a bound on the size; "
            "it limits the speed of waves; a steady pull's direction is another matter",
        ),
    ],
    note="Both figures wait for their papers to be read (docs/sources/TO_READ.md).",
)
