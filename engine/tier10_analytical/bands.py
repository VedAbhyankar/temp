"""H's band under Stormer-Verlet, proven for a linear oscillator.

For H = p^2 / (2m) + k q^2 / 2, one Verlet step (a half kick, a drift, a half kick) keeps
    H~ = p^2 / (2m) + 1/2 k (1 - (omega h / 2)^2) q^2
exactly, omega = sqrt(k / m): the step is a linear map with determinant 1 whose invariant
quadratic form this is. H - H~ = 1/2 k (omega h / 2)^2 q^2 lies between 0 and
H~ (omega h)^2 / (4 - (omega h)^2), so H stays in that band about H~ for every step,
with no growth: a proven band, beside the estimated one of a nonlinear system (A10.10).

Derivation: docs/tier_notes/tier10.md, "Why a symplectic step keeps H near its value".
"""


def shadow_energy(q, p, mass, stiffness, dt):
    """H~ = p^2 / (2m) + 1/2 k (1 - (omega h / 2)^2) q^2, the quantity Verlet keeps."""
    squeeze = 1.0 - stiffness * dt * dt / (4.0 * mass)
    return p * p / (2.0 * mass) + 0.5 * stiffness * squeeze * q * q


def band(omega, dt):
    """(omega h)^2 / (4 - (omega h)^2): how far H may lie above H~, as a fraction of H~.
    Verlet is stable below omega h = 2, where the band is finite (A10.10)."""
    x = omega * dt
    x2 = x * x
    if not x2 < 4.0:  # A10.10: beyond omega h = 2 the step is unstable and has no band
        raise ValueError(f"omega h = {x} is at or past Verlet's limit of stability, 2 (A10.10)")
    return x2 / (4.0 - x2)
