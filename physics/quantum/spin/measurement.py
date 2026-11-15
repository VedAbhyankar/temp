"""Ideal projective measurement of spin one half along a unit direction (A14c.1), by the Born rule.

For a unit direction n the projectors are P(s) = (1 + s sigma . n) / 2, with s = +1 or -1. The
probability of the outcome s is |<s n|psi>|^2, which equals <psi| P(s) |psi>; after the outcome
the state is P(s) psi / sqrt(p). The outcomes are +hbar/2 and -hbar/2 along n.
"""

TIER = (14, "c")  # the tier that introduced this module

import math

from physics.quantum.spin.pauli import IDENTITY, along
from physics.quantum.spin.spinor import Spinor

H_PLANCK = 6.62607015e-34  # J s, exact by the 2019 SI definition
HBAR = H_PLANCK / (2.0 * math.pi)  # J s
ZERO_PROBABILITY = 1e-12


def _check_sign(sign):
    if sign not in (1, -1):  # A14c.1
        raise ValueError(f"a spin outcome is +1 or -1, not {sign!r} (A14c.1)")


def outcome_value(sign):
    """The spin component along the measured direction, +hbar/2 or -hbar/2, in J s."""
    _check_sign(sign)
    return sign * HBAR / 2.0


def projector(direction, sign):
    """P(s) = (1 + s sigma . n) / 2: the projector onto the outcome s along the unit direction n."""
    _check_sign(sign)
    sigma = along(direction)
    return tuple(
        tuple((IDENTITY[i][j] + sign * sigma[i][j]) / 2.0 for j in range(2)) for i in range(2)
    )


def _apply(matrix, state):
    return (
        matrix[0][0] * state.up + matrix[0][1] * state.down,
        matrix[1][0] * state.up + matrix[1][1] * state.down,
    )


def probability(state, direction, sign):
    """The Born probability <psi| P(s) |psi> of the outcome s along n. Its imaginary part is zero
    in exact arithmetic, so the real part is returned."""
    projected = _apply(projector(direction, sign), state)
    return (state.up.conjugate() * projected[0] + state.down.conjugate() * projected[1]).real


def measure(state, direction, uniform):
    """Measure along n with a draw in [0, 1): return the outcome sign and the state after it.

    The outcome is +1 when the draw falls below the probability of +1, so one draw from a
    seeded generator fixes one outcome. The state after is P(s) psi / sqrt(p), unit norm again.
    """
    if not 0.0 <= uniform < 1.0:  # A14c.1
        raise ValueError(f"a draw lies in [0, 1), not {uniform!r} (A14c.1)")
    sign = 1 if uniform < probability(state, direction, 1) else -1
    p = probability(state, direction, sign)
    if p < ZERO_PROBABILITY:
        raise ValueError(f"outcome {sign} has probability {p!r}, so it cannot be the result")
    projected = _apply(projector(direction, sign), state)
    root = math.sqrt(p)
    return sign, Spinor(projected[0] / root, projected[1] / root)
