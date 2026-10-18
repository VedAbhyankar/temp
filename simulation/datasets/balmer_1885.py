"""Balmer's formula of 1885, the first law of the hydrogen lines: lambda = b n^2 / (n^2 - 4), with b the constant he fitted.

Balmer printed his constant in Angstrom, as 3645.6, in his note "Notiz uber die Spectrallinien des Wasserstoffs" (Annalen der
Physik und Chemie, new series 25, 80-87, 1885). The printed figure has its last place at 0.1 Angstrom, read as a maximum of
half that unit (A0.40), so its sigma is 0.05 Angstrom, carried as the record's. The constant is held UNVERIFIED: the paper's text
was not read for this record, and the figure is the one the secondary literature quotes. Balmer's wavelengths were in air, the
lines of Angstrom's measurements; the comparison with NIST is therefore in air (hydrogen_lines.py).
"""

from engine.tier0_kinematics_scalar.quantity import METRE
from simulation.data import Dataset, Source, measured

BALMER_1885_SOURCE = Source(
    "J. J. Balmer, 'Notiz uber die Spectrallinien des Wasserstoffs', Annalen der Physik und Chemie, new series 25, "
    "80-87 (1885)",
    "the constant b, printed as 3645.6 Angstrom (UNVERIFIED: the paper's text not read; the figure as the secondary "
    "literature quotes it)",
)

BALMER_CONSTANT = "Balmer's constant b"

BALMER_1885 = Dataset(
    "BALMER_1885",
    "Balmer's constant of 1885: the hydrogen lines' formula, lambda = b n^2 / (n^2 - 4), with b in air",
    BALMER_1885_SOURCE,
    [
        measured(BALMER_CONSTANT, "364.56e-9", "0.005e-9", METRE, BALMER_1885_SOURCE, kind="maximum",
                 note="printed 3645.6 Angstrom: least count 0.1 Angstrom, half of it a maximum; UNVERIFIED"),
    ],
    note="A statement of a historical figure: its sigma is read from the printed decimal, the paper not read (A0.40).",
)
