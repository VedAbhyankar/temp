"""The half-lives of even-even alpha emitters, from NUBASE 2020's ground states (docs/guides/data.md).

Each half-life is the printed figure in its printed unit, converted to seconds in code; the
unit's length is read from the table (y is taken as the Julian year, 365.25 days, unverified:
the saved file states no length, and Kondev et al. (2021) is to be read, audit D10). Only emitters whose printed alpha branch is 100 per cent are used, so
the half-life is the alpha half-life. The file is saved under files/ (retrieved 2026-10-12, with
its note there).
"""

from pathlib import Path

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, measured

NUBASE_TABLE = Path(__file__).resolve().parent / "files" / "nubase2020_nubase_4.mas20_2026-10-12.txt"

NUBASE_2020 = Source(
    "F. G. Kondev, M. Wang, W. J. Huang, S. Naimi and G. Audi, 'The NUBASE2020 evaluation of "
    "nuclear physics properties', Chinese Physics C 45, 030001 (2021), doi:10.1088/1674-1137/abddae",
    where="nubase_4.mas20.txt, the ground state (i = 0) of each nuclide: half-life T, its unit, "
    "and its uncertainty dT, in the columns the file's own format gives; the alpha branch is "
    "read from its decay-mode column. Saved whole as files/nubase2020_nubase_4.mas20_2026-10-12.txt",
    url="https://www-nds.iaea.org/amdc/ame2020/nubase_4.mas20.txt",
)

# (Z, A, name): even-even nuclides whose printed alpha branch is 100 per cent.
EMITTER_NUCLIDES = (
    (84, 210, "Po-210"),
    (84, 212, "Po-212"),
    (84, 214, "Po-214"),
    (84, 216, "Po-216"),
    (86, 220, "Rn-220"),
    (86, 222, "Rn-222"),
    (88, 224, "Ra-224"),
    (88, 226, "Ra-226"),
    (90, 228, "Th-228"),
    (90, 230, "Th-230"),
    (90, 232, "Th-232"),
    (92, 234, "U-234"),
    (92, 236, "U-236"),
    (92, 238, "U-238"),
    (94, 242, "Pu-242"),
)

# Seconds per unit as NUBASE prints it (y = 365.25 d).
SECONDS = {
    "ns": 1e-9,
    "us": 1e-6,
    "ms": 1e-3,
    "s": 1.0,
    "m": 60.0,
    "h": 3600.0,
    "d": 86400.0,
    "y": 365.25 * 86400.0,
    "ky": 1e3 * 365.25 * 86400.0,
    "My": 1e6 * 365.25 * 86400.0,
    "Gy": 1e9 * 365.25 * 86400.0,
}


def ground_states(text=None):
    """{(Z, A): (half-life text, unit, uncertainty text, decay-mode text)} for every ground state."""
    if text is None:
        text = NUBASE_TABLE.read_text(encoding="utf-8")
    states = {}
    for line in text.splitlines():
        if line.startswith("#") or len(line) < 90:
            continue
        Z, A = int(line[4:7]), int(line[0:3])
        if line[7] != "0" or line[16] != " ":  # i = 0: the ground state; no isomer letter
            continue
        states[(Z, A)] = (line[69:78].strip(), line[78:80].strip(), line[81:88].strip(),
                          line[119:].strip())
    return states


def _emitters():
    states = ground_states()
    emitters = []
    for Z, A, name in EMITTER_NUCLIDES:
        text, unit, spread, modes = states[(Z, A)]
        if "A=100" not in modes:  # the alpha branch must be 100 per cent as printed
            raise ValueError(f"{name}: the printed alpha branch is not 100 per cent: {modes}")
        factor = SECONDS[unit]
        value = f"{float(text) * factor:.9e}"
        sigma = f"{float(spread) * factor:.9e}"
        measurement = measured(f"{name} half-life, s", value, sigma, Dimension(time=1),
                               NUBASE_2020, note=f"NUBASE 2020 as printed: {text} {unit} "
                               f"+- {spread} {unit}")
        emitters.append((Z, A, name, measurement))
    return tuple(emitters)


EMITTERS = _emitters()

ALPHA_DECAY = Dataset(
    "ALPHA_DECAY",
    "The alpha half-lives of fifteen even-even emitters, ground states (NUBASE 2020)",
    NUBASE_2020,
    [measurement for _, _, _, measurement in EMITTERS],
    note="Each half-life is the alpha half-life: the printed branch is 100 per cent. Q-values "
    "come from the AME 2020 mass excesses (simulation/datasets/nuclei.py).",
)
