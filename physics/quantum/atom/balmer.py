"""The Balmer lines of hydrogen from the radial run's levels, with the reduced-mass correction,
in vacuum and in air, against NIST's measured air wavelengths.

The run's levels eps_n are in hartree for an infinite nucleus (radial.py). A finite nucleus
scales every energy by mu / m_e, mu = m_e m_p / (m_e + m_p), since the reduced mass takes the
place of m_e in the Hamiltonian (the Bohr radius scales inversely; not needed here). A line
between levels n and 2 has wavenumber

    1 / lambda_vac = R_M (1/4 - 1/n^2),   R_M = R_inf (mu / m_e),

and with the run's levels, (1/4 - 1/n^2) = 2 (eps_n - eps_2) since eps_n = -1/(2 n^2) in the
limit, the Rydberg R_inf = E_h / (h c) / 2 being half the hartree wavenumber. The air
wavelength is lambda_vac / (1 + (n - 1)) with Edlen's index (constants.py).

Derivation: docs/notes/tier_notes/tier14b.md, "The Balmer lines".
"""

TIER = (14, "b")  # the tier that introduced this module

from physics.quantum.atom.constants import (
    EDLEN_A,
    EDLEN_B,
    EDLEN_C,
    EDLEN_D,
    EDLEN_E,
    PROTON_ELECTRON_MASS_RATIO,
    RYDBERG_INFINITE,
)
from physics.quantum.atom.radial import eigenvalue

# The bound on a residual, cm^-1, set by the fine structure the Schrodinger levels leave out (A14b.3).
# Dirac's levels lie below Bohr's by alpha^2 R_M / n^3 (1 / (j + 1/2) - 3 / (4 n)); with alpha^2 R_M
# = 5.84 cm^-1 the n = 2, j = 1/2 levels lie 0.456 cm^-1 below, j = 3/2 0.091 cm^-1 (their split
# 0.365 cm^-1; the ASD's 2P3/2 energy 82259.2850014 less its 2P1/2 82258.9191133 gives 0.3658881
# cm^-1, retrieved 2026-10-12), and n = 3 spans 0.162 to 0.018 cm^-1 below (j = 1/2 to 5/2, a split
# of 0.145 cm^-1). The upper level shifts the same way as the lower, so every component of the lines
# n -> 2 lies from 0.071 cm^-1 below to 0.456 cm^-1 above the Schrodinger line (the extremes 3S1/2 ->
# 2P3/2 and n S1/2 -> 2P1/2 with n large). The ASD's own components agree: H-alpha's span 0.464
# cm^-1, H-beta's 0.407, H-gamma's 0.387. A bound of 0.5 cm^-1 holds each component, the Lamb shift
# (0.035 cm^-1 on 2S1/2) included; it is symmetric, so it is looser than the physics on the side
# where the run lies above NIST.
FINE_STRUCTURE_BOUND_CM = 0.5

# The lines compared. Their measured air wavelengths are NIST ASD's, held in the dataset record BALMER_AIR
# (simulation/datasets/hydrogen_lines.py) with their uncertainties; the caller reads them from there and passes them
# to comparisons, since the engine imports no simulation module.
BALMER_LINES = (
    {"name": "H-alpha", "upper": 3},
    {"name": "H-beta", "upper": 4},
    {"name": "H-gamma", "upper": 5},
)
ESTIMATE = (
    "estimate computed in floats from the run's levels (Eigen.estimate); the levels' errors are not carried into "
    "the wavenumbers (docs/notes/rigor/archive/tier14b_audit.md, D7)"
)


def reduced_mass_ratio():
    """mu / m_e = 1 / (1 + m_e / m_p), with m_p / m_e from CODATA 2018."""
    return 1.0 / (1.0 + 1.0 / PROTON_ELECTRON_MASS_RATIO)


def rydberg_reduced():
    """R_M = R_inf mu / m_e, m^-1."""
    return RYDBERG_INFINITE * reduced_mass_ratio()


def vacuum_wavenumber(upper, levels):
    """1 / lambda_vac, m^-1, of the Balmer line from level `upper` to level 2, from the run's
    levels (a dict n -> eigenvalue in hartree). The factor 2 turns the hartree difference into
    Rydbergs: the level difference eps_upper - eps_2 is (1/4 - 1/n^2) / 2 in the limit."""
    return 2.0 * rydberg_reduced() * (levels[upper] - levels[2])  # A14b.2: the reduced mass, after the solve


def within_fine_structure(residual_cm):
    """Whether a residual against NIST, cm^-1, lies within the fine-structure bound (A14b.3):
    the spin-orbit and relativistic splittings of these levels are under FINE_STRUCTURE_BOUND_CM."""
    return abs(residual_cm) < FINE_STRUCTURE_BOUND_CM  # A14b.3


def air_index(wavenumber_vacuum):
    """n_air of standard air at a vacuum wavenumber, m^-1: Edlen (1966)."""
    sigma = wavenumber_vacuum * 1e-6  # micrometres^-1
    s2 = sigma * sigma
    return 1.0 + 1e-8 * (EDLEN_A + EDLEN_B / (EDLEN_C - s2) + EDLEN_D / (EDLEN_E - s2))


def air_wavenumber(wavenumber_vacuum):
    """1 / lambda_air, m^-1."""
    return wavenumber_vacuum * air_index(wavenumber_vacuum)


def run_levels(upper_levels=(2, 3, 4, 5)):
    """The run's eigenvalues for the levels the lines need, a dict n -> Eigen."""
    return {n: eigenvalue(n) for n in upper_levels}


def comparisons(measured_air_nm, levels=None):
    """Each line: vacuum and air wavelengths in nm, the air wavenumber in cm^-1, and the
    difference from the measured air value in cm^-1 (the residual the fine structure is to explain).
    measured_air_nm: a dict line name -> the measured air wavelength in nm, read by the caller from
    the record BALMER_AIR. Every figure returned is a labelled estimate ("estimate")."""
    levels = levels if levels is not None else run_levels()
    out = []
    for line in BALMER_LINES:
        values = {n: levels[n].value for n in levels}
        vac = vacuum_wavenumber(line["upper"], values)
        air = air_wavenumber(vac)
        nist_air_cm = 1e7 / measured_air_nm[line["name"]]  # cm^-1, from the record BALMER_AIR
        out.append(
            {
                "name": line["name"],
                "vacuum_nm": 1e9 / vac,
                "air_nm": 1e9 / air,
                "air_cm": air * 1e-2,
                "nist_air_cm": nist_air_cm,
                "residual_cm": air * 1e-2 - nist_air_cm,
                "estimate": ESTIMATE,
            }
        )
    return out
