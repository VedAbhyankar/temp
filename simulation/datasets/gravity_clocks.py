"""What experiments found when clocks stood at different heights in the Earth's field: the data Tier
15a's presets set beside the weak-field clock.

The GPS figures live in simulation/datasets/relativity.py (Ashby 2003, equations 35 and 36), and
this module refers to them by their labels. Each figure is copied as its source prints it.
Conventions: docs/DATA.md.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE
from simulation.data import Dataset, Source, measured, stated

POUND_REBKA = Source(
    "R. V. Pound and G. A. Rebka, 'Apparent weight of photons', Physical Review Letters 4, "
    "337-341 (1960)",
    where="the measured fractional shift (2.57 ± 0.26) × 10^-15 for the 22.5 m flight path at "
    "Harvard's Jefferson Tower, and the predicted gh/c^2 = 2.46 × 10^-15; as the owner's brief and "
    "docs/plans/beyond_tier_13.md give them; the page is still to be read (verify)",
    url="https://doi.org/10.1103/PhysRevLett.4.337",
)
POUND_SNIDER = Source(
    "R. V. Pound and J. L. Snider, 'Effect of gravity on gamma radiation', Physical Review 140, "
    "B788-B803 (1965)",
    where="the ratio of the measured shift to its prediction, 0.9990 ± 0.0076; as the owner's brief "
    "and docs/plans/beyond_tier_13.md give it; the page is still to be read (verify)",
    url="https://doi.org/10.1103/PhysRev.140.B788",
)

HARVARD_TOWER_HEIGHT = "22.5"  # m, the flight path's height at Jefferson Tower, from the 1960 paper

GRAVITY_CLOCKS = Dataset(
    "GRAVITY_CLOCKS",
    "Clocks at different heights in the Earth's field: the measurements of gravitational redshift",
    POUND_REBKA,
    [
        measured(
            "fractional shift of gamma rays over 22.5 m at Harvard", "2.57e-15", "0.26e-15",
            DIMENSIONLESS, POUND_REBKA,
            note="The 1960 shift against the prediction 2.46 × 10^-15 (gh/c^2).",
        ),
        measured(
            "measured shift over the prediction, Pound and Snider", "0.9990", "0.0076",
            DIMENSIONLESS, POUND_SNIDER,
            note="The 1965 ratio, the measured shift over gh/c^2 (verify against the paper).",
        ),
        stated(
            "height of the Harvard flight path", HARVARD_TOWER_HEIGHT, METRE, POUND_REBKA,
            note="The flight path's vertical length, as the 1960 paper states it.",
        ),
    ],
    note="Figures from the owner's brief and docs/plans/beyond_tier_13.md; the GPS figures are in "
    "simulation/datasets/relativity.py (Ashby 2003).",
)
