"""Constants of Tier 16b. The fundamental ones are Tier 14b's, CODATA 2018 (Tiesinga et al., Rev. Mod.
Phys. 93, 025010, 2021); the measured levels are NIST's Atomic Spectra Database, version 5.12
(Kramida et al., 2024), H I, retrieved 2026-10-12 (the figures tier14b's balmer.py holds).
"""

from engine.tier0_kinematics_scalar.records import G_FACTOR_ANOMALY
from engine.tier14b_atom.constants import FINE_STRUCTURE, PROTON_ELECTRON_MASS_RATIO, RYDBERG_INFINITE

ALPHA = FINE_STRUCTURE  # alpha = 7.297 352 5693(11) x 10^-3, CODATA 2018
LIGHT_CM_PER_S = 2.99792458e10  # cm/s, exact (SI 2019)

# NIST ASD energy levels above the ground state, cm^-1, for the n = 2 doublet, with the standard
# uncertainties the ASD prints beside them (H I levels, reference L15291: Kramida, At. Data Nucl. Data
# Tables 96, 586, 2010). The 2P levels there rest on the QED theory of the levels fitted to the
# measured intervals, so the comparison below sets Dirac's levels against a compiled value.
LEVEL_2P12_CM = 82258.9191133  # standard uncertainty 0.0000003 cm^-1
LEVEL_2P32_CM = 82259.2850014  # standard uncertainty 0.0000004 cm^-1
LEVEL_2S12_CM = 82258.9543992821  # standard uncertainty 0.0000000010 cm^-1

# The n = 3 doublet, cm^-1 above the ground state: the Ek column of the ASD 5.12 H I lines query, the
# 2S1/2 - 3P1/2 and 2S1/2 - 3P3/2 lines (saved in simulation/datasets/files, 2026-10-12). The lines query
# prints no uncertainty for these levels, so the comparison below is undecided.
LEVEL_3P12_CM = 97492.211200
LEVEL_3P32_CM = 97492.319611

# The splitting 2P3/2 - 2P1/2 and its standard uncertainty: the two level uncertainties in quadrature,
# sqrt(3^2 + 4^2) x 1e-7 = 5e-7 cm^-1 (15 kHz). Their correlation is not printed; quadrature treats
# them as independent (an estimate, labelled as such).
NIST_SPLITTING_CM = LEVEL_2P32_CM - LEVEL_2P12_CM  # 0.3658881 cm^-1
NIST_SPLITTING_SIGMA_CM = 5e-7

# The electron's magnetic moment anomaly a_e = (g_s - 2) / 2: the one record every tier reads, Fan et al. 2023,
# 1.159 652 180 59(13) x 10^-3 (Tier 0's records.G_FACTOR_ANOMALY, re-opening 30). Taken as measured here; Tier 17b
# derives it from the radiative corrections.
ELECTRON_ANOMALY = G_FACTOR_ANOMALY.value.value

# The Lamb shift 2S1/2 - 2P1/2, MHz: the measurement of Lundeen and Pipkin, Phys. Rev. Lett. 46, 232
# (1981), doi 10.1103/PhysRevLett.46.232 (the DOI checked by Crossref: Lundeen and Pipkin, "Measurement
# of the Lamb Shift in Hydrogen, n = 2", pp. 232-235). The figure 1057.845(9) MHz is as CODATA quotes
# it; the paper's text was not read. The ASD's levels give 2S1/2 - 2P1/2 = 0.0352859821 cm^-1 =
# 1057.8471 MHz with 9 kHz, which agrees with it within 0.24 of its uncertainty.
LAMB_SHIFT_MHZ = 1057.845
LAMB_SHIFT_SIGMA_MHZ = 0.009

# m_e / m_p, CODATA 2018 (A16b.1); the recoil scale of the splitting is (m_e / m_p)^2 alpha^4 m_e c^2 / h c.
MASS_RATIO_E_OVER_P = 1.0 / PROTON_ELECTRON_MASS_RATIO
RYDBERG_CONSTANT_M = RYDBERG_INFINITE  # m^-1, R_inf
