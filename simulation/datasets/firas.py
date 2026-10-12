"""The cosmic microwave background's temperature, as COBE's FIRAS instrument fixed it: the black
body Tier 14d's photon gas is set beside (docs/DATA.md, "Tier 14d").

Fixsen (2009) gives T = 2.72548 +/- 0.00057 K for the whole spectrum. The record holds the
temperature alone. The 43 spectral points that FIRAS measured are not in this record, and no
fit of the photon gas to them was made: the comparison is of the peak frequency and of the
total energy density, each derived from this one figure.

The "+/-" is read here as one standard deviation, the convention Tier 14d uses for every
figure (A0.40). Fixsen's own statement of what his "+/-" measures was not read: this is the
one place the reading is an assumption, and the note of the measurement states it.
"""

from engine.tier12_thermodynamics.units import KELVIN
from simulation.data import Dataset, Source, measured

FIXSEN = Source(
    "D. J. Fixsen, 'The Temperature of the Cosmic Microwave Background', The Astrophysical "
    "Journal 707, 916-920 (2009), doi:10.1088/0004-637X/707/2/916",
    where="the abstract, as printed in arXiv:0911.1955 (the figure 2.72548 +/- 0.00057 K); the "
    "fit's section and table were not read",
    url="https://arxiv.org/abs/0911.1955",
)

FIRAS = Dataset(
    "FIRAS",
    "COBE FIRAS: the temperature of the cosmic microwave background",
    FIXSEN,
    [
        measured(
            "CMB temperature",
            "2.72548",
            "0.00057",
            KELVIN,
            FIXSEN,
            note="the whole-spectrum fit; +/- read as one standard deviation (see the module)",
        ),
    ],
    note="Crossref (10.1088/0004-637X/707/2/916): Fixsen, ApJ 707, 916-920, published 2009-11-30; "
    "the figure checked against the arXiv text on 2026-10-12.",
)
