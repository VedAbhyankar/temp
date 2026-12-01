"""Descents timed on tracks of several shapes: the brachistochrone tried on a bench.

A billiard ball rolled from rest down eight grooved tracks between one start and one
end, 73.4 cm lower; the third and fourth, the cycloid and its neighbours, were fastest.
The source prints no uncertainty: each time and length carries the least count of its last
printed digit (sigma = least count / (2 sqrt 3), data.md), so a single time is decided by the
pattern across the paths, which the record's note names as the evidence.
"""

from mathematics.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from physics.kinematics.records import last_place, least_count_sigma
from simulation.data import Dataset, Measurement, Source, measured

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
    """A length printed in cm, converted to metres, with the least count of its last digit
    (0.1 cm for "137.1", so 0.001 m): sigma = least / (2 sqrt 3)."""
    value = decimal(printed, DIMENSIONLESS) * CENTIMETRE
    least = decimal(last_place(printed), DIMENSIONLESS) * CENTIMETRE
    return Measurement(label, value, least_count_sigma(least), AKOGLU_2017, "Printed in cm.",
                       "least count")


DESCENTS = Dataset(
    "DESCENTS",
    "A billiard ball's times down eight tracks",
    AKOGLU_2017,
    [
        measured(f"Path P{k + 1}, time", time, last_place(time), SECOND, AKOGLU_2017,
                 kind="least count", note="printed to the millisecond: least count 0.001 s")
        for k, time in enumerate(TIMES)
    ]
    + [_in_centimetres(f"Path P{k + 1}, length", length) for k, length in enumerate(LENGTHS)]
    + [_in_centimetres("The drop, 2a", "73.4")],
    note="No uncertainty is printed: each time and length carries its printed least count. The "
    "ratio of the line's time to the cycloid's tests the shapes with g and the ball's "
    "rolling factored out.",
)
