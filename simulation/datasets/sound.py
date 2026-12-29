"""The speed of sound, measured: in metals, as a handbook prints it, and in dry air.

Tier 9's materials take their bar speed from here (A9.20), and its sound in air sets
Newton's and Laplace's predictions beside the measured speed. A handbook figure printed
without an uncertainty enters with the precision its digits show, half a unit of its last
nonzero digit, read as a bound (kind "maximum", decision 2 of docs/project/plans/decisions.md):
the rounding alone, which says nothing of how far one steel differs from another.
"""

from mathematics.core.quantity import Dimension
from simulation.epistemic.data import Dataset, Source, measured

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
            "deviation until the paper is read (docs/project/sources/TO_READ.md).",
        ),
        measured(
            "dry air at 0 C and 760 mm Hg, density",
            "1.2929",
            "0.00005",
            DENSITY,
            CRC_AIR,
            "maximum",
            "precision as printed, one source: a comparison that uses it is optimistic "
            "(decision 2 of docs/project/plans/decisions.md).",
        ),
    ],
    note="Every figure as its source prints it; the metals' digits carry their precision as "
    "printed alone. Traced by web search on 2026-10-06; the sources' own pages are listed "
    "in docs/project/sources/TO_READ.md where they were not read.",
)


MASS = Dimension(mass=1)

MOLDOVER = Source(
    "M. R. Moldover, J. P. M. Trusler, T. J. Edwards, J. B. Mehl and R. S. Davis, "
    "'Measurement of the universal gas constant R using a spherical acoustic resonator', "
    "J. Res. Natl. Bur. Stand. 93(2), 85-144 (1988)",
    where="section 9.3: A0 = c0^2 = 94756.178 m^2/s^2 at 273.16 K, the zero-pressure limit, "
    "its fit's imprecision 0.68 ppm; Table 1, one-sigma ppm: volume 0.28, 0.20, 0.67, 0.20, "
    "0.10, 0.14; temperature 0.8, 0.4; the zero-pressure limit 0.68, 0.30, 0.55; M/gamma0 "
    "0.7, 0.4; table 8: M/gamma0 = 23.968684 g/mol for the working gas, 0.8 ppm. Read on "
    "2026-10-07 from the open copy at PubMed Central, PMC5179197",
    url="https://pmc.ncbi.nlm.nih.gov/articles/PMC5179197",
)

ARGON_SOUND = Dataset(
    "ARGON_SOUND",
    "The speed of sound in argon at 273.16 K and zero pressure (1988)",
    MOLDOVER,
    [
        measured(
            "argon at 273.16 K, zero pressure, Moldover",
            "307.82491",
            "0.00023",
            SPEED,
            MOLDOVER,
            "standard",
            "c0 = sqrt(A0). Its sigma joins Table 1's rows that bear on c0^2 at 273.16 K: the "
            "volume's six (0.81 ppm), the temperature's two (0.89 ppm) and the zero-pressure "
            "limit's three (0.93 ppm), 1.52 ppm in c0^2, half that, 0.76 ppm, in c0. Zero "
            "pressure is the dilute limit, where the gas is ideal.",
        ),
        measured(
            "the mass of an atom of Moldover's working argon",
            "6.6334894e-26",
            "0.0000053e-26",
            MASS,
            MOLDOVER,
            "standard",
            "M = (5/3) 23.968684 g/mol = 39.947807 g/mol over N_A = 6.02214076e23 /mol, exact "
            "since 2019; 0.8 ppm, the isotopic analysis's.",
        ),
    ],
    note="A primary measurement: Moldover's resonator measured the speed of sound itself; R was "
    "the quantity it was built to find. With k and N_A exact since 2019, kinetic theory's "
    "prediction sqrt(5kT/3m) uses no fitted constant.",
)
