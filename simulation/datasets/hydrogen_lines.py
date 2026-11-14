"""The Balmer lines of hydrogen in air, as NIST's Atomic Spectra Database prints them (docs/guides/data.md).

Retrieved 2026-10-12 from the ASD lines query (H I, air wavelengths, 430 to 660 nm), and saved beside
this module as files/nist_asd_h_lines_2026-10-12.tsv; a fresh query on 2026-10-12 returned the same
figures. The ASD is version 5.12, released 7 November 2024 (its Version History page,
physics.nist.gov/PhysRefData/ASD/Html/verhist.shtml, read 2026-10-12). Its help page for lines
(physics.nist.gov/PhysRefData/ASD/Html/lineshelp.html) states: "All uncertainties given in ASD are meant
to be on the level of one standard deviation", so each printed uncertainty is a standard uncertainty.
The observed air wavelengths are the measured figures, each a blend of the line's fine-structure
components; the Ritz columns are the ASD's values computed from its levels, and they appear in the notes.
The ASD converts vacuum to air with Peck and Reeder (1972), J. Opt. Soc. Am. 62, 958; the engine uses
Edlen (1966), and the two move these lines by under 4e-5 cm^-1, below a thousandth of the smallest
uncertainty here (H-gamma's 0.0006 nm, 0.032 cm^-1).
"""

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, measured, stated

WAVELENGTH = Dimension(length=1)

NIST_ASD = Source(
    "A. Kramida, Yu. Ralchenko, J. Reader and NIST ASD Team, 'NIST Atomic Spectra Database', "
    "version 5.12, National Institute of Standards and Technology, Gaithersburg, MD (2024)",
    where="lines query, H I, air wavelengths, 430 to 660 nm, observed wavelength columns; "
    "retrieved 2026-10-12; saved as files/nist_asd_h_lines_2026-10-12.tsv",
    url="https://physics.nist.gov/cgi-bin/ASD/lines1.pl",
)

BALMER_AIR = Dataset(
    "BALMER_AIR",
    "The Balmer lines of hydrogen in air, observed by NIST's Atomic Spectra Database",
    NIST_ASD,
    [
        measured("H-alpha, air, observed", "656.279e-9", "0.003e-9", WAVELENGTH, NIST_ASD,
                 note="ASD observed wavelength, 3-2; its Ritz value 656.2819 +- 0.0007 nm"),
        measured("H-beta, air, observed", "486.135e-9", "0.005e-9", WAVELENGTH, NIST_ASD,
                 note="ASD observed wavelength, 4-2; its Ritz value 486.1333 +- 0.0003 nm"),
        measured("H-gamma, air, observed", "434.0472e-9", "0.0006e-9", WAVELENGTH, NIST_ASD,
                 note="ASD observed wavelength, 5-2; its Ritz value 434.0471 +- 0.0003 nm"),
    ],  # fmt: skip
    note="Air wavelengths in standard air; the ASD converts with Peck and Reeder (1972), the engine with "
    "Edlen (1966), under 4e-5 cm^-1 apart for these lines; the vacuum figures are the run's.",
)


# Tier 16b's levels and shift. The ASD prints each level in cm^-1 above the ground state with its standard
# uncertainty (H I levels, reference L15291: Kramida, At. Data Nucl. Data Tables 96, 586, 2010); the record holds them
# in m^-1, the printed decimal moved two places, so no rounding enters. The 2P levels rest on the QED theory of the
# levels fitted to the measured intervals: a compiled value, set beside Dirac's as such. The n = 3 levels are the Ek
# column of the lines query, printed with no uncertainty: statements. Retrieved 2026-10-12.
WAVENUMBER = Dimension(length=-1)
FREQUENCY = Dimension(time=-1)
ASD_LEVELS = Source(
    "A. Kramida, Yu. Ralchenko, J. Reader and NIST ASD Team, 'NIST Atomic Spectra Database', "
    "version 5.12, National Institute of Standards and Technology, Gaithersburg, MD (2024)",
    where="H I levels, n = 2: 2S1/2, 2P1/2, 2P3/2 with their printed uncertainties (reference L15291); n = 3: the Ek "
    "column of the lines query for 2S1/2 - 3P1/2 and 2S1/2 - 3P3/2, saved as files/nist_asd_h_lines_2026-10-12.tsv; "
    "retrieved 2026-10-12",
    url="https://physics.nist.gov/PhysRefData/ASD/levels_form.html",
)
LUNDEEN_PIPKIN = Source(
    "S. R. Lundeen and F. M. Pipkin, 'Measurement of the Lamb Shift in Hydrogen, n = 2', Phys. Rev. Lett. 46, "
    "232-235 (1981), doi:10.1103/PhysRevLett.46.232 (Crossref record checked)",
    where="the 2S1/2 - 2P1/2 shift, 1057.845(9) MHz, as CODATA 2018 quotes it; the paper's text was not read",
    url="https://doi.org/10.1103/PhysRevLett.46.232",
)

HYDROGEN_LEVELS = Dataset(
    "HYDROGEN_LEVELS",
    "Hydrogen's n = 2 and n = 3 levels (NIST ASD) and the n = 2 Lamb shift (Lundeen and Pipkin 1981)",
    ASD_LEVELS,
    [
        measured("2P1/2 level", "8225891.91133", "0.00003", WAVENUMBER, ASD_LEVELS,
                 note="printed 82258.9191133(3) cm^-1 above the ground state"),
        measured("2P3/2 level", "8225928.50014", "0.00004", WAVENUMBER, ASD_LEVELS,
                 note="printed 82259.2850014(4) cm^-1 above the ground state"),
        measured("2S1/2 level", "8225895.43992821", "0.00000010", WAVENUMBER, ASD_LEVELS,
                 note="printed 82258.9543992821(10) cm^-1 above the ground state"),
        stated("3P1/2 level", "9749221.1200", WAVENUMBER, ASD_LEVELS,
               note="the lines query's Ek, 97492.211200 cm^-1, printed with no uncertainty"),
        stated("3P3/2 level", "9749231.9611", WAVENUMBER, ASD_LEVELS,
               note="the lines query's Ek, 97492.319611 cm^-1, printed with no uncertainty"),
        measured("2S1/2 - 2P1/2 Lamb shift", "1057.845e6", "0.009e6", FREQUENCY, LUNDEEN_PIPKIN,
                 note="1057.845(9) MHz as CODATA 2018 quotes Lundeen and Pipkin; read as a standard uncertainty"),
    ],
    note="Levels in m^-1 (the printed cm^-1 times 100), the shift in Hz.",
)


def _cm(label):
    """A level of the record in cm^-1, as the engine's closed forms take it."""
    return HYDROGEN_LEVELS[label].value.value / 100.0


def _sigma_cm(label):
    return HYDROGEN_LEVELS[label].sigma.value / 100.0


LEVEL_2P12_CM = _cm("2P1/2 level")
LEVEL_2P32_CM = _cm("2P3/2 level")
LEVEL_2S12_CM = _cm("2S1/2 level")
LEVEL_3P12_CM = _cm("3P1/2 level")
LEVEL_3P32_CM = _cm("3P3/2 level")
# The splitting 2P3/2 - 2P1/2 and its standard uncertainty: the two levels' in quadrature, sqrt(3^2 + 4^2) x 1e-7 =
# 5e-7 cm^-1 (15 kHz). Their correlation is not printed; quadrature treats them as independent (an estimate).
NIST_SPLITTING_CM = LEVEL_2P32_CM - LEVEL_2P12_CM  # 0.3658881 cm^-1
NIST_SPLITTING_SIGMA_CM = (_sigma_cm("2P1/2 level") ** 2 + _sigma_cm("2P3/2 level") ** 2) ** 0.5
LAMB_SHIFT_MHZ = HYDROGEN_LEVELS["2S1/2 - 2P1/2 Lamb shift"].value.value / 1e6
LAMB_SHIFT_SIGMA_MHZ = HYDROGEN_LEVELS["2S1/2 - 2P1/2 Lamb shift"].sigma.value / 1e6

