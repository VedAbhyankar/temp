"""A free scalar field on a 1+1 lattice: its normal modes, zero-point energy, and Casimir energy.

The lattice has N sites at spacing a, with the field u_j = 0 at the sites 0 and N + 1 (Dirichlet
ends, A17a.1). Its modes are Tier 9's fixed-end chain (A9.16) with sqrt(k/m) = c/a:

    w_n = 2 (c/a) sin(n pi / (2 M)),    n = 1, ..., N,    M = N + 1,

and the box has length L = M a. Each mode is a quantum oscillator with levels (j + 1/2) hbar w_n,
so its ground state has energy (1/2) hbar w_n, and the vacuum's energy is the sum of these:

    E0 = sum_n (1/2) hbar w_n = (hbar c / a) S,
    S = sum_(n=1)^N sin(n theta),    theta = pi / (2M).

The sum S by Euler-Maclaurin. Let g(x) = sin(theta x), so g(0) = 0 and g(M) = 1, and the sum
over n = 1 to N is the sum over n = 0 to M less g(M): S = sum_(n=0)^M g(n) - 1. The
Euler-Maclaurin formula for a smooth g gives

    sum_(n=0)^M g(n) = int_0^M g dx + (g(0) + g(M)) / 2
        + sum_p B_(2p) / (2p)! (g^(2p-1)(M) - g^(2p-1)(0)) + R,

with the Bernoulli numbers B_2 = 1/6 and B_4 = -1/30. Each term is then evaluated:

- the integral: (1 - cos(theta M)) / theta = 1 / theta, since theta M = pi / 2;
- the end values: (0 + 1) / 2 = 1 / 2;
- B_2 / 2! = 1/12 with g'(M) - g'(0) = 0 - theta: the term -theta / 12 = -pi / (24 M);
- B_4 / 4! = -1/720 with g'''(M) - g'''(0) = 0 + theta^3: the term -theta^3 / 720;
- the remainder R is of order theta^5.

So S = 1/theta - 1/2 - theta/12 - theta^3/720 - ..., and the three parts of E0 are:

- the bulk: (hbar c / a) / theta = 2 hbar c L / (pi a^2), linear in the box's length L;
- the surface: -hbar c / (2 a), the two Dirichlet ends' share, independent of L;
- the Casimir energy: -(hbar c / a)(theta/12 + theta^3/720 + ...), whose leading term is
  -(hbar c / a) pi / (24 M) = -pi hbar c / (24 L).

The bulk and surface terms are subtracted in closed form from the exact sum; no fit enters,
so the Casimir energy is E0 - bulk - surface. The next term of the Casimir part is a fraction
theta^2 / 60 = pi^2 / (240 M^2) of the leading one: 1.0e-6, 2.6e-7 and 6.4e-8 at N = 200, 400
and 800.

The continuum result for a massless scalar between two plates of separation L is
E = -pi hbar c / (24 L) (the 1+1 analogue of the Casimir effect; Casimir 1948 gives the 3+1
force per area, -pi^2 hbar c / (240 d^4), a different formula, derived in a later tier). The
force is F = -dE/dL = -pi hbar c / (24 L^2): negative, the walls drawn together.
"""

TIER = (17, "a")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from mathematics.special.angles import PI, reduced, sin
from mathematics.core.units_energy import JOULE
from mathematics.core.units_oscillation import LIGHT
from physics.fields.units import HBAR


def _check(count, spacing):
    """A17a.1: the lattice has at least one site, and a spacing above zero, so that the
    cutoff pi / a is a real wavenumber and the field's modes exist."""
    if count < 1:
        raise ValueError(f"a lattice has at least one site, not {count} (A17a.1)")
    if not spacing.value > 0.0:
        raise ValueError(
            f"a lattice spacing is above zero, not {spacing.value!r} m (A17a.1)"
        )


def _turn(numerator, denominator):
    """The angle numerator pi / denominator, reduced by whole turns (A1.9)."""
    return reduced(PI * Quantity(float(numerator), DIMENSIONLESS) / float(denominator))


def mode_frequencies(count, spacing):
    """[w_1, ..., w_N] in rad/s: each normal mode of the field on N sites, from the lowest
    (A17a.1)."""
    _check(count, spacing)
    top = (
        LIGHT * 2.0 / spacing
    )  # 2 c / a: Tier 9's highest frequency with sqrt(k/m) = c / a
    return [top * sin(_turn(n, 2 * (count + 1))) for n in range(1, count + 1)]


def zero_point_energy(count, spacing):
    """E0 = sum (1/2) hbar w_n, in J: the vacuum's energy, positive whatever the state (A17a.1)."""
    return sum(
        (HBAR * w * 0.5 for w in mode_frequencies(count, spacing)), Quantity(0.0, JOULE)
    )


def box_length(count, spacing):
    """L = (N + 1) a, in m: the distance between the two Dirichlet sites (A17a.1)."""
    _check(count, spacing)
    return spacing * float(count + 1)


def bulk_and_surface(count, spacing):
    """(bulk, surface): the terms of E0 that the Euler-Maclaurin form gives in closed form,
    2 hbar c L / (pi a^2) and -hbar c / (2 a), in J (A17a.1)."""
    length = box_length(count, spacing)
    bulk = (HBAR * LIGHT * length) * 2.0 / (PI * spacing * spacing)
    surface = (HBAR * LIGHT) * (-0.5) / spacing
    return bulk, surface


def casimir_energy(count, spacing):
    """E0 minus its bulk and surface terms, in J: the part that depends on the box's length alone,
    approaching -pi hbar c / (24 L) as N grows (A17a.1)."""
    bulk, surface = bulk_and_surface(count, spacing)
    return zero_point_energy(count, spacing) - bulk - surface


def continuum_casimir_energy(length):
    """-pi hbar c / (24 L), in J: the 1+1 massless scalar's Casimir energy between two plates."""
    if not length.value > 0.0:
        raise ValueError(
            f"a box has a length above zero, not {length.value!r} m (A17a.1)"
        )
    return (PI * HBAR * LIGHT) * (-1.0) / (24.0 * length)


def casimir_force(length):
    """F = -dE/dL = -pi hbar c / (24 L^2), in N: negative, the two plates drawn together."""
    return (PI * HBAR * LIGHT) * (-1.0) / (24.0 * length * length)
