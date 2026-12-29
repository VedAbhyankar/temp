"""A massive free scalar field on a 1+1 lattice, its regulated Casimir energy, and its continuum limit (slice 24).

Notation. Omega = m c^2 / hbar (rad/s) is the field's mass frequency, mu = m c / hbar = Omega / c (1/m) its
inverse Compton wavelength, and kappa = 2 c / a the lattice's highest frequency (A17a.1).

The lattice. A Klein-Gordon field on N sites of spacing a has omega^2 = Omega^2 + (4 c^2 / a^2) sin^2(k a / 2).
With Dirichlet ends (u = 0 at the sites 0 and N + 1, L = (N + 1) a), k_n a / 2 = n pi / (2 M), M = N + 1, for
n = 1 ... N. With periodic ends (the chain closed on itself, L = N a), k_n a / 2 = n pi / N, for n = 0 ... N - 1,
and the zero mode n = 0 has omega = Omega. At Omega = 0 these are 17a's modes (A9.16 with sqrt(k/m) = c/a).

The regulated lattice sum, as 17a regulates its sums. The zero-point energy is E = (hbar / 2) sum omega_n. Its bulk
is (hbar / 2) I, I the integral of the mode function G(x) over the chain (x from 0 to M, or 0 to N), and its surface
is -(hbar / 4)(G(0) + G(M)) with Dirichlet ends and zero with periodic ends. The Casimir energy is what is left:
E - bulk - surface. G is analytic on the real axis, and its odd derivatives vanish at the Dirichlet ends (G is even
about x = 0 and x = M), so the Euler-Maclaurin corrections are exponentially small; the remainder is the Poisson sum
of the continuum, below. The integral I is taken by the trapezoidal rule on a grid of REFINE points per site, whose
error is exponentially small in REFINE times mu L (the strip of analyticity of G has half-width mu L / pi).

The continuum. Poisson summation of the lattice sum (the p = 0 term is the bulk) gives, with the integral
int cos(bk) sqrt(k^2 + mu^2) dk over the whole line = -2 mu K_1(mu |b|) / |b| (Gradshteyn and Ryzhik 3.771.2, unread for this tier), the regulated Casimir energies in closed form:

    E_D(L, m) = -(hbar c mu / (2 pi)) sum_{p >= 1} K_1(2 p mu L) / p           (Dirichlet),
    E_P(L, m) = -(hbar c mu / pi)     sum_{p >= 1} K_1(p mu L) / p             (periodic).

Their small-mu L form, from the Mellin transform of K_1 (M(0) = -pi/2 at the pole s = 0 of zeta(1 + s)), is
sum_p K_1(p z)/p = zeta(2)/z - pi/2 + O(z ln z), so

    E_D = -pi hbar c / (24 L) + m c^2 / 4 + O(mu^2 L ln(mu L)),
    E_P = -pi hbar c / (6 L)  + m c^2 / 2 + O(mu^2 L ln(mu L)).

The linear term is L-independent: it is the zero mode's (1/2) hbar Omega for the periodic chain, and for the
Dirichlet chain it is the mass part of the lattice surface's -(hbar/4)(G(0) + G(M)), with the continuum's +mc^2/4.
It does not enter the force. The Casimir force is -dE/dL, and its massless limit is the force of 17a.

Large mu L: the Dirichlet Casimir energy falls as exp(-2 mu L) (the image path of length 2L between the two ends),
the periodic one as exp(-mu L) (the winding path of length L around the circle); see dirichlet_tail_asymptote.

Derivation: docs/notes/tier_notes/tier17a.md, "A massive field, periodic ends, and the sphere-plate sum".
"""

TIER = (17, "a")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, SECOND, Quantity
from mathematics.core.units_energy import JOULE
from mathematics.core.units_oscillation import LIGHT
from mathematics.special.bessel import k1
from physics.fields.units import HBAR

ENDS = ("dirichlet", "periodic")
REFINE = 32  # the least grid points per site in the bulk's trapezoidal rule; refinement() is finer at small mu L
TAIL = 1e-17  # a Poisson sum stops once its next term is below this share of the sum, past the cutoff
CUTOFF = 40.0  # past an argument of 40, K_1's terms are below e^-40 of their first term's order
_UNIT = 2.0**-53  # binary64 unit roundoff, for the rounding radius of a sum of n terms: n u
_PI = math.pi


def _check_mass(mass):
    """A17a.2: the field's mass is not below zero, so Omega and mu are real and the sums converge."""
    if not mass.value >= 0.0:
        raise ValueError(f"the field's mass is not below zero, not {mass.value!r} kg (A17a.2)")


def _check_ends(ends, count):
    """A17a.3: the ends are Dirichlet or periodic, and a periodic chain has at least two sites."""
    if ends not in ENDS:
        raise ValueError(f"the ends are {ENDS[0]} or {ENDS[1]}, not {ends!r} (A17a.3)")
    if count < 1:
        raise ValueError(f"a lattice has at least one site, not {count} (A17a.1)")
    if ends == "periodic" and count < 2:
        raise ValueError(f"a periodic chain has at least two sites, not {count} (A17a.3)")


def _check_name(ends):
    """A17a.3: the ends are named Dirichlet or periodic (the continuum's forms take no site count)."""
    if ends not in ENDS:
        raise ValueError(f"the ends are {ENDS[0]} or {ENDS[1]}, not {ends!r} (A17a.3)")


def _check_length(length):
    """The box has a length above zero (A17a.1), as the continuum sums need L > 0."""
    if not length.value > 0.0:
        raise ValueError(f"a box has a length above zero, not {length.value!r} m (A17a.1)")


def mass_frequency(mass):
    """Omega = m c^2 / hbar, in rad/s (A17a.2)."""
    _check_mass(mass)
    return mass.value * LIGHT.value * LIGHT.value / HBAR.value


def inverse_compton(mass):
    """mu = m c / hbar, in 1/m (A17a.2): the inverse Compton wavelength of the field."""
    _check_mass(mass)
    return mass.value * LIGHT.value / HBAR.value


def lattice_length(count, spacing, ends):
    """L = (N + 1) a with Dirichlet ends, L = N a with periodic ends, as a Quantity in m (A17a.3)."""
    _check_ends(ends, count)
    sites = count + 1 if ends == "dirichlet" else count
    return spacing * float(sites)


def _mode_values(count, spacing, mass, ends):
    """The lattice modes' omega_n in rad/s, as floats, from the lowest (A17a.1 to A17a.3)."""
    _check_ends(ends, count)
    if not spacing.value > 0.0:
        raise ValueError(f"a lattice spacing is above zero, not {spacing.value!r} m (A17a.1)")
    big = mass_frequency(mass)
    top = 2.0 * LIGHT.value / spacing.value
    if ends == "dirichlet":
        theta = _PI / (2.0 * (count + 1))
        return [math.sqrt(big * big + (top * math.sin(theta * n)) ** 2) for n in range(1, count + 1)]
    theta = _PI / count
    return [math.sqrt(big * big + (top * math.sin(theta * n)) ** 2) for n in range(count)]


def mode_frequencies(count, spacing, mass, ends):
    """[omega_n] in rad/s, the lattice field's normal modes (A17a.1 to A17a.3); see the module's notes."""
    return [Quantity(w, DIMENSIONLESS / SECOND) for w in _mode_values(count, spacing, mass, ends)]


def zero_point_energy(count, spacing, mass, ends):
    """E = (hbar / 2) sum omega_n, in J: the lattice field's vacuum energy with its bulk and surface (A17a.1 to A17a.3)."""
    values = _mode_values(count, spacing, mass, ends)
    total = 0.5 * HBAR.value * math.fsum(values)
    radius = _UNIT * (len(values) + 2) * abs(total)
    return Quantity(total, JOULE, radius)


def refinement(count, spacing, mass, ends):
    """The grid points per site, max(REFINE, 40 / (mu L)), so that the trapezoid's error exp(-2 mu L q) (periodic:
    exp(-mu L q)) is below e^-40 of the bulk; at small mu L the grid is finer (the bulk is the sum's largest term)."""
    mu_l = inverse_compton(mass) * lattice_length(count, spacing, ends).value
    if mu_l <= 0.0:
        raise ValueError(f"the lattice's bulk needs mu L above zero, and it is {mu_l!r} (A17a.2)")
    return max(REFINE, math.ceil(CUTOFF / mu_l))


def _integral_of_mode_function(count, spacing, mass, ends):
    """I = integral of G over the chain, by the trapezoidal rule on REFINE points per site, in rad/s times sites.

    G(x) = sqrt(Omega^2 + kappa^2 sin^2(theta x)) with theta = pi / (2M) (Dirichlet) or pi / N (periodic); the
    sites are the integers from 0 to M (Dirichlet) or the periodic cell from 0 to N."""
    big = mass_frequency(mass)
    top = 2.0 * LIGHT.value / spacing.value
    if ends == "dirichlet":
        theta, span = _PI / (2.0 * (count + 1)), count + 1
    else:
        theta, span = _PI / count, count
    refine = refinement(count, spacing, mass, ends)
    h = 1.0 / refine
    steps = span * refine
    total = 0.0
    if ends == "dirichlet":
        # the ends carry half weight: the trapezoid on [0, M]
        for j in range(steps + 1):
            g = math.sqrt(big * big + (top * math.sin(theta * j * h)) ** 2)
            total += g * (0.5 if j in (0, steps) else 1.0)
    else:
        # the periodic cell [0, N) has N REFINE points with unit weight; the point N is the point 0 again
        for j in range(steps):
            total += math.sqrt(big * big + (top * math.sin(theta * j * h)) ** 2)
    return total * h, big, top


def lattice_casimir_energy(count, spacing, mass, ends):
    """The lattice's Casimir energy, E - bulk - surface, in J: the regulated sum of 17a, with a mass (A17a.1 to A17a.3).

    The bulk is (hbar / 2) I and the surface is -(hbar / 4)(G(0) + G(M)) for Dirichlet ends, zero for periodic ends.
    It converges to the continuum's E_D or E_P as the spacing goes to zero (continuum_limit gives the order)."""
    energy = zero_point_energy(count, spacing, mass, ends)
    integral, big, top = _integral_of_mode_function(count, spacing, mass, ends)
    bulk = 0.5 * HBAR.value * integral
    if ends == "dirichlet":
        surface = -0.25 * HBAR.value * (big + math.sqrt(big * big + top * top))
    else:
        surface = 0.0
    value = energy.value - bulk - surface
    radius = _UNIT * (count * refinement(count, spacing, mass, ends) + count + 4)
    radius *= abs(energy.value) + abs(bulk) + abs(surface)
    return Quantity(value, JOULE, radius)


def _bessel_sum(z):
    """sum_{p >= 1} K_1(p z) / p for z > 0, the Poisson sums' series, with its tail below TAIL of the sum (A17a.2)."""
    total = 0.0
    p = 0
    while True:
        p += 1
        arg = p * z
        term = k1(arg) / p
        total += term
        if arg > CUTOFF and term <= TAIL * abs(total):
            return total


def massless_casimir_energy(length, ends):
    """The massless field's Casimir energy: -pi hbar c / (24 L) with Dirichlet ends, -pi hbar c / (6 L) periodic, in J.

    Derived from the sums above at m = 0 (zeta(2)/z terms), and for Dirichlet ends agreeing with 17a's
    continuum_casimir_energy (A17a.3)."""
    _check_length(length)
    if ends == "dirichlet":
        factor = 24.0
    elif ends == "periodic":
        factor = 6.0
    else:
        _check_name(ends)
    return Quantity(-_PI * HBAR.value * LIGHT.value / (factor * length.value), JOULE)


def casimir_energy(length, mass, ends):
    """The continuum Casimir energy E_D or E_P of a massive field between the ends, in J (A17a.2, A17a.3).

    At m = 0 the closed form of massless_casimir_energy is returned, the sums' limit. At mu L above zero the Poisson
    sums are summed to a tail of TAIL; their small-mu L form is the linear term plus the massless energy."""
    _check_length(length)
    _check_name(ends)
    _check_mass(mass)
    if mass.value == 0.0:
        return massless_casimir_energy(length, ends)
    mu = inverse_compton(mass)
    if ends == "dirichlet":
        z = 2.0 * mu * length.value
        prefactor = -HBAR.value * LIGHT.value * mu / (2.0 * _PI)
    else:
        z = mu * length.value
        prefactor = -HBAR.value * LIGHT.value * mu / _PI
    return Quantity(prefactor * _bessel_sum(z), JOULE)


def linear_mass_term(mass, ends):
    """The L-independent part of the continuum energy at small m L: m c^2 / 4 (Dirichlet), m c^2 / 2 (periodic), in J.

    It is the zero mode's (1/2) hbar Omega with periodic ends; with Dirichlet ends it is the mass part of the lattice
    surface. It is set aside beside the massless energy, and does not enter the force (A17a.2)."""
    _check_mass(mass)
    _check_name(ends)
    share = 0.25 if ends == "dirichlet" else 0.5
    return Quantity(share * mass.value * LIGHT.value * LIGHT.value, JOULE)


def dirichlet_tail_asymptote(length, mass):
    """The large-mu L form of E_D: -(hbar c mu / 2 pi) sqrt(pi / 2z) exp(-z) (1 + 3/(8z) - 15/(128 z^2)), z = 2 mu L, in J.

    The two terms of K_1's asymptotic series (A17a.2); the next term is of order z^-3 relative, a check of the e^-2mL fall."""
    _check_length(length)
    _check_mass(mass)
    mu = inverse_compton(mass)
    z = 2.0 * mu * length.value
    series = 1.0 + 3.0 / (8.0 * z) - 15.0 / (128.0 * z * z)
    value = -HBAR.value * LIGHT.value * mu / (2.0 * _PI) * math.sqrt(_PI / (2.0 * z)) * math.exp(-z) * series
    return Quantity(value, JOULE)


def continuum_limit(count, spacing, mass, ends):
    """The chain's passage to the continuum, with its criterion and its error (A17a.5).

    The criterion: the spacing is small against the length, a / L, and against the Compton wavelength, a mu. Refused
    where a mu >= 1 (A17a.5): the chain cannot represent a mass gap finer than its spacing, and the expansion in a mu
    breaks down there. Returns (a / L, a mu, order), where order = (a / L)^2 + (a mu)^2 is the order of the model
    error of the lattice's Casimir energy relative to the continuum's (an order only; the massless coefficient is pi^2 / 240 for Dirichlet ends, from 17a)."""
    length = lattice_length(count, spacing, ends).value
    a_over_l = spacing.value / length
    a_mu = spacing.value * inverse_compton(mass)
    if not a_mu < 1.0:
        raise ValueError(f"the spacing is below the Compton wavelength, a mu = {a_mu!r} is below 1 (A17a.5)")
    return a_over_l, a_mu, a_over_l * a_over_l + a_mu * a_mu


def dispersion_error_bound(wavenumber, spacing):
    """The bound (k a)^2 / 12 on the relative error of the lattice's omega^2 against the continuum's c^2 k^2 + Omega^2.

    With x = k a / 2, 0 <= 1 - (sin x / x)^2 <= x^2 / 3 for 0 < x <= pi / 2, so the lattice's omega^2 - Omega^2 lies
    between c^2 k^2 (1 - (ka)^2/12) and c^2 k^2 (the same bound, with k a <= pi), and the relative error of omega^2
    is at most (ka)^2 / 12 (A17a.5)."""
    ka = wavenumber * spacing.value
    if not 0.0 <= ka <= _PI:
        raise ValueError(f"the wavenumber is in the first zone, k a in [0, pi], not {ka!r} (A17a.5)")
    return ka * ka / 12.0
