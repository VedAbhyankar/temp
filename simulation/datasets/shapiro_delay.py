"""The PPN parameter γ from Cassini's radio links past the Sun, for Tier 15c's preset SHAPIRO_DELAY_CASSINI.

Units: dimensionless. Conventions: docs/guides/data.md.

- Cassini, 2002 solar conjunction: Bertotti, Iess and Tortora, Nature 425, 374-376 (2003), DOI 10.1038/nature01997.
  The abstract prints γ = 1 + (2.1 ± 2.3) × 10⁻⁵, read from the publisher's page (confirmed); the body of the paper
  is not open to us, so the geometry of the conjunction is unverified (docs/notes/tier_notes/tier15c.md).
"""

from mathematics.core.quantity import DIMENSIONLESS
from simulation.epistemic.data import Dataset, Source, measured

BERTOTTI_2003 = Source(
    "B. Bertotti, L. Iess and P. Tortora, 'A test of general relativity using radio links with the Cassini "
    "spacecraft', Nature 425, 374-376 (2003)",
    where="γ = 1 + (2.1 ± 2.3) × 10⁻⁵, the abstract; the body of the paper is not open to us",
    url="https://doi.org/10.1038/nature01997",
)

CASSINI_GAMMA = "the PPN parameter γ − 1, by Cassini's radio links past the Sun, 2002"

SHAPIRO_DELAY_DATA = Dataset(
    "SHAPIRO_DELAY_CASSINI",
    "The PPN parameter γ − 1 from Cassini's radio links past the Sun, 2002",
    BERTOTTI_2003,
    [
        measured(CASSINI_GAMMA, "0.000021", "0.000023", DIMENSIONLESS, BERTOTTI_2003,
                 note="Dimensionless: γ − 1, 0 in general relativity (A0.40); the abstract's (2.1 ± 2.3) × 10⁻⁵."),  # fmt: skip
    ],
    note="Bertotti, Iess and Tortora (2003) for the 2002 conjunction of Cassini.",
)
