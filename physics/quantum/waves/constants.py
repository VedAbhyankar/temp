"""The constants of the waves: Planck's constant, exact by the SI of 2019, and hbar from it.

The electron's mass is Tier 11a's, CODATA 2022 with its three standard uncertainties (Tier 0's record).
Derivation: docs/notes/tier_notes/tier14a.md, "The equation".
"""

TIER = (14, "a")  # the tier that introduced this module

from mathematics.core.quantity import SECOND, decimal
from mathematics.special.angles import PI
from mathematics.core.units_energy import JOULE
from physics.electromagnetism.charge.units import ELECTRON_MASS  # noqa: F401  CODATA 2022, three sigmas

# Planck's constant is exact in the SI of 2019; it fixes the kilogram, so hbar is exact too
# (A14a.4).
PLANCK = decimal("6.62607015e-34", JOULE * SECOND)  # A14a.4: exact
HBAR = PLANCK / (2.0 * PI)  # hbar = h / 2 pi, J s; A14a.4
