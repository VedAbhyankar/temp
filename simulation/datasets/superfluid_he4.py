"""Superfluid helium-4 lambda-point specific heat critical exponent alpha in microgravity (docs/guides/data.md).

J. A. Lipa, J. A. Nissen, D. A. Stricker, D. R. Swanson, and T. C. P. Chui, 'Specific heat of liquid
helium in zero gravity very near the lambda point', Phys. Rev. B 68, 174518 (2003),
doi:10.1103/PhysRevB.68.174518. Space Shuttle Columbia microgravity measurement avoiding hydrostatic
pressure broadening: alpha = -0.0127 +- 0.0003.
"""

from mathematics.core.quantity import DIMENSIONLESS, Dimension
from simulation.epistemic.data import Dataset, Source, measured, stated

KELVIN = Dimension(temperature=1)

LIPA_2003 = Source(
    "J. A. Lipa, J. A. Nissen, D. A. Stricker, D. R. Swanson, and T. C. P. Chui, 'Specific heat of "
    "liquid helium in zero gravity very near the lambda point', Phys. Rev. B 68, 174518 (2003)",
    where="abstract: critical exponent alpha = -0.0127 +- 0.0003 in the 3D XY O(2) universality class",
    url="https://doi.org/10.1103/PhysRevB.68.174518",
)

SUPERFLUID_HE4_LAMBDA = Dataset(
    "SUPERFLUID_HE4_LAMBDA",
    "Liquid helium-4 lambda transition critical exponent alpha in zero gravity (Lipa et al. 2003)",
    LIPA_2003,
    [
        measured(
            "specific-heat critical exponent alpha (3D XY class)",
            "-0.0127",
            "0.0003",
            DIMENSIONLESS,
            LIPA_2003,
            note="Microgravity measurement down to |T - T_lambda| ~ 2 nK; tests 3D O(2) RG predictions.",
        ),
        stated(
            "saturated-vapour lambda temperature T_lambda of He-4",
            "2.1768",
            KELVIN,
            LIPA_2003,
            note="Standard reference transition temperature at saturated vapour pressure, stated.",
        ),
    ],
    note="Benchmark for 3D O(2) critical exponents alongside the 2D/3D Ising records.",
)
