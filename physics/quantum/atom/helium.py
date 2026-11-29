"""Tier 14b.4: helium's ground state by a variational estimate, in atomic units (hartree, bohr).

Two electrons share the nucleus of charge Z. The Hamiltonian is H = -(1/2) nabla_1^2 - (1/2) nabla_2^2 - Z/r_1 - Z/r_2 + 1/r_12,
and the trial state is the product of two hydrogenic 1s orbitals of one exponent zeta, phi = zeta^{3/2} e^{-zeta r} / sqrt(pi),
so Psi(1, 2) = phi(1) phi(2). The energy <Psi|H|Psi> is the sum of three terms (A14b.18).

Kinetic. For phi = zeta^{3/2} e^{-zeta r} / sqrt(pi), nabla^2 phi = (zeta^2 - 2 zeta / r) phi, so for one electron
<-(1/2) nabla^2> = -(1/2) zeta^2 + zeta <1/r>, and <1/r> = int 4 zeta^3 r^2 (1/r) e^{-2 zeta r} dr = 4 zeta^3 / (4 zeta^2) = zeta.
Hence <-(1/2) nabla^2> = zeta^2 / 2 per electron, and two electrons give zeta^2.

Nuclear attraction. For one electron, <1/r> = zeta, the mean of 1/r in the 1s density zeta^3 e^{-2 zeta r} / pi (the
integral 4 zeta^3 int_0^inf r e^{-2 zeta r} dr = zeta). Two electrons and the charge Z give -2 Z zeta.

Electron repulsion. <1/r_12> = (5/8) zeta. The average of 1/r_12 over the directions of r_2, for fixed r_1, is 1/max(r_1, r_2),
so with f(r) = 4 zeta^3 r^2 e^{-2 zeta r} (the radial density, unit integral) the integral is
J = int int f(r_1) f(r_2) / max(r_1, r_2) dr_1 dr_2 = 2 int_0^inf g(r) Q(r) dr, where g(r) = 4 zeta^3 r e^{-2 zeta r} = f(r) / r
and Q(r) = int_0^r f = 1 - e^{-x}(1 + x + x^2/2) with x = 2 zeta r (the derivative of -e^{-x}(1 + x + x^2/2) is e^{-x} x^2/2,
which is f in x). Then J = 8 zeta^3 int_0^inf r e^{-x} Q dr, and r dr = x dx / (4 zeta^2), so
J = 2 zeta int_0^inf x e^{-x} Q(x) dx. The integral is int x e^{-x} dx - int x e^{-2x}(1 + x + x^2/2) dx = 1 - (1/4 + 1/4 + 3/16)
= 5/16, so J = 2 zeta (5/16) = (5/8) zeta. The value is checked by quadrature in repulsion_quadrature (A14b.20).

Total. E(zeta) = zeta^2 - 2 Z zeta + (5/8) zeta, in hartree. Its derivative 2 zeta - 2 Z + 5/8 vanishes at zeta = Z - 5/16,
where E = -(Z - 5/16)^2: for helium, zeta = 27/16 and E = -(27/16)^2 = -2.8477 hartree (about -77.49 eV). Setting zeta = Z,
the first-order estimate, E = -Z^2 + (5/8) Z = -2.75 hartree for helium.

The product leaves out the electrons' correlation: the trial state has no dependence of one electron's position on the
other's beyond the common exponent. That omitted term is the model error, carried beside the number against the measured
binding energy by the notes and by the tests (A14b.18).

Derivation: docs/notes/tier_notes/tier14b.md, "Helium by a variational estimate".
"""

TIER = (14, "b")  # the tier that introduced this module

import math

from physics.quantum.atom.constants import HARTREE_EV
from physics.quantum.atom.orbital import _simpson, simpson_error

REPULSION_COEFFICIENT = 5.0 / 8.0  # <1/r_12> = (5/8) zeta for two 1s orbitals of exponent zeta, hartree (A14b.18)
TAIL_X = 60.0  # the outer end of the radial quadrature in x = 2 zeta r: the integrand's tail is below e^{-60} (A14b.20)
OUTER_STEPS = 400  # Simpson intervals in r for the repulsion's outer integral (A14b.20)
INNER_STEPS = 200  # Simpson intervals in r_1 for the enclosed charge Q, the inner integral (A14b.20)


def _check_zeta(zeta):
    """Refuse an exponent that is not a positive number (A14b.19)."""
    if not isinstance(zeta, (int, float)) or isinstance(zeta, bool) or not zeta > 0.0:
        raise ValueError(f"the exponent zeta is a positive number, not {zeta!r} (A14b.19)")


def _check_charge(z):
    """Refuse a nuclear charge that is not a positive number (A14b.19)."""
    if not isinstance(z, (int, float)) or isinstance(z, bool) or not z > 0.0:
        raise ValueError(f"the nuclear charge Z is a positive number, not {z!r} (A14b.19)")


def kinetic(zeta):
    """<T> = zeta^2 for two electrons in the product of 1s orbitals of exponent zeta, hartree (A14b.18)."""
    _check_zeta(zeta)
    return zeta * zeta


def nuclear(zeta, z):
    """<-Z/r_1 - Z/r_2> = -2 Z zeta, hartree (A14b.18)."""
    _check_zeta(zeta)
    _check_charge(z)
    return -2.0 * z * zeta


def repulsion(zeta):
    """<1/r_12> = (5/8) zeta, the Coulomb integral of the 1s product, hartree (A14b.18)."""
    _check_zeta(zeta)
    return REPULSION_COEFFICIENT * zeta


def energy(zeta, z=2):
    """E(zeta) = zeta^2 - 2 Z zeta + (5/8) zeta, the variational energy of the product, hartree (A14b.18).

    The Rayleigh quotient of the trial state: the true ground energy lies at or below its minimum over zeta (the
    variational principle; the tests check the family's least value).
    """
    return kinetic(zeta) + nuclear(zeta, z) + repulsion(zeta)


def zeta_minimum(z=2):
    """zeta = Z - 5/16, where dE/dzeta = 2 zeta - 2 Z + 5/8 vanishes; for helium 27/16 (A14b.18)."""
    _check_charge(z)
    return z - REPULSION_COEFFICIENT / 2.0


def energy_minimum(z=2):
    """E at zeta = Z - 5/16, which is -(Z - 5/16)^2 hartree; for helium -(27/16)^2 = -2.8477 (A14b.18)."""
    return energy(zeta_minimum(z), z)


def first_order_energy(z=2):
    """E at zeta = Z, the first-order (unoptimised) estimate, -Z^2 + (5/8) Z hartree; -2.75 for helium (A14b.18)."""
    return energy(float(z), z)


def energy_ev(value_hartree):
    """A value in hartree as electron volts, by CODATA's conversion (A14b.18)."""
    return value_hartree * HARTREE_EV


def repulsion_quadrature(zeta, n=OUTER_STEPS, m=INNER_STEPS):
    """<1/r_12> by Simpson sums, returned as (value, error) in hartree (A14b.20).

    J = 2 int_0^X g(r) Q(r) dr, with g = 4 zeta^3 r e^{-2 zeta r} and Q(r) = int_0^r f, computed as a Simpson sum over
    [0, r] in m intervals (the inner sum). The outer sum runs over [0, X] with X = TAIL_X / (2 zeta) in n intervals.
    The error of the fine value is the Richardson estimate of each sum (A14b.11): for the outer sum, whose error is
    proportional to h^4, V_h - I = e and V_2h - I = 16 e, so e = |V_h - V_2h| / 15; for the inner sum, the same with the
    steps m and m / 2, the error of V_m being (16/15) |V_m - V_{m/2}| (orbital.simpson_error). The passage from the sum
    to the integral is named in A14b.20 with this criterion and error.
    """
    _check_zeta(zeta)
    if n % 4 != 0 or m % 2 != 0:
        raise ValueError("the outer sum needs n divisible by 4 and the inner sum m even (A14b.20)")
    r_max = TAIL_X / (2.0 * zeta)
    h = r_max / n
    c = 4.0 * zeta ** 3

    def g(r):
        return c * r * math.exp(-2.0 * zeta * r)

    def f(r):
        return c * r * r * math.exp(-2.0 * zeta * r)

    def enclosed(r, steps):
        if r == 0.0:
            return 0.0
        step = r / steps
        return _simpson([f(j * step) for j in range(steps + 1)], step)

    def total(stride, steps):
        values = [g(j * h) * enclosed(j * h, steps) for j in range(0, n + 1, stride)]
        return 2.0 * _simpson(values, h * stride)

    fine = total(1, m)
    coarse = total(2, m)
    inner_half = total(1, m // 2)
    outer_error = abs(fine - coarse) / 15.0  # the error of the fine outer sum, Richardson with step ratio 2 (A14b.20)
    inner_error = simpson_error(fine, inner_half)  # the error of the fine inner sum, with step ratio 2 (A14b.20)
    return fine, outer_error + inner_error
