"""Positive muon anomalous magnetic moment a_mu from Fermilab Runs 1-3 (docs/guides/data.md).

D. P. Aguillard et al. (Muon g-2 Collaboration), 'Measurement of the Positive Muon Anomalous Magnetic
Moment to 0.20 ppm', Phys. Rev. Lett. 131, 161802 (2023), doi:10.1103/PhysRevLett.131.161802.
Combined Fermilab measurement: a_mu(FNAL) = 116 592 055(24) x 10^-11 (0.20 ppm).
"""

from mathematics.core.quantity import DIMENSIONLESS
from simulation.epistemic.data import Dataset, Source, measured

FERMILAB_MUON_G2_2023 = Source(
    "D. P. Aguillard et al. (Muon g-2 Collaboration), 'Measurement of the Positive Muon Anomalous "
    "Magnetic Moment to 0.20 ppm', Phys. Rev. Lett. 131, 161802 (2023)",
    where="abstract: combined Fermilab result a_mu(FNAL) = 116 592 055(24) x 10^-11 (0.20 ppm)",
    url="https://doi.org/10.1103/PhysRevLett.131.161802",
)

MUON_G2_2023 = Dataset(
    "MUON_G2_2023",
    "Fermilab Muon g-2 combined Run 1-3 measurement of the positive muon anomaly a_mu = (g - 2)/2",
    FERMILAB_MUON_G2_2023,
    [
        measured(
            "muon magnetic anomaly a_mu (FNAL 2023)",
            "0.00116592055",
            "0.00000000024",
            DIMENSIONLESS,
            FERMILAB_MUON_G2_2023,
            note="Printed 116 592 055(24) x 10^-11; 0.20 ppm total standard uncertainty.",
        ),
    ],
    note="Set beside the Schwinger leading term alpha / (2 pi) and higher-order QED + hadronic + weak terms.",
)
