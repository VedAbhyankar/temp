"""The constants Tier 17b reads, from CODATA 2022 (Mohr, Newell, Taylor and Tiesinga, Rev. Mod. Phys. 97, 025002, 2025).

alpha^-1 = 137.035 999 177 (21); m_e c^2 = 0.510 998 950 69 (16) MeV; hbar c = 197.326 980 4 MeV fm,
which follows from the exact SI values of h, c and e. The classical electron radius
r_e = alpha hbar c / (m_e c^2) is derived here from them.
"""

TIER = (17, "b")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS
from physics.kinematics.records import Source, measured

ALPHA_INVERSE = 137.035999177
ALPHA_INVERSE_UNCERTAINTY = 0.000000021
ALPHA = 1.0 / ALPHA_INVERSE
# alpha = 1/N, so delta alpha = delta N / N^2: the uncertainty the theory inherits from alpha.
ALPHA_UNCERTAINTY = ALPHA**2 * ALPHA_INVERSE_UNCERTAINTY
HBAR_C_MEV_FM = 197.3269804
ELECTRON_REST_ENERGY_MEV = 0.51099895069
CLASSICAL_ELECTRON_RADIUS_FM = ALPHA * HBAR_C_MEV_FM / ELECTRON_REST_ENERGY_MEV

# The coefficients of a_e = sum A_n (alpha/pi)^n and the terms outside the mass-independent series, each a record
# with its source and its printed least count or standard uncertainty. A printed decimal with no uncertainty is read
# as a bound of half its last digit ("maximum", a rectangular distribution, A0.40).
LAPORTA_REMIDDI_1996 = Source("S. Laporta and E. Remiddi, Phys. Lett. B 379, 283 (1996)", "A3, as printed")
AKN_2018 = Source(
    "T. Aoyama, T. Kinoshita and M. Nio, 'Revised and improved value of the QED tenth-order electron anomalous "
    "magnetic moment', Phys. Rev. D 97, 036001 (2018)",
    "eq. 9 (A4, Laporta 2017), eq. 16 (A5), eq. 5 (the muon and tau loops), eq. 17 (hadronic, weak)",
    "https://doi.org/10.1103/PhysRevD.97.036001",
)
QED_TERMS = {
    "A3": measured("A3", "1.181241456", "0.0000000005", DIMENSIONLESS, LAPORTA_REMIDDI_1996, kind="maximum"),
    "A4": measured("A4", "-1.912245764", "0.0000000005", DIMENSIONLESS, AKN_2018, kind="maximum",
                   note="Laporta 2017, as eq. 9 lists it"),
    "A5": measured("A5", "6.675", "0.192", DIMENSIONLESS, AKN_2018,
                   note="eq. 16, 6.675 (192); the abstract prints 6.678"),
    "mass-dependent": measured("muon and tau loops", "2.7476e-12", "0.00005e-12", DIMENSIONLESS, AKN_2018,
                               kind="maximum", note="eq. 5, printed with no uncertainty"),
    "hadronic": measured("hadronic", "1.6927e-12", "0.0120e-12", DIMENSIONLESS, AKN_2018, note="eq. 17"),
    "weak": measured("weak", "0.03053e-12", "0.00023e-12", DIMENSIONLESS, AKN_2018, note="eq. 17"),
}
