"""A local hidden-variable model of a pair (A14c.2), against the CHSH bound.

Each pair carries a hidden unit vector lambda, drawn by the caller. The detector along a unit
direction a gives sign(a . lambda); the detector along b gives -sign(b . lambda). Locality: the
outcome on one side depends on its own direction and lambda, and on no direction at the other
side (alice takes no b; bob takes no a). Detection: every pair gives an outcome on both sides,
a zero projection raises an error, so no silent detector is allowed.
"""

TIER = (14, "c")  # the tier that introduced this module

import math

from physics.quantum.spin.pauli import UNIT_TOLERANCE


def _sign_along(direction, hidden):
    """sign(direction . hidden), with the hidden vector checked to be a unit vector (A14c.2)."""
    if abs(hidden.magnitude().value - 1.0) > UNIT_TOLERANCE:  # A14c.2
        raise ValueError(f"a hidden vector is a unit vector, not {hidden!r} (A14c.2)")
    projection = direction.dot(hidden).value
    if projection == 0.0:  # A14c.2
        raise ValueError("a zero projection gives no outcome, so the detector would be silent (A14c.2)")
    return 1 if projection > 0.0 else -1


def alice(direction, hidden):
    """The outcome at the first side: sign(a . lambda). It takes no direction at the other side."""
    return _sign_along(direction, hidden)  # A14c.2 locality: only a and lambda


def bob(direction, hidden):
    """The outcome at the second side: -sign(b . lambda). It takes no direction at the other side."""
    return -_sign_along(direction, hidden)  # A14c.2 locality: only b and lambda


def local_chsh(hidden_vectors, a, a_prime, b, b_prime):
    """S of the local model over the pairs, and its sampling sigma.

    The four correlations come from the same pairs, so the estimate is the mean of the per-pair
    CHSH terms, and its sigma is the standard error of that mean (not a sum of independent ones).
    """
    terms = []
    for hidden in hidden_vectors:
        a_out = alice(a, hidden)
        a_prime_out = alice(a_prime, hidden)
        terms.append(
            a_out * bob(b, hidden)
            - a_out * bob(b_prime, hidden)
            + a_prime_out * bob(b, hidden)
            + a_prime_out * bob(b_prime, hidden)
        )
    count = len(terms)
    mean = sum(terms) / count
    variance = sum((term - mean) ** 2 for term in terms) / (count - 1)
    return mean, math.sqrt(variance / count)
