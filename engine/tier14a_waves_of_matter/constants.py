"""The constants of the waves: Planck's constant, exact by the SI of 2019, and hbar from it.

The electron's mass is Tier 11a's, CODATA 2022 with its three standard uncertainties (Tier 0's record).
Derivation: docs/tier_notes/tier14a.md, "The equation".
"""

from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from engine.tier1_vectors.angles import PI
from engine.tier3_energy.units import JOULE
from engine.tier11a_charge.units import ELECTRON_MASS  # noqa: F401  CODATA 2022, three sigmas

# Planck's constant is exact in the SI of 2019; it fixes the kilogram, so hbar is exact too
# (A14a.4).
PLANCK = decimal("6.62607015e-34", JOULE * SECOND)  # A14a.4: exact
HBAR = PLANCK / (2.0 * PI)  # hbar = h / 2 pi, J s; A14a.4
