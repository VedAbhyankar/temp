"""The baryon octet's masses and the light quark masses, for Tier 17d's Gell-Mann–Okubo preset.

The values are the engine's records (engine/tier17d_standard_model/octet.py holds the one copy, read from the PDG 2024
baryon and quark summary tables); this module gives each its source and standard uncertainty in MeV.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier17d_standard_model import octet
from engine.tier17d_standard_model.constants import GEV
from simulation.data import Dataset, Measurement, Source

MEV = GEV * 0.001  # one mega-electronvolt, in joules

PDG_BARYON = Source(
    "S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), baryon and quark summary tables",
    "printed masses of the N, Λ, Σ and Ξ multiplets (MeV) and of the light quarks (MS-bar at 2 GeV)",
    "https://pdg.lbl.gov/2024/tables/rpp2024-sum-baryons.pdf",
)

_LABELS = {
    "p": "proton", "n": "neutron", "Lambda": "Λ", "Sigma+": "Σ⁺", "Sigma0": "Σ⁰", "Sigma-": "Σ⁻",
    "Xi0": "Ξ⁰", "Xi-": "Ξ⁻",
}  # fmt: skip


def _mev(label, value, sigma, note):
    return Measurement(label, decimal(f"{value:.8f}", DIMENSIONLESS) * MEV,
                       decimal(f"{sigma:.10f}", DIMENSIONLESS) * MEV, PDG_BARYON, note, "stated")  # fmt: skip


OCTET = Dataset(
    "octet",
    "The baryon octet's masses and the light quark masses",
    PDG_BARYON,
    [_mev(_LABELS[name], value, sigma, "PDG 2024 baryon summary table, as printed")
     for name, (value, sigma) in octet.MASSES_MEV.items()]  # fmt: skip
    + [
        _mev("(m_u + m_d)/2, MS-bar at 2 GeV", *octet.M_UD_MEV, "PDG 2024 quark summary table"),
        _mev("m_s, MS-bar at 2 GeV", *octet.M_S_MEV, "PDG 2024 quark summary table"),
    ],
    note="The values are the engine's records (octet.py); the relation's residual and model error are computed there.",
)
