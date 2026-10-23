"""Effective temperatures of main-sequence spectral types, from Mamajek's archived table (Tier 19; docs/guides/data.md).

The table is the updated form of Pecaut and Mamajek (2013), Table 5, version 2022.04.16, saved in files/ on 2026-10-17
(EEM_dwarf_UBVIJHK_colors_Teff_2026-10-17.txt, with its NOTE). Each Teff is read from the file in code: the row of the
spectral type, the column headed Teff. The table prints no uncertainty for a type's mean Teff, so each figure is held
as a statement, its least count the printed unit, 1 K (A0.40).
"""

from pathlib import Path

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, stated

KELVIN = Dimension(temperature=1)
FILE = Path(__file__).resolve().parent / "files" / "EEM_dwarf_UBVIJHK_colors_Teff_2026-10-17.txt"

MAMAJEK = Source(
    "M. J. Pecaut and E. E. Mamajek, 'Intrinsic colors, temperatures, and bolometric corrections of pre-main "
    "sequence stars', ApJS 208, 9 (2013), arXiv:1307.2657, Table 5, in its updated form version 2022.04.16",
    where="the archived file files/EEM_dwarf_UBVIJHK_colors_Teff_2026-10-17.txt, the Teff column",
    url="https://doi.org/10.1088/0067-0049/208/1/9",
)


def printed_teff(spectral_type):
    """The Teff column of the first row of `spectral_type`, as the archived file prints it (a decimal text)."""
    header = None
    for line in FILE.read_text(encoding="utf-8").splitlines():
        if line.startswith("#SpT") and header is None:
            header = line.lstrip("#").split()
            continue
        fields = line.split()
        if header and fields and fields[0] == spectral_type:
            return fields[header.index("Teff")]
    raise KeyError(f"no row {spectral_type!r} in {FILE.name}")


STELLAR_TYPES = Dataset(
    "STELLAR_TYPES",
    "Main-sequence spectral types' effective temperatures, from Mamajek's archived table",
    MAMAJEK,
    [
        stated("A0V effective temperature", printed_teff("A0V"), KELVIN, MAMAJEK,
               note="the Teff column of the A0V row; no uncertainty printed"),
    ],  # fmt: skip
    note="Read from the archived file in code (printed_teff); Tier 19's notes cite the A0V row.",
)
