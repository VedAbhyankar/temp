"""Stern-Gerlach silver-beam space quantization measurements (1922) (docs/guides/data.md).

W. Gerlach and O. Stern, 'Der experimentelle Nachweis der Richtungsquantelung im Magnetfeld',
Zeitschrift fur Physik 9, 349-352 (1922), and companion paper 'Das magnetische Moment des
Silberatoms', Zeitschrift fur Physik 9, 353-355 (1922). Microscopic dimensions of the split silver
deposit: beam length 1.1 mm, beam width a = 0.11 mm, split width b = 0.20 mm; inferred magnetic
moment near one Bohr magneton.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE
from simulation.epistemic.data import Dataset, Source, stated

GERLACH_STERN_1922A = Source(
    "W. Gerlach and O. Stern, 'Der experimentelle Nachweis der Richtungsquantelung im Magnetfeld', "
    "Zeitschrift fur Physik 9, 349-352 (1922)",
    where="microscope dimensions of the silver deposit: length 1.1 mm, beam width 0.11 mm, "
    "split separation 0.20 mm",
    url="https://doi.org/10.1007/BF01326983",
)

GERLACH_STERN_1922B = Source(
    "W. Gerlach and O. Stern, 'Das magnetische Moment des Silberatoms', "
    "Zeitschrift fur Physik 9, 353-355 (1922)",
    where="evaluation of the silver atomic magnetic moment at one Bohr magneton within ~10%",
    url="https://doi.org/10.1007/BF01326984",
)

STERN_GERLACH_1922 = Dataset(
    "STERN_GERLACH_1922",
    "Gerlach and Stern (1922) silver-beam split dimensions and magnetic moment",
    GERLACH_STERN_1922A,
    [
        stated(
            "split silver-beam separation b on collector plate",
            "0.00020",
            METRE,
            GERLACH_STERN_1922A,
            note="Printed 0.20 mm under microscope; no standard uncertainty printed.",
        ),
        stated(
            "unsplit silver-beam width a",
            "0.00011",
            METRE,
            GERLACH_STERN_1922A,
            note="Printed 0.11 mm under microscope.",
        ),
        stated(
            "silver deposit length on collector plate",
            "0.0011",
            METRE,
            GERLACH_STERN_1922A,
            note="Printed 1.1 mm under microscope.",
        ),
        stated(
            "silver atom magnetic moment in Bohr magnetons",
            "1.0",
            DIMENSIONLESS,
            GERLACH_STERN_1922B,
            note="Reported as one Bohr magneton to within about 10%; no formal sigma stated.",
        ),
    ],
    note="Empirical anchor for Tier 14c and Tier 16b spin-1/2 Stern-Gerlach beam splitting.",
)
