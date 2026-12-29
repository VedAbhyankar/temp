"""The Patriot's clock at Dhahran: the GAO's table of the time lost after hours of running.

Appendix II of the General Accounting Office's report prints, for 0, 1, 8, 20, 48, 72 and
100 hours of continuous running, the inaccuracy of the time and the shift of the radar's
range gate it caused. The time lost is computed from the chopped tenth, so its printed place is
the least count of a computed figure (DATA.md). The gate's shift depends on the Scud's speed,
which the report does not state for the column: it stays undecided. The report gives the
Scud's speed as Mach 5, about 3750 miles an hour.
"""

from mathematics.core.quantity import METRE, SECOND
from physics.kinematics.records import last_place
from simulation.epistemic.data import Dataset, Source, measured, stated

GAO = Source(
    "U.S. General Accounting Office, 'Patriot Missile Defense: Software Problem Led to "
    "System Failure at Dhahran, Saudi Arabia', report GAO/IMTEC-92-26, 4 February 1992",
    where="Appendix II, 'Effect of Extended Run Time on Patriot Operation', p. 15; the "
    "Scud's speed, pp. 5-6",
    url="https://www-users.cse.umn.edu/~arnold/disasters/GAO-IMTEC-92-96.pdf",
)
SKEEL = Source(
    "R. Skeel, 'Roundoff Error and the Patriot Missile', SIAM News 25, no. 4 (July 1992), p. 11",
    where="the register's tenth, 0.1 x (1 - 2^-20), and the patch that broke the cancellation",
)

# (hours of continuous running, the time's inaccuracy in s, the range gate's shift in m),
# as Appendix II prints them.
GAO_TABLE = (
    ("1", "0.0034", "7"),
    ("8", "0.0275", "55"),
    ("20", "0.0687", "137"),
    ("48", "0.1648", "330"),
    ("72", "0.2472", "494"),
    ("100", "0.3433", "687"),
)
SCUD_MILES_PER_HOUR = "3750"  # GAO, pp. 5-6: "Mach 5", about 3750 miles an hour
MILE = "1609.344"  # metres in an international mile, exact by definition (1959)

PATRIOT = Dataset(
    "PATRIOT",
    "The Patriot's clock at Dhahran: time lost and the range gate's shift, by hours run",
    GAO,
    [
        # computed from the chopped tenth (0.1 x (1 - 2^-20)) for each tick count: the rounding of
        # an exact computation from stated inputs to its printed place (data.md), least count 10^-4 s
        measured(f"Time lost after {h} hours", s, last_place(s), SECOND, GAO,
                 kind="least count",
                 note="Appendix II, as printed; least count 0.0001 s, the rounding of a computed figure.")
        for h, s, _ in GAO_TABLE
    ]
    + [
        stated(f"Range gate shift after {h} hours", m, METRE, GAO,
               "Appendix II, as printed. The Scud's speed the column assumed is not stated, so the "
               "shift is not an exact computation from stated inputs: no sigma (undecided).")
        for h, _, m in GAO_TABLE
    ],
    note="The time lost carries the least count of its printed place, 10^-4 s, as the rounding of "
    "a computed figure. The range gate's shift is undecided: the report does not state the speed "
    "its column assumed, so the shift is not computed from stated inputs.",
)
