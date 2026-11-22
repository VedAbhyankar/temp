"""The hartree in electronvolts, CODATA 2018 (Tiesinga et al., Rev. Mod. Phys. 93, 025010, 2021):
E_h = 27.211 386 245 988(53) eV, the standard uncertainty 5.3e-12 eV. Atomic units: hbar = m_e =
e = 4 pi eps0 = 1, lengths in bohr radii, energies in hartree.
"""

TIER = (14, "b")  # the tier that introduced this module

HARTREE_EV = 27.211386245988  # eV, CODATA 2018; uncertainty 5.3e-12 eV

# CODATA 2018 (Tiesinga et al., Rev. Mod. Phys. 93, 025010, 2021):
RYDBERG_INFINITE = 10973731.568160  # m^-1, R_inf, standard uncertainty 0.000021 m^-1
PROTON_ELECTRON_MASS_RATIO = 1836.15267343  # m_p / m_e, standard uncertainty 0.00000011
FINE_STRUCTURE = 7.2973525693e-3  # alpha = 7.297 352 5693(11) x 10^-3, CODATA 2018 (A14b.1)

# Edlen (1966), Metrologia 2, 71: the refractive index of standard air (15 C, 101325 Pa, 0.03 %
# CO2), (n - 1) x 10^8 = 8342.13 + 2406030 / (130 - s^2) + 15997 / (38.9 - s^2), s = 1 / lambda
# in micrometres in vacuum. NIST ASD converts by Peck and Reeder (1972), within about 1e-8 of this.
EDLEN_A, EDLEN_B, EDLEN_C, EDLEN_D, EDLEN_E = 8342.13, 2406030.0, 130.0, 15997.0, 38.9
