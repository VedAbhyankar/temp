"""Saha's equation moved to engine/tier14d_statistics/saha.py (re-opening of Tier 14d, owner ruling note 125).

This shim keeps the names the callers import from here while the star-specific functions are split back into this
module (the logged re-opening of Tier 19, the second step of note 125). Nothing here computes physics.
"""

from engine.tier14d_statistics.saha import (  # noqa: F401  (re-exported for the callers, note 125)
    BOLTZMANN,
    HYDROGEN_LEVEL_CUT,
    PAYNE_1925_LOG_A_R,
    balmer_n2_fraction,
    balmer_peak,
    boltzmann_n2_share,
    electron_density,
    hydrogen_partition_function,
    level_cut_change,
    neutral_fraction,
    saha_factor,
)
