"""The Balmer lines of hydrogen in air, as NIST's Atomic Spectra Database prints them (docs/DATA.md).

UNVERIFIED: the ASD query was refused on 2026-10-12 (its form rejected the column settings), so
these figures are the values the coordinator gave, not read from the ASD page. Their uncertainties
are not read either, so each is stated without a sigma and no comparison decides on it. Verify
against https://physics.nist.gov/cgi-bin/ASD/lines1.pl before any figure is quoted.
"""

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, stated

WAVELENGTH = Dimension(length=1)

NIST_ASD = Source(
    "A. Kramida, Yu. Ralchenko, J. Reader and NIST ASD Team, 'NIST Atomic Spectra Database', "
    "version 5.12, National Institute of Standards and Technology, Gaithersburg, MD (2024)",
    where="lines query, H I, air wavelengths, 430 to 660 nm; UNVERIFIED (query refused 2026-10-12)",
    url="https://physics.nist.gov/asd",
)

BALMER_AIR = Dataset(
    "BALMER_AIR",
    "The Balmer lines of hydrogen in air, from NIST's measured wavelengths (unverified)",
    NIST_ASD,
    [
        stated("H-alpha, air, nm", "656.279", WAVELENGTH, NIST_ASD,
               note="UNVERIFIED: no uncertainty read"),
        stated("H-beta, air, nm", "486.135", WAVELENGTH, NIST_ASD,
               note="UNVERIFIED: no uncertainty read"),
        stated("H-gamma, air, nm", "434.047", WAVELENGTH, NIST_ASD,
               note="UNVERIFIED: no uncertainty read"),
    ],  # fmt: skip
    note="Air wavelengths by Edlen (1966), the formula NIST ASD uses; the vacuum figures are the run's.",
)
