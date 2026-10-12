"""The standard model's tree-level inputs, each as a Quantity in SI (A0.6).

Energies are in joules: one GeV is GEV joules, exact (the SI definition of the elementary
charge). A mass enters as its rest energy, m c² (Tier 13b, A13.6).

- FERMI_CONSTANT: G_F = 1.1663785(6) × 10⁻⁵ GeV⁻², PDG 2026, Electroweak model, eq. (10.24).
- Z_REST_ENERGY: m_Z c² = 91.1876 ± 0.0021 GeV, PDG 2026, eq. (10.28), the LEP 1 combination.
- SIN2_THETA_W: sin²θ_W, MS-bar at m_Z, 0.23122 ± 0.00006, PDG 2026, its table of weak mixing
  angles. The tree-level widths take this value; the effective angle 0.23154 in the same table
  carries the loops and is not used here.
- ALPHA_S_Z: α_s(m_Z) = 0.1177 ± 0.0009, PDG 2026, eq. (10.41).

The printed uncertainties are not carried in these Quantities; they are stated where the
widths' sensitivity to them is tested (tests/test_tier17d_widths.py).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier3_energy.units import JOULE

GEV = decimal("1.602176634e-10", JOULE)  # one giga-electronvolt in joules, exact
FERMI_CONSTANT = decimal("1.1663785e-5", DIMENSIONLESS) / (GEV * GEV)  # G_F, in J⁻²
Z_REST_ENERGY = decimal("91.1876", DIMENSIONLESS) * GEV  # m_Z c², in J
SIN2_THETA_W = decimal("0.23122", DIMENSIONLESS)  # sin²θ_W, MS-bar at m_Z, a number
ALPHA_S_Z = decimal("0.1177", DIMENSIONLESS)  # α_s(m_Z), a number
ALPHA_MZ = decimal("1", DIMENSIONLESS) / decimal("127.930", DIMENSIONLESS)  # α(m_Z), MS-bar
ALPHA_ZERO = decimal("1", DIMENSIONLESS) / decimal("137.035999084", DIMENSIONLESS)  # α(0), CODATA 2018
