"""Constants of Tier 16b. The fundamental ones are Tier 14b's, CODATA 2018 (Tiesinga et al., Rev. Mod.
Phys. 93, 025010, 2021); the measured levels are NIST's Atomic Spectra Database, version 5.12
(Kramida et al., 2024), H I, retrieved 2026-10-12 (the figures tier14b's balmer.py holds).
"""

from engine.tier14b_atom.constants import FINE_STRUCTURE, PROTON_ELECTRON_MASS_RATIO, RYDBERG_INFINITE

ALPHA = FINE_STRUCTURE  # alpha = 7.297 352 5693(11) x 10^-3, CODATA 2018
LIGHT_CM_PER_S = 2.99792458e10  # cm/s, exact (SI 2019)

# NIST ASD energy levels above the ground state, cm^-1, for the n = 2 doublet. No uncertainty is
# printed for a level; the uncertainty below is derived from the Ritz components (see the note).
LEVEL_2P12_CM = 82258.9191133
LEVEL_2P32_CM = 82259.2850014

# The measured splitting 2P3/2 - 2P1/2 and its standard uncertainty. The ASD's Ritz components
# 656.270970 nm (2P1/2-3D3/2) and 656.286734 nm (2P3/2-3D3/2) each carry 0.000003 nm (one standard
# uncertainty); in wavenumber that is 6.97e-5 cm^-1 each, and 9.85e-5 cm^-1 for their difference,
# rounded to 1e-4 cm^-1. The uncertainty is derived here: NIST prints none for the levels.
NIST_SPLITTING_CM = LEVEL_2P32_CM - LEVEL_2P12_CM  # 0.3658881 cm^-1
NIST_SPLITTING_SIGMA_CM = 1e-4

# The Lamb shift 2S1/2 - 2P1/2, MHz: the measurement of Lundeen and Pipkin, Phys. Rev. Lett. 46, 232
# (1981), doi 10.1103/PhysRevLett.46.232 (the DOI checked by Crossref). The figure 1057.845(9) MHz is
# as CODATA quotes it. UNVERIFIED: the figure's text in that paper was not read.
LAMB_SHIFT_MHZ = 1057.845
LAMB_SHIFT_SIGMA_MHZ = 0.009

# m_e / m_p, CODATA 2018 (A16b.1); the recoil scale is (m_e / m_p) alpha^4 m_e c^2 / h c.
MASS_RATIO_E_OVER_P = 1.0 / PROTON_ELECTRON_MASS_RATIO
RYDBERG_CONSTANT_M = RYDBERG_INFINITE  # m^-1, R_inf
