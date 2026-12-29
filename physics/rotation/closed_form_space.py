"""The calculator of a body turning in three axes: closed forms with proven ranges (A6.20).

- the period of a free body's polhode, 4 K(k) / p, from Jacobi's solution of Euler's
  equations, K by the arithmetic-geometric mean, whose iterates bracket it;
- the growth rate of a spin disturbed about the intermediate axis;
- the period of a three-moment moon's small swing about the line to its planet;
- the rate at which a ring of mass turns an oblate planet's spin axis round the ring's pole.

Derivation: docs/notes/tier_notes/tier6.md, "Re-opening 2: a body turning in three axes".
"""

TIER = (6, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, between, require, sqrt
from mathematics.special import angles
from mathematics.core.units_rotation import RADIAN_PER_SECOND

AGM_STEPS = 40  # a cap; any step is sound (docs/notes/rigor/archive/tier6_audit.md, section 4.4)


def agm(a, b):
    """The arithmetic-geometric mean of two positive numbers, as a proven range (A6.20).

    a ← (a + b) / 2,  b ← √(a b)

    Proof (docs/notes/rigor/archive/tier6_audit.md, section 4.4). For any a₀, b₀ > 0, min(a₀, b₀) ≤ M ≤
    max(a₀, b₀), and a₁ = (a₀ + b₀) / 2 ≥ √(a₀ b₀) = b₁ in either order (the arithmetic mean is
    not below the geometric). From n = 1 on, b_n ≤ b_(n+1) ≤ a_(n+1) ≤ a_n, so both sequences are
    monotone and bounded, with one limit M, and b_n ≤ M ≤ a_n. The interval iterates enclose the
    exact iterates of every pair in the input boxes (each operation rounds outward), so the span
    of the two ranges, [min of the lower ends, max of the upper ends], holds M at any stopping
    index n, the inputs' boxes overlapping or not. Every n is therefore sound, and the best is the
    one whose span is narrowest: the exact span falls to zero, but the ranges of a_n and b_n grow
    at each root step, so the computed span falls and then rises. The loop stops at the first
    step whose span is not narrower than the step before, and returns that step's span through
    `between`, which takes the same two ends: one of the computed spans, no intersection of two.
    """

    def span(a, b):  # the width of between(a, b)
        return max(a.upper, b.upper) - min(a.lower, b.lower)

    prev_a, prev_b, prev_span = a, b, span(a, b)
    for _ in range(AGM_STEPS):
        a, b = (a + b) * 0.5, sqrt(a * b)
        width = span(a, b)
        if width >= prev_span:  # A6.20: not narrower, so the step before was the narrowest
            break
        prev_a, prev_b, prev_span = a, b, width
    return between(prev_b, prev_a)  # A6.20: the mean lies in the span of the iterates


def _ordered(tensor):
    """The principal moments, refused unless they rise strictly, I₁ < I₂ < I₃ (A6.20)."""
    i1, i2, i3 = tensor.moments
    if (i2 - i1).lower <= 0.0 or (i3 - i2).lower <= 0.0:  # A6.20: Jacobi's case
        raise ValueError(f"the calculator needs moments that surely rise: {tensor.moments}")
    return i1, i2, i3


def polhode_period(tensor, omega):
    """The period of a free body's ω, read in its own frame (Landau and Lifshitz §37; A6.20).

    T = 4 K(k) / p = 2π / (p M(1, k'))
    about axis 1 (2E I₂ > L²): p² = (I₂ - I₁)(2E I₃ - L²) / (I₁ I₂ I₃),
        k'² = (I₃ - I₁)(2E I₂ - L²) / ((I₂ - I₁)(2E I₃ - L²))
    about axis 3, the indices 1 and 3 exchanged
    """
    require(omega[0], RADIAN_PER_SECOND, "an angular velocity")
    i1, i2, i3 = _ordered(tensor)
    w1, w2, w3 = (w * w for w in omega)
    # each difference written as a sum of terms of one sign, so no cancellation enters
    high = i1 * (i3 - i1) * w1 + i2 * (i3 - i2) * w2  # 2E I₃ - L²
    low = i2 * (i2 - i1) * w2 + i3 * (i3 - i1) * w3  # L² - 2E I₁
    middle = i1 * (i2 - i1) * w1 - i3 * (i3 - i2) * w3  # 2E I₂ - L²
    product = i1 * i2 * i3
    if middle.lower > 0.0:  # about the long axis, the least moment
        p = sqrt((i2 - i1) * high / product)
        k_prime = sqrt((i3 - i1) * middle / ((i2 - i1) * high))
    elif middle.upper < 0.0:  # about the short axis, the greatest moment
        p = sqrt((i3 - i2) * low / product)
        k_prime = sqrt((i3 - i1) * -middle / ((i3 - i2) * low))
    else:  # A6.20: on the separatrix the period is infinite
        raise ValueError("the spin may lie on the separatrix, where the period is infinite")
    return angles.PI * 2.0 / (p * agm(Quantity(1.0), k_prime))


def growth_rate(tensor, spin):
    """How fast a small disturbance of a spin about the intermediate axis grows (A6.20).

    λ = Ω √((I₂ - I₁)(I₃ - I₂) / (I₁ I₃))
    """
    i1, i2, i3 = _ordered(tensor)
    return spin * sqrt((i2 - i1) * (i3 - i2) / (i1 * i3))


def small_swing_period(n, gamma):
    """The period of a moon's small swing about the line to its planet (A6.20).

    T = 2π / (n √(3γ)),  γ = (B - A) / C, n the orbit's rate
    """
    require(n, RADIAN_PER_SECOND, "an orbit's rate")
    require(gamma, DIMENSIONLESS, "gamma")
    return angles.PI * 2.0 / (n * sqrt(gamma * 3.0))


def precession_rate(tensor, spin, tilt, strengths):
    """The rate rings of mass turn an oblate planet's spin axis round their pole (A6.20).

        dψ/dt = -(3/2) Σ (G M / a³) (C - A) / (C ω) cos ε

    strengths: G M / a³ of each ring, in 1/s²; tilt: ε, between the spin axis and the pole
    """
    require(spin, RADIAN_PER_SECOND, "a spin")
    a = (tensor.moments[0] + tensor.moments[1]) * 0.5
    c = tensor.moments[2]
    total = strengths[0]
    for strength in strengths[1:]:
        total = total + strength
    return -total * 1.5 * (c - a) / (c * spin) * angles.cos(angles.reduced(tilt))
