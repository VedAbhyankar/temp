"""Electrons as waves: Davisson and Germer's beams on nickel (1927), and the electron double slit of Tonomura and
colleagues (1989).

Davisson and Germer print each beam's colatitude to a whole degree, with no uncertainty beside it; their own bound on
a beam's offset from the grating line is "from zero to about four degrees" (p. 730), read as a maximum, so each angle's
sigma is 4 / sqrt 3 degrees (A0.40). The grating constant is printed as 2.15 Angstrom, its least count 0.01 Angstrom,
read as a maximum of half that unit. The accelerating voltages, 54 V and 65 V, are printed to the volt with no
uncertainty: statements (A0.40), entered at their printed values.

Tonomura's record is confirmed through Crossref (doi:10.1119/1.16104); its text was not read. The accelerating voltage
of 50 kV is held as a statement, UNVERIFIED. The run's slit separation and screen distance are not the paper's: they
are an illustrative geometry, labelled so in `simulation/mechanics/wave_runs.py`, and no figure here stands for them.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE
from physics.electromagnetism.charge.units import VOLT
from simulation.epistemic.data import Dataset, Source, measured, stated


DAVISSON_GERMER_SOURCE = Source(
    "C. Davisson and L. H. Germer, Phys. Rev. 30, 705 (1927), Table I (p. 722), pp. 718, 724, 730",
    "the {111}-azimuth beam at 54 V and colatitude 50 degrees, the {100}-azimuth beam at 65 V and "
    "44 degrees (Table I); the grating constant d = 3^(1/2) s / 2 = 2.15 Angstrom from s = 2.48 "
    "Angstrom (p. 724); the angles corrected by 2 cos(phi - 1 deg) for the target's tilt (p. 718); "
    "the beams' systematic offsets from the grating lines, 'corrections in angle ranging from zero "
    "to about four degrees' (p. 730); read from the scanned paper",
)

ANGLE_54 = "the 54 V beam, colatitude in degrees"
ANGLE_65 = "the 65 V beam, colatitude in degrees"
GRATING = "the surface grating's constant d"
VOLTAGE_54 = "the first beam's accelerating voltage"
VOLTAGE_65 = "the second beam's accelerating voltage"
_OFFSET = "the paper's 0 to 4 degree offsets (p. 730), a maximum; printed to the whole degree"

DAVISSON_GERMER_1927 = Dataset(
    "DAVISSON_GERMER_1927",
    "Davisson and Germer, 1927: electron beams diffracted by a nickel crystal",
    DAVISSON_GERMER_SOURCE,
    [
        measured(ANGLE_54, "50", "4", DIMENSIONLESS, DAVISSON_GERMER_SOURCE, kind="maximum", note=_OFFSET),
        measured(ANGLE_65, "44", "4", DIMENSIONLESS, DAVISSON_GERMER_SOURCE, kind="maximum", note=_OFFSET),
        measured(GRATING, "2.15e-10", "0.005e-10", METRE, DAVISSON_GERMER_SOURCE, kind="maximum",
                 note="printed as 2.15 Angstrom (p. 724): least count 0.01 Angstrom, half of it a maximum"),
        stated(VOLTAGE_54, "54", VOLT, DAVISSON_GERMER_SOURCE, "printed to the volt, no uncertainty given"),
        stated(VOLTAGE_65, "65", VOLT, DAVISSON_GERMER_SOURCE, "printed to the volt, no uncertainty given"),
    ],
    note="Angles are colatitudes in degrees, after the paper's tilt correction (p. 718).",
)

TONOMURA_SOURCE = Source(
    "A. Tonomura, J. Endo, T. Matsuda, T. Kawasaki and H. Ezawa, Demonstration of single-electron buildup of an "
    "interference pattern, Am. J. Phys. 57, 117-120 (1989), doi:10.1119/1.16104",
    "the accelerating voltage, 50 kV (UNVERIFIED: the paper's text not read; the Crossref record confirmed)",
    url="https://doi.org/10.1119/1.16104",
)

TONOMURA_VOLTAGE = "the electrons' accelerating voltage"

TONOMURA_1989 = Dataset(
    "TONOMURA_1989",
    "Tonomura and colleagues, 1989: the electron double slit built up one electron at a time",
    TONOMURA_SOURCE,
    [
        stated(TONOMURA_VOLTAGE, "50e3", VOLT, TONOMURA_SOURCE,
               "UNVERIFIED; no uncertainty known; the apparatus was an electron biprism"),
    ],
    note="Only the voltage is held, UNVERIFIED. The run's slit geometry is illustrative and is not the paper's.",
)
