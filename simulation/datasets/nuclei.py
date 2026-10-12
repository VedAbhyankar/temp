"""The atomic mass excesses of the trigger's nuclei, and the whole AME 2020 table for the fit.

The mass excess of a nuclide is its atomic mass less its mass number, in keV (AME 2020's
convention). The table is saved whole under files/ (retrieved 2026-10-12, with its note there);
a figure printed with '#' is extrapolated, and no row of this module uses one. The AME gives
each uncertainty as one standard deviation (Wang et al., Part II).
"""

import re
from pathlib import Path

from engine.tier0_kinematics_scalar.quantity import Dimension, decimal
from simulation.data import Dataset, Source, measured

AME_TABLE = Path(__file__).resolve().parent / "files" / "ame2020_mass_1.mas20_2026-10-12.txt"

AME_2020 = Source(
    "W. J. Wang et al., 'The AME 2020 atomic mass evaluation (II). Tables, graphs and "
    "references', Chinese Physics C 45, 030003 (2021), doi:10.1088/1674-1137/abddaf",
    where="mass_1.mas20.txt, the table of mass excesses: the column of mass excess in keV and "
    "its uncertainty in keV, read for the nuclides named; saved whole as files/"
    "ame2020_mass_1.mas20_2026-10-12.txt",
    url="https://www-nds.iaea.org/amdc/ame2020/mass_1.mas20.txt",
)

# (Z, A) and the name the trigger gives each nucleus; H-1 and the neutron close the binding sum.
TRIGGER_NUCLIDES = (
    (1, 2, "H-2"),
    (2, 4, "He-4"),
    (6, 12, "C-12"),
    (26, 56, "Fe-56"),
    (28, 62, "Ni-62"),
    (82, 208, "Pb-208"),
    (92, 235, "U-235"),
    (92, 238, "U-238"),
)
_NUMBER = re.compile(r"-?\d+(\.\d*)?")
_ELEMENT = re.compile(r"[A-Za-z]{1,2}")


def ame_rows(text=None):
    """Every nuclide of the table: (Z, N, A, element, excess text, uncertainty text, measured).

    The integers before the element are N, Z, A in that order; the first two numbers after it
    are the mass excess and its uncertainty, as printed. A row whose mass excess carries '#' is
    extrapolated (measured False). Each row's N + Z = A is checked as it is read.
    """
    if text is None:
        text = AME_TABLE.read_text()
    rows = []
    for line in text.splitlines():
        tokens = line.split()
        position = next((i for i, t in enumerate(tokens) if _ELEMENT.fullmatch(t)), None)
        if position is None or position < 3:
            continue
        ints = tokens[position - 3:position]
        if not all(t.lstrip("-").isdigit() for t in ints):
            continue
        N, Z, A = (int(t) for t in ints)
        numbers = [t for t in tokens[position + 1:] if _NUMBER.fullmatch(t.rstrip("#"))]
        if len(numbers) < 2:
            continue
        if N + Z != A:  # a row that fails this check raises an error
            raise ValueError(f"row {A}{tokens[position]}: N + Z = {N + Z} is not A = {A}")
        excess, spread = numbers[0], numbers[1]
        measured_row = "#" not in excess and "#" not in spread
        rows.append((Z, N, A, tokens[position], excess.rstrip("#"), spread.rstrip("#"),
                     measured_row))
    return rows


# 12C's mass excess is zero by definition: the unified mass unit is a twelfth of its atomic mass.
# A definition enters through decimal(), with no uncertainty (DATA.md).
C12_EXCESS = decimal("0.0", Dimension())


def mass_excess_table():
    """Every measured nuclide's mass excess: {(Z, A): (keV, standard uncertainty keV)} as floats.

    Extrapolated rows (printed with '#') are left out, so every entry is a measurement.
    """
    return {
        (Z, A): (float(excess), float(spread))
        for Z, N, A, element, excess, spread, measured_row in ame_rows()
        if measured_row
    }


def _excess_measurements():
    wanted = {(Z, A): name for Z, A, name in TRIGGER_NUCLIDES}
    wanted[(1, 1)] = "H-1"
    wanted[(0, 1)] = "neutron"
    found = {}
    for Z, N, A, element, excess, spread, measured_row in ame_rows():
        if (Z, A) in wanted and measured_row:
            found[wanted[(Z, A)]] = (excess, spread)
    if float(found["C-12"][0]) != float(C12_EXCESS.value):
        raise ValueError(f"the table prints 12C's mass excess as {found['C-12'][0]}, not 0")
    measured_names = [n for _, _, n in TRIGGER_NUCLIDES if n != "C-12"] + ["H-1", "neutron"]
    return [
        measured(f"{name} mass excess, keV", *found[name], Dimension(), AME_2020,
                 note="AME 2020, 1 sigma, as printed")
        for name in measured_names
    ]


NUCLEI = Dataset(
    "NUCLEI",
    "The mass excesses of the trigger's eight nuclei, and of H-1 and the neutron (AME 2020)",
    AME_2020,
    _excess_measurements(),
    note="Atomic masses: the electrons are counted, their binding energy is not subtracted "
    "(engine assumption A14e.1). The uncertainties are combined in quadrature by the engine, "
    "which neglects the correlations the AME's adjustment leaves between its values.",
)
