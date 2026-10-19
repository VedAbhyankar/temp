"""Tier 17c.2: phi^4 theory in 1+1 dimensions on the lattice, for a field taking every real value.

The action (A17c.2). On a periodic side x side square lattice (lattice spacing a = 1), with a real field phi_x:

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
the form the slice names (docs/plans/phase_a_rest.md, slice 19). The normalisation of the paper's own lattice coupling
(Schaich and Loinaz, Phys. Rev. D 79, 056008 (2009), arXiv:0902.0045) is to be read, not taken from memory: the abstract
gives the continuum value lam_crit = lam/m^2 = 10.8 (+0.10, -0.05) in its normalisation, with the previous value 10.26
(+0.08, -0.04); the paper's lattice table is not transcribed here, so no lattice comparison is made from it.

Ising limit. As lam grows, phi^2 is pinned near 1 and the action approaches Ising's with coupling K = kappa, so the
critical coupling at lam -> infinity is Onsager's K_c = (1/2) ln(1 + sqrt 2) (L. Onsager, Phys. Rev. 65, 117 (1944)).

Continuum passage (A17c.3). The lattice spacing is set to 1 here; the continuum limit is read from the correlation
length in lattice units, xi / a, through the criterion in continuum_check. Its model error is O(a^2) for this action
(a labelled order: the nearest-neighbour Laplacian's truncation, as in discrete_to_continuous.md, section 2).

Field sampling. The chain of Metropolis single-site moves (the proposal phi -> phi + step (2u - 1), symmetric)
accepts with min(1, e^(-dS)), read from uniforms as Tier 12's samplers are. The sums are over the whole lattice.
"""

import math
from collections import namedtuple

from engine.tier12_thermodynamics import ising_exact
from engine.tier12_thermodynamics.montecarlo import Estimate, jackknife

ISING_KAPPA_CRITICAL = 1.0 / ising_exact.critical_temperature().value  # K_c = (1/2) ln(1 + sqrt 2), A17c.2
CONTINUUM_RATIO_MINIMUM = 10.0  # A17c.3: (a/xi)^2 <= 1e-2 bounds O(a^2) at 1 per cent, so xi/a >= 10
Verdict = namedtuple("Verdict", "ratio ok")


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
    """The action S of the real field on the side x side lattice (A17c.2)."""
    nbr = neighbours(side)
    total = 0.0
    for x, phi in enumerate(field):
        forward = field[nbr[x][0]] + field[nbr[x][1]]  # each bond once: forward neighbours only
        total += -kappa * phi * forward + phi * phi + lam * (phi * phi - 1.0) ** 2
    return total


def delta_action(field, nbr, x, new, kappa, lam):
    """The change in S when site x takes the value new, from its four neighbours alone (A17c.2)."""
    old = field[x]
    around = field[nbr[x][0]] + field[nbr[x][1]] + field[nbr[x][2]] + field[nbr[x][3]]
    return (-kappa * (new - old) * around + (new * new - old * old)
            + lam * ((new * new - 1.0) ** 2 - (old * old - 1.0) ** 2))  # fmt: skip


def accept_probability(d_action):
    """Metropolis's acceptance min(1, e^(-dS)) for a symmetric proposal (A17c.2, detailed balance)."""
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


def run_chain(side, kappa, lam, step, sweeps, settle, uniforms, seed=None):
    """A chain of Metropolis sweeps from a random real field: `settle` sweeps discarded, then `sweeps` samples, one
    per sweep, of m (the magnetisation per site, sum of phi over V), m^2, m^4, |m|, and the correlator at separations
    1 and 2 along e1 (per site). `seed` is returned with the series (A17c.2)."""
    if kappa < 0.0:  # A17c.2: the hopping is non-negative, the ferromagnetic bond of the Ising limit
        raise ValueError(f"the hopping kappa is zero or above, not {kappa} (A17c.2)")
    if lam < 0.0:  # A17c.2: the double well needs lam >= 0; a negative lam has no minimum at phi^2 = 1
        raise ValueError(f"the quartic lam is zero or above, not {lam} (A17c.2)")
    if step <= 0.0 or sweeps < 2 or settle < 0 or side < 4:  # A17c.2: the chain samples and proposes
        raise ValueError("a chain needs step > 0, 2+ sweeps, settle >= 0 and side >= 4 (A17c.2)")
    volume = side * side
    nbr = neighbours(side)
    far = [nbr[nbr[x][0]][0] for x in range(volume)]  # the site two steps along e1
    field = [2.0 * uniforms() - 1.0 for _ in range(volume)]
    for _ in range(settle):
        sweep(field, nbr, kappa, lam, step, uniforms)
    absm, m2, m4, c1, c2, accepted = [], [], [], [], [], 0.0
    for _ in range(sweeps):
        accepted += sweep(field, nbr, kappa, lam, step, uniforms)
        m = sum(field) / volume
        absm.append(abs(m))
        m2.append(m * m)
        m4.append(m * m * m * m)
        c1.append(sum(field[x] * field[nbr[x][0]] for x in range(volume)) / volume)
        c2.append(sum(field[x] * field[far[x]] for x in range(volume)) / volume)
    return {"seed": seed, "side": side, "kappa": kappa, "lam": lam, "absm": absm, "m2": m2, "m4": m4,
            "c1": c1, "c2": c2, "acceptance": accepted / sweeps}  # fmt: skip


def correlation_length(run, blocks=20):
    """The correlation length in lattice units, 1 / ln(C(1) / C(2)), from the correlator's two separations, with its
    standard error by the jackknife over blocks (A12.62). The correlator is positive and falling only in the
    ordered and disordered phases away from kappa_c (A17c.3): a ratio at or below 1 has no correlation length."""
    c1, c2 = run["c1"], run["c2"]
    if min(sum(c1), sum(c2)) <= 0.0:  # A17c.3: the correlator must be positive for its log to be read
        raise ValueError("the correlator at separations 1 and 2 is not positive, so no correlation length (A17c.3)")
    found = jackknife([c1, c2], lambda a, b: 1.0 / math.log(a / b), blocks)
    if found.mean <= 0.0:  # A17c.3: a correlation length is positive
        raise ValueError(f"the correlation length must be positive, not {found.mean} (A17c.3)")
    return found


def continuum_check(xi_in_lattice_units):
    """Whether a correlation length in lattice units is far enough from the spacing for the continuum passage (A17c.3):
    the ratio xi/a is returned with the verdict ok when it is at least CONTINUUM_RATIO_MINIMUM."""
    if not (xi_in_lattice_units > 0.0 and math.isfinite(xi_in_lattice_units)):  # A17c.3: a length, finite
        raise ValueError(f"a correlation length is positive and finite, not {xi_in_lattice_units} (A17c.3)")
    return Verdict(xi_in_lattice_units, xi_in_lattice_units >= CONTINUUM_RATIO_MINIMUM)


def integrated_autocorrelation_time(series, c=5.0):
    """The integrated autocorrelation time tau_int = 1/2 + sum_t rho(t), summed to the automatic window
    W with W >= c tau_int (U. Wolff's and A. Sokal's windowing; c = 5 is Sokal's choice). Its unit is one sweep."""
    n = len(series)
    if n < 4:  # a window needs a few samples
        raise ValueError(f"an autocorrelation time needs four or more samples, not {n}")
    mean = math.fsum(series) / n
    dev = [v - mean for v in series]
    var = math.fsum(d * d for d in dev) / n
    if var == 0.0:  # A17c.2: a chain that never moves has no autocorrelation to read
        raise ValueError("the series is constant, so its autocorrelation time is undefined (A17c.2)")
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
    tau_int (A17c.2). For b >> tau it changes nothing."""
    block = sweeps / blocks
    factor = math.sqrt(1.0 + 2.0 * tau / block)
    return Estimate(found.mean, found.error * factor, found.time, found.count)
