"""First observation of Bose-Einstein condensation in dilute rubidium-87 vapour (docs/guides/data.md).

M. H. Anderson, J. R. Ensher, M. R. Matthews, C. E. Wieman, and E. A. Cornell, 'Observation of
Bose-Einstein Condensation in a Dilute Atomic Vapor', Science 269, 198-201 (1995),
doi:10.1126/science.269.5221.198. Condensate onset occurred near 170 nK with roughly 2000 atoms.
"""

from mathematics.core.quantity import DIMENSIONLESS, Dimension
from simulation.epistemic.data import Dataset, Source, stated

KELVIN = Dimension(temperature=1)

ANDERSON_1995 = Source(
    "M. H. Anderson, J. R. Ensher, M. R. Matthews, C. E. Wieman, and E. A. Cornell, 'Observation of "
    "Bose-Einstein Condensation in a Dilute Atomic Vapor', Science 269, 198-201 (1995)",
    where="abstract and text: Bose-Einstein condensate onset near 170 nK in a magnetically trapped "
    "cloud of rubidium-87 atoms",
    url="https://doi.org/10.1126/science.269.5221.198",
)

BEC_RUBIDIUM_1995 = Dataset(
    "BEC_RUBIDIUM_1995",
    "Rubidium-87 Bose-Einstein condensation onset temperature and atom count (JILA 1995)",
    ANDERSON_1995,
    [
        stated(
            "condensate onset temperature T_c for trapped Rb-87",
            "1.7e-7",
            KELVIN,
            ANDERSON_1995,
            note="Printed as approximately 170 nK; held as a statement with no printed sigma.",
        ),
        stated(
            "condensate atom count near onset",
            "2000",
            DIMENSIONLESS,
            ANDERSON_1995,
            note="Printed as approximately 2000 condensed Rb-87 atoms in the initial condensate peak.",
        ),
    ],
    note="Tests Tier 14d Bose-Einstein condensation critical temperature k_B T_c = hbar omega (N / zeta(3))^(1/3).",
)
