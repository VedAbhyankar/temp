"""Newton's pendulum collisions (Principia, 1687, the Scholium after the Laws of Motion): the
third law and the keeping of momentum in collisions, tested with pendulums of ten feet.

Newton let the bodies fall through arcs of 8, 12 or 16 feet and measured the chords of the
arcs they rose through after meeting, a chord standing for a velocity; he "found always,
without an error of 3 inches, that when the bodies concurred together directly, equal
changes towards the contrary parts were produced in their motions". The figure kept here
is that statement: the imbalance of the two changes of motion, as a share of the motion
before, is zero within 3 inches in 8 feet, a stated maximum read as a rectangular
uncertainty, sigma = a / sqrt(3) (JCGM 100:2008, section 4.3.7; docs/plans/decisions.md,
decision 3).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal, sqrt
from simulation.data import Dataset, Measurement, Source

PRINCIPIA_SCHOLIUM = Source(
    "I. Newton, Philosophiae Naturalis Principia Mathematica (1687), translated by A. Motte as "
    "The Mathematical Principles of Natural Philosophy (1729)",
    where="the Scholium after the Axioms, or Laws of Motion: 'Thus trying the thing with "
    "pendulums of ten feet, in unequal as well as equal bodies, and making the bodies to concur "
    "after a descent through large spaces, as of 8, 12, or 16 feet, I found always, without an "
    "error of 3 inches, that when the bodies concurred together directly, equal changes towards "
    "the contrary parts were produced in their motions'",
    url="https://archive.org/details/newtonspmathema00newtrich",
)

# A stated maximum of 3 inches in the shortest descent's chord of 8 feet, 96 inches: the
# rectangular uncertainty a / sqrt(3) of the share 3/96.
MAXIMUM = decimal("3", DIMENSIONLESS) / decimal("96", DIMENSIONLESS)

NEWTON_COLLISIONS = Dataset(
    "NEWTON_COLLISIONS",
    "Newton's pendulum collisions, the third law in percussions",
    PRINCIPIA_SCHOLIUM,
    [
        Measurement(
            "momentum imbalance, pendulums",
            decimal("0", DIMENSIONLESS),
            MAXIMUM / sqrt(decimal("3", DIMENSIONLESS)),
            PRINCIPIA_SCHOLIUM,
            note="Newton found the two changes equal; the largest error he admits, 3 inches in "
            "the chords, over the shortest descent, 8 feet, is a stated maximum of 1/32 of the "
            "motion, whose standard uncertainty is (1/32)/sqrt(3) = 0.018.",
            basis="stated maximum",
        ),
    ],
    note="The share is dimensionless; its uncertainty is one standard deviation.",
)
