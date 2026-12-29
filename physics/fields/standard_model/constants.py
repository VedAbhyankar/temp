"""The standard model's tree-level inputs, each as a Quantity in SI (A0.6).

Energies are in joules: one GeV is GEV joules, exact (the SI definition of the elementary
charge). A mass enters as its rest energy, m c² (Tier 13b, A13.6).

- FERMI_CONSTANT: G_F = 1.1663785(6) × 10⁻⁵ GeV⁻², PDG 2026, Electroweak model, eq. (10.24).
- Z_REST_ENERGY: m_Z c² = 91.1876 ± 0.0021 GeV, PDG 2026, eq. (10.28), the LEP 1 combination.
- SIN2_THETA_W: the effective leptonic angle sin²θ_eff = 0.23153 ± 0.00016, measured by LEP and
  SLD from the Z-pole asymmetries (arXiv:hep-ex/0509008, eq. 7.11). It is defined by the ratio of
  the couplings at the Z pole, g_V/g_A = 1 − 4|Q| sin²θ_eff, the form the widths take, so the Z's
  widths use it. PDG 2026, Table 10.2, gives the other schemes from it: the MS-bar 0.23122 ± 0.00006
  and the on-shell 1 − m_W²/m_Z² = 0.22342 ± 0.00009. The schemes agree at tree level and differ
  by the loops; Γ_Z at tree level is 2480.5 MeV with the effective angle, 2481.3 MeV with the
  MS-bar one, 2502.4 MeV with the on-shell one.
- ALPHA_S_Z: α_s(m_Z²) = 0.1180 ± 0.0009, PDG 2024 QCD review, section 9.4.8 (read). The value 0.1177 that
  this module held before cited PDG 2026 eq. (10.41), which could not be read; see docs/guides/data.md.
- ALPHA_MZ: α̂⁽⁵⁾(m_Z)⁻¹ = 127.930 ± 0.008, MS-bar, PDG 2024, Electroweak model, section 10.2.

The printed uncertainties are not carried in these Quantities; they are stated where the
widths' sensitivity to them is tested (tests/test_tier17d_widths.py).
"""

TIER = (17, "d")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, decimal
from physics.kinematics.records import CODATA_2022
from mathematics.core.units_energy import JOULE

GEV = decimal("1.602176634e-10", JOULE)  # one giga-electronvolt in joules, exact
FERMI_CONSTANT = decimal("1.1663785e-5", DIMENSIONLESS) / (GEV * GEV)  # G_F, in J⁻²
Z_REST_ENERGY = decimal("91.1876", DIMENSIONLESS) * GEV  # m_Z c², in J
SIN2_THETA_W = decimal("0.23153", DIMENSIONLESS)  # sin²θ_eff, LEP and SLD, a number
ALPHA_S_Z_TEXT = "0.1180"  # α_s(m_Z²), PDG 2024 QCD review, section 9.4.8 (read); the one record of this value
ALPHA_S_Z_SIGMA_TEXT = "0.0009"  # its standard uncertainty, the same printed value
ALPHA_S_Z = decimal(ALPHA_S_Z_TEXT, DIMENSIONLESS)  # α_s(m_Z), a number
ALPHA_S_Z_SIGMA = decimal(ALPHA_S_Z_SIGMA_TEXT, DIMENSIONLESS)  # σ of α_s(m_Z)
ALPHA_MZ = decimal("1", DIMENSIONLESS) / decimal("127.930", DIMENSIONLESS)  # α(m_Z), MS-bar, PDG 2024
ALPHA_ZERO = CODATA_2022["fine-structure constant"].value  # α(0), CODATA 2022, from Tier 0's record
