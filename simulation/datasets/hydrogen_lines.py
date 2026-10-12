"""The Balmer lines of hydrogen in air, as NIST's Atomic Spectra Database prints them (docs/DATA.md).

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
from simulation.data import Dataset, Source, measured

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
