"""The speed of sound, measured: in metals, as a handbook prints it, and in dry air.

Tier 9's materials take their bar speed from here (A9.20), and its sound in air sets
Newton's and Laplace's predictions beside the measured speed. A handbook figure printed
without an uncertainty enters with the precision its digits show, half a unit of its last
nonzero digit, read as a bound (kind "maximum", decision 2 of docs/plans/decisions.md):
the rounding alone, which says nothing of how far one steel differs from another.
"""

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, measured

SPEED = Dimension(length=1, time=-1)
DENSITY = Dimension(length=-3, mass=1)

CRC = Source(
    "D. R. Lide (ed.), CRC Handbook of Chemistry and Physics, Boca Raton: CRC Press, table "
    "'Speed of sound in various media', solids",
    where="rows 'Aluminum, rolled', 'Iron, Armco', 'Steel, mild', 'Steel, stainless 347': "
    "V_l (plane longitudinal), V_s (plane shear), V_ext (extensional, thin rods), m/s",
    url="https://www.rfcafe.com/references/general/velocity-sound-media.htm",
)
WONG = Source(
    "G. S. K. Wong, 'Speed of sound in standard air', J. Acoust. Soc. Am. 79(5), 1359-1366 "
    "(1986)",
    where="abstract: c0 = 331.29 m/s in standard dry air at 0 C and 101.325 kPa, maximum "
    "uncertainty about 200 ppm",
)
HARDY = Source(
    "H. C. Hardy, D. Telfair and W. H. Pielemeier, 'The velocity of sound in air', J. Acoust. "
    "Soc. Am. 13(3), 226-233 (1942)",
    where="abstract: interferometer measurements, 331.44 +- 0.05 m/s in dry air at 0 C",
)
CRC_AIR = Source(
    "R. C. Weast (ed.), CRC Handbook of Chemistry and Physics, 61st ed., Boca Raton: CRC "
    "Press (1980), the density of dry air, as quoted by G. Elert (ed.), The Physics "
    "Factbook, 'Density of air'",
    where="dry air at 0 C and 760 mm Hg: 1.2929 kg/m^3",
    url="https://hypertextbook.com/facts/2000/RachelChu.shtml",
)

PRINTED = (
    "precision as printed: half a unit of the last nonzero digit, a bound read as a "
    "rectangular distribution; the spread between alloys is wider and unstated"
)

ROWS = (  # material: plane longitudinal, plane shear, extensional in a thin rod
    ("rolled aluminium", "6420", "3040", "5000"),
    ("Armco iron", "5960", "3240", "5200"),
    ("mild steel", "5960", "3235", "5200"),
    ("stainless steel 347", "5790", "3100", "5000"),
)


def _bound(text):
    """Half a unit of the printed figure's last nonzero digit, as decimal text."""
    digits = text.rstrip("0")
    place = len(text) - len(digits)
    return f"{5 * 10 ** place // 10}" if place else "0.5"


def _rows():
    found = []
    for name, plane, shear, rod in ROWS:
        for column, text in (("bulk", plane), ("shear", shear), ("bar", rod)):
            found.append(
                measured(f"{name}, {column}", text, _bound(text), SPEED, CRC, "maximum", PRINTED)
            )
    return found


SOUND = Dataset(
    "SOUND",
    "The speed of sound in metals and in dry air",
    CRC,
    _rows()
    + [
        measured(
            "dry air at 0 C, Wong",
            "331.29",
            "0.066258",
            SPEED,
            WONG,
            "maximum",
            "200 ppm of 331.29 m/s, a maximum. Wong computed it from the equation of state "
            "and published thermodynamic data for the gases of standard air (gamma / M): a "
            "figure derived from measurements of other quantities, no timing of a sound.",
        ),
        measured(
            "dry air at 0 C, Hardy, Telfair and Pielemeier",
            "331.44",
            "0.05",
            SPEED,
            HARDY,
            "standard",
            "Their interferometer's own measurement. The abstract does not say whether +- 0.05 "
            "is a standard uncertainty, a probable error or a bound; read as one standard "
            "deviation until the paper is read (docs/sources/TO_READ.md).",
        ),
        measured(
            "dry air at 0 C and 760 mm Hg, density",
            "1.2929",
            "0.00005",
            DENSITY,
            CRC_AIR,
            "maximum",
            "precision as printed, one source: a comparison that uses it is optimistic "
            "(decision 2 of docs/plans/decisions.md).",
        ),
    ],
    note="Every figure as its source prints it; the metals' digits carry their precision as "
    "printed alone. Traced by web search on 2026-10-06; the sources' own pages are listed "
    "in docs/sources/TO_READ.md where they were not read.",
)
