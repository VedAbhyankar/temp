"""The Mars Climate Orbiter's periapsis: the Mishap Investigation Board's figures.

The Phase I report gives the first periapsis the last trajectory correction aimed for, the
estimates made after it, the lowest altitude the craft could survive, the estimate made
afterwards with the small forces read in newton seconds, and the factor by which the
impulses were low. It gives no uncertainty for any of them, and neither the number nor the
size of the angular momentum desaturation (AMD) events: those stay out of every comparison.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE
from simulation.data import Dataset, Source, stated

MIB = Source(
    "Mars Climate Orbiter Mishap Investigation Board, Phase I Report, NASA, 10 November 1999",
    where="p. 6 (root cause; the AMD events 10 to 14 times more often than expected); p. 7 (about "
    "170 km lower than planned); p. 13 (226 km aimed for by TCM-4, 150 to 170 km the week "
    "before, 110 km an hour before MOI, 80 km survivable); p. 14 ('low by a factor of 4.45 "
    "(1 pound force=4.45 Newtons)'; 57 km reconstructed)",
    url="https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf",
)

MARS_CLIMATE_ORBITER = Dataset(
    "MARS_CLIMATE_ORBITER",
    "The Mars Climate Orbiter's first periapsis: aimed, estimated, survivable, reconstructed",
    MIB,
    [
        stated("Periapsis aimed for by TCM-4", "226e3", METRE, MIB, "p. 13."),
        stated("Periapsis estimated an hour before MOI", "110e3", METRE, MIB, "p. 13."),
        stated("Lowest periapsis survivable", "80e3", METRE, MIB, "p. 13."),
        stated("Periapsis reconstructed, impulses in N s", "57e3", METRE, MIB, "p. 14."),
        stated("Trajectory lower than planned", "170e3", METRE, MIB, "p. 7: 'approximately'."),
        stated("Factor the impulses were low", "4.45", DIMENSIONLESS, MIB, "p. 14, as printed."),
    ],
    note="Figures as printed, each checked against the report's text on 2026-10-08, none with an "
    "uncertainty: statements, every comparison "
    "undecided. The AMD events' count and size are not given and are not used.",
)
