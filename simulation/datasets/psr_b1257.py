"""The planets of the pulsar PSR B1257+12 (Lich): Draugr (A), Poltergeist (B) and Phobetor (C), the first planets
found outside the Solar System (Wolszczan and Frail 1992), weighed by their mutual perturbations in the pulsar's
timing.

Every figure is as Konacki and Wolszczan print it (arXiv:astro-ph/0305536, Table 2 and the text, read 2026-12-12 as
the ar5iv copy), with its standard uncertainty: each figure in parentheses is one standard deviation in the last
digits. The periods are printed in days and converted here exactly, 86 400 s to the day. The pulsar's mass is the
canonical 1.4 M_sun the paper assumes, an assumption and not a measurement, so it carries no uncertainty of its own;
the planets' masses and semi-major axes scale with it. The semi-major axes are printed to two figures; a program that
needs more takes them from the periods by Kepler's third law with the assumed mass. Planet A's mass assumes an
inclination of 50 degrees (the text); B's and C's use the first of the paper's two solutions (53 and 47 degrees).
Conventions: docs/guides/data.md.
"""

from mathematics.core.quantity import DIMENSIONLESS, SECOND
from simulation.epistemic.data import Dataset, Source, measured

KONACKI_WOLSZCZAN = Source(
    "M. Konacki and A. Wolszczan, 'Masses and Orbital Inclinations of Planets in the PSR B1257+12 System', The "
    "Astrophysical Journal 591, L147 (2003), doi:10.1086/377093",
    where="Table 2 (periods, semi-major axes, eccentricities, inclinations, masses, epochs of periastron) and the "
    "text (the assumed pulsar mass of 1.4 M_sun; planet A's inclination of 50 degrees). Read as the ar5iv copy of "
    "arXiv:astro-ph/0305536 on 2026-12-12",
    url="https://doi.org/10.1086/377093",
)
DAY = 86400  # exact, the SI day

PSR_B1257 = Dataset(
    "PSR_B1257",
    "PSR B1257+12: the masses and orbits of its three planets",
    KONACKI_WOLSZCZAN,
    [
        measured("orbital period of A (Draugr)", "2182636.8", "259.2", SECOND, KONACKI_WOLSZCZAN,
                 note="25.262(3) d, x 86 400 s/d exactly."),
        measured("orbital period of B (Poltergeist)", "5749220.16", "8.64", SECOND, KONACKI_WOLSZCZAN,
                 note="66.5419(1) d, x 86 400 s/d exactly."),
        measured("orbital period of C (Phobetor)", "8485464.96", "17.28", SECOND, KONACKI_WOLSZCZAN,
                 note="98.2114(2) d, x 86 400 s/d exactly."),
        measured("mass of A (Draugr)", "0.020", "0.002", DIMENSIONLESS, KONACKI_WOLSZCZAN,
                 note="In Earth masses, as printed; inclination 50 degrees assumed."),
        measured("mass of B (Poltergeist)", "4.3", "0.2", DIMENSIONLESS, KONACKI_WOLSZCZAN,
                 note="In Earth masses, as printed; inclination 53(4) degrees."),
        measured("mass of C (Phobetor)", "3.9", "0.2", DIMENSIONLESS, KONACKI_WOLSZCZAN,
                 note="In Earth masses, as printed; inclination 47(3) degrees."),
        measured("eccentricity of B", "0.0186", "0.0002", DIMENSIONLESS, KONACKI_WOLSZCZAN, note="As printed."),
        measured("eccentricity of C", "0.0252", "0.0002", DIMENSIONLESS, KONACKI_WOLSZCZAN, note="As printed."),
        measured("semi-major axis of A", "0.19", "0.005", DIMENSIONLESS, KONACKI_WOLSZCZAN,
                 note="In AU, printed to two figures: half a unit of the last digit."),
        measured("semi-major axis of B", "0.36", "0.005", DIMENSIONLESS, KONACKI_WOLSZCZAN,
                 note="In AU, printed to two figures: half a unit of the last digit."),
        measured("semi-major axis of C", "0.46", "0.005", DIMENSIONLESS, KONACKI_WOLSZCZAN,
                 note="In AU, printed to two figures: half a unit of the last digit."),
    ],
    note="The pulsar's mass, 1.4 M_sun, is the canonical value the paper assumes (no uncertainty is printed).",
)
