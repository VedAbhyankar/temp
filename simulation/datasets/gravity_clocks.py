"""What experiments found when clocks stood at different heights in the Earth's field: the data Tier
15a's presets set beside the weak-field clock.

The GPS figures live in simulation/datasets/relativity.py (Ashby 2003, equations 18, 35 and 36), and
this module refers to them by their labels. Conventions: docs/DATA.md.

Pound and Rebka's figures are traced through two secondary sources that print them, since the
paper's page could not be read from the review's container (2026-10-12: the APS page sits behind a
challenge, the course mirror did not resolve): J. Mester's IHP 2006 lecture "Experimental tests of
general relativity" (luth.obspm.fr/IHP06/lectures/mester-vinet/IHP-2GravRedshift.pdf, slides 5 and
10), and arXiv:2604.23250, equation 13. Pound and Snider's ratio is read from the abstract of the
1965 paper as a search of the APS page returned it. Each is to be checked against the printed page.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE
from simulation.data import Dataset, Source, measured, stated

POUND_REBKA = Source(
    "R. V. Pound and G. A. Rebka, 'Apparent weight of photons', Physical Review Letters 4, "
    "337-341 (1960)",
    where="the tower's 22.5 m; the difference of the fractional shifts with the source below and "
    "with it above, (5.13 ± 0.51) × 10^-15, twice the one-way shift g h/c^2: the "
    "reversal cancels every shift that keeps its sign when the path turns round; the ratio of the "
    "measured to the predicted shift, +1.05 ± 0.10. Traced through Mester (IHP 2006, slides 5 and "
    "10) and arXiv:2604.23250 eq. 13; the page itself is still to be read",
    url="https://doi.org/10.1103/PhysRevLett.4.337",
)
POUND_SNIDER = Source(
    "R. V. Pound and J. L. Snider, 'Effect of gravity on gamma radiation', Physical Review 140, "
    "B788-B803 (1965)",
    where="the abstract: the result is 0.9990 ± 0.0076 times the value the equivalence principle "
    "predicts, the ± its statistical standard deviation from the counts, with a systematic limit "
    "of 0.010 given apart; the 75 ft path of the Jefferson Laboratory tower. Read as a search "
    "returned the abstract; the page is still to be read",
    url="https://doi.org/10.1103/PhysRev.140.B788",
)

HARVARD_TOWER_HEIGHT = "22.5"  # m, the flight path's height at Jefferson Tower (Mester, slide 5)

GRAVITY_CLOCKS = Dataset(
    "GRAVITY_CLOCKS",
    "Clocks at different heights in the Earth's field: the measurements of gravitational redshift",
    POUND_REBKA,
    [
        measured(
            "Pound and Rebka's shift, source below minus source above", "5.13e-15", "0.51e-15",
            DIMENSIONLESS, POUND_REBKA,
            note="The difference of the two directions' fractional shifts, 2 g h/c^2 in "
            "prediction; half of it, (2.57 ± 0.26) × 10^-15, is the one-way figure often quoted, "
            "which the paper does not print as such.",
        ),
        measured(
            "Pound and Rebka's measured shift over the prediction", "1.05", "0.10",
            DIMENSIONLESS, POUND_REBKA,
            note="Printed as (Δν)exp/(Δν)th = +1.05 ± 0.10. With 5.13 it implies a prediction "
            "near 4.9 × 10^-15 for the two directions.",
        ),
        measured(
            "Pound and Snider's measured shift over the prediction", "0.9990", "0.0076",
            DIMENSIONLESS, POUND_SNIDER,
            note="The ± is statistical; the authors set a systematic limit of 0.010 apart, which "
            "this standard uncertainty leaves out.",
        ),
        stated(
            "height of the Harvard flight path", HARVARD_TOWER_HEIGHT, METRE, POUND_REBKA,
            note="The tower's vertical path; Pound and Snider's abstract gives 75 ft.",
        ),
    ],
    note="Pound and Rebka through secondary sources (module docstring); the GPS figures are in "
    "simulation/datasets/relativity.py (Ashby 2003).",
)
