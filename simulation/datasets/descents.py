"""Descents timed on tracks of several shapes: the brachistochrone tried on a bench.

A billiard ball rolled from rest down eight grooved tracks between one start and one
end, 73.4 cm lower; the third and fourth, the cycloid and its neighbours, were fastest.
The source prints no uncertainty, so each time is a statement and decides nothing alone
(A0.40); the pattern across the paths is the evidence.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from simulation.epistemic.data import Dataset, Measurement, Source, stated

AKOGLU_2017 = Source(
    "R. Akoglu, S. H. Mazharimousavi and M. Halilsoy, 'Cycloid experiment for freshmen "
    "physics labs', arXiv 1702.06597 (2017)",
    where="Table I, 'The length and the time taken, corresponding to each path'; the "
    "track's height 2a = 73.4 cm, Eq. (4); P1 the straight line, P4 the cycloid (Eq. 5)",
    url="https://arxiv.org/abs/1702.06597",
)

LENGTHS = ("137.1", "142.1", "144.1", "146.2", "150.2", "154.3", "158.5", "162.6")  # cm
CENTIMETRE = decimal("0.01", METRE)
TIMES = ("0.740", "0.663", "0.654", "0.652", "0.654", "0.656", "0.668", "0.677")  # s


def _in_centimetres(label, printed):
    """A length printed in cm with no uncertainty, converted to metres: a statement."""
    value = decimal(printed, DIMENSIONLESS) * CENTIMETRE
    return Measurement(label, value, None, AKOGLU_2017,
                       "Printed in cm to the last digit, no resolution cited: no sigma (undecided).",
                       "unknown")


DESCENTS = Dataset(
    "DESCENTS",
    "A billiard ball's times down eight tracks",
    AKOGLU_2017,
    [
        stated(f"Path P{k + 1}, time", time, SECOND, AKOGLU_2017,
               note="Printed to the millisecond, no resolution cited: no sigma (undecided).")
        for k, time in enumerate(TIMES)
    ]
    + [_in_centimetres(f"Path P{k + 1}, length", length) for k, length in enumerate(LENGTHS)]
    + [_in_centimetres("The drop, 2a", "73.4")],
    note="No uncertainty is printed and no instrument's resolution is cited, so each time and "
    "length is a statement: every comparison with one time is undecided; the "
    "ratio of the line's time to the cycloid's tests the shapes with g and the ball's "
    "rolling factored out.",
)
