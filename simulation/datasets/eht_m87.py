"""Event Horizon Telescope shadow ring measurements of M87* (2019) and Sgr A* (2022) (docs/guides/data.md).

M87* figures are from Event Horizon Telescope Collaboration, ApJL 875, L1 (2019), doi:10.3847/2041-8213/ab0ec7.
Sgr A* figures are from Event Horizon Telescope Collaboration, ApJL 930, L12 (2022), doi:10.3847/2041-8213/ac6674.
Angles are stored in radians (1 microarcsecond = pi / (180 * 3600 * 1e6) rad = 4.84813681109536e-12 rad).
"""

from mathematics.core.quantity import DIMENSIONLESS
from simulation.epistemic.data import Dataset, Source, measured

EHT_M87_2019 = Source(
    "Event Horizon Telescope Collaboration (K. Akiyama et al.), 'First M87 Event Horizon Telescope "
    "Results. I. The Shadow of the Supermassive Black Hole', ApJL 875, L1 (2019)",
    where="abstract and Section 1: ring diameter 42 +- 3 microarcseconds; central mass "
    "(6.5 +- 0.7) x 10^9 solar masses",
    url="https://doi.org/10.3847/2041-8213/ab0ec7",
)

EHT_SGRA_2022 = Source(
    "Event Horizon Telescope Collaboration (K. Akiyama et al.), 'First Sagittarius A* Event Horizon "
    "Telescope Results. I. The Shadow of the Supermassive Black Hole in the Center of the Milky Way', "
    "ApJL 930, L12 (2022)",
    where="abstract: ring diameter 51.8 +- 2.3 microarcseconds (68% credible interval) for a "
    "black hole of mass ~4 x 10^6 solar masses",
    url="https://doi.org/10.3847/2041-8213/ac6674",
)

EHT_BLACK_HOLES = Dataset(
    "EHT_BLACK_HOLES",
    "Event Horizon Telescope black hole shadow ring diameters for M87* (2019) and Sgr A* (2022)",
    EHT_M87_2019,
    [
        measured(
            "M87* bright emission ring diameter (rad)",
            "2.03621746e-10",
            "0.14544410e-10",
            DIMENSIONLESS,
            EHT_M87_2019,
            note="42 +- 3 microarcseconds converted by 1 uas = 4.848136811e-12 rad.",
        ),
        measured(
            "M87* black hole mass in billions of solar masses",
            "6.5",
            "0.7",
            DIMENSIONLESS,
            EHT_M87_2019,
            note="(6.5 +- 0.7) x 10^9 M_sun inferred from GRMHD image-library comparison.",
        ),
        measured(
            "Sgr A* bright emission ring diameter (rad)",
            "2.51133487e-10",
            "0.11150715e-10",
            DIMENSIONLESS,
            EHT_SGRA_2022,
            note="51.8 +- 2.3 microarcseconds (68% credible interval) converted to radians.",
        ),
    ],
    note="Tests Kerr and Schwarzschild shadow scaling theta_shadow = 2 sqrt(27) G M / (c^2 D) across "
    "three orders of magnitude in black hole mass.",
)
