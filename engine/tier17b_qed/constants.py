"""The constants Tier 17b reads, from CODATA 2018 (Tiesinga et al., Rev. Mod. Phys. 93, 025010, 2021).

alpha^-1 = 137.035 999 084 (21); hbar c = 197.326 980 4 MeV fm; m_e c^2 = 0.510 998 950 00 MeV.
The classical electron radius r_e = alpha hbar c / (m_e c^2) is derived here from them.
"""

ALPHA_INVERSE = 137.035999084
ALPHA = 1.0 / ALPHA_INVERSE
HBAR_C_MEV_FM = 197.3269804
ELECTRON_REST_ENERGY_MEV = 0.51099895000
CLASSICAL_ELECTRON_RADIUS_FM = ALPHA * HBAR_C_MEV_FM / ELECTRON_REST_ENERGY_MEV
