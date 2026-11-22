"""Tier 14b.2: the Lyman-alpha line and the H-alpha components the Schrodinger atom gives, with the first omitted term.

The Schrodinger levels -1/(2 n^2) (times the reduced mass, balmer.py) are the Coulomb levels, degenerate in l. A line
between shells n_u and n_l has, in the Schrodinger atom, one wavenumber:

    1 / lambda_vac = R_M (1 / n_l^2 - 1 / n_u^2),

the same for every allowed (l, l') pair of the two shells (selection.py). Where the spin and the relativistic shift
split the components, the Schrodinger line sits at a weighted centre, and the first omitted term of its expansion in
alpha^2 is the Dirac shift of Tier 16 (A14b.7). That term is sized here by Dirac's energy formula only to state a model
error: the tier never imports Tier 16.

Dirac's energies (Dirac 1928; Sommerfeld 1916, the fine-structure formula) are

    E_{n j} = -R_M / n^2 [1 + (alpha^2 / n^2) (n / (j + 1/2) - 3/4)],

and the shift of the 1s - 2p line's centre from the Schrodinger line is the (2j + 1)-weighted mean of the 2p levels
minus the 1s level. Its size is a labelled estimate of the model error (A14b.7); it is not a measurement.
"""

TIER = (14, "b")  # the tier that introduced this module

import math

from physics.quantum.atom.balmer import air_wavenumber, rydberg_reduced
from physics.quantum.atom.constants import FINE_STRUCTURE


def schrodinger_wavenumber(upper, lower):
    """1 / lambda_vac, m^-1, of the Schrodinger line between shells upper and lower, with the reduced mass (A14b.2)."""
    if not (isinstance(upper, int) and isinstance(lower, int) and upper > lower >= 1):  # a line down the series
        raise ValueError(f"a line needs integer shells upper > lower >= 1, not {upper} and {lower} (A14b.2)")
    return rydberg_reduced() * (1.0 / (lower * lower) - 1.0 / (upper * upper))


def schrodinger_wavelength_vacuum_nm(upper, lower):
    """lambda_vac, nm, of the Schrodinger line."""
    return 1e9 / schrodinger_wavenumber(upper, lower)


def schrodinger_wavelength_air_nm(upper, lower):
    """lambda_air, nm, of the Schrodinger line, by Edlen (1966) (the balmer module's index)."""
    return 1e9 / air_wavenumber(schrodinger_wavenumber(upper, lower))


def dirac_level_shift(n, j):
    """Dirac's fine-structure shift of level (n, j) from the Schrodinger level, in units of R_M, a labelled estimate
    (A14b.7): -(alpha^2 / n^2) (n / (j + 1/2) - 3/4) / n^2, from Dirac's energy formula."""
    alpha2 = FINE_STRUCTURE * FINE_STRUCTURE
    return -(alpha2 / (n * n)) * (n / (j + 0.5) - 0.75) / (n * n)  # A14b.7: the first omitted term in alpha^2


def lyman_alpha_centre_shift_cm():
    """The Dirac shift of the 1s - 2p line's centre from the Schrodinger line, cm^-1, a labelled estimate (A14b.7).

    The 2p centre is the mean of 2p1/2 and 2p3/2 weighted by 2j + 1; the 1s level is j = 1/2. The shift is
    R_M (centre_2p - E_1s) with the shift terms, in cm^-1 (R_M in m^-1, times 1e-2)."""
    centre_2p = (2.0 * dirac_level_shift(2, 0.5) + 4.0 * dirac_level_shift(2, 1.5)) / 6.0
    return rydberg_reduced() * 1e-2 * (centre_2p - dirac_level_shift(1, 0.5))


def centre_model_error_cm():
    """The size of the model error of a Schrodinger line's centre, |Dirac shift|, cm^-1 (A14b.7)."""
    return math.fabs(lyman_alpha_centre_shift_cm())


def dirac_wavenumber_vacuum(upper, j_upper, lower, j_lower):
    """1 / lambda_vac, m^-1, of the line between Dirac levels (upper, j_upper) and (lower, j_lower): the Schrodinger
    line with the first omitted term of both levels, R_M [(1/n_l^2 + x_l) - (1/n_u^2 + x_u)], where
    x = -dirac_level_shift(n, j) is Dirac's fine-structure term (A14b.7). A labelled estimate of the component."""
    x_upper = -dirac_level_shift(upper, j_upper)
    x_lower = -dirac_level_shift(lower, j_lower)
    return rydberg_reduced() * ((1.0 / (lower * lower) + x_lower) - (1.0 / (upper * upper) + x_upper))


def dirac_component_model_error_nm(upper, j_upper, lower, j_lower):
    """The model error of the Schrodinger line for one component, nm in air: the difference between the component's
    Dirac position and the Schrodinger line, |lambda_Dirac - lambda_Schrodinger|, the first omitted term (A14b.7)."""
    dirac = 1e9 / air_wavenumber(dirac_wavenumber_vacuum(upper, j_upper, lower, j_lower))
    return abs(dirac - schrodinger_wavelength_air_nm(upper, lower))
