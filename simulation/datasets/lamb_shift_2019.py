"""Precision atomic hydrogen n = 2 Lamb shift and proton charge radius (Bezginov et al. 2019) (docs/guides/data.md).

N. Bezginov, T. Valdez, M. Horbatsch, A. Marsman, A. C. Vutha, and E. A. Hessels,
'A measurement of the atomic hydrogen Lamb shift and the proton charge radius',
Science 365, 1007-1012 (2019), doi:10.1126/science.aau7807.
Measured proton rms charge radius r_p = 0.833 +- 0.010 fm from the 2S_1/2 - 2P_1/2 FOSOF interval.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, Dimension
from simulation.epistemic.data import Dataset, Source, measured

HERTZ = Dimension(0, -1)

BEZGINOV_2019 = Source(
    "N. Bezginov, T. Valdez, M. Horbatsch, A. Marsman, A. C. Vutha, and E. A. Hessels, "
    "'A measurement of the atomic hydrogen Lamb shift and the proton charge radius', "
    "Science 365, 1007-1012 (2019)",
    where="abstract and Table 1: n = 2 Lamb shift 1057829.8(3.2) kHz and extracted proton "
    "charge radius r_p = 0.833(10) fm",
    url="https://doi.org/10.1126/science.aau7807",
)

LAMB_SHIFT_2019 = Dataset(
    "LAMB_SHIFT_2019",
    "Atomic hydrogen n = 2 Lamb shift (FOSOF) and proton charge radius (Bezginov et al. 2019)",
    BEZGINOV_2019,
    [
        measured(
            "hydrogen 2S_1/2 - 2P_1/2 Lamb shift frequency",
            "1057829800",
            "3200",
            HERTZ,
            BEZGINOV_2019,
            note="1057829.8 +- 3.2 kHz converted to Hz.",
        ),
        measured(
            "proton rms charge radius r_p",
            "8.33e-16",
            "0.10e-16",
            METRE,
            BEZGINOV_2019,
            note="0.833 +- 0.010 fm converted to metres; agrees with muonic hydrogen.",
        ),
    ],
    note="Precision QED benchmark complementing BETHE_1947 and HYDROGEN_LEVELS.",
)
