"""The electroweak figures the standard model's calculators are set beside (Tier 17d): the Z-pole results of LEP,
the full Standard Model's Z width, the W mass's world average and CDF's value of 2022, and the inputs the tree
calculators read. Each figure as its source prints it, in MeV or GeV, with its standard uncertainty (A0.40).

Sources: LEP Electroweak Working Group et al., Physics Reports 427, 257 (2006), arXiv:hep-ex/0509008 (the journal
reference is not in the arXiv text and is marked unverified there); Particle Data Group, Review of Particle
Physics (rev. May 2026) and (2024); CDF Collaboration, Science 376, 170 (2022). The conventions: docs/DATA.md.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier17d_standard_model.constants import GEV
from simulation.data import Dataset, Measurement, Source

MEV = GEV * 0.001  # one mega-electronvolt, in joules, from the exact GeV of constants.py

LEP = Source(
    "ALEPH, DELPHI, L3, OPAL, SLD Collaborations, LEP Electroweak Working Group, SLD Electroweak and "
    "Heavy Flavour Groups, 'Precision electroweak measurements on the Z resonance', Physics Reports "
    "427, 257 (2006), arXiv:hep-ex/0509008 (journal reference unverified in the arXiv text)",
    "abstract (Γ_Z); Table 7.1 (Γ_inv, Γ_ℓℓ, the Standard Model Γ_inv of 501.7 MeV); eq. (7.7) (R_inv); "
    "eq. (7.8) (N_ν); eq. (7.11) (sin²θ_eff)",
    "https://arxiv.org/abs/hep-ex/0509008",
)
PDG_2026 = Source(
    "Particle Data Group, Review of Particle Physics (rev. May 2026), Electroweak model and constraints on "
    "new physics",
    "eq. (10.33) (m_W, world average without CDF); Table 10.4 (the Standard Model Γ_Z); eq. (10.41) (α_s(m_Z))",
    "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-standard-model.pdf",
)
PDG_2024 = Source(
    "Particle Data Group, Review of Particle Physics (2024), Electroweak model, section 10.2",
    "α̂(5)(M_Z)⁻¹ = 127.930 ± 0.008 (MS-bar)",
    "https://pdg.lbl.gov/2024/reviews/rpp2024-rev-standard-model.pdf",
)
CDF = Source(
    "CDF Collaboration, 'High-precision measurement of the W boson mass with the CDF II detector', "
    "Science 376, 170 (2022), doi:10.1126/science.abk1781",
    "abstract: m_W = 80.4335 ± 0.0094 GeV",
    "https://doi.org/10.1126/science.abk1781",
)


def _mev(label, value, sigma, source, note=""):
    return Measurement(label, decimal(value, DIMENSIONLESS) * MEV, decimal(sigma, DIMENSIONLESS) * MEV,
                       source, note, "stated")  # fmt: skip


def _gev(label, value, sigma, source, note=""):
    return Measurement(label, decimal(value, DIMENSIONLESS) * GEV, decimal(sigma, DIMENSIONLESS) * GEV,
                       source, note, "stated")  # fmt: skip


def _plain(label, value, sigma, source, note=""):
    return Measurement(label, decimal(value, DIMENSIONLESS), decimal(sigma, DIMENSIONLESS), source, note, "stated")


ELECTROWEAK = Dataset(
    "electroweak",
    "Z-pole and W-mass figures for the standard model's calculators",
    LEP,
    [
        _mev("Z total width", "2495.2", "2.3", LEP, "the LEP combination's Γ_Z, abstract"),
        _mev("invisible width", "499.0", "1.5", LEP, "LEP's combined Γ_inv, Table 7.1"),
        _mev("charged lepton width", "83.985", "0.086", LEP, "Γ_ℓℓ, lepton universality, Table 7.1"),
        Measurement("SM invisible width", decimal("501.7", DIMENSIONLESS) * MEV, None, LEP,
                    "the Standard Model's Γ_inv, as LEP quotes it: a statement, no uncertainty printed",
                    "unknown"),  # fmt: skip
        _plain("R_inv", "5.943", "0.016", LEP, "R_inv = Γ_inv/Γ_ℓℓ, eq. (7.7)"),
        _plain("N_nu", "2.9840", "0.0082", LEP, "LEP's number of light neutrino kinds, eq. (7.8)"),
        _mev("Z total width, full SM", "2494.56", "0.73", PDG_2026, "the Standard Model's Γ_Z, Table 10.4"),
        _gev("W mass, world average", "80.3625", "0.0077", PDG_2026, "eq. (10.33), without the CDF value"),
        _gev("W mass, CDF 2022", "80.4335", "0.0094", CDF),
        _plain("sin2 theta eff", "0.23153", "0.00016", LEP, "the effective leptonic angle, eq. (7.11)"),
        _plain("inverse alpha at m_Z", "127.930", "0.008", PDG_2024, "α(m_Z)⁻¹, MS-bar, PDG 2024"),
        _plain("alpha_s at m_Z", "0.1177", "0.0009", PDG_2026, "α_s(m_Z), eq. (10.41)"),
    ],
    note="Each measurement carries its own source; the figures are copied as printed and converted in code.",
)
