"""Higgs boson mass measurements from LHC Run 1 and PDG 2024 (docs/guides/data.md).

ATLAS and CMS Collaborations, Phys. Rev. Lett. 114, 191803 (2015), doi:10.1103/PhysRevLett.114.191803:
m_H = 125.09 +- 0.24 GeV/c^2 (stat and sys combined in quadrature from 0.21 stat, 0.11 sys).
Particle Data Group (S. Navas et al., Phys. Rev. D 110, 030001, 2024):
m_H = 125.20 +- 0.11 GeV/c^2.
Converted to SI kilograms by 1 GeV/c^2 = 1.782661921e-27 kg (exact e and c).
"""

from mathematics.core.quantity import Dimension
from simulation.epistemic.data import Dataset, Source, measured

KILOGRAM = Dimension(mass=1)

ATLAS_CMS_2015 = Source(
    "G. Aad et al. (ATLAS and CMS Collaborations), 'Combined Measurement of the Higgs Boson Mass in "
    "pp Collisions at sqrt(s) = 7 and 8 TeV with the ATLAS and CMS Experiments', Phys. Rev. Lett. "
    "114, 191803 (2015)",
    where="abstract: m_H = 125.09 +- 0.21 (stat) +- 0.11 (syst) GeV = 125.09 +- 0.24 GeV",
    url="https://doi.org/10.1103/PhysRevLett.114.191803",
)

PDG_2024_HIGGS = Source(
    "S. Navas et al. (Particle Data Group), 'Review of Particle Physics', Phys. Rev. D 110, 030001 "
    "(2024)",
    where="Higgs boson summary table: world average m_H = 125.20 +- 0.11 GeV/c^2",
    url="https://doi.org/10.1103/PhysRevD.110.030001",
)

HIGGS_LHC = Dataset(
    "HIGGS_LHC",
    "Higgs boson mass from ATLAS+CMS Run 1 (2015) and PDG 2024 world average",
    PDG_2024_HIGGS,
    [
        measured(
            "Higgs boson mass (ATLAS+CMS Run 1, 2015)",
            "2.22993180e-25",
            "0.00427839e-25",
            KILOGRAM,
            ATLAS_CMS_2015,
            note="125.09 +- 0.24 GeV/c^2 converted to kg by 1.782661921e-27 kg / (GeV/c^2).",
        ),
        measured(
            "Higgs boson mass (PDG 2024 average)",
            "2.23189273e-25",
            "0.00196093e-25",
            KILOGRAM,
            PDG_2024_HIGGS,
            note="125.20 +- 0.11 GeV/c^2 converted to kg; fixes quartic coupling lambda = m_H^2 / (2 v^2).",
        ),
    ],
    note="Anchors Tier 17d electroweak symmetry breaking and scalar self-coupling checks.",
)
