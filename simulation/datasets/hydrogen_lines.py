"""The Balmer lines of hydrogen in air, as NIST's Atomic Spectra Database prints them (docs/DATA.md).

Retrieved 2026-10-12 from the ASD lines query (H I, air wavelengths, 430 to 660 nm), and saved beside
this module as files/nist_asd_h_lines_2026-10-12.tsv. The observed air wavelengths are the measured
figures, each with the uncertainty the ASD prints, read as a standard uncertainty (one standard
deviation). The ASD's own statement of its uncertainty convention, and its version number, were not
read: the page prints neither, so the version is taken as 5.12 as the review of this module set it.
The Ritz columns are the ASD's fitted values from the levels, and they appear in the notes below.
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
    note="Air wavelengths by Edlen (1966), the formula NIST ASD uses; the vacuum figures are the run's.",
)
