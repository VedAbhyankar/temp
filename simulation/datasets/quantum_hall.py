"""Integer quantum Hall resistance plateau and the von Klitzing constant R_K = h / e^2 (docs/guides/data.md).

K. v. Klitzing, G. Dorda, and M. Pepper, 'New Method for High-Accuracy Determination of the
Fine-Structure Constant Based on Quantized Hall Resistance', Phys. Rev. Lett. 45, 494-497 (1980).
Since the 2019 SI redefinition (exact h and e), R_K = h / e^2 = 25812.8074593045... ohm.
"""

from mathematics.core.quantity import Dimension
from simulation.epistemic.data import Dataset, Source, stated

OHM = Dimension(2, -3, mass=1, current=-2)

VON_KLITZING_1980 = Source(
    "K. v. Klitzing, G. Dorda, and M. Pepper, 'New Method for High-Accuracy Determination of the "
    "Fine-Structure Constant Based on Quantized Hall Resistance', Phys. Rev. Lett. 45, 494-497 (1980)",
    where="Silicon MOSFET Hall resistance plateaus at i = 2, 4, ... yielding R_H = h / (i e^2) "
    "with R_K near 25812.8 ohm",
    url="https://doi.org/10.1103/PhysRevLett.45.494",
)

SI_2019_RK = Source(
    "BIPM, The International System of Units (SI), 9th edition (2019); exact h = 6.62607015e-34 J s "
    "and exact e = 1.602176634e-19 C",
    where="exact derived value R_K = h / e^2 = 25812.8074593045 ohm",
    url="https://www.bipm.org/en/publications/si-brochure",
)

QUANTUM_HALL_1980 = Dataset(
    "QUANTUM_HALL_1980",
    "Integer quantum Hall resistance quantum R_K = h / e^2 (von Klitzing 1980 and SI 2019)",
    VON_KLITZING_1980,
    [
        stated(
            "von Klitzing Hall resistance quantum R_K (1980 benchmark)",
            "25812.8",
            OHM,
            VON_KLITZING_1980,
            note="First-plateau scale h / e^2 reported near 25812.8 ohm; stated with no sigma here.",
        ),
        stated(
            "exact SI 2019 von Klitzing constant h / e^2",
            "25812.8074593045",
            OHM,
            SI_2019_RK,
            note="Exact rational quotient of defined SI constants h and e^2, truncated to 15 digits.",
        ),
    ],
    note="Checks topological Landau-level quantization R_xy = h / (nu e^2) in two-dimensional electron gases.",
)
