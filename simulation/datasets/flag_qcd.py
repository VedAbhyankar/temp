"""Flavour Lattice Averaging Group (FLAG) lattice QCD strong coupling constant alpha_s(M_Z) (docs/guides/data.md).

Y. Aoki et al. (Flavour Lattice Averaging Group), 'FLAG Review 2024', arXiv:2411.04268 (2024)
(superseding FLAG Review 2021, Eur. Phys. J. C 82, 869, 2022, arXiv:2111.09849).
Lattice QCD world average: alpha_s(M_Z) = 0.1183 +- 0.0007 (5 active quark flavours, MS-bar scheme).
"""

from mathematics.core.quantity import DIMENSIONLESS
from simulation.epistemic.data import Dataset, Source, measured

FLAG_2024 = Source(
    "Y. Aoki et al. (Flavour Lattice Averaging Group), 'FLAG Review 2024', arXiv:2411.04268 (2024)",
    where="strong coupling summary: 5-flavour MS-bar lattice QCD average alpha_s(M_Z) = 0.1183(7)",
    url="https://arxiv.org/abs/2411.04268",
)

FLAG_QCD_2024 = Dataset(
    "FLAG_QCD_2024",
    "FLAG 2024 lattice QCD world average of the strong coupling alpha_s(M_Z)",
    FLAG_2024,
    [
        measured(
            "strong coupling alpha_s(M_Z) (FLAG 2024 lattice average)",
            "0.1183",
            "0.0007",
            DIMENSIONLESS,
            FLAG_2024,
            note="Printed 0.1183(7) in MS-bar at M_Z with n_f = 5 active flavours.",
        ),
    ],
    note="Benchmarks Tier 17c two-loop QCD beta-function running in simulation/solvers/qft_rg.py.",
)
