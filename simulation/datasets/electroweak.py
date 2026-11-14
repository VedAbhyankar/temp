"""The electroweak figures the standard model's calculators are set beside (Tier 17d): the Z-pole results of LEP,
the full Standard Model's Z width, the W mass's world average and CDF's value of 2022, and the inputs the tree
calculators read. Each figure as its source prints it, in MeV or GeV, with its standard uncertainty (A0.40).

Sources: LEP Electroweak Working Group et al., Physics Reports 427, 257 (2006), arXiv:hep-ex/0509008 (the journal
reference is not in the arXiv text and is marked unverified there); Particle Data Group, Review of Particle
Physics (rev. May 2026) and (2024); CDF Collaboration, Science 376, 170 (2022). The conventions: docs/guides/data.md.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier17d_standard_model.constants import ALPHA_S_Z_SIGMA_TEXT, ALPHA_S_Z_TEXT, GEV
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
    "eq. (10.24) (G_F); eq. (10.28) (m_Z); Table 10.2 (sin²θ in three schemes); eq. (10.33) (m_W, world average "
    "without CDF); eq. (10.38) (m_b); eq. (10.41) (α_s(m_Z)); eq. (10.42b) (A₀); Table 10.4 (the Standard Model "
    "Γ_Z); section 10.4.7 and its ref. [215] (the reanalysed luminosity: Γ_Z, N_ν)",
    "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-standard-model.pdf",
)
PDG_2024 = Source(
    "Particle Data Group, Review of Particle Physics (2024), Electroweak model, section 10.2",
    "α̂(5)(M_Z)⁻¹ = 127.930 ± 0.008 (MS-bar)",
    "https://pdg.lbl.gov/2024/reviews/rpp2024-rev-standard-model.pdf",
)
QCD_2024 = Source(
    "Particle Data Group, Review of Particle Physics (2024), QCD review (revised August 2023), section 9.4.8",
    "α_s(m_Z²) = 0.1180 ± 0.0009, the world average as printed (read from the review's PDF)",
    "https://pdg.lbl.gov/2024/reviews/rpp2024-rev-qcd.pdf",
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
        _plain("alpha_s at m_Z", ALPHA_S_Z_TEXT, ALPHA_S_Z_SIGMA_TEXT, QCD_2024,
               "α_s(m_Z²), section 9.4.8: the record constants.py reads"),  # fmt: skip
        _plain("Fermi constant, GeV^-2", "1.1663785e-5", "0.0000006e-5", PDG_2026, "G_F, eq. (10.24)"),
        _gev("Z mass", "91.1876", "0.0021", PDG_2026, "m_Z c², eq. (10.28), the LEP 1 combination"),
        _plain("sin2 theta, on-shell", "0.22342", "0.00009", PDG_2026, "1 - m_W²/m_Z², Table 10.2"),
        _plain("sin2 theta, MS-bar", "0.23122", "0.00006", PDG_2026, "at m_Z, Table 10.2"),
        _gev("b quark mass", "4.183", "0.004", PDG_2026, "m_b(m_b), MS-bar, eq. (10.38)"),
        _gev("A0", "37.28038", "0.000005", PDG_2026,
             "A₀ = (πα(0)/√2 G_F)^½, eq. (10.42b), printed with no uncertainty: half its last digit, a bound"),
        _mev("Z total width, reanalysed luminosity", "2495.5", "2.3", PDG_2026, "section 10.4.7, ref. [215]"),
        _plain("N_nu, reanalysed luminosity", "2.9963", "0.0074", PDG_2026, "section 10.4.7, ref. [215]"),
        _plain("SM neutrino to charged lepton width ratio", "1.99125", "0.00083", LEP,
               "the Standard Model's Γ_νν/Γ_ℓℓ, as the LEP paper quotes it"),
    ],
    note="Each measurement carries its own source; the figures are copied as printed and converted in code.",
)
