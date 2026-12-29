"""Gauss-Legendre quadrature, written here because the engine runs on the math module alone.

Nodes and weights of the n-point rule are the roots of the Legendre polynomial P_n, found by Newton's
method from the standard cosine start, and the weights are 2 / ((1 - x^2) P_n'(x)^2). The integral over
[a, b] is split into panels, each with the 5-point rule (exact for polynomials of degree 9).

Error: the rule's error on a panel of width h falls as h^10 times the fourth-derivative-type constant of
the integrand; the estimate returned is |I(2N panels) - I(N panels)|, which bounds the error of the finer
value from above in the smooth case, since the finer value's error is smaller by about 2^10.
"""

TIER = (18, "a")  # the tier that introduced this module

import math

ORDER = 5
PANELS = 8


def _legendre(n, x):
    p_prev, p = 1.0, x
    for k in range(2, n + 1):
        p_prev, p = p, ((2 * k - 1) * x * p - (k - 1) * p_prev) / k
    dp = n * (x * p - p_prev) / (x * x - 1.0)
    return p, dp


def _nodes_and_weights(n):
    nodes, weights = [], []
    for i in range(1, n + 1):
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(100):
            p, dp = _legendre(n, x)
            step = p / dp
            x -= step
            if abs(step) < 1e-16:
                break
        _, dp = _legendre(n, x)
        nodes.append(x)
        weights.append(2.0 / ((1.0 - x * x) * dp * dp))
    return nodes, weights


NODES, WEIGHTS = _nodes_and_weights(ORDER)


def _panel_sum(f, a, b, panels):
    h = (b - a) / panels
    total = 0.0
    for j in range(panels):
        middle = a + (j + 0.5) * h
        for x, w in zip(NODES, WEIGHTS):
            total += w * f(middle + 0.5 * h * x)
    return total * h / 2.0


def integrate(f, a, b, panels=PANELS):
    """Return (value, error) for the integral of f over [a, b]; the error is |I(2 panels) - I(panels)|."""
    if a == b:
        return 0.0, 0.0
    coarse = _panel_sum(f, a, b, panels)
    fine = _panel_sum(f, a, b, 2 * panels)
    return fine, abs(fine - coarse)
