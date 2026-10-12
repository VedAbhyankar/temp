"""The n = 2 doublet and the Lamb shift against the measurements (Tier 16b, A16b.1 and A16b.2).

The one-electron Dirac levels are taken with the reduced mass mu for m (A16b.1): the electron and
proton then form one body of mass mu. The recoil correction of order (m/M) alpha^4 m c^2 is outside
this approximation; its scale, recoil_scale_cm, bounds the residual the approximation may leave.
"""

from engine.tier14b_atom.balmer import rydberg_reduced
from engine.tier16b_fine_structure.constants import (
    ALPHA,
    LAMB_SHIFT_MHZ,
    LAMB_SHIFT_SIGMA_MHZ,
    LIGHT_CM_PER_S,
    MASS_RATIO_E_OVER_P,
    NIST_SPLITTING_CM,
    NIST_SPLITTING_SIGMA_CM,
    RYDBERG_CONSTANT_M,
)
from engine.tier16b_fine_structure.dirac import electron_rest_cm, energy_above_rest, splitting_3_2_minus_1_2


def reduced_mass_rest_cm():
    """mu c^2 / h c, cm^-1: the rest energy of the body the Dirac levels describe (A16b.1)."""
    return electron_rest_cm(rydberg_reduced())


def dirac_splitting_cm():
    """2P3/2 - 2P1/2 from Dirac's levels with the reduced mass, cm^-1."""
    return splitting_3_2_minus_1_2(reduced_mass_rest_cm(), n=2)


def recoil_scale_cm():
    """(m/M) alpha^4 m c^2 / h c, cm^-1: the scale of the recoil correction left outside A16b.1."""
    return MASS_RATIO_E_OVER_P * ALPHA ** 4 * electron_rest_cm(RYDBERG_CONSTANT_M)


def check_recoil_scale(residual_cm):
    """A16b.1: a residual of the reduced-mass levels must lie within the recoil scale; a larger one
    means the approximation has failed, and the residual is refused."""
    if abs(residual_cm) > recoil_scale_cm():  # A16b.1
        raise ValueError(f"A16b.1: residual {residual_cm:.3e} cm^-1 exceeds the recoil scale")
    return residual_cm


def splitting_residual_cm():
    """Dirac's splitting less NIST's, cm^-1, checked against the recoil scale (A16b.1)."""
    return check_recoil_scale(dirac_splitting_cm() - NIST_SPLITTING_CM)


def splitting_residual_sigma():
    """The residual in NIST's standard uncertainties; 3 agree, 5 disagree (the owner's rule)."""
    return splitting_residual_cm() / NIST_SPLITTING_SIGMA_CM


def cm_to_mhz(cm):
    """A wavenumber in cm^-1 as a frequency in MHz, nu = c / lambda with c exact."""
    return cm * LIGHT_CM_PER_S * 1e-6


def lamb_residual_mhz():
    """The measured 2S1/2 - 2P1/2 shift less Dirac's, MHz. Dirac's 2S1/2 and 2P1/2 are the same
    (n = 2, j = 1/2) level (A16b.2), so the Dirac part is zero and the residual is the whole shift,
    which Tier 17b's radiative corrections must explain."""
    mc2 = reduced_mass_rest_cm()
    dirac_cm = energy_above_rest(2, 0.5, mc2) - energy_above_rest(2, 0.5, mc2)  # 2S1/2 - 2P1/2
    return LAMB_SHIFT_MHZ - cm_to_mhz(dirac_cm)


def lamb_residual_sigma():
    """The Lamb residual in the measurement's standard uncertainties."""
    return lamb_residual_mhz() / LAMB_SHIFT_SIGMA_MHZ
