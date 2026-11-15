"""Constants of Tier 16b. The fundamental ones are Tier 14b's, CODATA 2018 (Tiesinga et al., Rev. Mod.
Phys. 93, 025010, 2021); the measured levels are NIST's Atomic Spectra Database, version 5.12
(Kramida et al., 2024), H I, retrieved 2026-10-12 (the figures tier14b's balmer.py holds).
"""

TIER = (16, "b")  # the tier that introduced this module

from physics.kinematics.records import G_FACTOR_ANOMALY
from physics.quantum.atom.constants import (
    FINE_STRUCTURE,
    PROTON_ELECTRON_MASS_RATIO,
    RYDBERG_INFINITE,
)

ALPHA = FINE_STRUCTURE  # alpha = 7.297 352 5693(11) x 10^-3, CODATA 2018
LIGHT_CM_PER_S = 2.99792458e10  # cm/s, exact (SI 2019)

# The measured levels and the Lamb shift are the record HYDROGEN_LEVELS of simulation/datasets/hydrogen_lines.py
# (rule 3); the functions of fine_structure.py take them as arguments, read there by the caller.

# The electron's magnetic moment anomaly a_e = (g_s - 2) / 2: Tier 0's one record, Fan, Myers, Sukra and Gabrielse
# (2023), 1.159 652 180 59(13) x 10^-3, read by Tiers 16b and 17b alike (re-opening 30). Taken as measured here; Tier
# 17b derives it from the radiative corrections.
ELECTRON_ANOMALY = G_FACTOR_ANOMALY.value.value

# m_e / m_p, CODATA 2018 (A16b.1); the recoil scale of the splitting is (m_e / m_p)^2 alpha^4 m_e c^2 / h c.
MASS_RATIO_E_OVER_P = 1.0 / PROTON_ELECTRON_MASS_RATIO
RYDBERG_CONSTANT_M = RYDBERG_INFINITE  # m^-1, R_inf
