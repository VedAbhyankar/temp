"""The speed of a musket ball Robins deduced from his ballistic pendulum (rigour sprint P5, Tier 4).

Benjamin Robins's *New Principles of Gunnery* (London, 1742) reports the pendulum's experiments, with
the speed of the ball each one gives, and the *Mathematical Tracts of the late Benjamin Robins* (1761)
reprints the treatise. The Internet Archive's scan of the 1761 volume was read by two optical-character
passes, and both give the reference result as "the velocity of the bullet is that of 1641 Feet in a
second" (the running head of that page is p. 98 of the reprint). The page marker was read from the
running head in the OCR text; it is to be checked against the page image.

Only this figure is recorded here. The pendulum's own measures (its mass, the centre of gravity's
distance from the axis, the ribbon's distance and the chord of the swing) and the ball's mass come
through the OCR too garbled to take as figures (for instance "xV of a pound" for the ball, "71 4."
inches for the ribbon); they wait for a reading of the page images.

Least count: the figure is printed to a whole foot per second, so the range is half a foot per second
either side, 0.1524 m/s. Robins's own error on the experiment is not stated in the passage read, so
the range is the least count alone, and no comparison holds it as a measured uncertainty.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from simulation.data import Measurement, Source

ROBINS_1742 = Source(
    "B. Robins, New Principles of Gunnery (London, J. Nourse, 1742), reprinted in Mathematical "
    "Tracts of the late Benjamin Robins (1761)",
    where="Proposition IX, the reprint's p. 98 (OCR of the Internet Archive scan "
    "mathematicaltra01robigoog; the page marker from the running head, to be checked against the image)",
    url="https://archive.org/details/mathematicaltra01robigoog",
)

# The international foot is exactly 0.3048 m by definition (1959)
FOOT = decimal("0.3048", METRE)
HALF_FOOT_PER_SECOND = decimal("0.5", DIMENSIONLESS) * FOOT / SECOND

ROBINS_DEDUCED_SPEED = Measurement(
    "Robins: the velocity of the musket ball his pendulum gives, 1641 feet in a second",
    (decimal("1641", DIMENSIONLESS) * FOOT / SECOND).widened_by(HALF_FOOT_PER_SECOND),
    None,
    ROBINS_1742,
    "printed as above, to the foot per second: a historical statement with no uncertainty "
    "printed; the range is the least count, half a foot per second either side (0.1524 m/s)",
)
