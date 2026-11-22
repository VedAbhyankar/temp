"""The n = 2 doublet and the Lamb shift against the measurements (Tier 16b, A16b.1 and A16b.2).

The one-electron Dirac levels are taken with the reduced mass mu for m (A16b.1): the electron and
proton then form one body of mass mu. The recoil correction beyond it is outside: its term of order
(m/M) alpha^4 m c^2 depends on n alone and cancels in the splitting, so its effect on 2P3/2 - 2P1/2
is of order (m/M)^2 alpha^4 m c^2 (Barker and Glover 1955; Eides, Grotch and Shelyuto, Phys. Rep.
342, 63, 2001, eq. 2.6), recoil_scale_cm.

The residual of Dirac's splitting against NIST's, -8.46e-4 cm^-1 (-25.36 MHz), is the electron's
magnetic anomaly a_e = (g_s - 2) / 2 (A16b.3). The spin-orbit term of the Pauli reduction is

    H_so = (g_s - 1) (1 / (2 m^2 c^2)) (1 / r) (dV / dr) L.S,

g_s / 2 from the electron's moment in the magnetic field of its motion, -1/2 from Thomas
precession. Dirac's g_s = 2 makes the factor 1; g_s = 2 (1 + a_e) makes it 1 + 2 a_e. At l = 1 the
kinetic correction depends on n and l alone and the Darwin term is zero, so the whole order-alpha^4
splitting of 2P is the spin-orbit term's, mu c^2 alpha^4 / 32, and the anomaly adds 2 a_e of it,
with (mu/m)^2 more since the moment carries e / 2m: a_e alpha^4 (mu^3 / m^2) c^2 / 16. That is
25.353 MHz of the 25.361; the 2P Lamb shifts' j-dependence at this order is this term (their
Bethe-logarithm part depends on n and l alone). What is left is of order alpha (Z alpha)^6 m c^2 / n^3
(17 kHz), qed_scale_cm, with the recoil.
"""

TIER = (16, "b")  # the tier that introduced this module

from physics.quantum.atom.balmer import rydberg_reduced
from physics.quantum.fine_structure.constants import (
    ALPHA,
    ELECTRON_ANOMALY,
    LIGHT_CM_PER_S,
    MASS_RATIO_E_OVER_P,
    RYDBERG_CONSTANT_M,
)
from physics.quantum.fine_structure.dirac import (
    electron_rest_cm,
    energy_above_rest,
    splitting_3_2_minus_1_2,
)


def reduced_mass_rest_cm():
    """mu c^2 / h c, cm^-1: the rest energy of the body the Dirac levels describe (A16b.1)."""
    return electron_rest_cm(rydberg_reduced())


def dirac_splitting_cm():
    """2P3/2 - 2P1/2 from Dirac's levels with the reduced mass, cm^-1."""
    return splitting_3_2_minus_1_2(reduced_mass_rest_cm(), n=2)


def recoil_scale_cm():
    """(m/M)^2 alpha^4 m c^2 / h c, cm^-1: the scale of the recoil left outside A16b.1 in the
    splitting (the (m/M) alpha^4 term depends on n alone and cancels)."""
    return MASS_RATIO_E_OVER_P ** 2 * ALPHA ** 4 * electron_rest_cm(RYDBERG_CONSTANT_M)


def qed_scale_cm(n=2):
    """alpha^7 m c^2 / (n^3 h c), cm^-1: the scale of the radiative terms beyond the anomaly's leading
    one, of order alpha (Z alpha)^6 m c^2 / n^3, left outside A16b.3."""
    return ALPHA ** 7 * electron_rest_cm(RYDBERG_CONSTANT_M) / n ** 3


def check_recoil_scale(residual_cm):
    """A16b.1 and A16b.3: the residual left after the anomaly term must lie within the scale of what
    is outside (recoil and higher radiative terms); a larger one means an approximation has failed,
    and the residual is refused."""
    if abs(residual_cm) > recoil_scale_cm() + qed_scale_cm():  # A16b.1, A16b.3
        raise ValueError(f"A16b.1/A16b.3: residual {residual_cm:.3e} cm^-1 exceeds the recoil and QED scales")
    return residual_cm


def splitting_residual_cm(nist_cm):
    """Dirac's splitting less NIST's `nist_cm` (the record HYDROGEN_LEVELS), cm^-1: -8.46e-4, the anomaly's part
    (A16b.3) not yet added."""
    return dirac_splitting_cm() - nist_cm


def splitting_residual_sigma(nist_cm, sigma_cm):
    """The residual in NIST's standard uncertainties; 3 agree, 5 disagree (the owner's rule)."""
    return splitting_residual_cm(nist_cm) / sigma_cm


def anomaly_splitting_cm(anomaly=ELECTRON_ANOMALY, n=2):
    """The anomaly's part of nP3/2 - nP1/2, cm^-1: a_e alpha^4 (mu^3 / m^2) c^2 / 16 / h c at n = 2, the
    factor g_s - 1 = 1 + 2 a_e on the spin-orbit term (A16b.3; module docstring). The spin-orbit term's
    <1/r^3> is 1 / (n^3 l (l + 1/2) (l + 1) a^3), so at l = 1 the anomaly's part scales as 8 / n^3."""
    mu_over_m = reduced_mass_rest_cm() / electron_rest_cm(RYDBERG_CONSTANT_M)
    at_two = anomaly * ALPHA ** 4 * mu_over_m ** 3 * electron_rest_cm(RYDBERG_CONSTANT_M) / 16.0
    return at_two * 8.0 / n ** 3


def residual_after_anomaly_cm(nist_cm):
    """Dirac's splitting plus the anomaly's part, less NIST's, cm^-1, checked against the scale of
    what is left outside (A16b.1, A16b.3)."""
    return check_recoil_scale(splitting_residual_cm(nist_cm) + anomaly_splitting_cm())


def residual_after_anomaly_sigma(nist_cm, sigma_cm):
    """The residual after the anomaly in NIST's standard uncertainties."""
    return residual_after_anomaly_cm(nist_cm) / sigma_cm


def cm_to_mhz(cm):
    """A wavenumber in cm^-1 as a frequency in MHz, nu = c / lambda with c exact."""
    return cm * LIGHT_CM_PER_S * 1e-6


def lamb_residual_mhz(measured_mhz):
    """The measured 2S1/2 - 2P1/2 shift `measured_mhz` (the record HYDROGEN_LEVELS) less Dirac's, MHz. Dirac's 2S1/2 and 2P1/2 are the same
    (n = 2, j = 1/2) level (A16b.2), so the Dirac part is zero and the residual is the whole shift,
    which Tier 17b's radiative corrections must explain."""
    mc2 = reduced_mass_rest_cm()
    dirac_cm = energy_above_rest(2, 0.5, mc2) - energy_above_rest(2, 0.5, mc2)  # 2S1/2 - 2P1/2
    return measured_mhz - cm_to_mhz(dirac_cm)


def lamb_residual_sigma(measured_mhz, sigma_mhz):
    """The Lamb residual in the measurement's standard uncertainties."""
    return lamb_residual_mhz(measured_mhz) / sigma_mhz
