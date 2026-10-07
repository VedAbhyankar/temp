"""Sensitivity to the start, measured: twins, the largest Lyapunov exponent and the horizon.

The laws give one future for each exact start (A0.4). Two starts a small delta_0 apart
part, while the separation is small, as delta_0 e^(lambda t), lambda the largest Lyapunov
exponent: the linearized flow, the step's Jacobian Phi, stretches a small separation most
along one direction, and almost every separation turns into it. Benettin's method reads
lambda from twins: step both by tau, measure their separation delta_k, record
ln(delta_k / delta_0), and pull the twin back to delta_0 along the line joining them, so
that the separation stays in the linear regime; then

    lambda ~ (1 / (N tau)) sum_k ln(delta_k / delta_0).

A phase-space separation mixes coordinates and momenta, so it is measured in scales, one
per component: |delta z|^2 = sum (delta z_i / s_i)^2. Any two such norms bound each other
by constants, which drop out of (1/t) ln as t grows: lambda does not depend on the scales,
and a finite-time estimate depends on them by at most ln(C) / t.

The estimate is read in windows of equal length; their spread is shown beside it, since a
chaotic motion stretches unevenly. The horizon of a start known to delta_0 is the moment
the range it implies spans the motion: ln(Delta / delta_0) / lambda while the separation
grows as e^(lambda t), read from a run where a twin's angle and the system's span Delta
(A10.11).

G. Benettin, L. Galgani, A. Giorgilli and J.-M. Strelcyn, Meccanica 15, 9-20 and 21-30
(1980). Derivation: docs/tier_notes/tier10.md, "Twins, and the horizon".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier10_analytical.coordinates import PhaseState


class LyapunovEstimate:
    """lambda over the whole run, and its estimate in each window, in s^-1 (A10.11)."""

    def __init__(self, logs, tau, windows):
        if len(logs) < windows or windows < 1:
            raise ValueError(f"{len(logs)} renormalizations cannot fill {windows} windows")
        self.logs, self.tau = list(logs), tau
        self.value = compensated_sum(logs) / (len(logs) * tau)
        size = len(logs) // windows
        self.windows = [
            compensated_sum(logs[w * size : (w + 1) * size]) / (size * tau) for w in range(windows)
        ]
        mean = compensated_sum(self.windows) / windows
        spread = compensated_sum((x - mean) ** 2 for x in self.windows) / max(windows - 1, 1)
        self.spread = math.sqrt(spread)  # the windows' standard deviation
        self.running = []  # (t, the estimate from 0 to t)
        total = 0.0
        for k, x in enumerate(self.logs):
            total += x
            self.running.append(((k + 1) * tau, total / ((k + 1) * tau)))

    def __repr__(self):
        return f"LyapunovEstimate({self.value:.4g} s^-1, window spread {self.spread:.2g})"


def separation(a, b, scales=None):
    """|delta z| between two phase states, each component over its scale (1 by default)."""
    za, zb = a.flat(), b.flat()
    scales = scales or [1.0] * len(za)
    return math.sqrt(compensated_sum(((x - y) / s) ** 2 for x, y, s in zip(za, zb, scales)))


def offset(phase, component, delta):
    """A twin: `phase` with component `component` of z = (q, p) moved by delta."""
    z = list(phase.flat())
    z[component] += delta
    n = len(z) // 2
    return PhaseState(z[:n], z[n:], phase.t)


def twin_run(step, phase, twin, steps, every=1):
    """Step a system and its twin together: [(t, phase, twin)] each `every` steps, from t0."""
    history = [(phase.t, phase, twin)]
    for k in range(steps):
        phase, twin = step(phase), step(twin)
        if (k + 1) % every == 0:
            history.append((phase.t, phase, twin))
    return history


def benettin(step, phase, delta0, steps_per_tau, renormalizations, scales=None, component=0):
    """ln(delta_k / delta_0) for each tau of a run, the twin pulled back to delta_0 along
    the line joining them after each, Benettin's method (A10.11)."""
    scales = scales or [1.0] * len(phase.flat())
    twin = offset(phase, component, delta0 * scales[component])
    logs = []
    for _ in range(renormalizations):
        for _ in range(steps_per_tau):
            phase, twin = step(phase), step(twin)
        d = separation(phase, twin, scales)
        if d == 0.0:  # A10.11: twins that meet exactly cannot be pulled apart along a line
            raise ValueError("the twins met: no direction to renormalize along (A10.11)")
        logs.append(math.log(d / delta0))
        za, zb = phase.flat(), twin.flat()
        z = [x + (y - x) * (delta0 / d) for x, y in zip(za, zb)]
        n = len(z) // 2
        twin = PhaseState(z[:n], z[n:], twin.t)
    return logs


def lyapunov_estimate(step, phase, delta0, dt, steps_per_tau, renormalizations, windows,
                      scales=None, component=0):  # fmt: skip
    """The largest Lyapunov exponent of the run from `phase`, with its windows (A10.11)."""
    logs = benettin(step, phase, delta0, steps_per_tau, renormalizations, scales, component)
    return LyapunovEstimate(logs, steps_per_tau * dt, windows)


def horizon(history, span=2.0 * math.pi):
    """The first t at which a range (t, lower, upper) spans `span`, or None (A10.11)."""
    for t, lower, upper in history:
        if upper - lower >= span:  # A10.11: the range covers the motion; no prediction holds
            return t
    return None


def predicted_horizon(delta0, lam, size=1.0):
    """ln(size / delta_0) / lambda: when a separation growing as e^(lambda t) reaches size."""
    if lam <= 0.0:
        return math.inf
    return math.log(size / delta0) / lam
