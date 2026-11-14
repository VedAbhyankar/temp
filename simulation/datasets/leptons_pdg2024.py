"""The charged leptons' masses, as the Particle Data Group's 2024 leptons table prints them (docs/guides/data.md).

Read on 2026-10-19 from the saved copy of https://pdg.lbl.gov/2024/tables/rpp2024-sum-leptons.pdf (S. Navas et al.,
Phys. Rev. D 110, 030001 (2024)), page 1 (e, mu) and page 2 (tau), whose text layer was read by the tool that decodes
the PDF's streams. The table prints the masses in MeV/c^2:

    e:   0.51099895000 +- 0.00000000015 MeV
    mu:  105.6583755   +- 0.0000023   MeV
    tau: 1776.93       +- 0.09        MeV

The engine's masses are in kilograms (SI), so each is converted by 1 MeV/c^2 = 1.782 661 921 x 10^-30 kg, the factor
from the exact e and c: 1.602 176 634 x 10^-13 J divided by c^2 = (299 792 458 m/s)^2. The electron and muon agree with
the CODATA 2018 records of simulation/datasets/particles.py to the digits both print, which checks the factor.
"""

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, measured

KILOGRAM = Dimension(mass=1)

PDG_2024_LEPTONS = Source(
    "S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), leptons summary table",
    where="rpp2024-sum-leptons.pdf, page 1 (e, mu) and page 2 (tau), read 2026-10-19 from the saved copy",
    url="https://pdg.lbl.gov/2024/tables/rpp2024-sum-leptons.pdf",
)

LEPTON_MASSES = Dataset(
    "LEPTON_MASSES",
    "The electron's, the muon's and the tau's masses, PDG 2024, in kilograms",
    PDG_2024_LEPTONS,
    [
        measured("electron mass (PDG 2024)", "9.10938370157e-31", "0.000000002674e-31", KILOGRAM, PDG_2024_LEPTONS,
                 note="0.51099895000(15) MeV/c^2 converted"),
        measured("muon mass (PDG 2024)", "1.883531627e-28", "0.000000041e-28", KILOGRAM, PDG_2024_LEPTONS,
                 note="105.6583755(23) MeV/c^2 converted"),
        measured("tau mass (PDG 2024)", "3.167665448e-27", "0.0001604e-27", KILOGRAM, PDG_2024_LEPTONS,
                 note="1776.93(9) MeV/c^2 converted"),
    ],
    note="Read by tests/test_tier17b_running.py. The tau mass is not in the records before this one.",
)
