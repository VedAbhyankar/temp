"""The action of a path, S = integral of L dt, and how it changes when the path is wiggled.

A path is given at the times t_k = t0 + k h, k = 0..n with n even: its coordinates and
their rates there. Simpson's rule,

    S_n = h/3 [L_0 + 4 L_1 + 2 L_2 + ... + 4 L_(n-1) + L_n],

errs by -(t1 - t0) h^4 L''''/180 for a smooth integrand, so S_n - S_(n/2) is 15 times the
error of S_n to leading order, and (S_n - S_(n/2)) / 15 is the estimate of it (Richardson,
A10.10), returned beside S_n.

A wiggle that vanishes at both ends, eta(t) = eps sin(pi (t - t0) / tau), tau = t1 - t0,
added to a true path q(t), changes S by

    S(eps) - S(0) = 1/2 integral (M eta_dot^2 - K eta^2) dt + O(eps^3),

the first-order term zero because q is a true path (the Euler-Lagrange equations,
integrated by parts against eta). For the ball in a pull of strength g (M = m, K = 0, U
linear in the height): m pi^2 eps^2 / (4 tau), a minimum. For a small swing (M = m l^2,
K = m g l): (m l^2 eps^2 tau / 4)(pi^2 / tau^2 - omega^2), which changes sign at tau = pi /
omega, half a period: past it the true path is a saddle of S, no minimum (Jacobi).

Derivation: docs/tier_notes/tier10.md, "The action of a path".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum


def action(system, times, path):
    """S along a path by Simpson's rule, and its error estimate (A10.10): path(t) gives
    (q, q_dot) in floats at each of `times`, equally spaced, an even number of steps."""
    n = len(times) - 1
    if n < 4 or n % 2:
        raise ValueError("Simpson's rule needs an even number of steps, at least four")
    values = []
    for t in times:
        q, q_dot = path(t)
        values.append(float(system.lagrangian(list(q), list(q_dot), t)))
    fine = _simpson(values, times[1] - times[0])
    coarse = _simpson(values[::2], times[2] - times[0])
    return fine, abs(fine - coarse) / 15.0  # A10.10: Richardson's estimate


def wiggled(path, coordinate, size, start, end):
    """The path with eta = size sin(pi (t - start) / (end - start)) added to one coordinate:
    zero at both ends, so every wiggled path joins the same two events."""
    span = end - start

    def moved(t):
        q, q_dot = path(t)
        phase = math.pi * (t - start) / span
        q, q_dot = list(q), list(q_dot)
        q[coordinate] += size * math.sin(phase)
        q_dot[coordinate] += size * math.pi / span * math.cos(phase)
        return q, q_dot

    return moved


def _simpson(values, h):
    inner = compensated_sum(
        (4.0 if k % 2 else 2.0) * v for k, v in enumerate(values[1:-1], start=1)
    )
    return h / 3.0 * (values[0] + inner + values[-1])
