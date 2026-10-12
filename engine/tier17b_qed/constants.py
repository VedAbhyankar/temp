"""The constants Tier 17b reads, from CODATA 2022 (Tiesinga et al., Rev. Mod. Phys. 97, 025002, 2025).

alpha^-1 = 137.035 999 177 (21); m_e c^2 = 0.510 998 950 69 (16) MeV; hbar c = 197.326 980 4 MeV fm,
which follows from the exact SI values of h, c and e. The classical electron radius
r_e = alpha hbar c / (m_e c^2) is derived here from them.
"""

ALPHA_INVERSE = 137.035999177
ALPHA_INVERSE_UNCERTAINTY = 0.000000021
ALPHA = 1.0 / ALPHA_INVERSE
# alpha = 1/N, so delta alpha = delta N / N^2: the uncertainty the theory inherits from alpha.
ALPHA_UNCERTAINTY = ALPHA**2 * ALPHA_INVERSE_UNCERTAINTY
HBAR_C_MEV_FM = 197.3269804
ELECTRON_REST_ENERGY_MEV = 0.51099895069
CLASSICAL_ELECTRON_RADIUS_FM = ALPHA * HBAR_C_MEV_FM / ELECTRON_REST_ENERGY_MEV
