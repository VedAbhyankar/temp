"""Balmer's formula of 1885, the first law of the hydrogen lines: lambda = b n^2 / (n^2 - 4), with b the constant he fitted.

Balmer's note "Notiz uber die Spectrallinien des Wasserstoffs" (Annalen der Physik und Chemie, new series 25, 80-87, 1885)
gives the constant as h = 3645.6 in units of 10^-7 mm, that is 3645.6 Angstrom = 364.56 nm; he derived it from Angstrom's
wavelengths, whose own fundamental number Angstrom gave as 3645.589. The text was read in a transcription with a translation,
Carmen Giunta's page (web.lemoyne.edu/~giunta/balmer.html), which quotes the sentence with h = 3645.6 (mm / 10^7) and the
comparison table; the original Annalen scan was not read. The constant is therefore VERIFIED against that transcription, and
not against the scan.

Balmer states the agreement of his formula with Angstrom's four lines as deviations "in the most unfavorable case not more
than 1/40000 of a wavelength" (the same transcription). Read as a maximum, that is a standard uncertainty of (1/40000)/sqrt 3.

Angstrom's 1868 wavelengths rest on a metre standard of Uppsala whose length the sources give as 999.94 or 999.81 mm: the
ratio 999.94/999.81 is 1.30e-4. The sources disagree on which length is true, so the record carries the systematic as a
standard uncertainty of 1.30e-4 centred at zero: its magnitude is the sources' ratio, its sign is not settled by them, and the
explainer reads the sign from the table (BALMER_AIR). Sources: Britannica's biography of Angstrom (the cause), and the
search summaries of sizes.com and Uppsala University's units page (the lengths; those pages were not read in full).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE
from simulation.data import Dataset, Source, measured

BALMER_1885_SOURCE = Source(
    "J. J. Balmer, 'Notiz uber die Spectrallinien des Wasserstoffs', Annalen der Physik und Chemie, new series 25, "
    "80-87 (1885)",
    "h = 3645.6 (10^-7 mm), read in Carmen Giunta's transcription and translation, web.lemoyne.edu/~giunta/balmer.html "
    "(the original scan not read); the 1/40000 agreement from the same transcription",
    url="https://web.lemoyne.edu/~giunta/balmer.html",
)

ANGSTROM_SCALE_SOURCE = Source(
    "A. J. Angstrom, 'Recherches sur le spectre solaire' (1868), and the Uppsala metre standard's length as corrected by "
    "R. Thalen (1884-1885); H. A. Rowland's tables (1887-1893) as the later standard",
    "the ratio 999.94 / 999.81 = 1.30e-4 from search summaries of sizes.com (not read in full) and Britannica's biography "
    "of Angstrom (the cause); the primary Thalen and Rowland papers not read",
)

BALMER_CONSTANT = "Balmer's constant b"
ANGSTROM_SCALE = "Angstrom's wavelength scale, relative systematic"
BALMER_PRECISION = "Balmer's stated agreement with Angstrom, relative"

BALMER_1885 = Dataset(
    "BALMER_1885",
    "Balmer's constant of 1885, the hydrogen lines' formula lambda = b n^2 / (n^2 - 4), with the systematics of Angstrom's scale",
    BALMER_1885_SOURCE,
    [
        measured(BALMER_CONSTANT, "364.56e-9", "0.005e-9", METRE, BALMER_1885_SOURCE, kind="maximum",
                 note="printed 3645.6 (10^-7 mm): least count 0.1 Angstrom, half of it a maximum; VERIFIED against the "
                      "transcription; the scan is still unread"),
        measured(BALMER_PRECISION, "0", "0.0000144", DIMENSIONLESS, BALMER_1885_SOURCE, kind="maximum",
                 note="deviations 'not more than 1/40000 of a wavelength', a maximum: sigma = (1/40000) / sqrt 3"),
        measured(ANGSTROM_SCALE, "0", "0.000130", DIMENSIONLESS, ANGSTROM_SCALE_SOURCE,
                 note="magnitude 999.94 / 999.81 - 1 = 1.30e-4 as a standard uncertainty centred at zero: the sources "
                      "disagree on the sign"),
    ],
    note="Balmer's constant as printed, and the two systematics that bound it: Angstrom's scale and Balmer's stated agreement.",
)
