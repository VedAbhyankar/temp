"""U(1) lattice gauge theory on a two-dimensional periodic lattice (slice 20, 17c.3): link
variables, Wilson's plaquette action, gauge transformations, a Metropolis update of the links, the
topological charge, and the exact finite-volume form of the mean plaquette.

Links. A link is U_mu(x) = exp(i theta_mu(x)), with mu = 0 (the first axis) or 1 (the second), and
x a site of a side x side torus, held as the index x = a side + b. The angle theta is a binary64
number; U is never multiplied out, since every quantity below is a function of the angles. The
plaquette at x is U_P(x) = U_0(x) U_1(x + e_0) U_0(x + e_1)^* U_1(x)^*, with angle

    P(x) = theta_0(x) + theta_1(x + e_0) - theta_0(x + e_1) - theta_1(x),

and Re U_P(x) = cos P(x). Wilson's action (K. G. Wilson, Phys. Rev. D 10, 2445 (1974); not opened for
this slice) is S = beta sum_x (1 - Re U_P(x)).

Gauge transformations. For a function alpha on the sites, theta_mu(x) -> theta_mu(x) + alpha(x) -
alpha(x + e_mu) is the transformation U_mu(x) -> exp(i alpha(x)) U_mu(x) exp(-i alpha(x + e_mu)). In
the plaquette angle the four alpha terms cancel in pairs, since x + e_0 + e_1 is reached both ways
round the plaquette, so P(x) is unchanged in exact arithmetic and S is invariant; in binary64 the two
sums differ by rounding only (A17c.2).

Two dimensions: the mean plaquette, derived. The angles satisfy one identity: summed over all the
sites, the plaquette angles telescope to zero, sum_x P(x) = 0 exactly. Fix a gauge with a maximal tree
of the links (set theta to zero on the tree's links, which any alpha can do); the V = side^2 plaquettes
are then free except for that identity, and the two holonomies around the torus integrate to a
constant. So, with dP the uniform measure,

    Z = integral prod_x dP(x) delta(sum_x P(x) mod 2 pi) prod_x exp(beta cos P(x)).

Writing the delta as (1/2 pi) sum_n exp(i n sum_x P(x)) and using (1/2 pi) integral e^(beta cos t) e^(i n t)
dt = I_n(beta) (the cos(nt) part integrates to I_n, the sin part to zero), each plaquette contributes
I_n for the same n:

    Z = (2 pi)^(V-1) sum_n I_n(beta)^V,

and, since cos t e^(beta cos t) is d/dbeta e^(beta cos t) and d/dbeta I_n = (I_(n-1) + I_(n+1))/2,

    <cos P>_V(beta) = sum_n I_n^(V-1) (I_(n-1) + I_(n+1)) / (2 sum_n I_n^V).

The sums run over all integers n, with I_(-n) = I_n. The n = 0 term of the numerator is I_0^(V-1) I_1,
and of the denominator I_0^V, so the ratio tends to I_1(beta)/I_0(beta) as V grows, the n = +-1 terms
being smaller by (I_1/I_0)^(V-1) and its like (I_1 < I_0 for beta > 0). This is the infinite-lattice
value <Re U_P> = I_1(beta)/I_0(beta). The finite-volume correction <cos P>_V - I_1/I_0 is the model error
of the infinite-volume value on a torus of V sites (A17c.3); it is computed here from the exact form,
with its tails bounded.

The tails. The identity sum_(n in Z) I_n(beta) = e^beta is the generating function
exp((beta/2)(t + 1/t)) = sum_n I_n(beta) t^n at t = 1. With I_n <= h^|n| e^(h^2)/|n|! (h = beta/2,
bessel.py), every |n| >= N + 1 with N + 1 >= h has I_n <= B = e^(h^2) h^(N+1)/(N+1)!, so the tails of
the sums beyond |n| > N are at most B^(V-1) e^beta each (A17c.4).

Metropolis. A link is proposed at theta + d with d uniform in [-eps, eps] and accepted with probability
min(1, exp(-dS)), dS the change of the Wilson action. The proposal is symmetric, so the chain satisfies
detailed balance with the weight exp(-S) of the Haar measure on the links (A17c.2). A link (0, x) lies
in the plaquettes at x and x - e_1; a link (1, x) in those at x and x - e_0.

Topological charge. Q = (1/2 pi) sum_x Arg U_P(x), with Arg the principal value in (-pi, pi]. Since the
raw angles sum to zero, the principal values sum to a multiple of 2 pi, so Q is an integer on a periodic
lattice, checked to 1e-9 (A17c.2).

Derivation: docs/notes/tier_notes/tier17c.md, "The gauge slice".
"""

TIER = (17, "c")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from mathematics.special.exponential import exp as _exp
from mathematics.spectral.montecarlo import estimate
from mathematics.special import bessel_i as bessel

TWO_PI = 2.0 * math.pi
CHARGE_TOLERANCE = 1e-9  # A17c.2: a topological charge is read as an integer to this tolerance


def _check_side(side):
    if isinstance(side, bool) or not isinstance(side, int) or side < 3:  # A17c.2: a torus of 3+ sites
        raise ValueError(f"a periodic lattice has an integer side of 3 or more, not {side!r}")


def _wrap(angle):
    """The angle in (-pi, pi], by whole turns (exact in U, since exp(i 2 pi) = 1)."""
    return angle - TWO_PI * round(angle / TWO_PI)


def _forward(side, site, mu):
    a, b = divmod(site, side)
    if mu == 0:
        a = (a + 1) % side
    else:
        b = (b + 1) % side
    return a * side + b


def _backward(side, site, mu):
    a, b = divmod(site, side)
    if mu == 0:
        a = (a - 1) % side
    else:
        b = (b - 1) % side
    return a * side + b


def cold_links(side):
    """Every link at the identity, U = 1 (theta = 0)."""
    _check_side(side)
    return [[0.0] * (side * side) for _ in range(2)]


def random_links(side, uniforms):
    """Every link at a uniform angle in (-pi, pi]: a hot start. uniforms: the stream of numbers in
    [0, 1) the links are drawn from, as Tier 12's samplers take it (A17c.2)."""
    _check_side(side)
    return [[_wrap(-math.pi + TWO_PI * uniforms()) for _ in range(side * side)] for _ in range(2)]


def plaquette_angle(links, side, site):
    """P(x) = theta_0(x) + theta_1(x + e_0) - theta_0(x + e_1) - theta_1(x), the plaquette's angle."""
    return (links[0][site] + links[1][_forward(side, site, 0)]
            - links[0][_forward(side, site, 1)] - links[1][site])  # fmt: skip


def wilson_action(links, side, beta):
    """S = beta sum_x (1 - Re U_P(x)) = beta sum_x (1 - cos P(x)) (Wilson 1974, A17c.2)."""
    if beta < 0.0:  # A17c.2: the coupling beta is not negative, as the Boltzmann weight needs
        raise ValueError(f"the coupling beta is not negative, not {beta}")
    return beta * math.fsum(1.0 - math.cos(plaquette_angle(links, side, x))
                            for x in range(side * side))  # fmt: skip


def gauge_transform(links, side, alpha):
    """The gauge transformation of the links by alpha(x): theta_mu(x) -> theta_mu(x) + alpha(x) -
    alpha(x + e_mu), each angle wrapped to (-pi, pi]. The plaquette angles are unchanged (A17c.2)."""
    _check_side(side)
    if len(alpha) != side * side:
        raise ValueError(f"a gauge function has one value per site, not {len(alpha)}")
    out = [[0.0] * (side * side) for _ in range(2)]
    for mu in (0, 1):
        for x in range(side * side):
            shifted = _forward(side, x, mu)
            out[mu][x] = _wrap(links[mu][x] + alpha[x] - alpha[shifted])
    return out


def _plaquettes_on_link(side, mu, site):
    """The plaquettes that contain link (mu, site): the two sites whose plaquettes it bounds."""
    other = _backward(side, site, 1 - mu)
    return (site, other)


def _local_cosines(links, side, plaquettes):
    return math.fsum(math.cos(plaquette_angle(links, side, p)) for p in plaquettes)


def metropolis_sweep(links, side, beta, eps, uniforms):
    """One sweep: each link proposed once, in order, at theta + d, d uniform in [-eps, eps], and
    accepted with min(1, exp(-dS)) (A17c.2). Returns the fraction accepted."""
    _check_side(side)
    if eps <= 0.0:  # A17c.2: the proposal has a width
        raise ValueError(f"the proposal width is above zero, not {eps}")
    accepted = 0
    for mu in (0, 1):
        for site in range(side * side):
            old = links[mu][site]
            plaquettes = _plaquettes_on_link(side, mu, site)
            before = _local_cosines(links, side, plaquettes)
            links[mu][site] = _wrap(old + eps * (2.0 * uniforms() - 1.0))
            after = _local_cosines(links, side, plaquettes)
            d_action = beta * (before - after)  # S_new - S_old on the two plaquettes
            if d_action <= 0.0 or uniforms() < math.exp(-d_action):
                accepted += 1
            else:
                links[mu][site] = old
    return accepted / (2 * side * side)


def mean_plaquette(links, side):
    """The mean of Re U_P over the plaquettes, as the sample's <Re U_P>."""
    return math.fsum(math.cos(plaquette_angle(links, side, x)) for x in range(side * side)) / (
        side * side)  # fmt: skip


def topological_charge(links, side):
    """Q = (1/2 pi) sum_x Arg U_P(x), an integer on a periodic lattice (A17c.2)."""
    _check_side(side)
    total = math.fsum(math.atan2(math.sin(plaquette_angle(links, side, x)),
                                 math.cos(plaquette_angle(links, side, x)))
                      for x in range(side * side))  # fmt: skip
    charge = total / TWO_PI
    nearest = round(charge)
    if abs(charge - nearest) > CHARGE_TOLERANCE:  # A17c.2: an integer on a periodic lattice
        raise ValueError(f"the topological charge is not an integer: {charge}")
    return nearest


def run(side, beta, eps, sweeps, settle, uniforms, seed=None):
    """A chain from a hot start: `settle` sweeps discarded, then `sweeps` samples of the mean
    plaquette and of Q, one per sweep, with the mean acceptance. The stream is uniforms, a stream
    and the seed is returned with the series (A17c.2)."""
    if settle < 0 or sweeps < 2:  # A17c.2: a chain keeps two samples or more
        raise ValueError(f"a chain settles for 0 or more sweeps and keeps 2 or more, not {sweeps}")
    links = random_links(side, uniforms)
    for _ in range(settle):
        metropolis_sweep(links, side, beta, eps, uniforms)
    plaquettes, charges, acceptance = [], [], []
    for _ in range(sweeps):
        acceptance.append(metropolis_sweep(links, side, beta, eps, uniforms))
        plaquettes.append(mean_plaquette(links, side))
        charges.append(topological_charge(links, side))
    return {"seed": seed, "side": side, "beta": beta, "eps": eps, "plaquette": plaquettes,
            "charge": charges, "acceptance": math.fsum(acceptance) / sweeps}  # fmt: skip


def plaquette_estimate(series):
    """<Re U_P> with its standard error from the run's integrated autocorrelation time (A12.62)."""
    return estimate(series["plaquette"])


def _power(q, k):
    result = Quantity(1.0)
    for _ in range(k):
        result = result * q
    return result


def _with_tail(q, tail):
    """q's range widened upward by a tail's bound, the tail's bound a float upper end (A17c.3)."""
    return Quantity.from_ends(q.value, q.lower, (q + Quantity.from_ends(0.0, 0.0, tail)).upper,
                              DIMENSIONLESS)


def infinite_lattice_plaquette(beta):
    """I_1(beta)/I_0(beta), the mean plaquette of the infinite two-dimensional lattice (A17c.3),
    as a range from the two Bessel ranges (bessel.py). Its large-beta limit is the continuum
    passage of A17c.5: the formula is taken at beta above zero, and the passage's error is open."""
    if beta <= 0.0:  # A17c.3: the formula is the mean plaquette at a positive coupling
        raise ValueError(f"the coupling beta is above zero, not {beta}")
    return bessel.bessel_i(1, beta) / bessel.bessel_i(0, beta)


def torus_plaquette(beta, side):
    """<cos P>_V for a periodic side x side lattice, the exact finite-volume form of the derivation
    above, as a range. The sums are cut at |n| = N, where the tails are bounded (A17c.3, A17c.4):
    the numerator and the denominator each gain at most B^(V-1) e^beta, B the bound on I_n for
    |n| >= N + 1; N is the least integer, with N + 1 >= beta/2, for which that tail is below
    2^-60 of the denominator's lower end."""
    _check_side(side)
    if beta <= 0.0:  # A17c.3: the formula is taken at a positive coupling
        raise ValueError(f"the coupling beta is above zero, not {beta}")
    volume = side * side
    h = beta / 2.0
    e_beta = _exp(Quantity(beta))
    i_zero = bessel.bessel_i(0, beta)
    cut = 1
    while True:
        cut += 1
        if cut + 1 < h:
            continue
        big = _exp(Quantity(h * h)) * _power(Quantity(h), cut + 1) / Quantity(
            float(math.factorial(cut + 1)))  # B = e^(h^2) h^(N+1) / (N+1)!, A17c.4
        tail_bound = _power(big, volume - 1) * e_beta
        if tail_bound.upper <= bessel.TOLERANCE * _power(i_zero, volume).lower:
            break
    orders = range(-cut, cut + 1)
    bessel_values = {}
    for n in range(0, cut + 2):
        bessel_values[n] = bessel.bessel_i(n, beta)
    def i_of(n):
        return bessel_values[abs(n)]
    numerator = Quantity(0.0)
    denominator = Quantity(0.0)
    for n in orders:
        numerator = numerator + _power(i_of(n), volume - 1) * (i_of(n - 1) + i_of(n + 1)) * Quantity(0.5)
        denominator = denominator + _power(i_of(n), volume)
    num = _with_tail(numerator, tail_bound.upper)
    den = _with_tail(denominator, tail_bound.upper)
    return num / den
