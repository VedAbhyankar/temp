"""The CKM matrix's measured elements and the PDG's first-row sum of them, for Tier 17d's first-row preset.

The values are the engine's records (engine/tier17d_standard_model/ckm.py holds the one copy); this module gives each
its source and standard uncertainty as the review prints it. Sources: S. Navas et al. (Particle Data Group), Phys. Rev. D
110, 030001 (2024), Quark-Mixing (CKM) Matrix review, revised April 2024: eqs. 12.7, 12.8, 12.12 and section 12.4.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier17d_standard_model import ckm
from simulation.data import Dataset, Measurement, Source

PDG_CKM = Source(
    "S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), Quark-Mixing (CKM) Matrix review, "
    "revised April 2024 by A. Ceccucci, Z. Ligeti and Y. Sakai",
    "eq. 12.7 |V_ud| = 0.97367 ± 0.00032; eq. 12.8 |V_us| = 0.22431 ± 0.00085; eq. 12.12 |V_ub| = (3.82 ± 0.20) × 10⁻³; "
    "section 12.4 first row 0.9984 ± 0.0007",
    "https://pdg.lbl.gov/2024/reviews/rpp2024-rev-ckm-matrix.pdf",
)


def _plain(label, value, sigma, note):
    return Measurement(label, decimal(f"{value:.8f}", DIMENSIONLESS), decimal(f"{sigma:.8f}", DIMENSIONLESS),
                       PDG_CKM, note, "stated")


CKM = Dataset(
    "ckm",
    "The CKM matrix's first row: the elements and the PDG's sum of them",
    PDG_CKM,
    [
        _plain("|V_ud|", *ckm.V_UD, "eq. 12.7, the superallowed 0⁺→0⁺ average"),
        _plain("|V_us|", *ckm.V_US, "eq. 12.8, the average of the K and τ determinations"),
        _plain("|V_ub|", *ckm.V_UB, "eq. 12.12, the inclusive and exclusive average"),
        _plain("first row, the PDG's sum of the elements", ckm.FIRST_ROW_PDG_GLOBAL.value,
               ckm.FIRST_ROW_PDG_GLOBAL.radius, "section 12.4, printed, from the independently measured elements: a 2.3 σ tension with unitarity"),
    ],
    note="The elements are the engine's records (ckm.py); the first row's sum is computed from them in the preset.",
)
