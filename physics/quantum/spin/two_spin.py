"""Two spin one-half particles (A14c.1, A14c.2): their tensor product, the singlet state, the joint
measurement along two unit directions, and the correlation E(a, b) derived from the joint
probabilities. The CHSH combination is the sum of four such correlations.

The basis is |up up>, |up down>, |down up>, |down down>, in that order. The first particle is
measured along a, the second along b; the outcomes are +1 and -1 for each.
"""

TIER = (14, "c")  # the tier that introduced this module

import math

from physics.quantum.spin.measurement import projector
from physics.quantum.spin.pauli import in_plane
from physics.quantum.spin.spinor import NORM_TOLERANCE

OUTCOMES = ((1, 1), (1, -1), (-1, 1), (-1, -1))


class PairState:
    """A state of two spin one-half particles: four complex amplitudes of unit norm."""

    __slots__ = ("amplitudes",)

    def __init__(self, amplitudes):
        values = tuple(complex(value) for value in amplitudes)
        if len(values) != 4:
            raise ValueError(f"two spins have four amplitudes, not {len(values)} (A14c.1)")
        norm = sum(abs(value) ** 2 for value in values)
        if abs(norm - 1.0) > NORM_TOLERANCE:  # A14c.1
            raise ValueError(f"a pair state has unit norm, not {norm!r} (A14c.1)")
        self.amplitudes = values

    def __repr__(self):
        return f"PairState({self.amplitudes!r})"


def tensor(first, second):
    """The product state first (x) second: its amplitude (i, j) is first_i times second_j."""
    return PairState(
        (
            first.up * second.up,
            first.up * second.down,
            first.down * second.up,
            first.down * second.down,
        )
    )


def singlet():
    """The singlet (|up down> - |down up>) / sqrt(2): total spin zero, the pair anticorrelated."""
    root = 1.0 / math.sqrt(2.0)
    return PairState((0j, root, -root, 0j))


def _kron(first, second):
    """The 4 x 4 Kronecker product of two 2 x 2 matrices: row 2 i + k, column 2 j + l."""
    return tuple(
        tuple(first[r // 2][c // 2] * second[r % 2][c % 2] for c in range(4)) for r in range(4)
    )


def _expectation(matrix, amplitudes):
    """The real part of <psi| M |psi>, the rows and columns of M in the basis order above."""
    total = 0j
    for r in range(4):
        image = sum(matrix[r][c] * amplitudes[c] for c in range(4))
        total += amplitudes[r].conjugate() * image
    return total.real


def joint_probabilities(state, a, b):
    """The Born probabilities of the four outcome pairs (s, t) along a and b:
    p(s, t) = <psi| P_a(s) (x) P_b(t) |psi>."""
    probabilities = {}
    for s, t in OUTCOMES:
        matrix = _kron(projector(a, s), projector(b, t))
        probabilities[(s, t)] = _expectation(matrix, state.amplitudes)
    total = sum(probabilities.values())
    if abs(total - 1.0) > NORM_TOLERANCE:  # A14c.2
        raise ArithmeticError(f"the outcomes sum to {total!r}; they must sum to one (A14c.2)")
    return probabilities


def correlation(state, a, b):
    """E(a, b) = sum over s, t of s t p(s, t): the mean product of the two outcomes, from the state."""
    return sum(s * t * p for (s, t), p in joint_probabilities(state, a, b).items())


def measure_pair(state, a, b, uniform):
    """Measure both particles, along a and b, with one draw in [0, 1) from a seeded generator.

    The outcome pairs are taken in the order of OUTCOMES, each with its Born probability, so one
    draw fixes one pair of outcomes.
    """
    if not 0.0 <= uniform < 1.0:  # A14c.2
        raise ValueError(f"a draw lies in [0, 1), not {uniform!r} (A14c.2)")
    probabilities = joint_probabilities(state, a, b)
    # The four floats sum to one only up to rounding: the draw is scaled by their computed sum, so no draw falls past
    # the last cell, and a draw that lands on the sum's rounding goes to the last outcome of positive probability
    # (docs/notes/rigor/archive/tier14c_audit.md, D6).
    target = uniform * sum(probabilities[outcome] for outcome in OUTCOMES)
    cumulative, last_possible = 0.0, None
    for outcome in OUTCOMES:
        cumulative += probabilities[outcome]
        if probabilities[outcome] > 0.0:
            last_possible = outcome
            if target < cumulative:
                return outcome
    return last_possible


def standard_directions():
    """The four directions of the standard CHSH test, as (a, a', b, b') in the x-y plane.

    The angles are a at 0, a' at -pi/2, b at 3 pi/4 and b' at pi/4. With E(a, b) = -a . b the
    four terms are each +1 / sqrt(2), so S = 2 sqrt(2).
    """
    return (
        in_plane(0.0),
        in_plane(-math.pi / 2),
        in_plane(3 * math.pi / 4),
        in_plane(math.pi / 4),
    )


def chsh(state, a, a_prime, b, b_prime):
    """S = E(a, b) - E(a, b') + E(a', b) + E(a', b') for the state."""
    return (
        correlation(state, a, b)
        - correlation(state, a, b_prime)
        + correlation(state, a_prime, b)
        + correlation(state, a_prime, b_prime)
    )
