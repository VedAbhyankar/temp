"""The innermost stable circular orbit and the photon sphere of the Schwarzschild metric, with proofs.

In units of r_s = 2GM/c² and with λ = L²/(c² r_s²), the effective potential of a timelike orbit per
unit energy is

    V(x) = (1 − 1/x)(1 + λ/x²),        x = r/r_s,

and V'(x) = (x² − 2λx + 3λ)/x⁴ exactly. A circular orbit is a root of V'. Solving the root for λ gives

    λ(x) = x² / (2x − 3),        dλ/dx = 2x(x − 3)/(2x − 3)²,

so the circular orbits at x > 3/2 have λ(x) as their angular momentum. The ISCO is the minimum of
λ(x), where dλ/dx changes sign from − to +: x = 3, λ = 3, that is r = 3 r_s = 6GM/c² and L² = 12G²M²/c².
The photon sphere is the maximum of (1 − 1/x)/x², the λ → ∞ limit of V, where its derivative
x⁻⁴(3 − 2x) changes sign from + to −: x = 3/2, r = 1.5 r_s.

The proofs evaluate each sign in integer arithmetic at a rational point x = num/den, so a bracket is
decided exactly. Derivation: docs/notes/tier_notes/tier15b.md, "The innermost stable orbit".
"""

TIER = (15, "b")  # the tier that introduced this module

ISCO_RADIUS = 3  # in r_s: r = 3 r_s = 6GM/c² (A15b.1)
ISCO_LAMBDA = 3  # λ = L²/(c² r_s²) at the ISCO (A15b.1)
PHOTON_RADIUS = 1.5  # in r_s: r = 1.5 r_s (A15b.1)


def effective_potential(x, lam):
    """V(x) = (1 − 1/x)(1 + λ/x²), the timelike effective potential per unit energy (A15b.1)."""
    return (1 - 1 / x) * (1 + lam / (x * x))


def potential_slope(x, lam):
    """V'(x) = (x² − 2λx + 3λ)/x⁴: exact, the circular orbits are its roots (A15b.1)."""
    return (x * x - 2 * lam * x + 3 * lam) / (x ** 4)


def circular_lambda(x):
    """λ(x) = x²/(2x − 3): the angular momentum that makes x a circular orbit (A15b.1). x > 3/2."""
    if x <= 1.5:
        raise ValueError("a circular orbit lies outside the photon sphere, x > 3/2 (A15b.1)")
    return x * x / (2 * x - 3)


def _sign(value):
    return (value > 0) - (value < 0)


def _isco_slope_sign(num, den):
    """The sign of dλ/dx = 2x(x − 3)/(2x − 3)² at x = num/den, in integers (A15b.1)."""
    if num <= 0 or den <= 0:
        raise ValueError("a bracket point is a positive rational num/den (A15b.1)")
    if 2 * num == 3 * den:
        raise ValueError("the bracket point is on the pole x = 3/2 (A15b.1)")
    return _sign(num - 3 * den)  # 2x > 0 and (2x − 3)² > 0 for x > 0, x ≠ 3/2


def isco_proof(lower=(29, 10), upper=(31, 10)):
    """The ISCO by the sign change of dλ/dx on enclosing intervals: negative at `lower`, positive at
    `upper`, so the minimum of λ lies between them; the minimum is x = 3, λ = 3 (exact).

    lower and upper are rationals (num, den). Returns (sign at lower, sign at upper, ISCO radius,
    λ at the ISCO). Raises if the sign does not change over the bracket (A15b.1)."""
    below = _isco_slope_sign(*lower)
    above = _isco_slope_sign(*upper)
    if not (below < 0 < above):
        raise ValueError("dλ/dx does not change sign over the bracket: no proof (A15b.1)")
    return below, above, ISCO_RADIUS, ISCO_LAMBDA


def isco_double_root():
    """At λ = 3 the circular condition is (x − 3)² = 0: a double root, so V' ≥ 0 with V'(3) = 0 and
    V''(3) = 0. The ISCO is where two circular orbits merge (A15b.1)."""
    x, lam = ISCO_RADIUS, ISCO_LAMBDA
    value = potential_slope(x, lam)
    curvature = 2 * (x - 3) / x ** 4 - 4 * (x - 3) ** 2 / x ** 5  # V'' at λ = 3
    return value, curvature


def _photon_slope_sign(num, den):
    """The sign of d/dx[(1 − 1/x)/x²] = x⁻⁴(3 − 2x) at x = num/den, in integers (A15b.1)."""
    if num <= 0 or den <= 0:
        raise ValueError("a bracket point is a positive rational num/den (A15b.1)")
    return _sign(3 * den - 2 * num)


def photon_proof(lower=(14, 10), upper=(16, 10)):
    """The photon sphere by the sign change of the derivative of (1 − 1/x)/x² on enclosing intervals:
    positive at `lower`, negative at `upper`, so the maximum lies between them, and it is x = 3/2.

    Returns (sign at lower, sign at upper, photon radius)."""
    below = _photon_slope_sign(*lower)
    above = _photon_slope_sign(*upper)
    if not (below > 0 > above):
        raise ValueError("the photon slope does not change sign over the bracket (A15b.1)")
    return below, above, PHOTON_RADIUS
