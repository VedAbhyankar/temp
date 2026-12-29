"""The abelian Higgs model in the London limit on 17c.3's periodic lattice (slice 27, 17c.8 to 17c.12): a
unit-length complex scalar on the sites, coupled to the U(1) links by the gauge-covariant hop.

The continuum action. Euclidean, in two dimensions, with a gauge field A_mu (the covariant derivative
D_mu = d_mu - i A_mu, the coupling carried by the normalisation of F):

    S = integral d^2x [ (1/(4 e^2)) F_mu nu F_mu nu + (K/2) |D_mu phi|^2 + V(|phi|^2) ],

with V's minimum on the circle |phi| = v = 1: the potential has its minimum away from zero, and the London
limit freezes the modulus, |phi| = 1 (a fixed-length scalar, rho = 1, as the first case of this slice). The
scalar is then a phase, phi_x = e^{i phi_x} on the sites.

The lattice action, and the map. Links U_mu(x) = e^{i theta_mu(x)} as in u1_lattice. For unit |phi|,
|U phi_{x+mu} - phi_x|^2 = 2 - 2 Re(phi_x^* U phi_{x+mu}), and a^2 |D phi|^2 is that difference over a^2 with
the sum over sites, so the continuum kinetic term becomes (K/2) sum_{x,mu} (2 - 2 Re(...)). The Maxwell term
gives Wilson's plaquette action with F_01 = P/a^2 (P the plaquette angle): (1/(2 e^2)) F_01^2 a^2 per site
becomes (1/(e^2 a^2)) sum_x (1 - cos P). Hence the lattice action of this module:

    S = beta sum_x (1 - cos P(x)) - kappa sum_{x,mu} cos(theta_mu(x) + phi_{x+mu} - phi_x),

with the map beta = 1/(e^2 a^2) and kappa = K. In two dimensions K is dimensionless and the hop coefficient is
independent of a: only beta grows as the spacing goes to zero (the passage named as A17c.12). The Boltzmann
weight is exp(-S), so the hop favours alignment of the scalar along the links when kappa > 0.

Gauge transformation. alpha(x) acts as phi_x -> phi_x + alpha(x) and theta_mu(x) -> theta_mu(x) + alpha(x) -
alpha(x + e_mu), the convention of u1_lattice. The hop's angle theta_mu(x) + phi_{x+mu} - phi_x is then
unchanged in exact arithmetic, and so is the action (A17c.9).

Two gauge-invariant objects, and what each shows. (i) The open Wilson line with the scalar at its ends,
C(r) = <Re(phi_x^* U_0(x) ... U_0(x+(r-1)e_0) phi_{x+r e_0})>. In the unitary gauge it is the average of an open
line of r links. At beta = 0 the links are independent and C(r) = (I_1(kappa)/I_0(kappa))^r exactly (A17c.11).
It carries no photon: its decay is a rate of the line's link angles, and the module does not identify it with a
mass. (ii) The connected correlators of the local gauge-invariant fields, the plaquette cos P(x) and the hop
cos(theta_0(x) + phi_{x+e0} - phi_x), at separation r along axis 0. On a torus their decay is read as a cosh
(plaquette_mass), a rate in the plaquette channel, whose identity with the photon's mass is open (A17c.11).

Tree level, one line. Expanding the Maxwell term with the scalar's mass term from the London limit at tree
level gives m_gamma^2 = e^2 K (with v = 1), so m_gamma a = sqrt(kappa/beta). This is a leading-order estimate:
its loop corrections are its model error, which the run does not compute (A17c.11).

What the module does not claim. Elitzur's theorem (Elitzur 1975, to read) says that a gauge-variant local operator
has zero expectation value; the one-point function Re phi_x is such an operator, and its zero is tested on the
ensemble with single flips only (A17c.10). In two dimensions the photon's mass is not identified with any rate
above. The XY limit (beta to infinity, where the links are a pure gauge) is not run here. Instantons (the integer
topological charge of u1_lattice, nonzero in the samples) are present, and the runs do not separate them.

Metropolis. A link is proposed at theta + d, a phase at phi + d, with d uniform in [-eps, eps]; accepted with
min(1, exp(-dS)). The proposals are symmetric, so the chain obeys detailed balance with exp(-S) (A17c.8).

Sources. Wilson, Phys. Rev. D 10, 2445 (1974) (the plaquette action; not opened for this slice), Elitzur, Phys. Rev.
D 12, 3978 (1975), and Fradkin and Shenker, Phys. Rev. D 19, 3682 (1979): listed to read in docs/project/sources/TO_READ.md,
their citations stand provisional.
"""

TIER = (17, "c")  # the tier that introduced this module

import math

from mathematics.spectral.montecarlo import estimate
from physics.fields.lattice import u1_lattice as u1

TWO_PI = 2.0 * math.pi
SIGMA_CUT = 3.0  # A17c.11: a correlator's point enters a fit when its mean is this many standard errors above zero
PASSAGE_XI_MIN = 3.0  # A17c.12: a labelled choice (not derived): the correlation length in sites at which a -> 0 is read
PASSAGE_SIDE_FACTOR = 4.0  # A17c.12: a labelled choice (not derived): the torus side in correlation lengths
MASS_GRID_STEP = 0.001  # A17c.11: the grid of the cosh fit's mass, in lattice units


def _check_kappa(kappa):
    if kappa < 0.0:  # A17c.8: the hop favours alignment, so its coupling is not negative
        raise ValueError(f"the hopping coupling kappa is not negative, not {kappa}")


def _check_widths(eps_link, eps_phase):
    if eps_link <= 0.0 or eps_phase <= 0.0:  # A17c.8: each proposal has a width
        raise ValueError(f"the proposal widths are above zero, not {eps_link}, {eps_phase}")


def cold_phases(side):
    """Every scalar at phi = 0."""
    u1._check_side(side)
    return [0.0] * (side * side)


def random_phases(side, uniforms):
    """Every scalar's phase uniform in (-pi, pi]: a hot start, drawn from the stream as u1_lattice's links are."""
    u1._check_side(side)
    return [u1._wrap(-math.pi + TWO_PI * uniforms()) for _ in range(side * side)]


def hop_angle(links, phases, side, site, mu):
    """theta_mu(x) + phi_{x+mu} - phi_x: the phase of the hop Re(phi_x^* U_mu(x) phi_{x+mu}) (A17c.8)."""
    return links[mu][site] + phases[u1._forward(side, site, mu)] - phases[site]


def hopping_cosines(links, phases, side):
    """sum over sites and directions of cos of the hop angle, that is sum Re(phi_x^* U phi_{x+mu})."""
    return math.fsum(math.cos(hop_angle(links, phases, side, x, mu))
                     for x in range(side * side) for mu in (0, 1))  # fmt: skip


def action(links, phases, side, beta, kappa):
    """S = beta sum_x (1 - cos P) - kappa sum Re(phi^* U phi) (A17c.8, the map of the module's docstring)."""
    _check_kappa(kappa)
    return u1.wilson_action(links, side, beta) - kappa * hopping_cosines(links, phases, side)


def gauge_transform_phases(phases, alpha):
    """phi_x -> phi_x + alpha(x), each phase wrapped to (-pi, pi] (A17c.9)."""
    if len(alpha) != len(phases):
        raise ValueError(f"a gauge function has one value per site, not {len(alpha)}")
    return [u1._wrap(p + a) for p, a in zip(phases, alpha)]


def gauge_transform(links, phases, side, alpha):
    """The gauge transformation of links and scalar together, with one function alpha(x) (A17c.9)."""
    return u1.gauge_transform(links, side, alpha), gauge_transform_phases(phases, alpha)


def unitary_gauge(links, phases, side):
    """alpha(x) = -phi_x: every scalar at phi = 1, the links moved to match (the unitary gauge, A17c.10)."""
    return gauge_transform(links, phases, side, [-p for p in phases])


def _site_hops(links, phases, side, site):
    """cos of every hop that contains site: its two forward hops and its two backward ones."""
    total = 0.0
    for mu in (0, 1):
        total += math.cos(hop_angle(links, phases, side, site, mu))
        total += math.cos(hop_angle(links, phases, side, u1._backward(side, site, mu), mu))
    return total


def metropolis_sweep(links, phases, side, beta, kappa, eps_link, eps_phase, uniforms):
    """One sweep: every link, then every scalar, proposed once each, in order, and accepted with min(1, exp(-dS))
    (A17c.8). A link's dS is the change of its two plaquettes plus its hop; a scalar's is the change of its hops.
    Returns the fractions of links and of scalars accepted."""
    u1._check_side(side)
    _check_kappa(kappa)
    _check_widths(eps_link, eps_phase)
    if beta < 0.0:  # A17c.8: the Boltzmann weight of the plaquettes needs beta not negative
        raise ValueError(f"the coupling beta is not negative, not {beta}")
    volume = side * side
    link_accepted = 0
    for mu in (0, 1):
        for site in range(volume):
            old = links[mu][site]
            plaquettes = u1._plaquettes_on_link(side, mu, site)
            before = u1._local_cosines(links, side, plaquettes)
            hop_before = math.cos(hop_angle(links, phases, side, site, mu))
            links[mu][site] = u1._wrap(old + eps_link * (2.0 * uniforms() - 1.0))
            after = u1._local_cosines(links, side, plaquettes)
            hop_after = math.cos(hop_angle(links, phases, side, site, mu))
            d_action = beta * (before - after) + kappa * (hop_before - hop_after)  # A17c.8
            if d_action <= 0.0 or uniforms() < math.exp(-d_action):
                link_accepted += 1
            else:
                links[mu][site] = old
    phase_accepted = 0
    for site in range(volume):
        old = phases[site]
        before = _site_hops(links, phases, side, site)
        phases[site] = u1._wrap(old + eps_phase * (2.0 * uniforms() - 1.0))
        after = _site_hops(links, phases, side, site)
        d_action = -kappa * (after - before)  # A17c.8: the scalar's action is the hops alone
        if d_action <= 0.0 or uniforms() < math.exp(-d_action):
            phase_accepted += 1
        else:
            phases[site] = old
    return link_accepted / (2 * volume), phase_accepted / volume


def line_correlators(links, phases, side, rmax):
    """C(r) for r = 1 to rmax: the mean over sites x of Re(phi_x^* W(x, r) phi_{x+r e_0}), W the product of the
    links U_0(x) ... U_0(x + (r-1) e_0), the open Wilson line with the scalar at its ends (A17c.11). It is gauge
    invariant, and carries no photon: the module reads its decay as a rate of the line only."""
    volume = side * side
    sums = [0.0] * rmax
    for x in range(volume):
        line = 0.0
        y = x
        for r in range(1, rmax + 1):
            line += links[0][y]
            y = u1._forward(side, y, 0)
            sums[r - 1] += math.cos(phases[y] - phases[x] + line)
    return [s / volume for s in sums]


def _connected(field, side, rmax):
    """The connected correlator (1/V) sum_x f_x f_{x+r e_0} - (mean f)^2 for r = 1 to rmax (A17c.11)."""
    volume = side * side
    mean = math.fsum(field) / volume
    out = []
    for r in range(1, rmax + 1):
        total = 0.0
        for x in range(volume):
            y = x
            for _ in range(r):
                y = u1._forward(side, y, 0)
            total += field[x] * field[y]
        out.append(total / volume - mean * mean)
    return out


def connected_correlators(links, phases, side, rmax):
    """The connected correlators at separation r along axis 0 of the two gauge-invariant local fields: the plaquette
    cos P(x), and the hop cos(theta_0(x) + phi_{x+e0} - phi_x). Returned as {"plaquette": [...], "hop": [...]} for
    r = 1 to rmax (A17c.11)."""
    plaquette = [math.cos(u1.plaquette_angle(links, side, x)) for x in range(side * side)]
    hop = [math.cos(hop_angle(links, phases, side, x, 0)) for x in range(side * side)]
    return {"plaquette": _connected(plaquette, side, rmax), "hop": _connected(hop, side, rmax)}


def run(side, beta, kappa, eps_link, eps_phase, sweeps, settle, uniforms, seed=None, rmax=None,
        orbit_moves=False):
    """A chain from a hot start: `settle` sweeps discarded, then `sweeps` samples, one per sweep, of the mean
    plaquette, the mean hop, the mean of Re phi, the open-line correlators, the connected plaquette and hop
    correlators, and the acceptances. The stream is uniforms, as in u1_lattice's run; the seed is returned with the
    series (A17c.8).
    orbit_moves: after each sweep a constant gauge angle, drawn uniformly, is added to every scalar (links
    unchanged, action unchanged, so the move is always accepted). The move is a gauge transformation, so
    gauge-variant averages over the chain hold by construction (A17c.10); gauge-invariant observables are
    unchanged by it."""
    if rmax is None:
        rmax = side // 2
    if settle < 0 or sweeps < 2:  # A17c.8: a chain keeps two samples or more
        raise ValueError(f"a chain settles for 0 or more sweeps and keeps 2 or more, not {settle}, {sweeps}")
    if not 1 <= rmax <= side // 2:  # A17c.11: distances up to half the torus, where a torus's correlator is its own mirror
        raise ValueError(f"the correlators reach distances from 1 to side // 2, not {rmax}")
    links = u1.random_links(side, uniforms)
    phases = random_phases(side, uniforms)
    for _ in range(settle):
        metropolis_sweep(links, phases, side, beta, kappa, eps_link, eps_phase, uniforms)
    volume = side * side
    series = {"seed": seed, "side": side, "beta": beta, "kappa": kappa, "rmax": rmax,
              "eps_link": eps_link, "eps_phase": eps_phase, "plaquette": [], "hop": [],
              "phase_re": [], "line": [], "plaquette_corr": [], "hop_corr": [],
              "acceptance_link": [], "acceptance_phase": []}  # fmt: skip
    for _ in range(sweeps):
        a_link, a_phase = metropolis_sweep(links, phases, side, beta, kappa, eps_link, eps_phase, uniforms)
        if orbit_moves:
            gamma = u1._wrap(-math.pi + TWO_PI * uniforms())
            phases = gauge_transform_phases(phases, [gamma] * volume)
        series["acceptance_link"].append(a_link)
        series["acceptance_phase"].append(a_phase)
        series["plaquette"].append(u1.mean_plaquette(links, side))
        series["hop"].append(hopping_cosines(links, phases, side) / (2 * volume))
        series["phase_re"].append(math.fsum(math.cos(p) for p in phases) / volume)
        series["line"].append(line_correlators(links, phases, side, rmax))
        connected = connected_correlators(links, phases, side, rmax)
        series["plaquette_corr"].append(connected["plaquette"])
        series["hop_corr"].append(connected["hop"])
    return series


def _estimate_at(series, key, r):
    if not 1 <= r <= series["rmax"]:
        raise ValueError(f"the run holds distances 1 to {series['rmax']}, not {r}")
    return estimate([sample[r - 1] for sample in series[key]])


def line_estimate(series, r):
    """C(r) of the open Wilson line, with its standard error from the integrated autocorrelation time (A12.62)."""
    return _estimate_at(series, "line", r)


def plaquette_correlator_estimate(series, r):
    """The connected plaquette correlator at distance r (A17c.11)."""
    return _estimate_at(series, "plaquette_corr", r)


def hop_correlator_estimate(series, r):
    """The connected hop correlator at distance r (A17c.11)."""
    return _estimate_at(series, "hop_corr", r)


def phase_estimate(series):
    """<Re phi_x> over the sites and samples, with its standard error (Elitzur's zero, A17c.10)."""
    return estimate(series["phase_re"])


def hop_estimate(series):
    """<Re(phi_x^* U phi_{x+mu})>, the gauge-invariant link, with its standard error (A17c.8)."""
    return estimate(series["hop"])


def _weighted_line(points):
    """Weighted least squares of y = a + b r over points (r, y, sigma_y): the slope b and its standard error."""
    weights = [1.0 / (s * s) for _, _, s in points]
    sw = math.fsum(weights)
    sx = math.fsum(w * r for w, (r, _, _) in zip(weights, points))
    sy = math.fsum(w * y for w, (_, y, _) in zip(weights, points))
    sxx = math.fsum(w * r * r for w, (r, _, _) in zip(weights, points))
    sxy = math.fsum(w * r * y for w, (r, y, _) in zip(weights, points))
    delta = sw * sxx - sx * sx
    return (sw * sxy - sx * sy) / delta, math.sqrt(sw / delta)


def line_decay_length(series):
    """The decay length of the open Wilson line, xi_line, from ln C(r) = a - r / xi_line by weighted least squares
    over the distances r = 1, 2, ... where C(r) is SIGMA_CUT standard errors above zero; the first distance that
    fails ends the fit. Each point's weight is 1 / sigma_y^2 with sigma_y = error / C (A17c.11). The pure exponential
    is assumed, and the covariance between distances is not used. This is a rate of the line's link angles, and no
    photon's length (A17c.11). Returns xi_line, its standard error and the points used."""
    points = []
    for r in range(1, series["rmax"] + 1):
        e = line_estimate(series, r)
        if e.error <= 0.0:  # A17c.11: a point with no noise has no weight in the fit
            raise ValueError(f"the line correlator at distance {r} has no standard error")
        if e.mean <= SIGMA_CUT * e.error:
            break
        points.append((r, math.log(e.mean), e.error / e.mean, e.mean, e.error))
    if len(points) < 2:  # A17c.11: a line through fewer than two points has no slope
        raise ValueError(f"the line correlator is above its noise at {len(points)} distance(s); a fit needs two (A17c.11)")
    slope, slope_error = _weighted_line([(r, y, s) for r, y, s, _, _ in points])
    if slope >= 0.0:  # A17c.11: a decay length needs a correlator that falls with distance
        raise ValueError(f"the line correlator does not fall with distance: slope {slope}")
    xi = -1.0 / slope
    return {"xi": xi, "error": slope_error / (slope * slope),
            "points": [(r, c, err) for r, _, _, c, err in points], "slope": slope}


def plaquette_mass(series):
    """The rate m of the connected plaquette correlator on the torus, C_P(r) = A cosh(m (r - L/2)) for r = 1 to L/2
    (the periodic form, A17c.11): by weighted least squares, the amplitude A solved at each m on a grid of step
    MASS_GRID_STEP from 0.001 to 4, the best m the grid's minimum of chi^2, its error the half-width of the
    interval where chi^2 is within 1 of the minimum. The rate is read in the plaquette channel; its identity with
    the photon's mass is not claimed (A17c.11)."""
    side = series["side"]
    half = side / 2.0
    points = []
    for r in range(1, series["rmax"] + 1):
        e = plaquette_correlator_estimate(series, r)
        if e.error <= 0.0:  # A17c.11: a point with no noise has no weight
            raise ValueError(f"the plaquette correlator at distance {r} has no standard error")
        points.append((r, e.mean, e.error))
    if len(points) < 3:  # A17c.11: one amplitude and one rate need three points to leave a residual
        raise ValueError(f"a cosh fit needs three distances, not {len(points)} (A17c.11)")
    weights = [1.0 / (s * s) for _, _, s in points]

    def fit(m):
        shapes = [math.cosh(m * (r - half)) for r, _, _ in points]
        amplitude = (math.fsum(w * c * g for w, (_, c, _), g in zip(weights, points, shapes))
                     / math.fsum(w * g * g for w, g in zip(weights, shapes)))
        chi2 = math.fsum(w * (c - amplitude * g) ** 2
                         for w, (_, c, _), g in zip(weights, points, shapes))
        return chi2, amplitude

    count = int(round(4.0 / MASS_GRID_STEP))
    grid = [MASS_GRID_STEP * k for k in range(1, count + 1)]
    chis = [fit(m)[0] for m in grid]
    best = min(range(count), key=lambda k: chis[k])
    if best in (0, count - 1):  # A17c.11: the minimum inside the grid, or the grid is too small
        raise ValueError(f"the cosh fit's minimum lies at the edge of the grid, {grid[best]}")
    inside = [grid[k] for k in range(count) if chis[k] <= chis[best] + 1.0]
    chi2, amplitude = fit(grid[best])
    error = (max(inside) - min(inside)) / 2.0
    return {"mass": grid[best], "error": error, "amplitude": amplitude, "chi2": chi2,
            "dof": len(points) - 2, "points": points}


def beta_zero_line(kappa, r):
    """(I_1(kappa)/I_0(kappa))^r as a range: the open Wilson line's correlator at beta = 0 in the unitary gauge. At
    beta = 0 each link has the weight e^(kappa cos(theta + d)), and integrating its angle gives I_1/I_0 times e^(-id),
    the phases telescoping along the line (A17c.11). Exact at every volume."""
    if kappa <= 0.0:  # A17c.11: the closed form is taken at a positive hop
        raise ValueError(f"the hopping coupling is above zero, not {kappa}")
    if r < 1:
        raise ValueError(f"a line has one link or more, not {r}")
    return u1._power(u1.infinite_lattice_plaquette(kappa), r)


def elitzur_orbit_mean(links, phases, side, beta, kappa, copies):
    """The mean of Re phi_x over the sites, in copies of one configuration each shifted by a constant gauge angle
    2 pi k / copies, and the action of each copy. A constant alpha leaves every link unchanged and moves every
    scalar, so the copies have one action (A17c.9). The mean is the trigonometric identity
    sum_k cos(phi + 2 pi k / n) = 0 for n >= 2, so it is zero to rounding by construction (A17c.10); it is not a test
    of the ensemble."""
    if copies < 2:
        raise ValueError(f"a gauge orbit has two copies or more, not {copies}")
    volume = side * side
    total_cos = 0.0
    actions = []
    for k in range(copies):
        shift = TWO_PI * k / copies
        moved_links, moved_phases = gauge_transform(links, phases, side, [shift] * volume)
        actions.append(action(moved_links, moved_phases, side, beta, kappa))
        total_cos += math.fsum(math.cos(p) for p in moved_phases) / volume
    return total_cos / copies, actions


def tree_level_mass_in_lattice_units(kappa, beta):
    """m_gamma a = sqrt(kappa / beta), the tree-level estimate of the module's docstring: a leading order whose
    omitted loop corrections are its model error (A17c.11). It is set beside the plaquette channel's rate and not
    identified with it."""
    _check_kappa(kappa)
    if beta <= 0.0:
        raise ValueError(f"the coupling beta is above zero, not {beta}")
    return math.sqrt(kappa / beta)


def passage_criterion(xi, side):
    """Whether a correlation length xi, in sites, on a side x side torus meets the criterion of the passage a -> 0
    (A17c.12): xi at least PASSAGE_XI_MIN sites, and the side at least PASSAGE_SIDE_FACTOR xi. Both thresholds are
    labelled choices; none derived: the lattice artefact (a/xi)^2 is 0.11 at xi = 3 sites, and the torus's leading
    finite-size term e^(-L/xi) is e^(-4) = 0.018 at L = 4 xi, the orders the choices are read against. The criterion
    is applied only to a length that is the photon's; no run here gives one (A17c.12)."""
    if xi <= 0.0:  # A17c.12: a correlation length is above zero
        raise ValueError(f"the correlation length is above zero, not {xi}")
    met = xi >= PASSAGE_XI_MIN and side >= PASSAGE_SIDE_FACTOR * xi
    return {"met": met, "xi": xi, "side": side}
