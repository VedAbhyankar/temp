"""The Casimir effect's sources and Lamoreaux's 1997 figures, as printed (docs/guides/data.md; Tier 17a).

Casimir (1948) derives the parallel-plate energy and force; he prints no measurement, so the record holds his paper as
the formula's source. Lamoreaux (1997) measures the force between a flat plate and a spherical lens with a torsion
pendulum and fits it as (1 + delta) times the theory plus an offset; his figures were read in an open copy of the
paper (Tier 17a's notes, the literature). The paper does not state, in what was read, whether its +- is one standard
deviation, so each figure is held as a statement, its sigma None, and a comparison with it is undecided (A0.40) until
the convention is read; the printed digits are its least count.
"""

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, stated

DIMENSIONLESS = Dimension()
METRE = Dimension(length=1)

CASIMIR_1948 = Source(
    "H. B. G. Casimir, 'On the attraction between two perfectly conducting plates', Proc. K. Ned. Akad. Wet. 51, "
    "793 (1948)",
    where="the energy -pi^2 hbar c / (720 d^3) per area and the force -pi^2 hbar c / (240 d^4) per area; not opened "
    "(unverified): the formulas are checked against Tier 17a's derivation",
)
LAMOREAUX_1997 = Source(
    "S. K. Lamoreaux, 'Demonstration of the Casimir Force in the 0.6 to 6 um Range', Phys. Rev. Lett. 78, 5-8 (1997)",
    where="read in an open copy (https://www.mit.edu/~kardar/research/seminars/Casimir/PRL-Lamoreaux.pdf), "
    "2026-10-21 (4 pages, figures rendered; no values printed in Figs. 3 and 4); the erratum (Phys. Rev. Lett. 81, 5475, 1998) not opened",
    url="https://doi.org/10.1103/PhysRevLett.78.5",
)

CASIMIR = Dataset(
    "CASIMIR",
    "Lamoreaux's 1997 measurement of the Casimir force, as printed; Casimir's 1948 paper as the formula's source",
    LAMOREAUX_1997,
    [
        stated("delta, the fitted excess over the theory", "0.01", DIMENSIONLESS, LAMOREAUX_1997,
               note="printed 0.01 +- 0.05 over 216 sweeps (eq. 9, p. 8), 'taken as the degree of precision'; "
               "the paper does not define the +- as a standard deviation, so the figure stays a statement and "
               "its verdict is undecided"),
        stated("delta, the printed +- about it", "0.05", DIMENSIONLESS, LAMOREAUX_1997,
               note="the +- printed with delta; its convention not stated in the paper (read 2026-10-21 in the "
               "open copy, 4 pages)"),
        stated("lens radius of curvature", "0.113", METRE, LAMOREAUX_1997,
               note="printed 11.3 +- 0.1 cm; the erratum's 12.5 +- 0.3 cm, as later reviews report it, unverified"),
        stated("closest approach", "0.6e-6", METRE, LAMOREAUX_1997, note="printed 'about 0.6 um'"),
    ],  # fmt: skip
    note="Read by tests/test_tier17a_presets.py against the notes; Casimir 1948 is CASIMIR_1948, a source with "
    "no figure.",
)
