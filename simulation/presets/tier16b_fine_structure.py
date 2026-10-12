"""Tier 16b's presets: hydrogen's n = 2 and n = 3 fine structure, the residual budget, and the Lamb shift.

Three calculator presets, as Tier 14d's are: each scene holds one body at rest, named for what its explainer describes,
and stops after one second. The levels, the budget and the shift are closed forms (fine_structure.py, dirac.py), so the
motion plays no part in them; the explainers' numbers are the engine's, checked by tests/test_tier16b_presets.py.

Each evidence row is a theory's splitting or shift beside NIST's measured figure, in hertz: the theory's range is the
recoil and QED scales (A16b.1, A16b.3), and the verdict is statistical (A0.40). The n = 3 levels in the lines query
carry no uncertainty, so their row is undecided.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from engine.tier16b_fine_structure import constants as nist
from engine.tier16b_fine_structure import dirac
from engine.tier16b_fine_structure import fine_structure as fs
from simulation.data import Measurement, Source, measured
from simulation.presets.preset import Preset

FREQUENCY = Dimension(time=-1)  # hertz
TICK = decimal("1", SECOND)

ASD = Source(
    "A. Kramida, Yu. Ralchenko, J. Reader and NIST ASD Team, 'NIST Atomic Spectra Database', "
    "version 5.12, National Institute of Standards and Technology, Gaithersburg, MD (2024)",
    where="H I levels: the Ei and Ek columns of the lines query, retrieved 2026-10-12, saved as "
    "files/nist_asd_h_lines_2026-10-12.tsv; the n = 2 level values as Tier 16b's constants.py prints them",
    url="https://physics.nist.gov/cgi-bin/ASD/lines1.pl",
)
LUNDEEN = Source(
    "S. R. Lundeen and F. M. Pipkin, Phys. Rev. Lett. 46, 232 (1981), doi:10.1103/PhysRevLett.46.232, as CODATA 2018 quotes it",
    where="the 2S1/2 - 2P1/2 shift, 1057.845(9) MHz; the paper's text was not read",
    url="https://doi.org/10.1103/PhysRevLett.46.232",
)


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the object the explainer describes: the sandbox has
    something to show, and the levels are the closed forms, whose values its motion does not change."""
    scene.set_step_size(TICK)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))  # a positive horizon, for the lessons' previews


def hertz(wavenumber_cm):
    """A wavenumber in cm^-1 as a frequency in Hz, nu = c / lambda with c exact (Tier 16b's constants)."""
    return wavenumber_cm * nist.LIGHT_CM_PER_S


def _bound(n):
    """The recoil and QED scales in hertz at principal number n: the range each theory's prediction carries."""
    return hertz(fs.recoil_scale_cm() + fs.qed_scale_cm(n))


def schrodinger_splitting(n):
    """Tier 14b's splitting at n: zero, since its levels depend on n alone (A14b.3)."""
    return Quantity(0.0, FREQUENCY)


def dirac_splitting(n):
    """Dirac's 2P3/2 - 2P1/2 or nP3/2 - nP1/2 with the reduced mass (A16b.1), its range the recoil and QED scales."""
    return Quantity(hertz(dirac.splitting_3_2_minus_1_2(fs.reduced_mass_rest_cm(), n=n)), FREQUENCY,
                    radius=_bound(n))  # fmt: skip


def dirac_with_anomaly_splitting(n):
    """Dirac's splitting plus the electron's anomaly on the spin-orbit term, 1 + 2 a_e (A16b.3)."""
    cm = dirac.splitting_3_2_minus_1_2(fs.reduced_mass_rest_cm(), n=n) + fs.anomaly_splitting_cm(n=n)
    return Quantity(hertz(cm), FREQUENCY, radius=_bound(n))


def nist_splitting(n):
    """NIST's splitting at n as a Measurement: the ASD's n = 2 levels with their printed uncertainties, and the
    n = 3 levels from the lines query, which print none (the row is undecided)."""
    if n == 2:
        return measured("2P3/2 - 2P1/2, ASD levels", repr(hertz(nist.NIST_SPLITTING_CM)),
                        repr(hertz(nist.NIST_SPLITTING_SIGMA_CM)), FREQUENCY, ASD,
                        note="the two levels' uncertainties in quadrature, an estimate")  # fmt: skip
    cm = nist.LEVEL_3P32_CM - nist.LEVEL_3P12_CM
    return Measurement("3P3/2 - 3P1/2, ASD levels", decimal(repr(hertz(cm)), FREQUENCY), None, ASD,
                       "the lines query prints no uncertainty for these levels", "unknown")  # fmt: skip


def n2_evidence(scene):
    """Tier 14b's and Dirac's splittings beside NIST's, n = 2: the table of the budget (A16b.1, A16b.3)."""
    measurement = nist_splitting(2)
    return [
        ("Schrodinger's levels (A14b.3)", schrodinger_splitting(2), measurement),
        ("Dirac with the reduced mass (A16b.1)", dirac_splitting(2), measurement),
        ("Dirac plus a_e (A16b.3)", dirac_with_anomaly_splitting(2), measurement),
    ]


def n3_evidence(scene):
    """Dirac's and Dirac plus a_e's splittings at n = 3 beside the lines query's levels: undecided."""
    measurement = nist_splitting(3)
    return [
        ("Dirac with the reduced mass (A16b.1)", dirac_splitting(3), measurement),
        ("Dirac plus a_e (A16b.3)", dirac_with_anomaly_splitting(3), measurement),
    ]


def fine_structure_evidence(scene):
    """The n = 2 rows of the budget, Schrodinger's, Dirac's and Dirac plus a_e's, then the n = 3 rows."""
    return n2_evidence(scene) + n3_evidence(scene)


def lamb_theory():
    """Dirac's 2S1/2 - 2P1/2: zero, since the two are one level (A16b.2), with no range of its own."""
    return Quantity(0.0, FREQUENCY)


def lundeen_measurement():
    """The measured shift as CODATA quotes it: 1057.845 MHz with 9 kHz (Lundeen and Pipkin 1981)."""
    return measured("2S1/2 - 2P1/2, Lundeen and Pipkin", "1057.845e6", "0.009e6", FREQUENCY, LUNDEEN,
                    note="as CODATA 2018 quotes it")  # fmt: skip


def asd_lamb_measurement():
    """The shift from the ASD's levels: 2S1/2 - 2P1/2 with the 2P1/2 level's printed 3e-7 cm^-1 as its uncertainty."""
    cm = nist.LEVEL_2S12_CM - nist.LEVEL_2P12_CM
    return measured("2S1/2 - 2P1/2, ASD levels", repr(hertz(cm)), repr(hertz(3.0e-7)), FREQUENCY, ASD,
                    note="the 2S1/2 level's 1e-9 cm^-1 is negligible in quadrature")  # fmt: skip


def lamb_evidence(scene):
    """Dirac's zero beside the measured shift and the ASD's, both far beyond the standard uncertainties (A16b.2)."""
    return [
        ("Dirac's levels, one level for 2S1/2 and 2P1/2 (A16b.2)", lamb_theory(), lundeen_measurement()),
        ("Dirac's levels, one level for 2S1/2 and 2P1/2 (A16b.2)", lamb_theory(), asd_lamb_measurement()),
    ]


def hydrogen_fine_structure(scene):
    _at_rest(scene, "Hydrogen, n = 2 and n = 3 levels")


def hydrogen_residual_budget(scene):
    _at_rest(scene, "Hydrogen, the n = 2 residual budget")


def lamb_shift_residual(scene):
    _at_rest(scene, "Hydrogen, the Lamb shift 2S1/2 - 2P1/2")


HYDROGEN_FINE_STRUCTURE = Preset(
    "HYDROGEN_FINE_STRUCTURE",
    "The n = 2 and n = 3 levels of hydrogen",
    "The doublets of hydrogen's n = 2 and n = 3 levels: Schrodinger's zero, Dirac's 0.3650421 cm^-1 for n = 2 "
    "and Dirac's plus the electron's anomaly, 0.3658878 cm^-1, beside NIST's 0.3658881 cm^-1.",
    hydrogen_fine_structure,
    focus=None,
    view="systems",
    tier="16b",
    evidence=fine_structure_evidence,
)

HYDROGEN_RESIDUAL_BUDGET = Preset(
    "HYDROGEN_RESIDUAL_BUDGET",
    "The residual budget of the n = 2 doublet",
    "Dirac's splitting leaves -25.361 MHz, 1692 standard uncertainties, against NIST; the electron's anomaly, "
    "a_e, adds 25.353 MHz and leaves -7.9 kHz, 0.53 standard uncertainties.",
    hydrogen_residual_budget,
    focus=None,
    view="systems",
    tier="16b",
    evidence=n2_evidence,
)

LAMB_SHIFT_RESIDUAL = Preset(
    "LAMB_SHIFT_RESIDUAL",
    "The Lamb shift, the residual Dirac's levels cannot give",
    "2S1/2 and 2P1/2 are one level in Dirac's theory, so its shift is zero; the measured 2S1/2 - 2P1/2 is "
    "1057.845 MHz, the residual that Tier 17b's radiative corrections must explain.",
    lamb_shift_residual,
    focus=None,
    view="systems",
    tier="16b",
    evidence=lamb_evidence,
)

TIER16B_PRESETS = [HYDROGEN_FINE_STRUCTURE, HYDROGEN_RESIDUAL_BUDGET, LAMB_SHIFT_RESIDUAL]
