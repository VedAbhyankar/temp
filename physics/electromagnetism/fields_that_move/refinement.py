"""The grid's truncation estimated by refinement, where no proof is practical (A11.38).

A run is repeated at half the cell and half the step, the Courant number kept. For a scheme
of order p the coarse run's error is about 2^p / (2^p - 1) times the gap between the two:
4/3 for the Yee scheme's second order (Richardson). A third run at a quarter checks the
order the runs show, log2 of the ratio of the two gaps; an estimate whose observed order
lies far from 2 is flagged. The result is an estimate, labelled so: no proven range.
Derivation: docs/notes/tier_notes/tier11c.md, "What the dispersion relation proves".
"""

TIER = (11, "c")  # the tier that introduced this module

import math

ORDER = 2  # the Yee scheme's order in the cell and the step, at a fixed Courant number
TOLERANCE = 0.5  # an observed order further than this from ORDER flags the estimate


def estimate(coarse, fine, order=ORDER):
    """The estimated error of the coarse run's value: the gap times 2^p / (2^p - 1) (A11.38)."""
    return abs(fine - coarse) * 2.0**order / (2.0**order - 1.0)


def observed_order(coarse, fine, finest):
    """log2 of (coarse - fine) / (fine - finest): the order three runs, each at half the
    last's cell, show; None where a gap is zero or the gaps change sign."""
    first, second = coarse - fine, fine - finest
    if first == 0.0 or second == 0.0 or (first > 0.0) != (second > 0.0):
        return None
    return math.log2(first / second)


def trusted(order):
    """Whether an observed order is close enough to the scheme's to trust the estimate."""
    return order is not None and abs(order - ORDER) <= TOLERANCE
