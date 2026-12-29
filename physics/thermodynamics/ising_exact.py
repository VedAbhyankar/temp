"""The Ising model's exact results, each a proven range: what a Monte Carlo run is set against.

- every state of a small lattice counted, and its averages at any temperature and field;
- Onsager's critical temperature of the square lattice, kT_c/J = 2/ln(1 + sqrt 2) (1944);
- his energy per spin of the infinite square lattice, through the elliptic integral K;
- Yang's spontaneous magnetization, (1 - sinh(2J/kT)^-4)^(1/8) (1952);
- Kaufman's partition function of a finite square lattice on a torus (1949), and from it,
  by dual numbers, the exact energy and heat capacity of the very lattice a run samples;
- the chain in a field (Ising 1925), which orders at no temperature above zero;
- the mean-field theory of Weiss (1907), m = tanh((2d m + h)/t), its root bracketed.

Reduced units throughout: t = kT/J, h = mu B/J (A12.63).

Derivation: docs/notes/tier_notes/tier12.md, "The Ising model" and "Onsager's solution".
"""

TIER = (12, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity, between, require
from mathematics.special import angles
from mathematics.analysis.calculus import sqrt
from mathematics.special import exponential as ex
from physics.thermodynamics.ising import SpinLattice

_ONE = Quantity(1.0)
SQRT2 = sqrt(Quantity(2.0))


def critical_temperature():
    """Onsager's kT_c/J for the square lattice, 2/ln(1 + sqrt 2) = 2.269185..."""
    return 2.0 / ex.log(1.0 + SQRT2)


def _reduced(temperature):
    temperature = _quantity(temperature)
    if temperature.lower <= 0.0:  # A12.63
        raise ValueError(f"a temperature kT/J is above zero, not {temperature}")
    return temperature


def _quantity(value):
    if isinstance(value, Quantity):
        return require(value, DIMENSIONLESS, "a reduced quantity")
    return Quantity(float(value))


def spontaneous_magnetization(temperature):
    """Yang's magnetization per spin of the infinite square lattice below T_c, in zero field:
    (1 - sinh(2/t)^-4)^(1/8); zero at and above T_c."""
    t = _reduced(temperature)
    s = ex.sinh(2.0 / t)
    inside = 1.0 - 1.0 / (s * s * s * s)
    if inside.upper <= 0.0:
        return Quantity(0.0)
    return ex.power(inside, Quantity(0.125))


def energy_per_spin(temperature):
    """Onsager's energy per spin of the infinite square lattice in zero field, E/(N J):

        u = -coth(2K) [1 + (2/pi)(2 tanh^2(2K) - 1) K(kappa)],  kappa = 2 sinh 2K / cosh^2 2K

    with K = 1/t; undefined at T_c itself, where kappa = 1."""
    k = 1.0 / _reduced(temperature)
    two_k = 2.0 * k
    tanh2 = ex.tanh(two_k)
    cosh2 = ex.cosh(two_k)
    kappa = 2.0 * ex.sinh(two_k) / (cosh2 * cosh2)
    bracket = 1.0 + (2.0 / ex.PI) * (2.0 * tanh2 * tanh2 - 1.0) * ex.elliptic_k(kappa)
    return -(bracket / tanh2)


def log_partition_torus(rows, columns, coupling):
    """ln Z of the square lattice of rows x columns spins on a torus, zero field (Kaufman):

        Z = (1/2)(2 sinh 2K)^(mn/2) (Z1 + Z2 + Z3 + Z4)

    each Z_i a product over r < n of 2 cosh or 2 sinh of m gamma_l / 2, l = 2r + 1 for Z1 and
    Z2 and l = 2r for Z3 and Z4, with cosh gamma_l = cosh 2K coth 2K - cos(pi l/n) and
    gamma_0 = 2K + ln tanh K. coupling: K = J/kT, a quantity or a dual number."""
    m, n, k = rows, columns, coupling
    two_k = 2.0 * k
    cosh_coth = ex.cosh(two_k) / ex.tanh(two_k)

    def gamma(l):
        if l == 0:
            return two_k + ex.log(ex.tanh(k))
        angle = angles.PI * float(l) / float(n)
        return ex.acosh(cosh_coth - angles.cos(angle))

    second, third, fourth = _ONE, _ONE, _ONE  # Z2, Z3 and Z4 as shares of Z1
    log_first = Quantity(0.0)
    for r in range(n):
        odd, even = 0.5 * m * gamma(2 * r + 1), 0.5 * m * gamma(2 * r)
        cosh_odd = ex.cosh(odd)
        log_first = log_first + ex.log(2.0 * cosh_odd)
        second = second * ex.tanh(odd)
        third = third * ex.cosh(even) / cosh_odd
        fourth = fourth * ex.sinh(even) / cosh_odd
    shares = 1.0 + second + third + fourth
    return (
        ex.log(Quantity(0.5))
        + (0.5 * m * n) * ex.log(2.0 * ex.sinh(two_k))
        + log_first
        + ex.log(shares)
    )


def torus_energy_and_heat_capacity(side, temperature):
    """The exact energy per spin E/(N J) and heat capacity per spin C/(N k) of a side x side
    torus at t, from Kaufman's ln Z by dual numbers:

        E/N = -(J/N) d ln Z/dK,  C/(N k) = (K^2/N) d^2 ln Z/dK^2
    """
    k = 1.0 / _reduced(temperature)
    count = float(side * side)

    def log_z(coupling):
        return log_partition_torus(side, side, coupling)

    slope = ex.derivative(log_z, k)
    curvature = ex.derivative(lambda coupling: ex.derivative(log_z, coupling), k)
    return -(slope / count), k * k * curvature / count


def ring_log_partition(count, coupling, field):
    """ln Z of a ring of `count` spins by its transfer matrix (Kramers and Wannier 1941):

        Z = l+^N + l-^N,  l+- = e^K cosh h' +- sqrt(e^(2K) sinh^2 h' + e^(-2K))

    coupling: K = J/kT; field: h' = mu B/kT; either a quantity or a dual number."""
    up, down = ex.exp(coupling), ex.exp(-coupling)
    root = sqrt(up * up * ex.sinh(field) * ex.sinh(field) + down * down)
    larger, smaller = up * ex.cosh(field) + root, up * ex.cosh(field) - root
    share = smaller / larger
    return float(count) * ex.log(larger) + ex.log(1.0 + _whole_power(share, count))


def _whole_power(x, n):
    result = Quantity(1.0)
    for _ in range(n):
        result = result * x
    return result


def ring_averages(count, temperature, field=0.0):
    """The exact energy per spin E/(N J) and magnetization per spin of a ring of `count` spins,
    from its transfer matrix by dual numbers: E/N = -(J/N) d ln Z/dK, m = (1/N) d ln Z/dh'."""
    t, h = _reduced(temperature), _quantity(field)
    k = 1.0 / t
    reduced_field = h / t
    energy = -ex.derivative(lambda c: ring_log_partition(count, c, h * c), k)  # h' = h K
    moment = ex.derivative(lambda f: ring_log_partition(count, k, f), reduced_field)
    return energy / float(count), moment / float(count)


def chain_magnetization(temperature, field):
    """The magnetization per spin of the infinite chain in a field (Ising 1925):

        m = sinh(h/t) / sqrt(sinh^2(h/t) + e^(-4/t))

    zero in zero field at every temperature: the chain never orders."""
    t = _reduced(temperature)
    s = ex.sinh(_quantity(field) / t)
    return s / sqrt(s * s + ex.exp(-4.0 / t))


def chain_energy_per_spin(temperature):
    """The energy per spin of the infinite chain in zero field, -tanh(1/t)."""
    return -ex.tanh(1.0 / _reduced(temperature))


def chain_correlation_length(temperature):
    """The correlation length of the chain in sites, -1/ln tanh(1/t): <s_0 s_r> = tanh(1/t)^r."""
    return -1.0 / ex.log(ex.tanh(1.0 / _reduced(temperature)))


def mean_field_temperature(axes):
    """Weiss's critical temperature on a lattice of 2d neighbours, kT_c/J = 2d."""
    return Quantity(2.0 * axes)


def mean_field_magnetization(axes, temperature, field=0.0):
    """The root m of m = tanh((2d m + h)/t), the one of the field's sign (the upper one in zero
    field), bracketed between two points where m - tanh(...) is proven of opposite signs: it
    holds a root by continuity (A12.65)."""
    t, h = _reduced(temperature), _quantity(field)
    z = 2.0 * axes

    def gap(m):
        return Quantity(m) - ex.tanh((z * m + h) / t)

    if h.value == 0.0 and t.value >= z:
        return Quantity(0.0)
    sign = -1.0 if h.value < 0.0 else 1.0
    low, high = sign * 1e-9 if h.value == 0.0 else 0.0, sign * 1.0
    if not _opposite(gap(low), gap(high)):  # A12.65
        raise ArithmeticError(f"the mean-field root at t = {t} is not bracketed")
    for _ in range(80):
        middle = 0.5 * (low + high)
        found = gap(middle)
        if found.lower <= 0.0 <= found.upper:  # the sign is no longer proven: stop here
            break
        if (found.value < 0.0) == (sign > 0.0):
            low = middle
        else:
            high = middle
    return between(Quantity(low), Quantity(high))  # A12.65: a root lies between, by continuity


def _opposite(first, second):
    """Whether two ranges are proven of opposite signs."""
    return (first.upper < 0.0 < second.lower) or (second.upper < 0.0 < first.lower)


def density_of_states(side, axes):
    """Every state of a small periodic lattice counted: {(bond sum, magnetization): number of
    states}, exact whole numbers, visited in Gray-code order, one spin turned at a time."""
    lattice = SpinLattice(side, axes, [-1] * side**axes)
    if lattice.count > 24:  # A12.65: 2^24 states is the most counted here
        raise ValueError(f"{lattice.count} spins hold too many states to count one by one")
    counts = {(lattice.bond_sum, lattice.magnetization): 1}
    for code in range(1, 2**lattice.count):
        lattice.flip((code & -code).bit_length() - 1)  # the bit Gray's code turns at `code`
        key = (lattice.bond_sum, lattice.magnetization)
        counts[key] = counts.get(key, 0) + 1
    return counts


def exact_averages(counts, sites, temperature, field=0.0):
    """Canonical averages over a counted lattice at t and h, each a proven range: the energy
    per spin, <|m|>, <m^2>, <m^4>, the heat capacity and susceptibility per spin, and Binder's
    cumulant 1 - <m^4>/(3 <m^2>^2).

        Z = sum of g(B, M) e^((B + h M)/t)
    """
    t, h = _reduced(temperature), _quantity(field)
    top = max((b + h.value * mm) / t.value for b, mm in counts)
    sums = {name: Quantity(0.0) for name in ("z", "e", "e2", "am", "m2", "m4", "m")}
    for (bonds, moment), number in counts.items():
        energy = -(bonds + h * float(moment))
        weight = float(number) * ex.exp(-energy / t - top)
        m = float(moment) / sites
        sums["z"] += weight
        sums["e"] += weight * energy
        sums["e2"] += weight * energy * energy
        sums["m"] += weight * m
        sums["am"] += weight * abs(m)
        sums["m2"] += weight * (m * m)
        sums["m4"] += weight * (m * m * m * m)
    z = sums["z"]
    mean = {name: value / z for name, value in sums.items() if name != "z"}
    heat = (mean["e2"] - mean["e"] * mean["e"]) / (t * t) / float(sites)
    response = float(sites) * (mean["m2"] - mean["am"] * mean["am"]) / t
    return {
        "energy": mean["e"] / float(sites),
        "magnetization": mean["m"],
        "absolute magnetization": mean["am"],
        "m2": mean["m2"],
        "m4": mean["m4"],
        "heat capacity": heat,
        "susceptibility": response,
        "binder": 1.0 - mean["m4"] / (3.0 * mean["m2"] * mean["m2"]),
    }
