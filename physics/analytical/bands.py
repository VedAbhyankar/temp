"""H's band under Stormer-Verlet, proven for a linear oscillator.

For H = p^2 / (2m) + k q^2 / 2, one Verlet step (a half kick, a drift, a half kick) keeps
    H~ = p^2 / (2m) + 1/2 k (1 - (omega h / 2)^2) q^2
exactly, omega = sqrt(k / m): the step is a linear map with determinant 1 whose invariant
quadratic form this is. H - H~ = 1/2 k (omega h / 2)^2 q^2 lies between 0 and
H~ (omega h)^2 / (4 - (omega h)^2), so H stays in that band about H~ for every step,
with no growth: a proven band, beside the estimated one of a nonlinear system (A10.10).

Derivation: docs/notes/tier_notes/tier10.md, "Why a symplectic step keeps H near its value".

For a nonlinear separable H = 1/2 p^T M^-1 p + V(q) the step is the flow, to O(h^5) in one
step, of the modified Hamiltonian
    H~ = H + h^2 H2,  H2 = (1/12) V''(v, v) - (1/24) F . M^-1 F,  v = M^-1 p, F = -grad V,
found by matching the step's Taylor expansion in h to the flow's (Interlude D of the book). Its
remainder, of order h^4, is estimated (A10.10).
"""

TIER = (10, "")  # the tier that introduced this module

from physics.analytical import integrators
from mathematics.linalg import linear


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


def verlet_shadow(system, phase, dt, mass=None):
    """(H~, h^2 H2): Stormer-Verlet's modified Hamiltonian to its first correction at `phase`,
    and the correction itself, H2 = (1/12) V''(v, v) - (1/24) F . M^-1 F with v = M^-1 p and
    F = -grad V. Only for a separable H with a constant M (A10.9), the form the step itself
    needs; the remainder of the series, of order h^4, is left out and estimated (A10.10)."""
    q, p, t = list(phase.q), list(phase.p), phase.t
    if mass is None:
        mass = integrators.separable_mass(system, q, t)  # A10.9: the step's own condition
    n = len(q)
    jacobian = integrators.field_jacobian(system, q + p, t)  # its block d(p_dot)/dq is -V''
    v = linear.solve(mass, p)
    force = integrators.forces(system, q, t)
    pushed = linear.solve(mass, force)
    curvature = -sum(v[i] * jacobian[n + i][j] * v[j] for i in range(n) for j in range(n))
    pull = sum(f * g for f, g in zip(force, pushed))
    correction = dt * dt * (curvature / 12.0 - pull / 24.0)
    return system.hamiltonian(q, p, t) + correction, correction
