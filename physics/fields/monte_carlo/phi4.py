"""Tier 17c.2: phi^4 theory in 1+1 dimensions on the lattice, for a field taking every real value.

The action (A17c.6). On a periodic side x side square lattice (lattice spacing a = 1), with a real field phi_x:

    S = sum_x [ - kappa * sum_{mu=1,2} phi_x phi_{x+mu} + phi_x^2 + lam * (phi_x^2 - 1)^2 ]

The sum over mu takes the two forward neighbours, so each bond is counted once. The weight is exp(-S).

The map from the continuum Lagrangian. The standard lattice Lagrangian, with chi the field, is

    S_std = sum_x [ 1/2 sum_mu (chi_{x+mu} - chi_x)^2 + 1/2 m0^2 chi_x^2 + g chi_x^4 ]
          = sum_x [ 2 chi_x^2 - sum_mu chi_x chi_{x+mu} + 1/2 m0^2 chi_x^2 + g chi_x^4 ].

Put phi = chi / sqrt(kappa). Then the action above is, up to the constant lam * V,

    S = sum_x [ - sum_mu chi_x chi_{x+mu} + ((1 - 2 lam)/kappa) chi_x^2 + (lam/kappa^2) chi_x^4 ] + lam V,

so the two forms agree when

    m0^2 = 2 ((1 - 2 lam)/kappa - 2),        g = lam / kappa^2.

tests/test_tier17c_phi4.py checks this identity numerically. The hopping kappa is the coefficient of the bond term in
the form the slice names (docs/project/plans/archive/phase_a_rest.md, slice 19). The normalisation of the paper's own lattice coupling
(Schaich and Loinaz, Phys. Rev. D 79, 056008 (2009), arXiv:0902.0045) is to be read from the paper: the abstract
gives the continuum value lam_crit = lam/m^2 = 10.8 (+0.10, -0.05) in its normalisation, with the previous value 10.26
(+0.08, -0.04); the paper's lattice table is not transcribed here, so no lattice comparison is made from it.

Ising limit. As lam grows, phi^2 is pinned near 1 and the action approaches Ising's with coupling K = kappa, so the
critical coupling at lam -> infinity is Onsager's K_c = (1/2) ln(1 + sqrt 2) (L. Onsager, Phys. Rev. 65, 117 (1944)).

Continuum passage (A17c.7). The lattice spacing is set to 1 here. The continuum limit is taken as kappa approaches
kappa_c, where the correlation length in lattice units grows without bound; it is read as the second-moment length
xi_2 (correlation_length), through the criterion in continuum_check. Its model error is O(a^2) for this action
(a labelled order: the nearest-neighbour Laplacian's truncation, as in discrete_to_continuous.md, section 2).

Field sampling. The chain of Metropolis single-site moves (the proposal phi -> phi + step (2u - 1), symmetric)
accepts with min(1, e^(-dS)), read from uniforms as Tier 12's samplers are. The sums are over the whole lattice.
"""

TIER = (17, "c")  # the tier that introduced this module

import math

from physics.thermodynamics import ising_exact
from mathematics.spectral.montecarlo import Estimate, jackknife

ISING_KAPPA_CRITICAL = 1.0 / ising_exact.critical_temperature().value  # K_c = (1/2) ln(1 + sqrt 2), A17c.6
CONTINUUM_RATIO_MINIMUM = 10.0  # A17c.7: (a/xi)^2 <= 1e-2 bounds O(a^2) at 1 per cent, so xi/a >= 10


def neighbours(side):
    """For each site x, its four neighbours on the torus: x+e1, x+e2, x-e1, x-e2 (as indices)."""
    table = []
    for x in range(side * side):
        row, col = divmod(x, side)
        table.append((
            row * side + (col + 1) % side,
            ((row + 1) % side) * side + col,
            row * side + (col - 1) % side,
            ((row - 1) % side) * side + col,
        ))  # fmt: skip
    return table


def total_action(field, side, kappa, lam):
    """The action S of the real field on the side x side lattice (A17c.6)."""
    nbr = neighbours(side)
    total = 0.0
    for x, phi in enumerate(field):
        forward = field[nbr[x][0]] + field[nbr[x][1]]  # each bond once: forward neighbours only
        total += -kappa * phi * forward + phi * phi + lam * (phi * phi - 1.0) ** 2
    return total


def delta_action(field, nbr, x, new, kappa, lam):
    """The change in S when site x takes the value new, from its four neighbours alone (A17c.6)."""
    old = field[x]
    around = field[nbr[x][0]] + field[nbr[x][1]] + field[nbr[x][2]] + field[nbr[x][3]]
    return (-kappa * (new - old) * around + (new * new - old * old)
            + lam * ((new * new - 1.0) ** 2 - (old * old - 1.0) ** 2))  # fmt: skip


def accept_probability(d_action):
    """Metropolis's acceptance min(1, e^(-dS)) for a symmetric proposal (A17c.6, detailed balance)."""
    if d_action <= 0.0:
        return 1.0
    return math.exp(-d_action)


def sweep(field, nbr, kappa, lam, step, uniforms):
    """One Metropolis sweep: each site proposes phi + step (2u - 1) and keeps it with the acceptance above.
    Returns the fraction of proposals accepted. Two numbers are read per site, for the proposal and the test."""
    accepted = 0
    for x in range(len(field)):
        proposal = field[x] + step * (2.0 * uniforms() - 1.0)
        draw = uniforms()
        if draw < accept_probability(delta_action(field, nbr, x, proposal, kappa, lam)):
            field[x] = proposal
            accepted += 1
    return accepted / len(field)


def _axis_phases(side):
    """For each axis, the cosine and sine tables of 2 pi x / side per site (the phases of the smallest non-zero momentum
    along that axis, p = 2 pi / side, with the site x = row * side + col: e1 reads the column, e2 the row) (A17c.7)."""
    phases = []
    for axis in (0, 1):
        angle = [2.0 * math.pi * ((x % side) if axis == 0 else (x // side)) / side for x in range(side * side)]
        phases.append(([math.cos(a) for a in angle], [math.sin(a) for a in angle]))
    return phases


def second_moment_sample(field, phases):
    """One sample of F: the Fourier component |phi~(p)|^2 / V at the smallest non-zero momentum along each axis,
    averaged over the two axes, where phi~(p) = sum_x e^(-i p.x) phi_x (A17c.7)."""
    total = 0.0
    for cos_table, sin_table in phases:
        re = sum(p * c for p, c in zip(field, cos_table))
        im = sum(p * s for p, s in zip(field, sin_table))
        total += re * re + im * im
    return total / (2.0 * len(field))


def run_chain(side, kappa, lam, step, sweeps, settle, uniforms, seed=None):
    """A chain of Metropolis sweeps from a random real field: `settle` sweeps discarded, then `sweeps` samples, one
    per sweep, of m (the magnetisation per site, sum of phi over V, signed), m^2, m^4, |m|, the correlator at
    separations 1 and 2 along e1 (per site), and F, the second-moment sample of A17c.7. `seed` is returned with the
    series (A17c.6)."""
    if kappa < 0.0:  # A17c.6: the hopping is non-negative, the ferromagnetic bond of the Ising limit
        raise ValueError(f"the hopping kappa is zero or above, not {kappa} (A17c.6)")
    if lam < 0.0:  # A17c.6: the double well needs lam >= 0; a negative lam has no minimum at phi^2 = 1
        raise ValueError(f"the quartic lam is zero or above, not {lam} (A17c.6)")
    if step <= 0.0 or sweeps < 2 or settle < 0 or side < 4:  # A17c.6: the chain samples and proposes
        raise ValueError("a chain needs step > 0, 2+ sweeps, settle >= 0 and side >= 4 (A17c.6)")
    volume = side * side
    nbr = neighbours(side)
    far = [nbr[nbr[x][0]][0] for x in range(volume)]  # the site two steps along e1
    phases = _axis_phases(side)
    field = [2.0 * uniforms() - 1.0 for _ in range(volume)]
    for _ in range(settle):
        sweep(field, nbr, kappa, lam, step, uniforms)
    mean_series, absm, m2, m4, c1, c2, f, accepted = [], [], [], [], [], [], [], 0.0
    for _ in range(sweeps):
        accepted += sweep(field, nbr, kappa, lam, step, uniforms)
        m = sum(field) / volume
        mean_series.append(m)
        absm.append(abs(m))
        m2.append(m * m)
        m4.append(m * m * m * m)
        c1.append(sum(field[x] * field[nbr[x][0]] for x in range(volume)) / volume)
        c2.append(sum(field[x] * field[far[x]] for x in range(volume)) / volume)
        f.append(second_moment_sample(field, phases))
    return {"seed": seed, "side": side, "kappa": kappa, "lam": lam, "m": mean_series, "absm": absm, "m2": m2,
            "m4": m4, "c1": c1, "c2": c2, "f": f, "acceptance": accepted / sweeps}  # fmt: skip


def correlation_length(run, blocks=20):
    """The correlation length in lattice units from the second moment of the connected correlator (A17c.7), with its
    standard error by the jackknife over blocks (A12.62).

    Derivation. On the periodic torus of side L, V = L^2, let G(x) = <phi_0 phi_x> - <phi>^2 be the connected correlator
    and G~(p) = sum_x e^(-ip.x) G(x) its transform. The action is even in phi, so on a finite torus <phi> = 0 exactly and
    the connected correlator is the full one: G~(0) = V <m^2> = chi, with m = sum phi / V, and
    G~(p) = <|phi~(p)|^2> / V = F with phi~(p) = sum_x e^(-ip.x) phi_x, which is the sample of second_moment_sample. The
    Ornstein-Zernike form of the lattice propagator, G~(p) = Z / (mu^2 + sum_mu 4 sin^2(p_mu / 2)), gives
    chi / G~(p) - 1 = 4 sin^2(p/2) / mu^2 at p = (p, 0); with the correlation length xi = 1/mu this is

        xi_2 = sqrt(chi / F - 1) / (2 sin(p/2)),        p = 2 pi / L,

    the smallest non-zero momentum on the torus. Averaging F over the two axes changes nothing in expectation. The form
    is exact for the Gaussian model (gaussian_second_moment), whose exponential decay length is the different
    gaussian_correlation_length; in general xi_2 equals the exponential length only as xi / a grows without bound, and the
    difference at finite xi is the lattice dispersion's, a labelled model error (16 per cent at kappa = 0.2 for the
    Gaussian model, 2 per cent at kappa = 0.45). chi and F are block means of m^2 and F, so the jackknife reads them as
    the full series' means, with V = L^2 from run["side"]. The sample mean of m is not subtracted: its ensemble value is
    zero, and its sample value measures how long the chain stays in one vacuum (|<m>| is 0.74 to 0.88 on the 32-site
    chains at kappa 0.70 to 0.76), which is a property of the chain; m^2 and F are even in phi, so their means need no
    passage between the vacua. With the subtraction the 32-site readings above kappa = 0.69 fell to about 1 (review).
    """
    volume = run["side"] * run["side"]

    def second_moment(m2, f):
        ratio = volume * m2 / f - 1.0
        if not ratio > 0.0:  # A17c.7: a correlation length needs chi / F > 1; a left-out block may drive it below 1
            return float("nan")
        return math.sqrt(ratio) / (2.0 * math.sin(math.pi / run["side"]))

    found = jackknife([run["m2"], run["f"]], second_moment, blocks)
    if not math.isfinite(found.mean):  # A17c.7: the whole series must give chi / F > 1, else there is no length
        raise ValueError(f"chi / F - 1 is not positive on the whole series, so no correlation length (A17c.7)")
    return found


def gaussian_mass(kappa):
    """The mass mu of the Gaussian model (lam = 0) in lattice units, mu^2 = (2 - 4 kappa) / kappa, for 0 < kappa < 1/2.
    Its action is (1/2) phi^T M phi with M(p) = 2 - 2 kappa (cos p_1 + cos p_2) = kappa (mu^2 + 4 sum sin^2(p_mu/2)) (A17c.7)."""
    if not 0.0 < kappa < 0.5:  # A17c.7: the Gaussian model's propagator is positive only below kappa = 1/2
        raise ValueError(f"the Gaussian model needs 0 < kappa < 1/2, not {kappa} (A17c.7)")
    return math.sqrt((2.0 - 4.0 * kappa) / kappa)


def gaussian_second_moment(kappa):
    """xi_2 of the Gaussian model, 1/mu = sqrt(kappa / (2 - 4 kappa)), exactly, on every torus: with M(p) of gaussian_mass,
    chi / F - 1 = M(p)/M(0) - 1 = 4 kappa sin^2(pi/L) / (2 - 4 kappa), and the 2 sin(pi/L) of the formula cancels (A17c.7)."""
    return 1.0 / gaussian_mass(kappa)


def gaussian_correlation_length(kappa):
    """The exponential decay length of the Gaussian model's correlator along an axis, 1 / (2 arsinh(mu / 2)) = 1 /
    arccosh((1 - kappa) / kappa): the pole of the propagator in the complex momentum, from 4 sin^2(i y / 2) = -4 sinh^2(y/2)
    (A17c.7). It is the exact answer that xi_2 approaches as kappa goes to 1/2."""
    return 1.0 / (2.0 * math.asinh(gaussian_mass(kappa) / 2.0))


def continuum_check(xi_in_lattice_units, side):
    """Where a correlation length in lattice units lies for the continuum passage (A17c.7), read on a torus of side L.
    Returns (xi/a, status): 'reached' when CONTINUUM_RATIO_MINIMUM <= xi/a <= side/4 (the reading is the lattice's own),
    'short' when xi/a is below the criterion (the passage needs kappa nearer kappa_c), and 'finite size' when xi/a is
    above side/4, where the torus bounds the reading itself. The criterion is approached as kappa
    goes to kappa_c, where xi/a grows without bound: a shortfall at a finite side is not a failure of the passage."""
    if not (xi_in_lattice_units > 0.0 and math.isfinite(xi_in_lattice_units)):  # A17c.7: a length, finite
        raise ValueError(f"a correlation length is positive and finite, not {xi_in_lattice_units} (A17c.7)")
    if xi_in_lattice_units > side / 4.0:
        return xi_in_lattice_units, "finite size"
    if xi_in_lattice_units < CONTINUUM_RATIO_MINIMUM:
        return xi_in_lattice_units, "short"
    return xi_in_lattice_units, "reached"


def integrated_autocorrelation_time(series, c=5.0):
    """The integrated autocorrelation time tau_int = 1/2 + sum_t rho(t), summed to the automatic window
    W with W >= c tau_int (U. Wolff's and A. Sokal's windowing; c = 5 is Sokal's choice). Its unit is one sweep."""
    n = len(series)
    if n < 4:  # a window needs a few samples
        raise ValueError(f"an autocorrelation time needs four or more samples, not {n}")
    mean = math.fsum(series) / n
    dev = [v - mean for v in series]
    var = math.fsum(d * d for d in dev) / n
    if var == 0.0:  # A17c.6: a chain that never moves has no autocorrelation to read
        raise ValueError("the series is constant, so its autocorrelation time is undefined (A17c.6)")
    tau = 0.5
    for window in range(1, n):
        rho = math.fsum(dev[t] * dev[t + window] for t in range(n - window)) / ((n - window) * var)
        tau += rho
        if window >= c * tau:
            return tau
    return tau


def inflate(found, tau, sweeps, blocks=20):
    """The jackknife's standard error inflated for correlation: each block is b = sweeps/blocks samples long, and the
    error is multiplied by sqrt(1 + 2 tau/b), a conservative labelled correction for blocks not much longer than
    tau_int (A17c.6). For b >> tau it changes nothing."""
    block = sweeps / blocks
    factor = math.sqrt(1.0 + 2.0 * tau / block)
    return Estimate(found.mean, found.error * factor, found.time, found.count)
