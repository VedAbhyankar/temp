"""Kusch and Foley's measurement of the electron's g factor in 1948, the first to find the anomaly.

Kusch and Foley's abstract (Phys. Rev. 74, 250, 1948) states g_S = 2 (1.00119 +- 0.00005). READ FROM THE ABSTRACT ONLY, through
the publisher's page, on 2026-10-19; the paper's body was not read, and the uncertainty is the abstract's, kept as printed. The anomaly a = g_S / 2 - 1 is 0.00119 with the same
+- 0.00005, carried as printed: whether the printed +- is a standard uncertainty is not read, so it is taken as one, and the
note records this (A0.40).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from simulation.data import Dataset, Source, measured

KUSCH_FOLEY_SOURCE = Source(
    "P. Kusch and H. M. Foley, 'The Magnetic Moment of the Electron', Phys. Rev. 74, 250 (1948)",
    "the abstract only: g_S = 2 (1.00119 +- 0.00005); read on 2026-10-19; the paper's body not read; uncertainty as the abstract prints it",
    url="https://journals.aps.org/pr/abstract/10.1103/PhysRev.74.250",
)

KUSCH_FOLEY_ANOMALY = "a_e, Kusch and Foley 1948"

KUSCH_FOLEY_1948 = Dataset(
    "KUSCH_FOLEY_1948",
    "Kusch and Foley, 1948: the electron's g factor from the atomic beam, the anomaly 0.00119",
    KUSCH_FOLEY_SOURCE,
    [
        measured(KUSCH_FOLEY_ANOMALY, "0.00119", "0.00005", DIMENSIONLESS, KUSCH_FOLEY_SOURCE,
                 note="g_S / 2 - 1 = 0.00119 +- 0.00005, from the abstract's 1.00119 +- 0.00005; the +- taken as a "
                      "standard uncertainty (the convention not read)"),
    ],
    note="A historical figure, read from its abstract; its least count is the printed 0.00001 in the anomaly.",
)
